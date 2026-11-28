# Status eventlog on a real target

Two independent official VM runs matched the documented status projection after boot, repeated initialization, signed load and signed unload. The contribution adds upstream regression coverage for that behavior.

The upstream contract describes `tpm.eventlog.entries` and `bytes` in ordinary status JSON. With `--include-eventlog`, status also lists one projected object per completed record, in file order. The saved log carries additional fields. The comparison uses the timestamp, type and digest of each record, the init set digest, and each upatch name and payload digest. [Status format](https://github.com/shirudo-dev/shirudo/blob/dbdb125edbdf2cc83344669cd50f8c07d723668a/Documentation/reference/formats/status-json.rst) · [Saved log format](https://github.com/shirudo-dev/shirudo/blob/dbdb125edbdf2cc83344669cd50f8c07d723668a/Documentation/reference/eventlog.rst)

## How the observation works

The community runner checks out upstream `dbdb125edbdf2cc83344669cd50f8c07d723668a`, stages the official test kernel, builds the unmodified producer, and boots its QEMU target with a software TPM. It uses upstream's signed `shirudo-test-lifecycle` fixture and its paired unload file. On each checkpoint it copies `/var/lib/shirudo/eventlog`, runs ordinary and opt-in status, and compares the saved bytes with the file again after both reads. A concurrent append during either status command invalidates that observation. [Capture script](capture.sh) · [Runner](../../.github/workflows/upstream-eventlog-review.yml)

The post-boot comparison runs after the initrd and root filesystem have completed initialization. The next checkpoint runs `init` again on the same boot. The following two checkpoints load and unload the signed fixture. The replay requires the repeated init to preserve every saved byte and each measured operation to append exactly one record while preserving every preceding record. It compares the final operation with the signed fixture's independently queried name and payload digest. [Replay script](replay.sh)

## Observed behavior

The first independent VM run produced the following observations. The ordinary report omitted the `events` member at every checkpoint. Both reports agreed with the saved file's byte size and record count. The opt-in report matched the projected fields of every record in file order. [First run](https://github.com/culvert-labs/shirudo-python/actions/runs/46124546401)

| Checkpoint | Completed records | Saved bytes | Last record |
| --- | ---: | ---: | --- |
| Post-boot | 1 | 1,975 | `init` |
| Repeated init | 1 | 1,975 | Same `init` |
| Signed fixture loaded | 2 | 2,328 | `upatch_load` |
| Signed fixture unloaded | 3 | 2,683 | `upatch_unload` |

The first capture archive had SHA-256 `85101dea24428736817cbf06e9fd09b1337836b9fa29d635bda4c1a965313238`. A second independent capture reproduced all four counts, byte sizes and event sequences with its own boot records. Its archive had SHA-256 `5df37568d1f5cdd23187cc776a1a0ede802739b19fad0d2ef97bc33968204eb1`. Both downloads matched GitHub's artifact digests and passed offline replay on Windows. Six separate edits to temporary copies of each run's authentic reports each caused the test to fail: reversed event order, wrong count, wrong byte size, wrong fixture name, missing opt-in events and unexpected default events. These edits test the assertions and were never emitted by the producer. [Second capture and suite run](https://github.com/culvert-labs/shirudo-python/actions/runs/46124730595)

## Upstream regression

The unsigned patch extends the existing t4102 TPM target test before the load, immediately after it, and immediately after unload. A small Python helper compares the saved log with both reports. The existing TAP harness still owns the signed operation, cleanup and register checks. This patch changes the regression suite and its coverage inventory. [Patch](status-eventlog.patch) · [Existing host-side test for incomplete and malformed records](https://github.com/shirudo-dev/shirudo/blob/dbdb125edbdf2cc83344669cd50f8c07d723668a/testing/functional/tpm/t4007-status-eventlog.sh)

The complete patched test passed all 15 TAP cases on a fresh target using `make -C testing vm-test-tpm` with the t4102 filename filter. The documentation consistency check, shell syntax check and diff check also passed. Independent Codex review identified a portability issue in the community capture script: a guest that copies its workspace during boot can miss a helper added afterward. The verified script reads the helper through the VM's read-only source mount. [TAP transcript](t4102.tap) · [Verification job](https://github.com/culvert-labs/shirudo-python/actions/runs/46124730595/job/140916714150)

The test needs a quiescent target because the two status calls and the file read happen separately. It checks normal complete records and allows additive fields in the projection. Replaying these observations establishes agreement for a single boot of this producer revision. A second call to `init` does not exercise a reboot or a log spanning several boots. No SDK change is required to run the comparison.

## Reproduce

From this packet directory, use Bash, Git, Python 3, jq and unzip to replay the original VM output. The retained archive is the byte-for-byte download from Actions. It contains the saved JSONL and both complete status reports for every checkpoint, plus the fixture metadata. [Capture archive](observations.zip)

```sh
packet=$PWD
work=$(mktemp -d)
printf '%s  %s\n' 85101dea24428736817cbf06e9fd09b1337836b9fa29d635bda4c1a965313238 observations.zip | sha256sum -c -
printf '%s  %s\n' c6b9a8acd742bfd9c1a2d931a4c1892019f0fbfb3fce14b75b3cf22111fb28a6 status-eventlog.patch | sha256sum -c -
unzip -q observations.zip -d "$work/data"
git clone https://github.com/shirudo-dev/shirudo.git "$work/shirudo"
cd "$work/shirudo"
git switch --detach dbdb125edbdf2cc83344669cd50f8c07d723668a
git apply --check "$packet/status-eventlog.patch"
git apply "$packet/status-eventlog.patch"
bash "$packet/replay.sh" "$work/data"
```

The workflow includes the Ubuntu host setup, pinned kernel and root image, in-guest commands and a fresh target-suite run. The patch is a candidate for a separate human submission. The evidence and capture harness stay in the community record.
