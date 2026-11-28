"""Stage approved 0.1.0rc1 bytes or verify their production PyPI downloads."""

import argparse
import hashlib
import json
from pathlib import Path
import tarfile
import time
from urllib.error import HTTPError
from urllib.request import urlopen


RECEIPT = "https://raw.githubusercontent.com/culvert-labs/shirudo-python/d6d264823f1d0fb89a9b670d983d6ef3bda4fb06/candidates/0.1.0rc1"
REGISTRY = "https://pypi.org/pypi/shirudo-python/0.1.0rc1/json"
WHEEL = "shirudo_python-0.1.0rc1-py3-none-any.whl"
SDIST = "shirudo_python-0.1.0rc1.tar.gz"
HASHES = {
    WHEEL: "f381c8d7501733e3ef5847ed4c78fc3c247b7c88d5a73838f788d10f96a07732",
    SDIST: "4299b754e1aa8a5a903b5bedb8e8a416efdbd2ad68143aaf9ffa936912f1bc20",
}


def registry_files():
    try:
        with urlopen(REGISTRY, timeout=30) as response:
            release = json.load(response)
    except HTTPError as error:
        if error.code == 404:
            return {}
        raise
    files = {}
    for item in release["urls"]:
        name = item["filename"]
        if HASHES.get(name) != item["digests"]["sha256"] or name in files or item["yanked"]:
            raise ValueError(f"Unexpected or yanked PyPI file: {name}")
        files[name] = item["url"]
    return files


def download(url, path):
    with urlopen(url, timeout=30) as response:
        content = response.read()
    digest = hashlib.sha256(content).hexdigest()
    if digest != HASHES[path.name]:
        raise ValueError(f"Digest mismatch for {path.name}")
    path.write_bytes(content)
    print(f"{digest}  {path.name}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("stage", "verify"))
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    args.output.mkdir()  # A fresh directory prevents stale files from being uploaded.
    published = registry_files()
    if args.action == "stage":
        for name in HASHES.keys() - published.keys():
            download(f"{RECEIPT}/{name}", args.output / name)
        return
    for _ in range(12):
        if published.keys() == HASHES.keys():
            break
        time.sleep(5)
        published = registry_files()
    if published.keys() != HASHES.keys():
        raise RuntimeError(f"Incomplete registry release at {REGISTRY}")
    print(REGISTRY)
    for name, url in published.items():
        download(url, args.output / name)
    (args.output / "requirements.txt").write_text(
        f"shirudo-python==0.1.0rc1 --hash=sha256:{HASHES[WHEEL]}\n", encoding="ascii"
    )
    with tarfile.open(args.output / SDIST) as archive:
        archive.extractall(args.output, filter="data")


if __name__ == "__main__":
    main()
