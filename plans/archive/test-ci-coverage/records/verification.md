# Verification

## Scope and parity

The measured baseline is `c626c9dbbcea88a61965f8fb6af1924e95aab11c`. The frozen measured candidate is `dfe2aa773756d99e0f4070e72cb2f44e53ee953b`. Their diff changes plan records and guidance only. It does not change `tests/`, `src/`, `scripts/test_docker.sh`, `.github/workflows/`, `Dockerfile`, `pyproject.toml` or `uv.lock`. All baseline assertions therefore retain the same owners. [assertions.md](assertions.md) records considered overlaps and [reuse.md](reuse.md) records the no-change decision and two independent scratch mutation failures. Neither mutation changed the worktree. The review decision is in [review.md](review.md).

The tracked workflow retains the same pull request and main push events, jobs, action pins, permissions, conditions, execution commands and FUSE gate. There are no tracked tag, dispatch, schedule, release, artifact or deployment routes in this workflow to compare. Local and hosted results are different evidence. The exact hosted candidate evidence is recorded separately below.

## Native coverage comparison

Clean detached scratch clones at the exact revisions used the same existing Python 3.12.3 virtual environment and `PYTHONPATH=src`. Collection used `python -m pytest -p no:cacheprovider --hypothesis-seed=20261212 --collect-only -q`. The complete 63 collected node IDs matched exactly. The baseline record lists them, including parameter cases. Both core runs passed 62 tests and deselected the integration case. Both default runs passed 62 and skipped one with the same reason, `set LMDB_FS_RUN_FUSE_TESTS=1`. A native skip is not a real mount pass.

A scratch unittest result harness ran the preflight and secret guard modules and counted `addSubTest` callbacks. Each side ran 33 methods and 80 subtests with no failures or skips. The test code and assertion expressions are unchanged. Hypothesis used the same fixed seed with separate scratch storage, and pytest cache and bytecode writes were disabled. This comparison does not assert identical default Hypothesis examples. Exact collection, core, default and subtest logs remain in external scratch under `parity-{baseline,candidate}-*`.

## Full Docker gate comparison

The stock `bash scripts/test_docker.sh` ran from clean scratch clones. Both sides had warm-up runs, then three sequential pairs. Pair two reversed the execution order. Each full gate passed the context checks, 62 core cases with one deselected and one real FUSE mount case with 62 deselected. The mount had no skips. Both standalone local control routes also passed. These runs use generated synthetic mount data and preserve the real FUSE boundary.

| Pair | Baseline wall seconds | Candidate wall seconds | Candidate minus baseline |
| --- | ---: | ---: | ---: |
| 1 | 14.63 | 12.67 | -1.96 |
| 2 | 12.86 | 12.19 | -0.67 |
| 3 | 11.62 | 11.70 | +0.08 |
| Median | 12.86 | 12.19 | -0.67 |

The baseline range was 11.62 to 14.63 seconds and the candidate range was 11.70 to 12.67 seconds. They overlap and one pair favors the baseline. These three warm local pairs do not establish a runtime improvement. Test and tooling code did not change. The earlier cold baseline was 46.27 seconds and includes cold build dependency work. It is not a paired cold comparison. Do not extrapolate these local timings to hosted runners. Full logs and individual control outputs remain in scratch as `pair-*`, `warm-*` and `*-controls.log`.

No line or branch coverage metric was collected. Equality of test source, collected IDs and observed outcomes supports coverage parity for the unchanged code. It does not establish coverage of untested behavior. The required hosted checks and exact final candidate remain separate from these local results.

## Hosted implementation candidate

[PR #11](https://github.com/dullroar/lmdb-fs/pull/11) had base `c626c9dbbcea88a61965f8fb6af1924e95aab11c`, implementation head `dfe2aa773756d99e0f4070e72cb2f44e53ee953b` and synthetic candidate `f496c07ef6e6c0afa5bb61217c65bb022cdad9ca`. The candidate had the recorded base and head parents and its tree matched the head tree.

- `.github/workflows/context.yml` attempt 1 completed with `check` (success), `preflight` (success), `controls` (success), `docker` (success). [Actions run](https://github.com/dullroar/lmdb-fs/actions/runs/49031005113)

The archive update requires an independent exact-head run before merge. The PR keeps that final hosted result and merge record.

Each job checked out `f496c07ef6e6c0afa5bb61217c65bb022cdad9ca`. Both PR-only range scans ran successfully. The hosted Docker job passed the FUSE device check, 62 core tests and the separate no-skip mount test. The same base-to-head range scan passed locally.
