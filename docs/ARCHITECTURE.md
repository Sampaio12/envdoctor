# Architecture

```
CLI (argparse) ──► checks.py ──► models.Report ──► report.py (text / JSON / HTML)
                      │
                      ├─ system / disk      (platform, shutil)
                      ├─ tools              (PATH lookup + version probe)
                      ├─ ports              (socket bind test)
                      ├─ env files          (envparse.py — values never printed)
                      ├─ git hygiene        (git status, .gitignore coverage)
                      └─ project structure  (marker files, README/LICENSE/tests)
```

- **Zero runtime dependencies** — Python standard library only.
- **Safety by design:** secret *values* are never included in any report; only the variable name and the pattern label are reported.
- **Exit codes:** 0 = healthy, 1 = warnings/failures, 2 = a critical failure exists (CI-friendly).
