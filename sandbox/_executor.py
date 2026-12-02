import base64
import docker

docker_client = docker.from_env()

def exec_command(container_id: str, command: str) -> str:
    container = docker_client.containers.get(container_id)
    # 'timeout 20s' prevents infinite loops or hung servers from freezing the request
    exit_code, output = container.exec_run(
        ["/bin/sh", "-c", f"timeout 20s /bin/sh -c {command!r}"],
        workdir="/workspace",
    )
    if exit_code == 124:
        return "[exit 124] Error: Command timed out after 20 seconds."
    return f"[exit {exit_code}]\n{output.decode('utf-8', errors='replace')}"

def write_sandbox_file(container_id: str, path: str, content: str) -> None:
    encoded = base64.b64encode(content.encode("utf-8")).decode("ascii")
    exec_command(container_id, f"mkdir -p $(dirname '{path}') && echo '{encoded}' | base64 -d > '{path}'")