---
gist: "Read me when: you check the proof that the full test level of lmdb-fs is declared, passes and is fresh."
---

# Declaration record

runner-commit: 866c80f162ca8697a345dbeb5933a33c8434e8ce
declared-commit: ffea82f38eee0758c7ad0ad6c653c3635bc47983
validator: ok
full-level: passed
ids: none
ids-reason: One run of the suite prints two pytest summaries (core and FUSE mount), so one log cannot give the test IDs.
verdict: fresh
regression: none

## Notes

- `python3 -I <runner>/lib/levels.py validate test-levels.toml` printed `levels: ok`.
- `python3 -I <runner>/lib/checkpoint.py check . test-levels <scratch>/rt/test-levels <head> --level full` ended with `CHECK PASSED: full at ffea82f38eee`. Command times: 0.4 s, 0.2 s, 0.0 s and 37.6 s (`bash scripts/test_docker.sh`). Total 38.2 s.
- `python3 -I <runner>/lib/evidence.py status . test-levels <scratch>/rt/test-levels` printed `verdict fresh` for tree `3d13f1b9b776`.
- No regression level. The command `uv run --offline --locked pytest -m 'not integration'` fails on the host: the offline cache lacks `hypothesis`. No other host-side test command runs without Docker.
- The audit has `result: fail (ids not read)`, so the audit and the check have no IDs to compare. The gate accepts `ids: none` with a reason.
- `scripts/test_docker.sh` is unchanged. No `ids` key is set.
- Known differences between the workflow and the full level: `secret_guard.py --range` and the FUSE device check are in `ci_only`.
- Skipped: hosted CI on the exact head. Next verification: open the pull request and read the required checks, including `preflight`.
