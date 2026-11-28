# 0003. Keep one pinned conformance corpus in shirudo-python

Accepted on November 28, 2026. The Python and Go maintainers can update their SDKs independently. Shirudo owns the producer format and its versioning. Until an upstream release, its formats carry no compatibility promise. [Upstream version policy](https://github.com/shirudo-dev/shirudo/blob/dbdb125edbdf2cc83344669cd50f8c07d723668a/Documentation/reference/versions.rst#L14-L22)

## Options considered

| Location | Benefit | Cost or dependency |
| --- | --- | --- |
| Existing Python repository | Working CI in two languages already refers to an immutable revision. Capture commands, hashes, raw bytes and their provenance share a review history. | The Python repository hosts a contract other maintainers need to be able to review. |
| Dedicated community repository | Independent releases and co-maintainer rights could help projects with different release schedules. | A move adds a release process, migration of two pins and a decision about custody of captured host data. |
| Upstream tree | Maintainers could test important wire-level examples at the point of change. | Upstream must choose the scope, license and ownership. The downstream limits and error names are SDK decisions. |

Keep the manifest in its current location. A Rust crate can replay it from a Git commit without installing Python. Hash and read the original captures from the existing evidence archive. Keep projections explicitly labeled and avoid multiplying copies of inventory or certificate data. The canonical vectors are versioned separately from package versions through their profile name and Git commit. [Pinned manifest](https://github.com/culvert-labs/shirudo-python/blob/68a8b41a53810c66e4bfbb38b43b4401e8a83256/tests/fixtures/summary-v1.json) · [Go replay](https://github.com/culvert-labs/shirudo-go/blob/f776921c61112a5b3416e324dbe4cef3875eac48/status/conformance_test.go)

## Changes and reconsideration

Open a corpus PR with the upstream source, exact input, expected result and provenance. Invite the maintainers of affected readers to review. Replay old and proposed pins in each reader. Adding a test for existing behavior can retain the profile name. An intentional incompatible acceptance or outcome change needs a new profile identifier, its own manifest and migration notes. Retain existing pins for released readers.

Revisit extraction when an independent maintainer needs shared write or release authority, coordinated updates demonstrably block a consumer, or upstream offers to host a subset. Name the prospective maintainers and record the actual coordination cost. Before a move, replay the same hashes and outcomes from the proposed location in both SDKs, retain the historical archive links, and switch one consumer at a time. A third SDK can start using the corpus before that decision.
