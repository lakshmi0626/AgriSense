# PostgreSQL backup and restore runbook

## Backup
Use the deployment's approved PostgreSQL backup process and store backups in access-controlled storage separate from the running database.

Example for an operator with configured access:

```bash
pg_dump --format=custom --file=agrisense.dump "$DATABASE_URL"
```

## Restore drill
1. Restore into an isolated, non-production database.
2. Verify schema and migration state.
3. Check representative farmer, crop, and diagnosis records.
4. Run backend tests against the restored database.
5. Record duration and missing recovery steps.

Never attach production dumps to public issues or commits. Protect backups as sensitive user data and define a retention schedule.
