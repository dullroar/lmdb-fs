# Audit record

base-commit: 4acd44f8e6b549ee813324c8ac0e608cd1014759
python-version: 3.12.3
suite-command: bash scripts/test_docker.sh
id-format: pytest-verbose
runs: 3
ci-command: context.yml: python3 scripts/check_context.py
ci-command: context.yml: python3 scripts/secret_guard.py --tracked
ci-command: context.yml: python3 scripts/secret_guard.py --range "$BASE_SHA..$HEAD_SHA"
ci-command: context.yml: python3 scripts/secret_guard.py --tracked
ci-command: context.yml: python3 scripts/secret_guard.py --range "$BASE_SHA..$HEAD_SHA"
ci-command: context.yml: python3 scripts/check_context.py
ci-command: context.yml: python3 scripts/plan_preflight.py --all
ci-command: context.yml: if [[ ! -c /dev/fuse ]]; then
ci-command: context.yml: sudo modprobe fuse
ci-command: context.yml: fi
ci-command: context.yml: test -c /dev/fuse
ci-command: context.yml: bash scripts/test_docker.sh
run-1-seconds: 37.4
run-1-exit: 0
run-1-ids: none
run-1-id-hash: none
run-2-seconds: 12.2
run-2-exit: 0
run-2-ids: none
run-2-id-hash: none
run-3-seconds: 11.5
run-3-exit: 0
run-3-ids: none
run-3-id-hash: none
report-split: no
collect-refused: error: <scratch>/run1.log: no test
collect-refused: error: <scratch>/run2.log: no test
collect-refused: error: <scratch>/run3.log: no test
median-seconds: 12.2
ids-equal: unknown
result: fail (ids not read)

## Notes

- Tests that hosted CI does not run: none. The `context.yml` workflow runs `bash scripts/test_docker.sh`, which runs the core tests and the FUSE mount test.
- IDs not read: `scripts/test_docker.sh` runs `pytest` without `-v`, so the log has no test IDs. `f02-declare` adds `-v` and runs the audit again. The tool was run with `--ids pytest-verbose`.
- Commands that I could not run on the host: `docker info` and `uv run --offline --locked pytest -m 'not integration' -v` were refused by the agent permission mode. No host-side command was timed.
- Host-side command without Docker: not verified. The core tests use `uv run --offline --locked pytest -m 'not integration'`. This may work on the host. Its time is unknown. `f02-declare` must check it before it declares a `regression` level.
