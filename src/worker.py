import os
from enum import Enum
import subprocess
from pathlib import Path


class BoincUtils(str, Enum):
    dir_hier_path = "bin/dir_hier_path"
    create_wu = "bin/create_work"


PROJECT_ROOT = "/home/alvaro-marx/project"
RESOURCE_PATH = Path("/root/host_scripts/src/resources")
TMP_RESOURCE_PATH = Path("~/project/templates/")
master_data = range(1, 301)
chunk_size = 100


def create_work_unit(
    app_name: str,
    wu_name: str,
    wu_template_path: Path,
    result_template_path: Path,
    file_name: str,
):
    print("Registering workunit for {}".format(file_name))
    subprocess.run(
        [
            BoincUtils.create_wu.value,
            "--appname",
            app_name,
            "--wu_name",
            wu_name,
            "--wu_template",
            str(wu_template_path.absolute()),
            "--result_template",
            str(result_template_path.absolute()),
            file_name,
        ],
        check=True,
    )


def create_boinc_file(file_name: str) -> Path:
    path_output = subprocess.check_output([BoincUtils.dir_hier_path.value, file_name])
    dir_path = path_output.decode().strip()
    return Path(dir_path)


def main():
    os.chdir(PROJECT_ROOT)
    chunks_iterator = range(0, len(master_data), chunk_size)
    app_name = "vector_sum_app"

    wu_template = RESOURCE_PATH / "toy_vector_wu.xml"
    result_template = RESOURCE_PATH / "toy_vector_result.xml"

    for it_chunk, chunk in enumerate(chunks_iterator):
        file_name = "vector_{:02d}.txt".format(it_chunk)
        dir_path = str(create_boinc_file(file_name))

        # Write the file and let the context manager close it
        with open(dir_path, "w") as file_to_write:
            chunk_str = "\n".join(
                [str(x) for x in master_data[chunk : chunk + chunk_size]]
            )
            file_to_write.write(chunk_str)

        # Register the WU after the file is safely closed
        create_work_unit(
            app_name=app_name,
            wu_name="wu_chunk_{}".format(it_chunk),
            wu_template_path=wu_template,
            result_template_path=result_template,
            file_name=file_name,
        )
        print("Success! Job {} is ready for dispatch.".format(it_chunk))


if __name__ == "__main__":
    print("Starting...")
    main()
    print("End!")
