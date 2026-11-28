#!/usr/bin/env python3
"""Stage the three reviewed patches in independent upstream worktrees."""

import argparse
import hashlib
from pathlib import Path
import subprocess


UPSTREAM = "https://github.com/shirudo-dev/shirudo.git"
BASE = "dbdb125edbdf2cc83344669cd50f8c07d723668a"
PACKET = Path(__file__).resolve().parent
CHANGES = (
    (
        "hostname", "docs/report-hostname-redaction", "hostname.patch",
        "631c780e6c75c46f7e3b289051b6eb67db8d251d72cc69a30a7ad1c5ce3b78b7",
        {"Documentation/operate/troubleshoot/bug-report.rst"},
    ),
    (
        "ci-reporter", "ci/main-status-read-failure", "main-status-retry.patch",
        "75f899b6649580d54207cddec95e47b8a5d61ed2da5e3f092c155c914c0e182b",
        {
            ".github/scripts/main-status.sh",
            "Documentation/contribute/testing/test-coverage.rst",
            "testing/ci-checks/t0011-main-status.sh",
        },
    ),
    (
        "eventlog", "testing/target-status-eventlog", "status-eventlog.patch",
        "c6b9a8acd742bfd9c1a2d931a4c1892019f0fbfb3fce14b75b3cf22111fb28a6",
        {
            "Documentation/contribute/testing/test-coverage.rst",
            "testing/functional/tpm/t4102-tpm-chain.py",
            "testing/functional/tpm/t4102-tpm-chain.sh",
        },
    ),
)


def git(cwd, *args, capture=False):
    return subprocess.run(
        ["git", *args], cwd=cwd, check=True, text=True, stdout=subprocess.PIPE if capture else None,
    ).stdout


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path, help="new directory for the review worktrees")
    args = parser.parse_args()
    destination = args.directory.resolve()
    if destination.exists():
        parser.error(f"choose a new directory: {destination}")

    for name, _, filename, checksum, _ in CHANGES:
        patch = PACKET / name / filename
        if hashlib.sha256(patch.read_bytes()).hexdigest() != checksum:
            raise SystemExit(f"SHA-256 mismatch: {patch}")

    destination.mkdir(parents=True)
    repo = destination / "upstream"
    git(destination, "clone", "--depth=1", "--branch", "main", "-c", "core.autocrlf=false", UPSTREAM, str(repo))
    actual = git(repo, "rev-parse", "HEAD", capture=True).strip()
    if actual != BASE:
        raise SystemExit(f"Upstream main moved to {actual}. Refresh the packet against that revision before staging.")

    for name, branch, filename, _, expected_paths in CHANGES:
        worktree = destination / name
        patch = str(PACKET / name / filename)
        git(repo, "worktree", "add", "-b", branch, str(worktree), BASE)
        git(worktree, "apply", "--check", "--index", patch)
        git(worktree, "apply", "--index", patch)
        git(worktree, "diff", "--cached", "--check")
        paths = git(worktree, "diff", "--cached", "--name-only", capture=True).splitlines()
        if set(paths) != expected_paths:
            raise SystemExit(f"Unexpected paths in {branch}: {paths}")
        git(worktree, "diff", "--exit-code")
        print(f"{branch} staged and unsigned in {worktree}")


if __name__ == "__main__":
    main()
