import time
from google.genai import types
from ._llm_client import call_llm
from ._execute_tools import dispatch_tool

MAX_ITERATIONS = 15

def run_agent(user_prompt: str, container_id: str) -> tuple[str, dict]:
    contents = [
        types.Content(role="user", parts=[types.Part.from_text(text=user_prompt)])
    ]
    tracked_files = {}
    t0 = time.perf_counter()

    for step in range(1, MAX_ITERATIONS + 1):
        t = time.perf_counter()
        response = call_llm(contents)
        print(f"[timing] step {step} LLM: {time.perf_counter()-t:.1f}s", flush=True)

        model_content = response.candidates[0].content
        contents.append(model_content)

        if not response.function_calls:
            print(f"[Harness] Agent finished. Total: {time.perf_counter()-t0:.1f}s", flush=True)
            return response.text or "Task completed.", tracked_files

        response_parts = []
        for fn_call in response.function_calls:
            print(f"[Harness] Running tool: {fn_call.name}({fn_call.args})", flush=True)
            t = time.perf_counter()
            output = dispatch_tool(fn_call, container_id, tracked_files)
            print(f"[timing] step {step} tool {fn_call.name}: {time.perf_counter()-t:.1f}s", flush=True)
            print(f"[output] {output[:200]!r}", flush=True)
            response_parts.append(
                types.Part.from_function_response(
                    name=fn_call.name,
                    response={"result": output},
                )
            )

        contents.append(types.Content(role="user", parts=response_parts))

    print(f"[Harness] Max iterations hit. Total: {time.perf_counter()-t0:.1f}s", flush=True)
    return "Stopped: Max iterations reached.", tracked_files