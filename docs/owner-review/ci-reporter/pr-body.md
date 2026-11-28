When a GitHub read fails during duplicate detection, the reporter can
treat the read as an absent run URL and post another comment. Check the
read's status before deciding whether to post. A successful read of an
empty issue body still searches comments.

The Culvert Labs community runner reproduced both read failures with a stubbed API.
The patched suite passed all 12 cases, including both retries and a
cleared body. [Linux regression run](https://github.com/culvert-labs/shirudo-python/actions/runs/46124121037/job/140914791715)
