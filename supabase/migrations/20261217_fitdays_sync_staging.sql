-- Temporary private landing area for the first Fitdays protocol validation.
-- No anon/authenticated grants or policies: only service_role can access it.
create table if not exists public.fitdays_sync_staging (
  id uuid primary key default gen_random_uuid(),
  captured_at timestamptz not null default now(),
  payload jsonb not null,
  processed_at timestamptz,
  processing_notes text
);

alter table public.fitdays_sync_staging enable row level security;
revoke all on table public.fitdays_sync_staging from anon, authenticated;
grant all on table public.fitdays_sync_staging to service_role;

create index if not exists fitdays_sync_staging_captured_idx
  on public.fitdays_sync_staging (captured_at desc);
