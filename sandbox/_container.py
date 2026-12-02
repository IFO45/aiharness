import docker

docker_client = docker.from_env()

def create_sandbox(image: str = "python:3.11-slim") -> str:
    container = docker_client.containers.run(
        image=image,
        command="sleep infinity",
        working_dir="/workspace",
        detach=True,
        mem_limit="512m",
        network_disabled=True,  # Isolate network by default
    )
    container.exec_run("mkdir -p /workspace")
    return container.id

def destroy_sandbox(container_id: str) -> None:
    container = docker_client.containers.get(container_id)
    container.remove(force=True)