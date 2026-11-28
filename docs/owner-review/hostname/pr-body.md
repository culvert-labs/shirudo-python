Ordinary status JSON includes the top-level `host` even when the
`system` object is absent. With inventory enabled, the same name is
also in `system.hostname`. List both fields and the journal in the
bug-report guide's hostname redaction row.

The Culvert Labs community verification checked both real VM reports and the
rendered table row. [Documentation and rendering run](https://github.com/culvert-labs/shirudo-python/actions/runs/46115906304/job/140889569560)
