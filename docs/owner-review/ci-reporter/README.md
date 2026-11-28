# Main-branch CI reporter retries

Review branch `ci/main-status-read-failure`. The original shell pipelines treat a failed GitHub read as a search with no match. A run already recorded can then produce a duplicate comment and a successful workflow exit. The change checks each read's status before deciding whether to post. A cleared body is still a successful read and allows the comment search. [Unsigned patch](main-status-retry.patch) · [Commit message](commit-message.txt) · [Draft PR body](pr-body.md)

The nine original cases passed. Against the original reporter, both added read-failure cases failed as expected. The patched reporter passed all 12 cases, including a cleared body. The wider host CI suite passed 105 cases and skipped two suites for missing `checkpatch.pl` and `spatch`. GitHub reads and writes were simulated. Pagination was reviewed against the CLI contract. The patch addresses failures in duplicate detection. [Linux verification](https://github.com/culvert-labs/shirudo-python/actions/runs/46124121037/job/140914791715) · [Engineering assessment](https://github.com/culvert-labs/shirudo-python/blob/b96e03d5f49f24fd76b5c14d91aa5ee8356220a7/docs/upstream-main-status/README.md)

For personal review, trace a failed body read and a failed comment read through the exit before the POST. Explain why a successful empty search can still post a new run. From the staged worktree with dash, jq and ShellCheck, run the focused regression.

```sh
dash testing/run-tests.sh -t '^t0011-' ci-checks
shellcheck -s sh .github/scripts/main-status.sh
shellcheck -x -S warning -s sh testing/ci-checks/t0011-main-status.sh
sh .github/scripts/check-docs.sh
```
