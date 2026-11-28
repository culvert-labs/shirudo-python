# Python 0.1.0rc1 candidate

Source commit `947933236da8d8c799ea611fd2539d4a133359e6`. The wheel and sdist are the verified bytes from [GitHub Actions](https://github.com/culvert-labs/shirudo-python/actions/runs/46115904630). Download the distributions and SHA256SUMS into the same directory.

```sh
sha256sum -c SHA256SUMS
python -m pip install --no-index --no-deps ./shirudo_python-0.1.0rc1-py3-none-any.whl
```

The downloaded wheel passed all 31 tests packaged in the sdist on Windows with Python 3.12.0. The loaded-upatch VM capture produced `sdk-status ok` and the upatch name `basic`.

[Candidate PR](https://github.com/culvert-labs/shirudo-python/pull/4) · [Artifact verification](verified.json)
