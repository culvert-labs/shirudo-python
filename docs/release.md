# Rehearse a Python release

Run the release check from a Git checkout of the exact commit under review.
The package version lives in `pyproject.toml`. A candidate Git tag has the
form `v<project.version>`. The command below uses the current development
version as an example. Release tooling requires Python 3.12 or newer.

```sh
python -m venv .venv/release
. .venv/release/bin/activate
python -m pip install --require-hashes --only-binary=:all: -r tools/release-requirements.txt
python tools/release-check.py --tag v0.1.0.dev1 --out dist/rehearsal
```

On Windows, run `.venv\release\Scripts\python.exe` for the two commands
after environment creation. Choose a new output directory for each run.
The script builds the committed Git tree, so commit candidate changes
before rehearsing them. It prints the source commit, commit timestamp and
SHA-256 digests, and saves the verified wheel, sdist and `SHA256SUMS`.
From the output directory, `sha256sum -c SHA256SUMS` checks the files.

Each build begins in a separate directory. The backend selects the sdist
members. The release script normalizes their order, ownership, modes and
timestamps and the gzip timestamp, preserving each member's contents.
Each wheel is built from its corresponding unpacked sdist using the commit
timestamp as `SOURCE_DATE_EPOCH`. The check compares both artifact hashes
and verifies the name and version in both sets of package metadata. It
installs one verified wheel in a fresh environment and runs the tests from
the packaged sdist there. The release tool pins appear in
[release-requirements.txt](../tools/release-requirements.txt).

The main CI workflow calls the read-only release rehearsal on pull requests,
pushes to `main` and manual CI runs. Select the candidate branch in CI's
**Run workflow** menu to rehearse that revision before merging. The release
workflow also accepts candidate tags and standalone manual dispatch. Manual and tag runs retain
the exact tested files. A release record should identify the source SHA,
tag, workflow run, toolchain, compatibility baseline and artifact digests.
Digest equality is checked within the same toolchain and runner. Compare
digests from separate builders before claiming platform-independent bytes.
[Release workflow](../.github/workflows/release-check.yml)

## Publishing to PyPI

The project name in distribution metadata identifies the desired index
name. Check its availability or the releasing maintainer's ownership
on PyPI. Agree on the release version and review the tagged commit and
retained artifacts before publication. A maintainer can configure a
separate PyPI Trusted Publisher for an authorized workflow and environment.
Restrict its OIDC permission to the publishing job and pass the already
verified sdist and wheel to the PyPA publishing action. Then
download both distributions for the exact version, compare them with
`SHA256SUMS`, and record the public index link. The rehearsal runs with
read-only repository access and makes no registry uploads.
[PyPA packaging guide](https://packaging.python.org/en/latest/tutorials/packaging-projects/) ·
[PyPI Trusted Publishing](https://docs.pypi.org/trusted-publishers/)

For a maintainer-led first release, download the retained artifact from the
reviewed tag's successful run into an empty directory. Confirm the tag SHA
and independently compare the digest file to the workflow summary. In that
directory, an authorized PyPI maintainer with Twine installed can run:

```sh
sha256sum -c SHA256SUMS
python -m twine check --strict ./*.whl ./*.tar.gz
python -m twine upload --repository pypi ./*.whl ./*.tar.gz
```

The final command publishes the files. Supply credentials through the
maintainer's configured credential store. After publication, fetch the
version-specific PyPI JSON metadata and check each filename and SHA-256
under `urls` against the retained manifest before announcing the release.
Record any partial upload and reconcile existing filenames and digests
before retrying. [Twine commands](https://twine.readthedocs.io/en/stable/#commands) ·
[PyPI release metadata](https://docs.pypi.org/api/json/#get-a-release)

## Handoff for a future independent Rust maintainer

An independent crate owner chooses a registry name, confirms its
availability or ownership and records its repository, license, version
and minimum Rust version in `Cargo.toml`. Match the candidate tag's
version to `package.version`. The recipe below is for that
future repository. Its maintainer should pin the toolchain, commit the
lockfile used by the rehearsal and associate the exact conformance-vector
revision with the release.

```sh
cargo test --locked
cargo package --locked --list
cargo package --locked
cargo publish --locked --dry-run
```

Inspect the packaged file list for the license, source and test inputs.
In two clean checkouts of the same commit, run the same pinned toolchain,
test the unpacked `.crate`, and compare the SHA-256 of
`target/package/<name>-<version>.crate`. Record both results and any
unexplained difference. A real crates.io release requires the authorized
owner's explicit publication step. After publication, compare the registry
download's checksum with the reviewed artifact and record the crate/version
URL and conformance run. Rust package verification begins in the future
maintainer's repository.
[Cargo packaging](https://doc.rust-lang.org/cargo/commands/cargo-package.html) ·
[Cargo dry-run options](https://doc.rust-lang.org/cargo/commands/cargo-publish.html) ·
[Registry ownership and publishing](https://doc.rust-lang.org/cargo/reference/publishing.html)
