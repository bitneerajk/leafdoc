# Database scripts
- `01_schema.sql` – tables, enums, indexes (matches Alembic 001_initial plus three extra indexes).
- `02_hardening.sql` – CHECK constraints, views, roles, REVOKE/GRANT. NOT part of the Alembic migration yet; replace the placeholder passwords before use.
Run as a superuser: `psql -d leafdoc -v ON_ERROR_STOP=1 -f 01_schema.sql -f 02_hardening.sql`
