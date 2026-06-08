import os
import shutil
from enum import Enum
from pathlib import Path
import docker


class BoincUtils(str, Enum):
    dir_hier_path = "bin/dir_hier_path"
    create_wu = "bin/create_work"


PROJECT_ROOT = os.environ.get("PROJECT_ROOT")
RESOURCE_PATH = Path("/root/host_scripts/src/resources")
master_data = range(1, 301)
chunk_size = 100


class DockerSingleton:
    def __init__(self):
        self.client = docker.from_env()
        # Verify this name matches your `docker ps` exactly!
        self.apache_container = self.client.containers.get("server-apache-1")


docker_cursor = None


def create_work_unit(
    app_name: str,
    wu_name: str,
    wu_template_rel: str,
    result_template_rel: str,
    file_name: str,
    docker_cursor: DockerSingleton,
):
    print(f"Registering workunit for {file_name}")

    # Construct the command string for the Apache container
    cmd = (
        f"{PROJECT_ROOT}/{BoincUtils.create_wu.value} "
        f"--appname {app_name} "
        f"--wu_name {wu_name} "
        f"--wu_template {wu_template_rel} "
        f"--result_template {result_template_rel} "
        f"{file_name}"
    )

    # Execute via the Docker tunnel
    exit_code, raw_output = docker_cursor.apache_container.exec_run(cmd)
    print(raw_output.decode("utf-8").strip())


def create_boinc_file(
    file_name: str, docker_cursor: DockerSingleton, project_root: str
) -> Path:
    cmd = Path(project_root) / BoincUtils.dir_hier_path
    exit_code, cmd_result = docker_cursor.apache_container.exec_run(
        f"{cmd} {file_name}"
    )
    dir_path = Path(cmd_result.decode("utf-8").strip())
    return dir_path


def main():
    global docker_cursor
    if PROJECT_ROOT is None:
        print("Project root is not defined, are you sure you know what you are doing?")
        return
    if docker_cursor is None:
        docker_cursor = DockerSingleton()

    app_name = "vector_sum_app"

    # 1. Copy templates to the official BOINC templates directory
    target_template_dir = Path(PROJECT_ROOT) / "templates"
    shutil.copy(RESOURCE_PATH / "toy_vector_wu.xml", target_template_dir / "toy_vector_wu.xml")
    shutil.copy(RESOURCE_PATH / "toy_vector_result.xml", target_template_dir / "toy_vector_result.xml")

    # Use relative strings for the BOINC command
    wu_template_rel = "templates/toy_vector_wu.xml"
    result_template_rel = "templates/toy_vector_result.xml"

    # 2. Process the Data
    chunks_iterator = [master_data[i:i + chunk_size] for i in range(0, len(master_data), chunk_size)]

    for it_chunk, chunk in enumerate(chunks_iterator):
        file_name = f"vector_{it_chunk:02d}.txt"

        # Ask Apache for the designated storage path
        dir_path = create_boinc_file(file_name, docker_cursor, PROJECT_ROOT)

        # Write the actual data to the file on the shared volume
        chunk_data_str = "\n".join(str(x) for x in chunk)
        dir_path.write_text(chunk_data_str)
        print(f"Wrote {len(chunk)} lines to {dir_path}")

        # Tell Apache to officially register the task
        create_work_unit(
            app_name=app_name,
            wu_name=f"wu_vector_{it_chunk:02d}",
            wu_template_rel=wu_template_rel,
            result_template_rel=result_template_rel,
            file_name=file_name,
            docker_cursor=docker_cursor
        )

if __name__ == "__main__":
    main()
