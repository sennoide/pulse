# PULSE journal and visual refresh

This update improves typography, spacing, card hierarchy, form readability, responsive layouts, and navigation while preserving the existing blue color palette and theme variables.

The HIIT split value in the app is normalized to the database's documented `UPPER` / `LOWER` values. The live database error names a localized relation/constraint, however, so confirm its exact allowed values in Supabase before deploying the journal mapping change:

```sql
select
  n.nspname as schema_name,
  t.relname as table_name,
  c.conname as constraint_name,
  pg_get_constraintdef(c.oid) as definition
from pg_constraint c
join pg_class t on t.oid = c.conrelid
join pg_namespace n on n.oid = t.relnamespace
where c.conname ilike '%hiit_split%';
```

If the check constraint allows different values than `UPPER` / `LOWER`, the app mapping must match the returned definition. Do not remove the check constraint as a workaround.

The Astro production build was not verified because dependency installation timed out in this environment.


### HIIT split constraint compatibility

The journal save handler now normalizes the HIIT split to the exact database enum-like text values `UPPER` or `LOWER` before upserting into `public.sessions`. This matches `sessions_hiit_split_check`; the database constraint is intentionally unchanged.
