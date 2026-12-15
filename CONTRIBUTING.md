# Contributing

1. Fork, create a branch, keep the zero-dependency rule (stdlib only).
2. Add a test for every new check (valid, invalid and unexpected inputs).
3. Run `python -m pytest -q` — all tests must pass.
4. Never print secret values in checks, logs or tests.
