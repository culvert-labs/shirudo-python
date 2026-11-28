# Owner review session for two upstream changes

The owner can approve, revise, or defer each contribution independently. Both were checked against upstream main at `dbdb125edbdf2cc83344669cd50f8c07d723668a` on November 28, 2026. Each unsigned patch applied to its own pristine clone, passed `git diff --check`, and touched only the files listed below. The public patch downloads matched these SHA-256 digests. [Upstream revision](https://github.com/shirudo-dev/shirudo/tree/dbdb125edbdf2cc83344669cd50f8c07d723668a)

| Personal review | Upstream diff | SHA-256 of the unsigned patch |
| --- | --- | --- |
| [Hostname redaction packet](https://github.com/culvert-labs/shirudo-python/tree/6a60dcdb1e05e00ad474a12abe3842cb1575cd7a/docs/upstream-hostname) | One table cell in `Documentation/operate/troubleshoot/bug-report.rst` | `631c780e6c75c46f7e3b289051b6eb67db8d251d72cc69a30a7ad1c5ce3b78b7` |
| [CI reporter retry packet](https://github.com/culvert-labs/shirudo-python/tree/b96e03d5f49f24fd76b5c14d91aa5ee8356220a7/docs/upstream-main-status) | `.github/scripts/main-status.sh`, `testing/ci-checks/t0011-main-status.sh`, and its inventory in `Documentation/contribute/testing/test-coverage.rst` | `75f899b6649580d54207cddec95e47b8a5d61ed2da5e3f092c155c914c0e182b` |

Start in Bash on a Linux host with Git, Docker, make, jq, dash, ShellCheck and curl. These commands prepare the packet with the original hostname evidence and a clean upstream checkout. Work through the hostname packet there. Return to `"$session"` before running the CI packet, which creates its own checkout and verifies its patch digest.

```sh
session=$(mktemp -d)
git clone https://github.com/culvert-labs/shirudo-python.git "$session/packets"
git -C "$session/packets" switch --detach 6a60dcdb1e05e00ad474a12abe3842cb1575cd7a
export PACKET="$session/packets/docs/upstream-hostname"
printf '%s  %s\n' 631c780e6c75c46f7e3b289051b6eb67db8d251d72cc69a30a7ad1c5ce3b78b7 "$PACKET/hostname.patch" | sha256sum -c -
git clone https://github.com/shirudo-dev/shirudo.git "$session/hostname-review"
cd "$session/hostname-review"
```

### Hostname redaction

Read the existing table row and the proposed replacement alongside two unmodified reports. The default target report has `host: "sdk-status"` and no `system` object. The inventory report has the same value in both `host` and `system.hostname`. The row should direct someone sharing a bug report to both locations and the journal. This changes the redaction instructions; the producer emits the same JSON. The community Linux job applied the patch, ran the upstream documentation checker, built the HTML, and inspected the rendered row. [Producer](https://github.com/shirudo-dev/shirudo/blob/dbdb125edbdf2cc83344669cd50f8c07d723668a/builtin-status.c#L1818-L1825) · [Default report](https://github.com/culvert-labs/shirudo-python/blob/6a60dcdb1e05e00ad474a12abe3842cb1575cd7a/tests/fixtures/upstream/target-boot.json) · [Inventory report](https://github.com/culvert-labs/shirudo-python/blob/6a60dcdb1e05e00ad474a12abe3842cb1575cd7a/tests/fixtures/upstream/target-inventory.json) · [Linux verification](https://github.com/culvert-labs/shirudo-python/actions/runs/46115906304/job/140889569560)

**Owner decision.** Can you identify where the name remains after inventory is omitted and explain precisely what information the operator should redact? For a personal rehearsal, use the hostname packet's clean-checkout commands with branch `docs/report-hostname-redaction`, run the docs checks and inspect the rendered row. Record your decision and the checks you personally ran. [Diff, proposed message and exact commands](https://github.com/culvert-labs/shirudo-python/blob/6a60dcdb1e05e00ad474a12abe3842cb1575cd7a/docs/upstream-hostname/README.md)

### Main-branch CI reporter retries

Follow a failure run whose URL already appears in its issue or comments. When the API cannot read that history, the original shell pipelines can make a failed read look like an absent URL, allowing another comment and a successful job exit. The change checks each read before interpreting its result. A successfully read, cleared issue body still permits a comment lookup. The GitHub API double records attempted writes and exercises a retry after each read is restored. [Reporter diff](https://github.com/culvert-labs/shirudo-python/blob/b96e03d5f49f24fd76b5c14d91aa5ee8356220a7/docs/upstream-main-status/main-status-retry.patch)

**Owner decision.** Can you trace the return status from the failed body or comment read to the prevented POST, then explain why a subsequent successful search can still post a genuinely new run? Rehearse in a second clean checkout on `ci/main-status-read-failure`. Expect nine baseline passes, exactly two failures when only the new tests are applied, and twelve passes with the complete patch. Independent Codex review identified the cleared-body case and rechecked the correction. The wider host CI run passed 105 TAP cases; two prerequisite-dependent suites skipped. Pagination was reviewed against the CLI contract. The regression uses a local GitHub API double. [Reproduction, proposed message and exact commands](https://github.com/culvert-labs/shirudo-python/blob/b96e03d5f49f24fd76b5c14d91aa5ee8356220a7/docs/upstream-main-status/submission.md) · [Linux verification](https://github.com/culvert-labs/shirudo-python/actions/runs/46124121037/job/140914791715)

### Personal certification and submission

The two packet branches have separate diffs, checks, and proposed commit messages. Immediately before submitting either, fetch upstream main and check for an equivalent fix or active PR. If main advanced, review the intervening change and recheck the patch and tests on that revision. At the session check, searches for hostname and bug-report redaction, main-status, and reporter retries found no matching correction. PR #359 carried the initial reporter. [Related CI PR](https://github.com/shirudo-dev/shirudo/pull/359) · [Current upstream PRs](https://github.com/shirudo-dev/shirudo/pulls)

For each change you choose to submit, edit its message in your own words, confirm your full-name Git identity and reachable email, and decide whether you can personally certify the DCO. Use that packet's human-only `git commit -s`, DCO/style checks, fork push and PR steps from its own branch. Include the verification you performed and distinguish it from the linked community job. Open one PR per approved change and answer upstream reviewers personally. The user-facing patches and evidence for this session are public in the community repository; upstream submission awaits those decisions. [Upstream contribution rules](https://github.com/shirudo-dev/shirudo/blob/dbdb125edbdf2cc83344669cd50f8c07d723668a/CONTRIBUTING.md) · [DCO and author identity](https://github.com/shirudo-dev/shirudo/blob/dbdb125edbdf2cc83344669cd50f8c07d723668a/Documentation/contribute/code/contributing.rst#L91-L172)
