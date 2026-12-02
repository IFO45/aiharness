from sandbox import exec_command, write_sandbox_file

def dispatch_tool(fn_call, container_id: str, tracked_files: dict) -> str:
    name = fn_call.name
    args = fn_call.args or {}

    if name == "write_file":
        write_sandbox_file(container_id, args["path"], args["content"])
        tracked_files[args["path"]] = args["content"]
        return f"Successfully wrote {args['path']}"

    if name == "run_command":
        return exec_command(container_id, args["command"])

    return f"Unknown tool: {name}"