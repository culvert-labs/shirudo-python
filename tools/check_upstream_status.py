"""Compare two Shirudo Git trees and read the documented report as inert data."""

import argparse
from dataclasses import asdict
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import textwrap
from urllib.parse import quote_from_bytes

from shirudo_python import (
    StatusFormatError, StatusLimitError, UnsupportedSchemaError,
    parse_status, parse_status_bounded, parse_status_report,
)


BASELINE = "dbdb125edbdf2cc83344669cd50f8c07d723668a"
UPSTREAM = "https://github.com/shirudo-dev/shirudo"
FORMAT = "Documentation/reference/formats/status-json.rst"
WATCHED = (
    FORMAT, "Documentation/reference/cli/status.rst", "Documentation/operate/run/read-status.rst",
    "builtin-status.c", "util/bpm_tree_state.c", "util/bpm_tree*.h", "util/conditions.*",
    "util/sysinfo.*", "util/upatch_table.*", "util/eventlog.*", "util/chain*",
    "util/measured.*", "util/tpm.*", "util/image_runtime.*", "util/identity.*",
    "util/json*", "util/integrity.*", "util/tamper.*", "util/keyring.*",
    "bpf/lib/tamper.h", "bpf/lib/integrity.h",
    "testing/unit/conditions.c", "testing/unit/sysinfo.c", "testing/functional/*status*.sh",
    "testing/functional/tamperproof/t6004-conditions.sh",
)


def git(repository, *args):
    return subprocess.check_output(["git", "-C", str(repository), *args], timeout=120)


def example(repository, revision):
    obj = f"{revision}:{FORMAT}"
    if int(git(repository, "cat-file", "-s", obj)) > 1024 * 1024:
        raise ValueError("format document exceeds the 1 MiB tracking limit")
    lines = git(repository, "cat-file", "blob", obj).decode("utf-8").splitlines()
    heading = lines.index("Example")
    if not re.fullmatch(r"-{3,}", lines[heading + 1]):
        raise ValueError("missing Example section underline")
    for index in range(heading + 2, len(lines)):
        if lines[index] == ".. code-block:: json":
            block = []
            for line in lines[index + 1:]:
                if line and not line[0].isspace():
                    break
                block.append(line)
            if any(line.strip() for line in block):
                return textwrap.dedent("\n".join(block)).strip()
            break
        if re.fullmatch(r"[-=]{3,}", lines[index]):
            break
    raise ValueError("missing JSON example in the Example section")


def write_go_case(path, revision, payload, expectation):
    manifest = {
        "profile": "shirudo-status-summary-v1",
        "upstream_commit": revision,
        "cases": [{"name": "upstream-documented-example", "text": payload, **expectation}],
    }
    with path.open("x", encoding="utf-8") as output:
        json.dump(manifest, output, ensure_ascii=True)


def check_example(repository, revision, go_case):
    payload = example(repository, revision)
    try:
        bounded = parse_status_bounded(payload)
    except StatusFormatError as exc:
        if go_case is not None:
            if isinstance(exc, UnsupportedSchemaError):
                outcome = "unsupported_schema"
            elif isinstance(exc, StatusLimitError):
                outcome = "limit"
            else:
                outcome = "invalid"
            write_go_case(go_case, revision, payload, {"error": outcome})
        raise
    if go_case is not None:
        write_go_case(go_case, revision, payload, {"want": asdict(bounded)})
    if parse_status_report(payload).summary != bounded or parse_status(payload) != bounded:
        raise ValueError("the three SDK readers disagree on the example summary")


def compare(repository, baseline, candidate, go_case=None):
    print(f"Baseline `{baseline}`, candidate `{candidate}`")
    print(f"\n[Upstream comparison]({UPSTREAM}/compare/{baseline}...{candidate})\n")
    changed = git(repository, "diff", "--no-ext-diff", "--no-textconv", "--no-renames",
                  "--name-only", "-z", baseline, candidate, "--", *WATCHED).split(b"\0")[:-1]
    if changed:
        print(f"Review requested. {len(changed)} watched paths changed since the evidence baseline.\n")
        for path in changed[:50]:
            print(f"- `{quote_from_bytes(path)}`")
        if len(changed) > 50:
            print(f"- {len(changed) - 50} further paths in the comparison")
    else:
        print("No changes in watched status paths.")

    revisions = (("Baseline and candidate", baseline),) if baseline == candidate else (
        ("Baseline", baseline), ("Candidate", candidate)
    )
    for label, revision in revisions:
        try:
            check_example(repository, revision, go_case if revision == candidate else None)
        except StatusFormatError as exc:
            print(f"\n{label} documented example rejected by the SDK ({type(exc).__name__}).")
            return False
        except (ValueError, IndexError, subprocess.CalledProcessError) as exc:
            print(f"\n{label} example probe could not complete ({type(exc).__name__}).")
            return False
        print(f"\n{label} documented example passed all three readers.")
    return True


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repository", type=Path, help="read an existing local upstream Git repository")
    parser.add_argument("--candidate", help="full upstream commit SHA (defaults to upstream main)")
    parser.add_argument("--go-case", type=Path, help="write a new Go conformance manifest for the candidate example")
    args = parser.parse_args()
    if args.candidate and not re.fullmatch(r"[0-9a-f]{40}", args.candidate):
        parser.error("--candidate must be a full lowercase commit SHA")
    if args.go_case and args.go_case.exists():
        parser.error("--go-case requires a new output file")

    with tempfile.TemporaryDirectory() as scratch:
        if args.repository:
            repository = args.repository
            ref = args.candidate or "refs/heads/main"
        else:
            repository = Path(scratch)
            git(repository, "init", "--bare", "--quiet")
            git(repository, "remote", "add", "upstream", UPSTREAM + ".git")
            target = args.candidate or "refs/heads/main"
            ref = "refs/tracking/candidate"
            git(repository, "fetch", "--quiet", "--no-tags", "--depth=1", "--filter=blob:none",
                "--no-recurse-submodules", "upstream", f"{BASELINE}:refs/tracking/baseline", f"{target}:{ref}")
        candidate = git(repository, "rev-parse", "--verify", ref + "^{commit}").decode("ascii").strip()
        return 0 if compare(repository, BASELINE, candidate, args.go_case) else 1


if __name__ == "__main__":
    try:
        result = main()
    except (OSError, subprocess.SubprocessError) as exc:
        print(f"Upstream Git inspection failed ({type(exc).__name__}). Check the fetch or local repository.",
              file=sys.stderr)
        result = 2
    raise SystemExit(result)
