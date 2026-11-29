# Working on the recompilation

Read README.md for setup, revision.json for the disc fingerprint, and docs/findings.md for the last observed runtime milestone. A working build and a playable game are distinct test outcomes.

## Where changes belong

- Put title-specific code generation settings in re4hd_manifest.toml. Document the disc revision, guest address, expected behavior and before/after evidence for each change.
- Use src/ for host code and hooks. Reproduce an issue with the unmodified guest behavior before replacing a function. Keep generated/default/ disposable.
- Change tools/prepare.py, its archive hash, the manifest and CMake package requirement together when upgrading the SDK. Repeat the build and runtime checks on the pinned disc.
- Keep the disc, extracted files, generated translations, linked binaries, shader dumps and raw diagnostic logs local. Summarize findings in your own words. Update the README status when the observed player experience changes.

## Verification

1. Run `py -m unittest discover -s tests -v`. These tests use synthetic files and cover revision rejection, partial extraction and detection of changed content.
2. Stage intended paths explicitly, inspect `git diff --cached`, and run `py tools/check_source.py`. The script checks the staged Git blobs. Review the actual text for generated material and private paths too.
3. For changes affecting code generation, build or runtime behavior, prepare the supported disc and run `tools\build.cmd` followed by `tools\run.cmd`. A fresh clone exercises first-time generation. Record compiler, SDK, backend, settings, and the first visible game state.
4. For a rendering fix, compare the same scene on both backends. Verify that Start reaches a visible menu and New Game reaches a controllable scene before reporting gameplay. Test saving and loading separately with a disposable profile.
5. Put the smallest reproducer, the result, and the next unresolved question in docs/findings.md. Keep logs and the matching re4hd.map beside the local executable when investigating a crash.

GitHub Actions runs source checks and synthetic tests. Local disc-backed testing supplies the evidence for runtime claims.
