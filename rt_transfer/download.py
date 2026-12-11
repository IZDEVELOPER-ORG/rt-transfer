"""Download CSV exports from Review Tool."""
import argparse
from pathlib import Path

from rt_transfer.connection import cache_is_fresh, load_yaml, post_form, write_atomic


def download_csv(action, id_field, item_id, dest, cache_minutes, max_attempts):
    dest = Path(dest)
    if cache_is_fresh(dest, cache_minutes):
        print("cached {}".format(dest))
        return dest

    text = post_form(action, {id_field: item_id}, max_attempts=max_attempts)
    write_atomic(dest, text)
    print("saved {} ({} bytes)".format(dest, len(text)))
    return dest


def run(config):
    output_dir = Path(config["output_dir"])
    cache_minutes = float(config.get("cache_minutes", 0))
    max_attempts = int(config.get("max_attempts", 3))
    projects = config.get("projects") or []
    versions = config.get("versions") or []
    version_results = config.get("version_results") or []
    if not projects and not versions and not version_results:
        raise SystemExit("Config has no projects, versions, or version_results.")

    saved = []
    for project_id in projects:
        saved.append(download_csv(
            "ExportImagesData",
            "projectId",
            project_id,
            output_dir / "{}.csv".format(project_id),
            cache_minutes,
            max_attempts,
        ))
    for version_id in versions:
        saved.append(download_csv(
            "ExportVersion",
            "versionId",
            version_id,
            output_dir / "versions" / "{}.csv".format(version_id),
            cache_minutes,
            max_attempts,
        ))
    for version_id in version_results:
        saved.append(download_csv(
            "ExportEvents",
            "versionId",
            version_id,
            output_dir / "version_results" / "{}.csv".format(version_id),
            cache_minutes,
            max_attempts,
        ))
    return saved


def main(argv=None):
    parser = argparse.ArgumentParser(description="Download CSV files from Review Tool")
    parser.add_argument("--config", default="configs/download.yaml")
    args = parser.parse_args(argv)
    run(load_yaml(args.config))


if __name__ == "__main__":
    main()
