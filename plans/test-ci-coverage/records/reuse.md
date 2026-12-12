# Reuse decision

The comparison uses commit `1fc210171a7aace0f31757c46c2c1a4eeab87018`. It changes only the baseline record from the measured source tree. The test and production code remain unchanged. Keep the current function-scoped setup. The measurements do not justify a shared seed or a production cache. There is no repeated common metadata snapshot in the focused tests.

## Matched measurements

A scratch script used the existing five-node fixture and the worktree source with the same Python 3.12.3 environment as the baseline. It used a fresh temporary directory per repeat. The table gives mean milliseconds per operation in three sequential repeats. Each repeat measured ten successful builds, 100 opens and closes, 100 JSONL reads and parses, 1,000 node fixture plus memory backend and query constructions, three empty Python child starts and three 25-node generator processes. A separate scratch script copied a closed valid seed to 100 fresh paths per repeat. These are micro-measurements, not full gate timings. Raw script and JSON results are in the external execution scratch directory as `measure-reuse.py` and `measure-reuse.jsonl`.

| Operation | Repeat 1 | Repeat 2 | Repeat 3 |
| --- | ---: | ---: | ---: |
| Successful LMDB build | 9.312 | 8.986 | 9.261 |
| Open and close built LMDB | 0.028 | 0.030 | 0.030 |
| Copy a closed LMDB seed | 0.174 | 0.204 | 0.168 |
| Read and validate five JSONL rows | 0.023 | 0.023 | 0.024 |
| Construct nodes, memory backend and query | 0.0094 | 0.0095 | 0.0097 |
| Empty Python child | 7.178 | 7.855 | 7.385 |
| Synthetic generator child | 31.900 | 36.633 | 33.810 |

A successful LMDB build is the largest eligible repeated focused setup. Sharing one of the two builds has a gross upper bound near 9 ms before copy and isolation costs, even if the copy were free, compared with 6.57 to 6.76 seconds for the ordinary native core gate. The measured copies cost about 0.17 to 0.20 ms each and do not establish full isolation on their own. It is not a practical gain for this suite. Opening a seed is cheap but sharing would also require a safe copy and closed environments. The replacement-refusal test must start with an existing index and call the actual builder again. Reusing an already-built seed could alter what that test owns and must not eliminate the negative call. The backend equivalence test owns a real build and query against a memory backend.

Memory fixture construction and the one JSONL read are much cheaper. The latter is an intentional round-trip in one test. The generator launches two independent children to prove determinism. The separate real mount generates its own corpus and invokes the CLI and FUSE process. These child starts are not interchangeable with the focused fixture setup. Secret guard subprocess tests dominate the longer native cases and are protected controls. No workflow, control, test or production code changed. The full gate measurements and exact job inventory remain in [baseline.md](baseline.md). A later step must rerun the whole candidate gate.

## Ownership and isolation

`read_nodes_jsonl` reads each input when called and validates each row. The CLI build path passes its iterator to `LMDBBackend.build`. The focused config test reads a single file once. There is no cache or refresh contract to add. Its existing round-trip checks data fidelity but does not separately test invalid input. `nodes`, memory backend and query fixtures are function-scoped. The two LMDB tests use separate temporary directories. Cache policy and mutation tests keep their own state. FUSE mount testing uses a separate generated corpus and a real mount.

If future evidence supports sharing, retain one immutable validated snapshot per process or isolated worker and give mutation, cache and concurrency tests independent copies. A longer-lived cache would require tests for replacement, content and validation changes, missing files and tampering. No such cache is introduced here.

## Scratch mutation evidence

Two copies of the source package were placed outside the worktree. Each mutation was run with pytest against the original test files and a scratch package first on `PYTHONPATH`. The replacement mutation removed the refusal branch. `tests/test_lmdb_backend.py::test_lmdb_refuses_accidental_replacement` failed with `expected FileExistsError`. The JSONL mutation skipped its first input row. `tests/test_config.py::test_jsonl_round_trip` failed on the list equality with one row missing. The tests failed for the intended effects. The original package and tests were not edited. Logs are `mutation-overwrite.log` and `mutation-row.log` in execution scratch. These checks illustrate retained assertion sensitivity. No assertion was removed, so they are not proof of a migration map for removed work.
