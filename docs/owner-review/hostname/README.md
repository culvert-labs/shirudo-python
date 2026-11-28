# Hostname redaction

Review branch `docs/report-hostname-redaction`. The bug-report guide's hostname row points to `system.hostname` and the journal. Ordinary status JSON still carries `host` at the top level when `system` is absent. The one-cell correction directs operators to the top-level field, the inventory field when present, and the journal. [Unsigned patch](hostname.patch) · [Commit message](commit-message.txt) · [Draft PR body](pr-body.md)

The default VM capture contains `host: "sdk-status"` and omits `system`. The inventory capture contains the name in both fields. The Linux verification applied the patch, checked the upstream documentation, built the HTML, and inspected the rendered table row. These observations cover the two status modes at the pinned producer revision. The scope is the guide and the hostname locations it names. [Default capture](https://github.com/culvert-labs/shirudo-python/blob/6a60dcdb1e05e00ad474a12abe3842cb1575cd7a/tests/fixtures/upstream/target-boot.json) · [Inventory capture](https://github.com/culvert-labs/shirudo-python/blob/6a60dcdb1e05e00ad474a12abe3842cb1575cd7a/tests/fixtures/upstream/target-inventory.json) · [Documentation run](https://github.com/culvert-labs/shirudo-python/actions/runs/46115906304/job/140889569560)

For personal review, identify the field that still discloses the hostname when inventory is omitted. From the staged worktree on Linux with Docker, run the documentation check and inspect the rendered bug-report page.

```sh
git diff --cached -- Documentation/operate/troubleshoot/bug-report.rst
sh .github/scripts/check-docs.sh
make -C Documentation html CONTAINER=docker
```
