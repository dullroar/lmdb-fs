# Agent contract

`lmdb-fs` is a read-only FUSE filesystem built with Python, pyfuse3 and LMDB.
It projects immutable, metadata-rich objects. Each directory path is an
accumulated metadata predicate.

## Standing rules

- Before changing this repository's structure, read [repo-template](https://github.com/dullroar/repo-template) and [ralph-looper](https://github.com/dullroar/ralph-looper). Account for their layout, plan format, generated indexes, worktree rules, and validation commands in the change.
- Work on a branch. Never commit directly to `main`.
- Write in Simplified Technical English. Use short sentences, active voice and consistent terms.
- Do not commit credentials, personal data, personal paths, private host names or sensitive record-level examples. Use placeholders and aggregate evidence.
- Do not push, publish, force-push or add a remote without authorization. When the user says "PR it" or runs `/prit`, that is authorization to push the current branch, open a PR, merge it and delete the merged branch (see `docs/prit.md`). It does not cover other branches, force-push or a new remote.
- Do not weaken the controls. You may run the local checks at any time. CI runs them in all cases. Do not change or disable the controls, the pin (`scripts/controls-requirements.txt`), `controls.toml` or the workflows to make an unrelated task pass. The driver checks the gate and `touches` of each step. A change to the gate or a file outside `touches` fails the step. Send each piece of work to the cheapest executor that can do it, and let the gate decide if the work is done. The full policy is at https://github.com/dullroar/ralph-looper/blob/main/docs/routing.md.
- If sources conflict, use this order. Follow user instructions first, then this file, `docs/design/`, the named plan, domain documentation and references, `memory/`, implementation and tests, and historical notes.

<!-- BEGIN SHARED IMPLEMENTATION RULE -->
## Implementation rule

Before planning or changing code, confirm the need and trace the callers and data. Choose a solution in this order: existing repository code, standard library or platform features, installed dependencies, then a small complete implementation. Justify each new dependency, abstraction or option with a current requirement. Remove obsolete code when the contract permits it. Preserve security, accessibility, validation, error handling, correctness and effective tests.
<!-- END SHARED IMPLEMENTATION RULE -->

## Load context

1. Read this file.
2. Read the short indexes in full.

   | Index | What it routes |
   | --- | --- |
   | [README.md](./README.md) | Project status, setup and commands |
   | [docs/README.md](./docs/README.md) | Design, references and guides |
   | [memory/AGENTS.md](./memory/AGENTS.md) | Findings that cost time to discover |
   | [plans/AGENTS.md](./plans/AGENTS.md) | Plan format and execution state |
   | [scripts/AGENTS.md](./scripts/AGENTS.md) | Deterministic commands for agents and CI |

3. Open only the files whose **Read when**, **Read me when** or **Run me when** line matches the task. For a large file, find the relevant headings and read those sections.
4. Stop when you know the decision, intended files, constraints and validation method.

## Context ownership

- Universal rules belong in this file. Architectural reasons belong in `docs/design/`, one premise per file.
- Fix facts where they are maintained. Keep execution state in plans and deterministic automation in scripts.
- Give each Markdown file in a generated index a `gist` in its front matter.
- Run `python3 scripts/build_indexes.py` after you change a generated index's inputs. Edit the [documents index](./docs/README.md) by hand.

## Planned work

- Work on a named plan or a task that the user explicitly identifies as off-plan. See the [plan format](./plans/AGENTS.md).
- Once the user approves the spec, proceed through the steps. Diagnose and repair failures within scope. Ask the user to decide when requirements conflict, the scope must grow, or the work needs authority that the spec does not grant.
- Protect the acceptance checks in the spec. Never weaken, skip or delete a check to get it to pass. Escalate if a protected check cannot pass as written.
- Run parallel steps only when they have no dependency and no overlap in `touches`. Run the spec's combined validation after they merge.
- A step needs recorded evidence before it is done. Report unavailable verification.
- Record rule retirement, documentation correction and acceptance of a known violation as separate outcomes. See the [specification template](./plans/for-each-plan/spec.md).

## Test maintenance

- Read and validate shared metadata once per relevant snapshot or isolated worker. In separate processes, load once per process unless an explicit immutable artifact can be shared safely. Keep parser validation tests independent.
- Give tests separate mutable state, databases, files and environments. Before sharing a seed, verify its ownership and measure the cost. Close LMDB environments before copying them.
- Before adding an assertion, find its existing owner and compare the invariant, input, observable effect, layer and environment. Preserve distinct boundaries and negative cases. When retiring an assertion, map it to the retained assertion and update every affected requirement and gate link.

## Validation

Run the smallest check that proves the change. After any change to Markdown,
context files or scripts, run `python3 scripts/check_context.py`.

Run `bash scripts/test_docker.sh` from the repository root for the full core
and real FUSE mount gate. Stage new files and deletions first because the Docker
script builds from indexed paths. Record the exact candidate commit and any
staged or unstaged content used. The mount leg must run with no skips. A native
integration skip or a deselected test is not a mount pass. Record skips and
their reasons separately.

For hosted verification, compare the candidate repository, base and head SHA,
workflow, checkout SHA and latest attempt for each required job. Require an
explicit success for every required check on that candidate. Report missing,
stale, skipped, neutral or failed evidence separately. Verify the independent
`preflight` job as well as required checks. Do not infer hosted success from a
local pass or from checks on another revision.
