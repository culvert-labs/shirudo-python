# Hostname redaction in saved bug reports

**For the human submitter's personal review.** This unsigned patch changes one cell in the upstream bug-report guide. The producer writes a top-level `host` even when a report omits system inventory. The existing row mentions only `system.hostname` and the journal. [Minimal diff](hostname.patch) · [Proposed commit message](commit-message.txt) · [Status writer](https://github.com/shirudo-dev/shirudo/blob/dbdb125edbdf2cc83344669cd50f8c07d723668a/builtin-status.c#L1818-L1825)

| Original report from the disposable guest | Top-level `host` | `system.hostname` | SHA-256 |
| --- | --- | --- | --- |
| `target-boot.json` | `sdk-status` | Entire `system` block absent | `81a0d63a37d24e1b635d299a7ca17f4450919abd5be24f89f0d387fc31224d33` |
| `target-inventory.json` | `sdk-status` | `sdk-status` | `a13ce673c1eea2f1641d8801c5d7017307fcfef04dc05a4bbbfd8938506c624c` |

The pinned upstream base is `dbdb125edbdf2cc83344669cd50f8c07d723668a`. From this SDK checkout, inspect the original files locally. The proposed PR needs only the documentation diff. [Capture provenance](../evidence.md)

A clean Linux runner applied the patch, passed the upstream documentation checker, built the HTML with the upstream Docker target, and checked the text of the rendered hostname row. These checks ran in the community repository. [Verification log](https://github.com/culvert-labs/shirudo-python/actions/runs/46115906304/job/140889569560)

```sh
sha256sum tests/fixtures/upstream/target-{boot,inventory}.json
jq '{host,has_system:has("system"),inventory_hostname:.system.hostname}' \
  tests/fixtures/upstream/target-{boot,inventory}.json
```

## Personal review and submission

Use Bash on a Linux development host with Git, Docker and make for the upstream checks. Set `PACKET` to the absolute path of this directory. From a **clean** upstream checkout, fetch the current base, inspect the table for an equivalent fix and confirm the patch still applies.

```sh
git fetch origin main
git switch -c docs/report-hostname-redaction FETCH_HEAD
git apply --check "$PACKET/hostname.patch"
git apply "$PACKET/hostname.patch"
git diff --check
git diff -- Documentation/operate/troubleshoot/bug-report.rst
.github/scripts/check-docs.sh
make -C Documentation html CONTAINER=docker
```

If the branch already exists locally, use a fresh checkout or a different local branch name. Open the rendered bug-report page and inspect the hostname row. Read the DCO and confirm you understand and can explain the change. Upstream requires your full name and a reachable personal or work email. Your Git author and sign-off must match. Update the proposed message in your own words as appropriate. [Contribution rules](https://github.com/shirudo-dev/shirudo/blob/dbdb125edbdf2cc83344669cd50f8c07d723668a/CONTRIBUTING.md) · [DCO](https://github.com/shirudo-dev/shirudo/blob/dbdb125edbdf2cc83344669cd50f8c07d723668a/Documentation/contribute/code/contributing.rst#L91-L172)

The following are the **human submitter's** steps after personal review and certification. Check your identity before signing. Set `FORK_URL` to your own writable upstream fork URL. These instructions assume `origin` is the official Shirudo repository.

```sh
git var GIT_AUTHOR_IDENT
git var GIT_COMMITTER_IDENT
git add -- Documentation/operate/troubleshoot/bug-report.rst
git commit -s -F "$PACKET/commit-message.txt"
git show --stat --format=full HEAD
.github/scripts/check-dco.sh origin/main..HEAD
.github/scripts/check-style.sh origin/main..HEAD
git push "$FORK_URL" HEAD:refs/heads/docs/report-hostname-redaction
```

Follow the upstream pre-submission checks and open a pull request from your fork's `docs/report-hostname-redaction` to `shirudo-dev/shirudo:main`. Explain the two observed report shapes, list the checks you ran, and answer review personally. Suggested title is the first line of the commit message. The upstream maintainers decide acceptance. [Pre-submission checks](https://github.com/shirudo-dev/shirudo/blob/dbdb125edbdf2cc83344669cd50f8c07d723668a/Documentation/contribute/code/developer-guide.rst#L587-L619) · [Open the compare page](https://github.com/shirudo-dev/shirudo/compare)
