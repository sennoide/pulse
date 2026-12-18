# PULSE · Fitdays integration

## Stage 1: connection test (manual)

This project uses the upstream [kondratjev/fitdays-mcp-go](https://github.com/kondratjev/fitdays-mcp-go) diagnostic probe, pinned to release `v0.2.1`. The connector is unofficial and uses private Fitdays cloud APIs. Fitdays may change those APIs without notice.

The first workflow is intentionally **manual and diagnostic only**. It logs in, retrieves a 30-day sample, and writes the raw response to `public.fitdays_sync_staging`. It does not yet write into the production measurement history or enable a recurring schedule. This avoids guessing field names, measurement identifiers, timestamps, or impedance semantics.

### Required Supabase migration

Run `supabase/migrations/20261217_fitdays_sync_staging.sql` in the Supabase SQL Editor. This creates a private staging table. RLS is enabled; `anon` and `authenticated` receive no privileges. Only the service-role key can write/read it. Never expose that key in browser code.

### Required GitHub Actions secrets

In GitHub → repository `sennoide/pulse` → Settings → Secrets and variables → Actions, add:

| Secret | Value |
|---|---|
| `FITDAYS_EMAIL` | Email used to sign in to Fitdays |
| `FITDAYS_PASSWORD` | Fitdays password |
| `FITDAYS_CONFIG_KEY` | Optional 32-byte encryption key encoded as 64 hexadecimal characters; generate a fresh random value and keep it private |
| `PULSE_SUPABASE_URL` | Project URL from Supabase → Project Settings → API |
| `PULSE_SUPABASE_SERVICE_ROLE_KEY` | Service-role key from Supabase → Project Settings → API; keep private |

Do not paste credentials or keys into chat, source files, workflow YAML, or the public website. The workflow uses `FITDAYS_REGION=eu` as the initial endpoint and `FITDAYS_BACKEND=auto`. Brazil is not a separately documented region in the upstream connector, so the EU endpoint is a test assumption, not a confirmed account location.

### Run the test

1. Push this project update to the `main` branch.
2. Open GitHub → Actions → **PULSE · Fitdays connection test**.
3. Select **Run workflow**.
4. Wait for the job to finish.
5. If it succeeds, the diagnostic JSON is stored in the private Supabase staging table. Inspect it in Supabase SQL Editor; do not share unredacted tokens or credentials. Share only the measurement field names, sample values with personal identifiers removed, and the record timestamp/ID structure if asking for help mapping it.

The first run may fail if the account's region/backend is not the assumed EU endpoint or if Fitdays has changed its login protocol. A failed login should not be retried repeatedly; inspect the error first.

## Stage 2: production importer (not enabled yet)

After a successful live response, implement and validate:

- Exact stable measurement key and timestamp mapping.
- Unit verification (kg, %, kcal/day, bpm, ohms).
- The exact impedance collection and its relationship to each weigh-in.
- Profile/device selection, confirming the Relaxmedic RM-BD0263A.
- Encrypted persistent Fitdays session storage between temporary GitHub runners.
- Idempotent upsert into `body_composition_measurements`.
- Initial historical import, then scheduled incremental sync.
- Bilingual PULSE dashboard and charts.

Do not schedule recurring runs until these checks pass. The connector is read-only and unofficial. Its upstream README documents a probe command, supported backends/regions, and encryption-at-rest configuration.

## Stage 2: detailed read-only diagnostic

The workflow `PULSE · Fitdays detailed diagnostic` replaces the initial probe workflow under the same filename. It starts the upstream MCP server and calls its read-only tools for account/profile/device metadata, latest measurement, recent weight history, body-composition summary, and impedance history. If a measurement identifier is returned, it also requests the segmental body-composition detail. The response is stored as a second private row in `fitdays_sync_staging`.

The workflow uses `FITDAYS_REGION=us`, matching the region setting that produced the successful login test. It does not write to `body_composition_measurements`, change Fitdays data, or enable scheduled syncing. The upstream connector is unofficial and its private API can change. Review the new staging row's `payload.results` structure before enabling any importer.

After replacing the project files and pushing to `main`, run **Actions → PULSE · Fitdays detailed diagnostic → Run workflow**. If it fails, share only the failing step's error text with credentials and identifiers redacted.

## Stage 3: manual production import (first validation)

The workflow `PULSE · Fitdays import (manual validation)` retrieves the same read-only Fitdays responses and imports only supported data:

- Dated weight records are upserted into `public.body_composition_measurements`, keyed by `(user_id, source, source_record_key)`. Re-running the workflow does not duplicate an existing weigh-in.
- The five Fitdays aggregate metrics (`bmi`, `body_fat_pct`, `body_water_pct`, `muscle_pct`, `weight_kg`) are written to `public.fitdays_body_composition_summaries` with their `avg`, `count`, `min`, and `max` values. Each retrieval is stored as a timestamped snapshot, not as a dated weigh-in.
- The raw diagnostic response is retained in private `fitdays_sync_staging` for traceability.
- Unsupported per-measurement composition values remain NULL. The importer does not derive individual readings from summary statistics or treat the `20605` detail-endpoint error as valid composition data.

### One additional GitHub secret

Add `PULSE_USER_ID` in repository Settings → Secrets and variables → Actions. It must be the UUID of the PULSE account in Supabase Authentication → Users (the account that should own the imported measurements). Do not use the Fitdays account ID. Do not paste the UUID into chat.

### One additional Supabase migration

Run `supabase/migrations/20261217_fitdays_import_service_role_grants.sql` in the Supabase SQL Editor. It explicitly grants the GitHub Actions service role access to the three Fitdays tables while leaving RLS enabled. Keep the service-role key only in GitHub Actions secrets.

### Run the first import

1. Push the project update to `main`.
2. Open GitHub → Actions → **PULSE · Fitdays import (manual validation)** → Run workflow.
3. Confirm the workflow reports a successful import.
4. In Supabase SQL Editor, check the imported rows:

```sql
select measured_at, source_record_key, weight_kg, bmi
from public.body_composition_measurements
where source = 'fitdays'
order by measured_at desc
limit 20;

select captured_at, bmi_avg, body_fat_pct_avg, body_water_pct_avg,
       muscle_pct_avg, weight_kg_avg
from public.fitdays_body_composition_summaries
where source = 'fitdays'
order by captured_at desc
limit 10;
```

This workflow is manual only. Do not add a schedule until the first import has been checked in Supabase. Each successful run creates a new aggregate summary snapshot; dated weight records are duplicate-safe upserts.
