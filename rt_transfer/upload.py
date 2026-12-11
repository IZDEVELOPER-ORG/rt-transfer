"""Upload one results file to Review Tool as a version."""
import argparse
import io
from pathlib import Path

from rt_transfer.connection import connection, load_yaml

import grequests
import pandas as pd


def upload_version(
        project_id,
        results_path,
        version_name,
        version_description,
        is_add_empties=True,
        max_attempts=10,
):
    source = Path(results_path) / "rt_{}.txt".format(project_id)
    if not source.is_file():
        raise FileNotFoundError(str(source))

    frame = pd.read_csv(source)
    stream = io.StringIO()
    frame.to_csv(stream, index=False)
    payload = stream.getvalue()

    base_url, username, password = connection()
    url = "{}/Review/VersionUploadExt".format(base_url)
    data = {
        "projectId": project_id,
        "isAddEmpties": "true" if is_add_empties else "false",
        "username": username,
        "password": password,
        "versionName": version_name,
        "versionDescription": version_description,
    }

    last_status = None
    last_body = ""
    for attempt in range(1, max_attempts + 1):
        request = grequests.post(
            url,
            files={"fileVersion": ("version.txt", payload, "text/plain")},
            data=data,
        )
        response = grequests.map([request])[0]
        if response is None:
            print("attempt {}/{}: no response".format(attempt, max_attempts))
            continue

        last_status = response.status_code
        last_body = response.content.decode(errors="replace")
        print(last_status, last_body[:200])
        if last_status == 500:
            break
        if last_status == 200 and last_body == "True":
            print("uploaded project {} as {}".format(project_id, version_name))
            return

    raise RuntimeError(
        "upload failed after {} attempts: HTTP {}, body {!r}".format(
            max_attempts, last_status, last_body[:200]
        )
    )


def run(config):
    upload_version(
        project_id=config["project_id"],
        results_path=config["results_path"],
        version_name=config["version_name"],
        version_description=config["version_description"],
        is_add_empties=bool(config.get("is_add_empties", True)),
        max_attempts=int(config.get("max_attempts", 10)),
    )


def main(argv=None):
    parser = argparse.ArgumentParser(description="Upload a results file to Review Tool")
    parser.add_argument("--config", default="configs/upload.yaml")
    args = parser.parse_args(argv)
    run(load_yaml(args.config))


if __name__ == "__main__":
    main()
