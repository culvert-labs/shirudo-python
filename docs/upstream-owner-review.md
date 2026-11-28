# Owner review for three Shirudo contributions

The three changes are ready for personal review against upstream main at `dbdb125edbdf2cc83344669cd50f8c07d723668a`. Each packet has its exact unsigned patch, proposed commit message, draft PR body, evidence, and branch. The local worktrees already contain the staged diffs. [Upstream revision](https://github.com/shirudo-dev/shirudo/tree/dbdb125edbdf2cc83344669cd50f8c07d723668a)

| Review packet | Prepared branch | Change |
| --- | --- | --- |
| [Hostname redaction](owner-review/hostname/README.md) | `docs/report-hostname-redaction` | One cell in the bug-report guide lists the top-level `host` and the optional inventory hostname. |
| [CI reporter retries](owner-review/ci-reporter/README.md) | `ci/main-status-read-failure` | A failed GitHub read aborts duplicate detection before a comment can be posted. |
| [Target eventlog regression](owner-review/eventlog/README.md) | `testing/target-status-eventlog` | The existing TPM suite compares the saved log with ordinary and opt-in status across a signed load and unload. |

## Open the prepared review

In the current workspace, use the three worktrees under `shirudo-owner-ready`. From another computer, obtain the packet branch and run the preparation command once. It verifies each SHA-256, checks upstream's current tip, and creates three staged worktrees from one clone. Use a new output directory. [Preparation script](owner-review/prepare.py)

```sh
git clone --single-branch --branch engineering/owner-review-three https://github.com/culvert-labs/shirudo-python.git shirudo-review-packets
python3 shirudo-review-packets/docs/owner-review/prepare.py shirudo-owner-ready
```

From the directory containing both checkouts, run the following in Bash. For the existing local setup set `PACKETS` to the absolute path ending in `shirudo-owner-review-session/docs/owner-review`. Git can show the staged diffs on Windows. Use Linux for upstream's shell, documentation, and VM checks.

```sh
PACKETS="$PWD/shirudo-review-packets/docs/owner-review"
READY="$PWD/shirudo-owner-ready"
git -C "$READY/hostname" diff --cached
git -C "$READY/ci-reporter" diff --cached
git -C "$READY/eventlog" diff --cached
```

## Review, certify and submit each change

1. Open the corresponding packet above. Read the staged diff and evidence, answer its review question, and record the checks you personally ran. The published verification runs are community checks.
2. Read the DCO and confirm you understand every line, have the right to contribute it under upstream's license, and can answer maintainer review personally. Use a human GitHub account, your full name and a reachable email. Set the Git identity locally in the review clone if needed. Read or edit the proposed commit message and PR body. [Upstream contribution rules](https://github.com/shirudo-dev/shirudo/blob/main/CONTRIBUTING.md) · [Upstream DCO and identity rules](https://github.com/shirudo-dev/shirudo/blob/dbdb125edbdf2cc83344669cd50f8c07d723668a/Documentation/contribute/code/contributing.rst#L91-L172)
3. Select one packet in the commands below and run through the base and identity checks. Check current upstream PRs for overlap. If main advanced, review the intervening changes and reapply the packet in a clean worktree based on the new tip, then rerun the relevant checks before certifying. The upstream PR list showed no competing correction during preparation. [Open upstream PRs](https://github.com/shirudo-dev/shirudo/pulls)

```sh
candidate=hostname       # ci-reporter or eventlog for the other two
cd "$READY/$candidate"
packet="$PACKETS/$candidate"
branch=$(git branch --show-current)
git fetch origin main
test "$(git rev-parse HEAD)" = "$(git rev-parse FETCH_HEAD)"
git diff --cached --check
git diff --cached --stat
git var GIT_AUTHOR_IDENT
git var GIT_COMMITTER_IDENT
```

4. Continue only if the base check passed, the staged diff is the one you reviewed, and both identities match your full name and reachable email. Once you personally approve the change and can certify the DCO, run the sign-off and upstream checks below. A personal fork of `shirudo-dev/shirudo` and GitHub CLI authenticated to your contributor account are needed for the push. Confirm the authenticated login and complete the applicable upstream pre-submit checks for the change. [Upstream pre-submit checks](https://github.com/shirudo-dev/shirudo/blob/dbdb125edbdf2cc83344669cd50f8c07d723668a/.agents/skills/pre-submit/SKILL.md)

```sh
git commit -s -F "$packet/commit-message.txt"
git log -1 --format=full
sh .github/scripts/check-dco.sh FETCH_HEAD..HEAD
sh .github/scripts/check-style.sh FETCH_HEAD..HEAD
owner=$(gh api user --jq .login)
gh repo view "$owner/shirudo" --json parent --jq .parent.nameWithOwner
```

5. Verify that the fork's parent is `shirudo-dev/shirudo`. Edit `pr-body.md` to include any checks you performed or assumptions a maintainer should review. Push the single reviewed branch and open the PR from your personal fork. Repeat the review and certification for any other change you choose to submit. Reply to reviewers from your contributor account.

```sh
git push "https://github.com/$owner/shirudo.git" "HEAD:refs/heads/$branch"
gh pr create --repo shirudo-dev/shirudo --base main --head "$owner:$branch" \
  --title "$(git log -1 --format=%s)" --body-file "$packet/pr-body.md"
```
