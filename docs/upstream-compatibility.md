# Tracking upstream status changes

The [compatibility workflow](../.github/workflows/upstream-compatibility.yml) runs every Monday at 05:23 UTC and on manual dispatch from the SDK default branch. Supply a full lowercase upstream commit SHA to replay a particular revision. The default is the current `main` of `shirudo-dev/shirudo`.

Each run identifies the exact Python SDK, Go SDK, upstream baseline and candidate commits. Both SDKs replay the shared conformance vectors and all six original reports. The workflow then fetches upstream commits and trees into a temporary bare repository. It requests the format-guide blobs on demand and passes the candidate JSON example to all three Python readers.

The tracker writes the exact extracted example text and Python's bounded-summary outcome into a temporary one-case manifest. The [pinned Go conformance test](https://github.com/culvert-labs/shirudo-go/blob/f776921c61112a5b3416e324dbe4cef3875eac48/status/conformance_test.go) gives the same text to `status.Parse` and `status.Decode` and compares all seven fields, or the error category. Go replay also runs when the full Python reader rejects a field outside the shared summary. The tracked producer supplies data only. The job has read-only repository permissions.

| Result | Interpretation and next step |
| --- | --- |
| Pinned tests fail | The SDK failed previously accepted evidence. Reproduce the named test against the recorded report or conformance vector. |
| Watched files changed, both examples pass | Review the linked upstream diff. The warning covers emitter, data collection, format-guide and selected status-test changes. Additive changes can pass all readers. |
| Candidate example rejected | Reproduce with the recorded SHA. Inspect whether the example, producer, schema support or reader changed. |
| Go disagrees with Python | One or both Go entry points returned different summary fields or an unexpected error. Inspect the named conformance subtest at the two recorded SDK revisions. |
| Example probe could not complete, or fetch failed | Check the format guide layout, object availability and job logs. Compatibility is unresolved for this probe. |

The example is documentation data. A green run alone cannot establish the behavior of a newly compiled binary or changes outside the [watch list](../tools/check_upstream_status.py). Update the compatibility baseline only after reviewing the producer and recording [fresh integration evidence](evidence.md). The workflow leaves triage and upstream communication to maintainers.

To replay locally from the SDK root with Python 3.10+ and Git:

```sh
python -m unittest -v tests.test_upstream_reports tests.test_conformance tools.test_upstream_status
python -m tools.check_upstream_status
# Offline, with both commits already available:
python -m tools.check_upstream_status --repository /path/to/shirudo --candidate dbdb125edbdf2cc83344669cd50f8c07d723668a
```

To repeat the Go comparison, use a **disposable checkout** of the pinned Go SDK. The commands below replace its test manifest. Run them from the Python SDK root on a POSIX shell with Go 1.26+ installed.

```sh
replay=$(mktemp -d)
git clone https://github.com/culvert-labs/shirudo-go.git "$replay/go"
git -C "$replay/go" checkout --detach f776921c61112a5b3416e324dbe4cef3875eac48
cp tests/fixtures/summary-v1.json "$replay/go/testdata/conformance/summary-v1.json"
SHIRUDO_CONFORMANCE_DIR="$PWD/tests/fixtures" go -C "$replay/go" test -count=1 ./status -run '^TestSharedConformance$'
python -m tools.check_upstream_status --go-case "$replay/candidate.json"
cp "$replay/candidate.json" "$replay/go/testdata/conformance/summary-v1.json"
go -C "$replay/go" test -count=1 ./status -run '^TestSharedConformance$'
```
