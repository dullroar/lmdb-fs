# Baseline for test and CI coverage

## Identity and environment

The measured tree is `c626c9dbbcea88a61965f8fb6af1924e95aab11c` on the current `main` snapshot. Measurements ran on 2026-12-12 in an isolated Linux WSL2 worktree. The kernel is `6.6.87.2-microsoft-standard-WSL2` on x86-64. Native Python is 3.12.3, pytest 9.1.1 and Hypothesis 6.168.0. `PYTHONPATH=src` selected this worktree's `lmdb_fs` package. The interpreter and dependencies came from the existing project virtual environment. No dependency install was performed for native runs. The native host had no `/dev/fuse`.

`uv.lock` pins the Python dependency resolution. The Dockerfile uses Ubuntu 24.04 and `ghcr.io/astral-sh/uv:0.11.7`. The deterministic-controls pin is `3a2e9f3d95136958c54f73c831e84b971fc9a054` in `scripts/controls-requirements.txt`. The worktree root was the working directory. Raw output, profiles and timings remain outside Git in the execution scratch directory.

## Native baseline

The three ordinary full core runs used `PYTHONPATH=src <venv-python> -m pytest -m 'not integration' --durations=20`. Wall times in seconds were 6.76, 6.70 and 6.57. Each reported 62 passed and one integration case deselected. The interpreter environment was already installed. These are warm runs, not cold dependency installation measurements. The first three runs used pytest and Hypothesis defaults, including their worktree-local caches. Hypothesis had no fixed seed, so example sequences are not proven identical. These outputs are retained as `full-{1,2,3}.log` and `.time` in scratch.

The focused command `PYTHONPATH=src <venv-python> -m pytest tests/test_config.py tests/test_lmdb_backend.py tests/test_query.py --durations=20` took 0.34, 0.36 and 0.37 seconds wall. All seven cases passed each time. The native integration case alone skipped with reason `set LMDB_FS_RUN_FUSE_TESTS=1`. The native skip is not evidence of a mount pass. The real mount is a separate Docker gate.

Collection with `pytest --collect-only -q` found 63 items. The 62 core items include 21 unittest methods in the secret guard and 12 preflight methods. Parameter cases appear as separate node IDs below. Unittest `subTest` cases are executed inside their parent methods and are not separately enumerated by pytest collection. The property test covers permutations and Hypothesis chooses examples at runtime. No fixed example count is asserted here.

## Cost and ownership

The focused cProfile run reported three `LMDBBackend.build` calls with 0.029 seconds cumulative instrumented time. Two create independent five-node indexes. The third is the intentional replacement-refusal call and must remain a negative test. The profile reported two actual write batches at 0.005 seconds cumulative. Each successful build test took about 0.01 seconds in the ordinary focused timing. This bounds the possible saving from sharing the seed to only a small part of the suite. The five-node `nodes`, memory backend and query fixtures are function-scoped. Focused query calls totaled 0.001 seconds cumulative under profiling. A shared fixture would need immutable ownership and per-test copies for mutations, cache state and concurrency, with LMDB environments closed before copying. That complexity has no measured payoff here.

The JSONL round-trip writes one five-node file and reads it once. The generator resumes six times to yield five rows and finish. Both JSONL functions measured below 0.001 seconds at profile resolution. The source format is JSONL. The focused tests do not repeatedly parse a common metadata file. The current config test checks round-trip only. It does not establish separate invalid-metadata coverage. There is no evidence that hashing a reusable metadata snapshot is needed in this path. Parser validation must not be suppressed by caching.

The generator test launches two independent processes with the same seed and compares outputs. It took 0.08 seconds in the first full run. Those two executions own the determinism assertion and are not redundant setup. The real mount independently generates 100 nodes, builds an index and starts the FUSE process. Those subprocesses exercise the CLI and mount boundary and must remain independent. The largest reported individual core times came from guard cases, including forbidden names at 1.14 seconds and rule cases at 0.80 seconds. They launch isolated guard and Git subprocesses. These are protected controls, not eligible shortcut targets. Preflight cases also exercise subprocess exit behavior.

