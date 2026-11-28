# Target eventlog regression

Review branch `testing/target-status-eventlog`. The patch extends upstream's existing t4102 TPM lifecycle test. It compares the saved log with ordinary and opt-in status before load, after a signed load and after unload. It checks sizes, counts, default omission of the detailed records, record order, projected fields, and the expected operation and fixture identity. The observed producer behavior matched the documented contract. [Unsigned patch](status-eventlog.patch) · [Commit message](commit-message.txt) · [Draft PR body](pr-body.md)

Two independent official VM captures produced 1, 1, 2 and 3 records after boot, repeated init, load and unload. Repeated init preserved every byte. Both reports matched the saved counts and sizes. The opt-in report preserved the documented projection and order. All 15 cases of patched t4102 passed on a fresh VM. The captures cover one boot each on a quiescent guest. Multi-boot history and concurrent appends were outside the capture. [Pinned observations and provenance](https://github.com/culvert-labs/shirudo-python/tree/1f39035f551b03855b7161925c94afa93c820666/docs/upstream-eventlog) · [Full target run](https://github.com/culvert-labs/shirudo-python/actions/runs/46124730595/job/140916714150)

For personal review, check why the log is compared record by record and why the load and unload checks also require the expected final operation. From the staged worktree, replay the retained capture with Bash, Python 3, jq and unzip. Use the official VM workflow linked in the provenance for a fresh live rehearsal.

```sh
packet="$PACKETS/eventlog"
data=$(mktemp -d)
printf '%s  %s\n' 85101dea24428736817cbf06e9fd09b1337836b9fa29d635bda4c1a965313238 "$packet/observations.zip" | sha256sum -c -
unzip -q "$packet/observations.zip" -d "$data"
bash "$packet/replay.sh" "$data"
sh .github/scripts/check-docs.sh
```
