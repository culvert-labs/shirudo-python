# Shirudo community engineering roadmap

Reviewed November 28, 2026. Culvert Labs maintains unofficial integrations. Shirudo owns status generation, the meaning of verdicts, attestation and its telemetry backend. The two SDKs read a saved document and preserve what the producer reported. [Upstream](https://github.com/shirudo-dev/shirudo/tree/dbdb125edbdf2cc83344669cd50f8c07d723668a) · [Upstream backend](https://github.com/shirudo-dev/shirudo/tree/dbdb125edbdf2cc83344669cd50f8c07d723668a/tools/backend)

## Current evidence

| Component reviewed | Available today | Evidence boundary |
| --- | --- | --- |
| [Python at 92a584d](https://github.com/culvert-labs/shirudo-python/tree/92a584d1ce51a112878041fe043889f42bb271a3) | Original summary, bounded summary and immutable full diagnostic model. Installed-wheel CI on Linux, macOS and Windows. | Only the bounded summary is shared across languages. |
| [Go at f776921](https://github.com/culvert-labs/shirudo-go/tree/f776921c61112a5b3416e324dbe4cef3875eac48) | Standard-library byte and stream readers, bounded inputs, shared error categories, race/fuzz tests and cross-platform CI. | Seven fields. Callers own collection and deadlines. |
| [Shared evidence](evidence.md) | The original 40 vectors include six raw outputs. A separate pair of XDP captures exercises both SDKs against the same producer pin. | Three observed verdicts (`ok`, `lsm-off`, `degraded`) from one x86-64 workflow. Physical TPMs and three other documented verdicts remain unverified. |

The upstream compatibility proposal was open with zero replies at review. GitHub repository search for `shirudo language:Rust` and the crates.io search for `shirudo` yielded no matching Rust SDK. These searches cannot establish anyone's private plans. No external adoption of either SDK has been verified. [Upstream proposal #389](https://github.com/shirudo-dev/shirudo/issues/389) · [Rust onboarding](rust-onboarding.md)

## Consumers and collaboration

| Public project or operator | Observed need | Next useful collaboration |
| --- | --- | --- |
| [Treeward's Go adapter](https://github.com/treeward-ai/treeward/blob/b52ce0b20b06e71c5ba32d04b58e75ee9b409f5a/internal/runtime/shirudo.go#L75-L133) | Reads verdicts and loaded upatch names; also accommodates a string-list representation. | Establish the origin of that representation and ask which fields a reusable reader would replace before expanding Go. The existing summary cannot replace the entire adapter. |
| [OpenClaw Shirudo plugin](https://github.com/daniel-lxs/openclaw-shirudo-plugin/blob/499c1cb26cd5b0ae642f7cc8452d6cd4cac34d7d/src/status.js#L78-L103) | Displays the producer verdict, conditions, upatches and counter information. | The support example below demonstrates these fields from a saved report. Offer compatible examples or vectors if the JavaScript maintainers identify a gap. |
| [Spin Stack](https://github.com/spin-stack/shirudo-demo/tree/d0b0a59b40de1d4061763db621d691ae7394db28) and [Rootz verifier](https://github.com/rootz-global/rootz-shirudo-verify/tree/eaefdcccf5fce3f6706efbc2927423c99771f2e5) | A runnable guest demonstration and an attestation evidence consumer already exist. | Refer callers to these projects where their formats and trust requirements fit. Keep evidence verification with its maintainers. |
| [Shirudo operators](https://github.com/shirudo-dev/shirudo/blob/dbdb125edbdf2cc83344669cd50f8c07d723668a/Documentation/operate/run/read-status.rst#L893-L931) | A monitoring job must read the producer's verdict, even when the producer exits successfully. | Exercise the Go saved-report check against a real adverse report and future verdicts. [Go example](https://github.com/culvert-labs/shirudo-go/tree/main/examples/statuscheck) |

### Using the support summary

On a workstation with the Python SDK installed, run this from the SDK checkout. The original incident report stays on the workstation. The example selects fields and preserves their text verbatim. Review producer-controlled strings before sharing the output.

```sh
python examples/support_summary.py < tests/fixtures/upstream/target-loaded.json
```

The loaded VM report gives `ok`, one loaded name (`basic`), a tamper total of 24 and an integrity total of zero. The operator capture instead gives `lsm-off` with a null integrity total. If an older report omits that counter block, the example omits the output field. [Example](../examples/support_summary.py) · [Regression tests](../tests/test_support_example.py)

## Next decisions and completion evidence

| Priority | Owner and next action | Evidence for completion |
| --- | --- | --- |
| Keep the shared contract reproducible | Both SDK maintainers review changes to the bounded profile. Keep one corpus in Python for now. | Both languages pass the same new pin and retain coverage of older captures. Revisit extraction when ownership or release coordination warrants it. [Ownership decision](decisions/0003-conformance-ownership.md) |
| Catch producer changes early | Python maintainers run the upstream drift check and triage changes to writers, documentation or tests. For behavior changes, capture from the candidate producer and replay both readers before moving the pin. | Review record names both SHAs, changed behavior, captures and each reader's result. A matching documentation sample alone cannot certify a new binary. |
| Release the existing SDKs | Each SDK maintainer rehearses a clean build or module download from a revision, validates metadata and exercises the installed public API. | Record archive or module hashes, tool versions, CI and exact source tag. Check registry ownership before the first publication. |
| Enable independent Rust maintainership | A volunteer owns the crate and selects its API and dependency policy. | A public native CI run checks all cases at the same pin; the maintainer documents support and rehearses a crate release. [Onboarding](rust-onboarding.md) |
| Contribute upstream | Offer small changes that solve an upstream operator problem and follow the project's contribution process. | Link the upstream decision or merged commit. Keep proposed, submitted and accepted changes distinct. |
| Expand diagnostic coverage | Start with a documented consumer gap or a producer change. Seek a shareable capture of an uncovered state with a willing operator. | Record consent, minimized data, exact revision, reproducible read-only check and an independent replay before claiming coverage. |

For release and compatibility work, follow the [upstream tracker runbook](upstream-compatibility.md), [Python distribution rehearsal](release.md), and [Go module rehearsal](https://github.com/culvert-labs/shirudo-go/blob/main/docs/release.md).

## Candidate for upstream

The [personal review packet](upstream-hostname/README.md) contains the unsigned minimal diff, the two original-report observations and the submission commands.

The bug-report redaction table lists `system.hostname` and the journal. The JSON writer also emits top-level `host` with inventory disabled. The target-boot capture contains only the top-level hostname; the inventory capture contains both. A one-line change can help operators review both locations before sending a report. Suggested replacement for the **Where** cell is “`status.json` (`host` and, when present, `system.hostname`) and the journal”. Upstream requires a human reviewer to sign off and submit agent-assisted patches. This candidate is ready for that review. [Guide](https://github.com/shirudo-dev/shirudo/blob/dbdb125edbdf2cc83344669cd50f8c07d723668a/Documentation/operate/troubleshoot/bug-report.rst#L171-L179) · [Writer](https://github.com/shirudo-dev/shirudo/blob/dbdb125edbdf2cc83344669cd50f8c07d723668a/builtin-status.c#L1818-L1825) · [Contribution rules](https://github.com/shirudo-dev/shirudo/blob/dbdb125edbdf2cc83344669cd50f8c07d723668a/Documentation/contribute/code/contributing.rst#L169-L172)

The upatch-table and similarity tests proposed in issue #255 already have a contributor and an open PR. Coordinate there if the author asks for help. [Existing upstream contribution #313](https://github.com/shirudo-dev/shirudo/pull/313)

Update this record when evidence changes. Track accepted upstream patches, public downstream use, independent maintainers and repeatable conformance runs by linking their actual artifacts. For developer experience, record a contributor's first successful replay or a concrete installation obstacle and its fix.