Query-order assertions have similar inputs at different boundaries. The memory query checks canonical ordering and facets. The LMDB comparison checks backend and query equivalence. The FUSE integration checks observable directory contents and payload reads through a real mount. The operation tests check adapter behavior and read-only errors without a mount. Keep all of them because their layer and observable effect differ. Path parser cases cover malformed paths. The accidental replacement case covers index safety. Cache tests own hit, eviction and size policy. Keep the real mount read and write-denial checks.

Recommendation for step 02 is a measured no-change decision for test and production code. Preserve the existing negative tests, generator determinism, fixture isolation and full FUSE path. No assertion retirement or coverage remapping is proposed. No production cache is proposed. Revisit if larger inputs or repeated setup become measurable.

## Hosted workflow and required checks

The tracked workflow `context` runs on pull requests and pushes to `main`. Jobs are `controls`, `check`, `preflight` and `docker`. All four run on `ubuntu-latest`. The Docker job builds the image and executes both core and real mount legs. Checkout is pinned to `11d5960a326750d5838078e36cf38b85af677262`. Workflow contents permission is read. `preflight` disables persisted checkout credentials. Pull requests additionally run the commit-range secret guard. There are no workflow matrix, artifact, release or deploy steps in this workflow. No live publish or deploy was invoked.

