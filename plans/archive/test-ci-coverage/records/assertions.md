# Assertion ownership

No tests or assertions are retired. The retained ID is the old ID in every row. The inventory below records similar checks that were considered for consolidation. The full collected inventory and job contract are in [baseline.md](baseline.md). The measured decision and mutation results are in [reuse.md](reuse.md). The requirement is R2 unless a row says otherwise.

| Existing and retained test | Invariant and fixture boundary | Consumer and evidence |
| --- | --- | --- |
| `tests/test_config.py::test_jsonl_round_trip` | JSONL write and read preserve all five nodes. Temporary file and production parser. | Native and Docker core. Scratch dropped-row mutation failed at list equality. |
| `tests/test_lmdb_backend.py::test_lmdb_refuses_accidental_replacement` | An existing index cannot be replaced by default. Separate temporary LMDB and actual build calls. | Native and Docker core. Scratch overwrite mutation failed with the expected missing `FileExistsError` assertion. |
| `tests/test_lmdb_backend.py::test_lmdb_matches_memory_backend` | LMDB matches memory for node sets, listings and facets across four paths. Real temporary LMDB and memory backend. | Native and Docker core. Both implementations and index construction are part of the boundary. |
| `tests/test_query.py::test_order_equivalence_and_used_facet_suppression` | Predicate order preserves matches and remaining facets. Memory query and synthetic nodes. | Native and Docker core. Similar path inputs do not replace LMDB or mounted observations. |
| `tests/test_invariants.py::test_all_permutations_have_identical_results` | All six permutations preserve matched nodes through the query. Memory backend. | Native and Docker core. Distinct exhaustive query invariant. |
| `tests/test_invariants.py::test_property_order_canonicalization_is_stable` | Canonicalization is stable under reversal. Hypothesis-generated permutations at the path layer. | Native and Docker core. Property examples have their own boundary. |
| `tests/test_fuse_integration.py::test_mounted_lmdb_fs_supports_normal_reads` | Generated corpus, CLI build, real mount, forward and reverse path reads, payload content and write refusal. | Docker integration and hosted `docker`. The native default skips it without opt-in. Never replace it with adapter tests. |
| `tests/test_fuse_operations.py::test_operations_expose_directory_and_payload` | FUSE adapter exposes a directory and payload via direct operations. Temporary payload and memory backend. | Native and Docker core. Distinct adapter boundary. |
| `tests/test_fuse_operations.py::test_mutations_report_erofs` | Each of mkdir, unlink and rmdir reports read-only errors. Three parametrized adapter cases. | Native and Docker core. Distinct from kernel-mounted write refusal. |
| `tests/test_generate_data.py::test_generator_is_deterministic_and_correlated` | Two independently generated 25-node outputs match and satisfy manifest and metadata checks. Two subprocesses and directories. | Native and Docker core. Independent generation is the assertion, not redundant setup. |
| `tests/test_cache.py` and `tests/test_query_cache_policy.py` | LRU eviction, shared query ordering and large-result policy. Fresh cache and query fixtures. | Native and Docker core. Preserve mutable cache isolation. |
| `tests/test_paths.py` | Round-trip and canonicalization plus four malformed path cases. | Native and Docker core. Invalid path inputs are not equivalent to JSONL validation. |

The Docker script is the hosted `docker` job's full gate. It runs core and real mount as separate legs and fails if the mount is skipped. Hosted `check`, `controls` and `preflight` have separate responsibilities and remain unchanged. The baseline lists their commands and required status. No duplicate assertion has been found at the same input, observable effect, layer and environment that can be retired with an equivalent owner.
