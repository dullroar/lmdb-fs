# Documents

This folder holds design notes, references and guides.
Update this index when you add a document. Open only the file whose **Read when** line matches the task.

| File | Read when |
| --- | --- |
| [Architecture](./architecture.md) | Read when changing the FUSE adapter, LMDBFSQuery, the MetadataBackend protocol or the LMDB index layout. |
| [Benchmark results](./benchmark-results.md) | Read when judging query or directory-enumeration performance, changing caching, or comparing a backend against recorded measurements. |
| [Controls adoption](./controls-adoption.md) | Read when you change the pinned controls library, the check shim, `controls.toml` or the control jobs in CI, or when a control check fails. |
| [Architecture premises](./design/README.md) | Read when changing the design, boundaries or dependencies, or before simplifying a deliberate seam. |
| [Ralph Looper](https://github.com/dullroar/ralph-looper#use) | Read when you need the upstream runner commands and worktree rules. |
| [Plan preflight](./plan-preflight.md) | Read when you run the plan preflight checker, or when CI fails on `plan_preflight.py`. |
| [prit.md](./prit.md) | The `/prit` skill: commit check, push, PR, merge and cleanup in five scripts. |