The authenticated rules query reported strict required checks `check`, `controls` and `docker` in ruleset 27270359. `preflight` is an independent existing job that must also be preserved and checked. The exact baseline push [run 49005979814](https://github.com/dullroar/lmdb-fs/actions/runs/49005979814) succeeded for all four jobs on the measured commit. This baseline evidence does not prove checks on a later candidate.

Hosted runner logs identify Ubuntu 26.04.1 and runner image `20261129.15.1`. Job API timestamps report setup, checkout, test and cleanup separately. Preflight setup took about 2 seconds, checkout 4 seconds and its test less than one timestamp second. Check setup and checkout took about 1 second each, tracked secret guard 1 second and context checks 6 seconds. Controls setup and checkout took about 1 second each, context checks 6 seconds and tracked secret guard less than one timestamp second. Docker setup and checkout took about 1 second total, device check less than one timestamp second and build plus both tests 83 seconds. Timestamp resolution is one second. Queue time cannot be separated reliably from the job start data retained here. The build stage includes dependency setup. There were no artifact or deployment stages. Pull-request-only range checks did not run on this push.

## Test inventory

The integration ID is deselected by the core command and is a required separate real mount in Docker. The first list uses pytest IDs. The second lists secret-guard methods as Python class-qualified names. To reconstruct each pytest ID, prepend the file path and join the path, class and method with double colons. Raw collection output is retained with the other baseline logs.

```text
tests/test_cache.py::test_bounded_lru_evicts_least_recent_and_counts
tests/test_cache.py::test_query_cache_is_shared_by_path_order
tests/test_config.py::test_jsonl_round_trip
tests/test_fuse_integration.py::test_mounted_lmdb_fs_supports_normal_reads
tests/test_fuse_operations.py::test_operations_expose_directory_and_payload
tests/test_fuse_operations.py::test_direct_facet_lookup_does_not_enumerate_parent
tests/test_fuse_operations.py::test_opendir_keeps_and_releases_a_snapshot
tests/test_fuse_operations.py::test_mutations_report_erofs[mkdir]
tests/test_fuse_operations.py::test_mutations_report_erofs[unlink]
tests/test_fuse_operations.py::test_mutations_report_erofs[rmdir]
tests/test_generate_data.py::test_generator_is_deterministic_and_correlated
tests/test_invariants.py::test_all_permutations_have_identical_results
tests/test_invariants.py::test_property_order_canonicalization_is_stable
tests/test_invariants.py::test_monotonic_filtering_and_finite_depth
tests/test_lmdb_backend.py::test_lmdb_matches_memory_backend
tests/test_lmdb_backend.py::test_lmdb_refuses_accidental_replacement
tests/test_paths.py::test_component_round_trip[year-2026]
tests/test_paths.py::test_component_round_trip[disease-COVID 19]
tests/test_paths.py::test_component_round_trip[odd/facet-a/b=c % \U0001f600]
tests/test_paths.py::test_component_round_trip[\u65e5\u672c\u8a9e-M\xfcnchen]
tests/test_paths.py::test_path_canonicalizes_order_without_rewriting_component_rules
tests/test_paths.py::test_invalid_path_is_rejected[year=2026/year=2025]
tests/test_paths.py::test_invalid_path_is_rejected[year=%]
tests/test_paths.py::test_invalid_path_is_rejected[year=]
tests/test_paths.py::test_invalid_path_is_rejected[year=2026=bad]
tests/test_plan_preflight.py::PreflightCliTests::test_all_checks_only_active_folders_with_steps
tests/test_plan_preflight.py::PreflightCliTests::test_bad_input_exits_two
tests/test_plan_preflight.py::PreflightCliTests::test_clean_and_done_fixtures_pass
tests/test_plan_preflight.py::PreflightCliTests::test_lane_fails_with_gate_of_independent_step
tests/test_plan_preflight.py::PreflightCliTests::test_note_is_counted_but_visible_only_on_request
tests/test_plan_preflight.py::PreflightCliTests::test_overlap_fails_with_gate_of_one_member
tests/test_plan_preflight.py::GraphTests::test_ancestor_of_only_one_member_cannot_witness_a_conflict
tests/test_plan_preflight.py::GraphTests::test_block_inline_and_quoted_values_parse_the_same
tests/test_plan_preflight.py::GraphTests::test_dependency_cycle_gets_a_diagnostic
tests/test_plan_preflight.py::GraphTests::test_done_or_unknown_dependencies_do_not_connect_live_steps
tests/test_plan_preflight.py::GraphTests::test_segment_overlap
tests/test_plan_preflight.py::GraphTests::test_transitively_ordered_pairs_are_ignored
tests/test_query.py::test_matching_files_are_visible_at_each_query_level
tests/test_query.py::test_order_equivalence_and_used_facet_suppression
tests/test_query.py::test_nonempty_children_and_redundant_facets_are_visible
tests/test_query.py::test_virtual_filenames_are_unique_and_portable
tests/test_query_cache_policy.py::test_large_results_are_not_cached
```

`tests/test_secret_guard.py` contains these 21 methods.

```text
TestRules.test_each_rule
TestRules.test_generic_formats
TestRules.test_generic_needs_length_and_entropy
TestRules.test_placeholders
TestRules.test_private_key_kinds
TestExceptions.test_allow_entry_needs_reason
TestExceptions.test_fingerprint_allow
TestExceptions.test_inline_allow_needs_reason
TestFiles.test_binary_file
TestFiles.test_forbidden_names
TestFiles.test_large_file
TestFiles.test_npmrc_with_token
TestFiles.test_unreadable_file
TestModes.test_bad_range_and_not_a_repo
TestModes.test_history
TestModes.test_new_ref
TestModes.test_range_added_and_removed
TestModes.test_range_forbidden_file_and_spaces
TestModes.test_staged
TestModes.test_tracked
TestRedaction.test_secret_never_printed
```

Collection reported 63 items.

## Controlled repeat and Docker measurements

A second native core series isolated Hypothesis storage in a fresh scratch directory per run, disabled pytest's cache provider and bytecode writes, and set `--hypothesis-seed=20261212`. It took 6.14, 5.74 and 5.64 seconds wall. Each run passed 62 cases with the integration case deselected. This fixes the Hypothesis random seed for comparison but is not a claim that it reproduces the default examples. The ordinary series above retains the original default behavior. Focused profiling also disabled pytest caching and moved Hypothesis storage to scratch.

`bash scripts/test_docker.sh` took 46.27 seconds with cold build dependencies and 13.26 and 13.57 seconds on the two warm repeats. Each completed 62 core tests and the one real FUSE mount test. The mount had no skips. The core and mount legs intentionally deselect each other's cases. The image copies indexed repository content. The mount itself uses a generated synthetic corpus. Docker's tests run without container network access. Docker and native timings describe different environments and are not directly interchangeable. Raw logs are retained in scratch as `baseline-docker-{1,2,3}.log`.
