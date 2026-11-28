Extend the TPM lifecycle test to compare ordinary and opt-in status
with the eventlog on a booted target. Check record count and size in
both modes, the ordered opt-in projection, and the expected load and
unload records.

Two Culvert Labs runs of upstream's official VM matched the documented
producer behavior. The patched t4102 passed all 15 cases on a fresh
target. Each capture covered one boot. [Evidence and replay](https://github.com/culvert-labs/shirudo-python/tree/1f39035f551b03855b7161925c94afa93c820666/docs/upstream-eventlog) · [Target run](https://github.com/culvert-labs/shirudo-python/actions/runs/46124730595)
