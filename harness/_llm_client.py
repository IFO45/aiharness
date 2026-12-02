import time
import httpx
from google import genai
from google.genai import types, errors
from ._tools import TOOLS_SCHEMA

client = genai.Client(http_options=types.HttpOptions(timeout=25_000))

SYSTEM_PROMPT = (
    "You are a coding agent working in /workspace. "
    "The sandbox has NO internet and NO pip; use Python 3.11 stdlib only. "
    "Be efficient: write the file, run it once, and if the output is correct "
    "reply with a short final answer and call no more tools."
)

MODELS = ["gemini-3.6-flash", "gemini-3.8-flash", "gemini-3.5-flash-lite"]

_unhealthy_until: dict[str, float] = {}
_no_thinking_cfg: set[str] = set()   # models that rejected thinking_config

def _config(model: str) -> types.GenerateContentConfig:
    kwargs = dict(system_instruction=SYSTEM_PROMPT, tools=TOOLS_SCHEMA)
    if model not in _no_thinking_cfg:
        kwargs["thinking_config"] = types.ThinkingConfig(thinking_budget=0)
    return types.GenerateContentConfig(**kwargs)

def _mark_bad(model: str, seconds: int = 300):
    _unhealthy_until[model] = time.time() + seconds

def _ordered_models() -> list[str]:
    now = time.time()
    healthy = [m for m in MODELS if _unhealthy_until.get(m, 0) <= now]
    return healthy + [m for m in MODELS if m not in healthy]

def call_llm(contents: list):
    last_err = None

    for model in _ordered_models():
        for _ in range(2):   # 2nd pass only used after dropping thinking_config
            t = time.perf_counter()
            try:
                resp = client.models.generate_content(
                    model=model, contents=contents, config=_config(model)
                )
                print(f"[LLM] {model} ok in {time.perf_counter()-t:.1f}s", flush=True)
                return resp

            except errors.APIError as e:
                last_err = e
                print(f"[LLM] {model} failed {e.code} {e.status}: {e.message}", flush=True)

                if e.code == 400 and model not in _no_thinking_cfg:
                    _no_thinking_cfg.add(model)       # retry same model without it
                    print(f"[LLM] retrying {model} without thinking_config", flush=True)
                    continue
                if e.code == 429:
                    _mark_bad(model, 120)             # rate limited: skip for 2 min
                elif e.code in (500, 502, 503, 504):
                    _mark_bad(model, 300)
                break                                  # go to next model

            except httpx.TimeoutException as e:
                last_err = e
                print(f"[LLM] {model} timeout", flush=True)
                _mark_bad(model, 300)
                break

    raise last_err