# First native Rust conformance run

This BSD-2-Clause test helper runs inside a maintainer's own crate. The maintainer owns the parser, API, error mapping, CI, registry name and release decisions. The helper reads the canonical corpus from disk and verifies the manifest and original report hashes before comparison. It needs no Python interpreter. [Profile and evidence limits](../rust-onboarding.md) · [License](../../LICENSE)

1. Obtain the SDK checkout containing this guide. Copy [summary_v1.rs](summary_v1.rs) to `tests/support/summary_v1.rs` in the crate. Add `serde_json = "1"` and `sha2 = "0.10"` to its **dev-dependencies** if the crate uses this helper. Commit the lockfile used for the test run.
2. Obtain a separate reference checkout and set the fixture path. The older commit identifies the corpus, independently of the revision containing this guide.

```sh
git clone https://github.com/culvert-labs/shirudo-python.git /tmp/shirudo-corpus
git -C /tmp/shirudo-corpus checkout --detach 68a8b41a53810c66e4bfbb38b43b4401e8a83256
export SHIRUDO_CONFORMANCE_DIR=/tmp/shirudo-corpus/tests/fixtures
```

3. Place the following test in `tests/conformance.rs`. Supply the crate-specific adapter `read_summary_for_test` in that file. It takes the original byte slice and calls the crate's public reader. Return `Ok(serde_json::Value)` with the seven wire field names, or `Err(&'static str)` with `invalid`, `limit` or `unsupported_schema`. Use the parsed values and preserve JSON types. For example, serialize a present null reason as JSON null. The adapter is test code and can be replaced by a native vector runner of the maintainer's choice.

```rust
#[path = "support/summary_v1.rs"]
mod summary_v1;

#[test]
fn shared_summary_profile() {
    let fixtures = std::env::var_os("SHIRUDO_CONFORMANCE_DIR").expect("set fixture path");
    summary_v1::replay(std::path::Path::new(&fixtures), read_summary_for_test);
}
```

4. With dependencies and fixtures available locally, run the test from the crate root.

```sh
cargo test --locked --offline --test conformance -- --nocapture
```

The expected output includes `40 cases passed` and the manifest SHA-256. Six cases use original reports and 34 use constructed inputs. The first mismatch identifies its case name. Keep original captures in the canonical archive. CI can check out the corpus by SHA alongside the crate.

The native helper compiled and ran on Linux. A test adapter backed by the existing Python reader passed all 40 cases. A deliberately incorrect adapter failed on the named operator case as expected. [Rehearsal and logs](https://github.com/culvert-labs/shirudo-python/actions/runs/46115906304/job/140889569449)

## Record for an independent implementation

Copy the table into the crate's pull request after a real run.

| Item | Evidence to supply |
| --- | --- |
| Maintainer and source | Public repository, maintainer contact, exact crate commit and public parser entry point |
| Test environment | Rust version, minimum supported Rust version, OS, command and CI run |
| Profile | Corpus commit, manifest digest, pass count and any mismatches |
| Coverage | Six original reports at the pinned corpus revision, their observed verdicts, synthetic coverage and native boundary tests |
| Maintenance | Where to report a mismatch, how releases are authorized, and who owns the package |

A working adapter backed by the independent crate and a reproducible run provide evidence of Rust implementation. A rehearsal using an existing SDK demonstrates the test helper only. [Release handoff](../release.md#handoff-for-a-future-independent-rust-maintainer)
