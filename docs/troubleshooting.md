# Troubleshooting (made-up sample)

## Container exits immediately

Run `docker logs <container>` to see the error. The usual cause is a missing environment variable, shown as `KeyError` at start-up.

## Port already in use

If Docker reports `port is already allocated`, another process is using port 8000. Stop it, or map a different port with `-p 8001:8000`.

## Database is locked

SQLite returns `database is locked` when two processes write at the same time. Run only one backend instance against the same database file.
