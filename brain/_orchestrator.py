import time
from sandbox import create_sandbox, destroy_sandbox
from harness import run_agent
from db import persist_run

def process_prompt(prompt: str) -> dict:
    t = time.perf_counter()
    container_id = create_sandbox()
    print(f"[timing] create_sandbox: {time.perf_counter()-t:.1f}s", flush=True)
    try:
        final_response, generated_files = run_agent(prompt, container_id)

        t = time.perf_counter()
        run_id = persist_run(prompt, final_response, generated_files)
        print(f"[timing] persist_run: {time.perf_counter()-t:.1f}s", flush=True)

        return {
            "run_id": run_id,
            "response": final_response,
            "files": list(generated_files.keys()),
        }
    finally:
        t = time.perf_counter()
        destroy_sandbox(container_id)
        print(f"[timing] destroy_sandbox: {time.perf_counter()-t:.1f}s", flush=True)