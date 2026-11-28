#!/usr/bin/env bash
# Run from the pinned upstream checkout on the official VM host.
set -euo pipefail

test "$(git rev-parse HEAD)" = dbdb125edbdf2cc83344669cd50f8c07d723668a
out=$(realpath -m "${1:?supply a new evidence directory}")
mkdir "$out"
export VM_NAME=eventlog-review LOCAL_STACK=0 TEST_VM_TIMEOUT=900
export TEST_VM_ROOTFS_URL=https://cloud-images.ubuntu.com/releases/server/26.04/release-20261108/ubuntu-26.04-server-cloudimg-amd64.img
export TEST_VM_ROOTFS_SHA256=7b90593f5532b49b7e3fe3d2743f0d1f0d822e5b07cebcd8e00c0df8069ecab9
test ! -e "build/test-vm/vms/$VM_NAME"
make -j"$(nproc)"
make -j"$(nproc)" shirudo-build
export PATH="$PWD:$PWD/tools/shirudo-build:$PATH"

guest() {
    VM_SSH_COMMAND="$1" make --no-print-directory -s -C testing vm-ssh
}

capture() {
    local dir="$out/$1" guestdir="/tmp/eventlog-review/$1" tail=""
    case $1 in
        loaded) tail="upatch_load shirudo-test-lifecycle $digest" ;;
        unloaded) tail="upatch_unload shirudo-test-lifecycle $digest" ;;
    esac
    mkdir "$dir"
    guest "umask 077 && mkdir -p $guestdir && cd $guestdir &&
        cat /var/lib/shirudo/eventlog >eventlog.jsonl &&
        shirudo-runtime status --json >default.json &&
        shirudo-runtime status --json --include-eventlog >explicit.json &&
        cmp eventlog.jsonl /var/lib/shirudo/eventlog"
    for file in eventlog.jsonl default.json explicit.json; do
        guest "cat $guestdir/$file" >"$dir/$file"
    done
    jq -e '.is_target and .tpm.bound_in == "initrd"' "$dir/default.json" >/dev/null
    guest "cd $guestdir && python3 /workspace/shirudo/testing/functional/tpm/t4102-tpm-chain.py eventlog.jsonl default.json explicit.json $tail"
}

trap 'make -C testing vm-stop VM_NAME="$VM_NAME" >/dev/null || true' EXIT
make -C testing vm VM_NAME="$VM_NAME" </dev/null
# Build and boot from pristine source, then expose the regression helper to the guest.
git apply --check ../docs/upstream-eventlog/status-eventlog.patch
git apply ../docs/upstream-eventlog/status-eventlog.patch
fixture=/mnt/shirudo-bundle/fixtures/shirudo-test-lifecycle
guest "shirudo-runtime upatch info --json $fixture.upatch" >"$out/upatch.json"
digest=$(jq -er '.payload_sha256 | select(test("^[a-f0-9]{64}$"))' "$out/upatch.json")
capture boot
guest 'shirudo-runtime init'
capture reinit
cmp "$out/boot/eventlog.jsonl" "$out/reinit/eventlog.jsonl"
guest "shirudo-runtime upatch load $fixture.upatch"
capture loaded
guest "shirudo-runtime upatch unload $fixture.unload.upatch"
capture unloaded
