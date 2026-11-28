# Personal review and submission

The change belongs in `shirudo-dev/shirudo`. The patch carries three files and no commit trailers. The community verification workflow is separate. The submitter must be able to explain the POSIX shell error path, check the implementation, certify the DCO personally and answer upstream review. [Contribution rules](https://github.com/shirudo-dev/shirudo/blob/dbdb125edbdf2cc83344669cd50f8c07d723668a/CONTRIBUTING.md)

## Reproduce on the assessed revision

Use a clean Linux checkout with Git, dash, jq and ShellCheck. The reporter test supplies its own `gh` executable. Run the following from a directory where you want to create the checkout.

```sh
git clone https://github.com/shirudo-dev/shirudo.git shirudo-review
cd shirudo-review
git switch -c ci/main-status-read-failure dbdb125edbdf2cc83344669cd50f8c07d723668a
patch=$(mktemp)
curl -fsSL https://raw.githubusercontent.com/culvert-labs/shirudo-python/2b71ba5372f2ce14a1179a8d349d95b684c2ccc9/docs/upstream-main-status/main-status-retry.patch -o "$patch"
printf '%s  %s\n' 75f899b6649580d54207cddec95e47b8a5d61ed2da5e3f092c155c914c0e182b "$patch" | sha256sum -c -
git apply --check "$patch"
dash testing/ci-checks/t0011-main-status.sh
git apply --include=testing/ci-checks/t0011-main-status.sh "$patch"
dash testing/ci-checks/t0011-main-status.sh
```

The first run should pass nine cases. The last command should exit 1 with exactly two failures, one for each failed read. Inspect those two TAP lines before continuing.

```sh
git apply --exclude=testing/ci-checks/t0011-main-status.sh "$patch"
dash testing/run-tests.sh -t '^t0011-' ci-checks
git diff --check
shellcheck -s sh .github/scripts/main-status.sh
shellcheck -x -S warning -s sh testing/ci-checks/t0011-main-status.sh
sh .github/scripts/check-docs.sh
sh .github/scripts/check-spdx.sh
make -C testing ci-checks
git diff
```

The focused suite should pass twelve cases. Check that a matching body can avoid a comment lookup, that a completed search with no matches still permits one comment, and that a failed lookup exits before the POST. An empty successful result and a failed command substitution take different paths.

## Proposed commit message

```text
ci: stop reporting a run when reading its issue history fails

When the main status reporter checks whether a run is already on an
open issue, grep supplies the exit status of each read pipeline. If
GitHub fails to return the issue or its comments, the reporter can
post the same run again and exit successfully.

Check the status of each read before using its result. Filter for the
run URL in gh so the shell keeps only matches. Exercise both failed
reads and their retries, including a run recorded in a comment on an
issue whose body has been cleared.

Fixes: bc1dd9492746 ("ci: open an issue when a workflow fails on main")
```

## Submit after personal review

Check your Git identity against upstream's full-name and email requirements. If you accept the patch and can certify the DCO, save the message above outside the checkout and run the following yourself. Replace `/path/to/message.txt` with that file. Upstream's per-commit check reads the author identity and the sign-off.

```sh
git var GIT_AUTHOR_IDENT
git add .github/scripts/main-status.sh testing/ci-checks/t0011-main-status.sh Documentation/contribute/testing/test-coverage.rst
git commit -s -F /path/to/message.txt
git fetch origin main
git rebase origin/main
dash testing/run-tests.sh -t '^t0011-' ci-checks
.github/scripts/check-style.sh origin/main..HEAD
.github/scripts/check-dco.sh origin/main..HEAD
```

Review any intervening upstream changes affecting the reporter and rerun the applicable upstream pre-submit checks on the rebased commit. From your personal contributor account, push the branch to your fork and open the PR. With an existing personal fork named `shirudo` and GitHub CLI authenticated to that account, the commands are below. In the PR body, link the public verification run, describe the two failed reads, and identify the commands you personally ran. [Upstream pre-submit checks](https://github.com/shirudo-dev/shirudo/blob/dbdb125edbdf2cc83344669cd50f8c07d723668a/.agents/skills/pre-submit/SKILL.md)

```sh
owner=$(gh api user --jq .login)
git push "https://github.com/$owner/shirudo.git" HEAD:refs/heads/ci/main-status-read-failure
gh pr create --repo shirudo-dev/shirudo --base main --head "$owner:ci/main-status-read-failure" --web
```
