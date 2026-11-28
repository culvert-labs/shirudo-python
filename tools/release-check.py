"""Build the committed source twice and test its distributions (Python 3.12+)."""

import argparse
import gzip
import hashlib
import os
import shutil
import subprocess
import sys
import tarfile
import tempfile
import venv
from email.parser import BytesParser
from importlib.metadata import version
from pathlib import Path
from zipfile import ZipFile

import tomllib


def normalize_sdist(raw: Path, dest: Path, epoch: int) -> None:
    # Setuptools preserves checkout ownership and times in tar members and
    # the build time in the gzip header. Keep the backend-selected file bytes.
    with (
        tarfile.open(raw) as source,
        dest.open("xb") as out,
        gzip.GzipFile(filename="", fileobj=out, mode="wb", mtime=epoch) as zipped,
        tarfile.open(fileobj=zipped, mode="w|", format=tarfile.PAX_FORMAT) as target,
    ):
        for member in sorted(source.getmembers(), key=lambda item: item.name):
            if not (member.isfile() or member.isdir()):
                raise ValueError(f"unexpected sdist member type for {member.name}")
            member.uid = member.gid = 0
            member.uname = member.gname = ""
            member.mtime = epoch
            member.pax_headers = {}
            member.mode = 0o755 if member.isdir() or member.mode & 0o111 else 0o644
            target.addfile(
                member, source.extractfile(member) if member.isfile() else None
            )


def build_pair(root: Path, snapshot: Path, epoch: int, project: dict) -> Path:
    source, artifacts = root / "source", root / "artifacts"
    artifacts.mkdir(parents=True)
    with tarfile.open(snapshot) as archive:
        archive.extractall(source, filter="data")
    env = {
        **os.environ,
        "SOURCE_DATE_EPOCH": str(epoch),
        "PYTHONHASHSEED": "0",
        "TZ": "UTC",
    }
    build = [sys.executable, "-I", "-m", "build", "--no-isolation"]
    subprocess.run(
        [*build, "--sdist", "--outdir", root / "raw", source], check=True, env=env
    )
    (raw,) = (root / "raw").glob("*.tar.gz")
    sdist = artifacts / raw.name
    normalize_sdist(raw, sdist, epoch)
    with tarfile.open(sdist) as archive:
        archive.extractall(root / "unpacked", filter="data")
    (unpacked,) = (root / "unpacked").iterdir()
    subprocess.run(
        [*build, "--wheel", "--outdir", artifacts, unpacked], check=True, env=env
    )
    (wheel,) = artifacts.glob("*.whl")
    with ZipFile(wheel) as package:
        (metadata,) = (
            name for name in package.namelist() if name.endswith(".dist-info/METADATA")
        )
        wheel_meta = package.read(metadata)
    for encoded in (wheel_meta, (unpacked / "PKG-INFO").read_bytes()):
        meta = BytesParser().parsebytes(encoded)
        if (meta["Name"], meta["Version"]) != (project["name"], project["version"]):
            raise ValueError("distribution metadata differs from pyproject.toml")
    return artifacts


def checksums(folder: Path) -> dict[str, str]:
    result = {}
    for file in folder.iterdir():
        with file.open("rb") as stream:
            result[file.name] = hashlib.file_digest(stream, "sha256").hexdigest()
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tag", help="expected tag, e.g. v0.1.0.dev1")
    parser.add_argument("--out", type=Path, help="new directory for the verified files")
    args = parser.parse_args()
    repo = Path(__file__).resolve().parents[1]
    git = ["git", "-C", repo]
    commit = subprocess.check_output([*git, "rev-parse", "HEAD"], text=True).strip()
    epoch = int(subprocess.check_output([*git, "log", "-1", "--format=%ct", commit]))
    project = tomllib.loads(
        subprocess.check_output([*git, "show", f"{commit}:pyproject.toml"]).decode()
    )["project"]
    if args.tag is not None and args.tag != "v" + project["version"]:
        parser.error(f"tag must match project.version ({project['version']})")
    if args.tag:
        tagged = subprocess.run(
            [
                *git,
                "rev-parse",
                "--verify",
                "--quiet",
                f"refs/tags/{args.tag}^{{commit}}",
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        if tagged.returncode == 0 and tagged.stdout.strip() != commit:
            parser.error("the existing tag names a different commit")

    with tempfile.TemporaryDirectory() as temp:
        root = Path(temp)
        snapshot = root / "source.tar"
        subprocess.run(
            [*git, "archive", "--format=tar", "-o", snapshot, commit], check=True
        )
        first, second = [
            build_pair(root / n, snapshot, epoch, project) for n in ("one", "two")
        ]
        hashes = checksums(first)
        if hashes != checksums(second):
            raise RuntimeError("the two clean builds differ")

        # Discover tests from the packaged sdist and import the wheel from an
        # isolated interpreter outside the source tree (including on Windows).
        venv.create(root / "venv", with_pip=True)
        python = (
            root / "venv" / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
        )
        (wheel,) = first.glob("*.whl")
        subprocess.run(
            [python, "-I", "-m", "pip", "install", "--no-index", "--no-deps", wheel],
            cwd=root,
            check=True,
        )
        (source,) = (root / "one" / "unpacked").iterdir()
        subprocess.run(
            [python, "-I", "-m", "unittest", "discover", "-s", source / "tests"],
            cwd=root,
            check=True,
        )
        sums = "".join(f"{digest}  {name}\n" for name, digest in sorted(hashes.items()))
        print(
            f"Python {sys.version.split()[0]}, build {version('build')}, setuptools {version('setuptools')}"
        )
        print(f"Commit {commit}\nSOURCE_DATE_EPOCH={epoch}\n{sums}", end="")
        if args.out:
            shutil.copytree(first, args.out)
            (args.out / "SHA256SUMS").write_bytes(sums.encode("ascii"))


if __name__ == "__main__":
    main()
