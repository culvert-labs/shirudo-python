# Onboarding an independently maintained Rust reader

An independent maintainer can implement the bounded summary profile using an idiomatic Rust API. The crate maintainer owns its name, dependencies, minimum Rust version, release rights and support. An offline byte-slice parser returning a typed result is enough to demonstrate interoperability. No FFI, command execution, TPM, backend or verifier is required. Successful decoding reports a producer claim. Collection, freshness and authentication belong to the caller and upstream tooling.

## Inputs and observable results

| Input | Required observation |
| --- | --- |
| One schema-1 UTF-8 JSON object | Return integer `schema`, strings `version_id`, `host`, `status`, independent booleans `is_target` and `is_operator`, and a nullable string `reason`. Preserve unfamiliar status strings and both role flags exactly. |
| Missing required member, wrong type, malformed encoding or JSON | Return `invalid`. A present null reason differs from a missing reason and from an empty string. Treat decimal or exponent spellings of schema as invalid. |
| Integer schema other than 1 | Return `unsupported_schema`, including integer spellings outside native integer range within the digit budget. |
| Input exceeding a resource limit | Return `limit`. Check the entire document, including fields the returned model omits. |

Keys are case-sensitive. Reject duplicate decoded keys anywhere, isolated surrogate escapes, trailing documents and a UTF-8 BOM. Permit valid paired escapes and additive members. A deserializer that overwrites duplicates before validation loses evidence. Budgets are inclusive maxima of 8 MiB of input, 64 nested containers counting the root, 262,144 opening containers plus commas outside strings, and 128 decimal digits per integer token excluding its sign. For multiple independent faults the first detected fault may differ. Keep I/O errors distinct in any optional reader API. [Shared profile](summary-conformance.md)

## Running the acceptance suite

The [native Rust onboarding kit](rust-kit/README.md) provides a copyable Cargo integration-test helper and a results template.

1. Check out `culvert-labs/shirudo-python` at `68a8b41a53810c66e4bfbb38b43b4401e8a83256`. Read `tests/fixtures/summary-v1.json` as data. Verify SHA-256 `0f34d9dfbddcbe7d341fb2a6e447f6819d7209d0a4cb267c0701f5b9ef3a4de1`, profile `shirudo-status-summary-v1`, and producer revision `dbdb125edbdf2cc83344669cd50f8c07d723668a`.
2. In a native integration test, iterate every case. Read a `file` as exact bytes relative to the fixture directory and verify its `sha256`. Encode a `text` value as UTF-8 after decoding the manifest once. Decode `hex` as bytes. Pass that input directly to the Rust reader without normalizing it.
3. Compare all seven fields of each success to `want` using exact JSON types and values. For failure, map the crate's own typed errors to the three profile outcomes and compare to `error`. A panic, ignored case or partial result fails the run. Print the case name for a mismatch. Both existing suites are executable references. [Python](../tests/test_conformance.py) · [Go](https://github.com/culvert-labs/shirudo-go/blob/f776921c61112a5b3416e324dbe4cef3875eac48/status/conformance_test.go)
4. Add native boundary tests at and just beyond the four budgets, including dense unknown fields. Run in offline CI on supported OSes with the corpus already checked out. Keep test-only hash and fixture dependencies separate from the parser. Use a corpus mismatch to open a focused discussion with the input, producer SHA, profile pin and observed outcome.
5. Publish a compatibility record in the crate repository giving the crate commit, compiler and minimum supported version, profile and producer pins, test command, OS results, and limitations. At this pin 6 of the 40 cases are original reports. Only `ok` and `lsm-off` were observed. Link the original capture evidence and mark all constructed inputs as synthetic. [Evidence](evidence.md)

A maintainer can share that record in the SDK repositories for review. Registry publication and ownership stay with the crate team. Runtime enforcement, attestation, keepalive decoding and a full diagnostic model each require their own producer contract and consumer use case. [Crate release rehearsal](release.md#handoff-for-a-future-independent-rust-maintainer)
