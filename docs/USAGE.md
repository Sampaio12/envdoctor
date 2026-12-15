# Usage guide

## Full scan
```
envdoctor scan .
envdoctor scan ~/my-project --ports 3000,8080 --format json --out report.json
envdoctor scan . --format html --out report.html
```

## Focused checks
```
envdoctor env .        # .env vs .env.example drift, empties, placeholders, secret patterns
envdoctor ports 3000 5432 8000
envdoctor tools        # python, git, node, docker... with minimum-version hints
envdoctor demo         # creates /tmp/envdoctor-demo (intentionally broken) and diagnoses it
```

## In CI
Fail the job only on critical problems:
```
envdoctor scan . ; test $? -ne 2
```

## Backup & restore
EnvDoctor is read-only: it creates no state of its own. Reports you export (`--out`) are plain files — back them up with your project; restoring is copying them back. No database exists to restore.
