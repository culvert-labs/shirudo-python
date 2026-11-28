#!/usr/bin/env bash
# Run from the patched upstream checkout with the VM evidence directory.
set -euo pipefail
data=$(realpath "${1:?supply the VM evidence directory}")
name=shirudo-test-lifecycle
digest=$(jq -er '.payload_sha256' "$data/upatch.json")
for state in boot reinit loaded unloaded; do
    dir=$data/$state
    args=()
    case $state in
        loaded) args=(upatch_load "$name" "$digest") ;;
        unloaded) args=(upatch_unload "$name" "$digest") ;;
    esac
    python3 testing/functional/tpm/t4102-tpm-chain.py "$dir/eventlog.jsonl" \
        "$dir/default.json" "$dir/explicit.json" "${args[@]}"
    printf '%s ' "$state"
    jq -c '.tpm.eventlog | {entries, bytes, types: [.events[].type]}' "$dir/explicit.json"
done
python3 - "$data" <<'PY'
import sys
from pathlib import Path

root = Path(sys.argv[1])
boot, reinit, loaded, unloaded = [
    (root / state / "eventlog.jsonl").read_bytes().splitlines(keepends=True)
    for state in ("boot", "reinit", "loaded", "unloaded")
]
assert boot == reinit, "a second init changed a saved record"
assert loaded[:-1] == reinit, "load did not append exactly one record"
assert unloaded[:-1] == loaded, "unload did not append exactly one record"
PY
