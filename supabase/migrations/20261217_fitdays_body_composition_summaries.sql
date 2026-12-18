-- PULSE · Fitdays aggregate body-composition summary snapshots
-- Run in Supabase SQL Editor as project owner.
-- These are aggregate statistics returned by Fitdays, NOT dated weigh-in records.

create table if not exists public.fitdays_body_composition_summaries (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references auth.users(id) on delete cascade,
  source text not null default 'fitdays',
  captured_at timestamptz not null,

  bmi_avg numeric,
  bmi_count bigint,
  bmi_min numeric,
  bmi_max numeric,

  body_fat_pct_avg numeric,
  body_fat_pct_count bigint,
  body_fat_pct_min numeric,
  body_fat_pct_max numeric,

  body_water_pct_avg numeric,
  body_water_pct_count bigint,
  body_water_pct_min numeric,
  body_water_pct_max numeric,

  muscle_pct_avg numeric,
  muscle_pct_count bigint,
  muscle_pct_min numeric,
  muscle_pct_max numeric,

  weight_kg_avg numeric,
  weight_kg_count bigint,
  weight_kg_min numeric,
  weight_kg_max numeric,

  raw_payload jsonb not null default '{}'::jsonb,
  imported_at timestamptz not null default now(),

  constraint fitdays_body_composition_summary_snapshot_unique
    unique (user_id, source, captured_at)
);

create index if not exists fitdays_body_composition_summaries_user_captured_idx
  on public.fitdays_body_composition_summaries (user_id, captured_at desc);

alter table public.fitdays_body_composition_summaries enable row level security;

grant select, insert, update, delete
  on public.fitdays_body_composition_summaries to authenticated;

drop policy if exists "Users manage own Fitdays summary snapshots"
  on public.fitdays_body_composition_summaries;
create policy "Users manage own Fitdays summary snapshots"
  on public.fitdays_body_composition_summaries
  for all to authenticated
  using (auth.uid() = user_id)
  with check (auth.uid() = user_id);

-- GitHub Actions will write through the Supabase service-role key.
grant all on public.fitdays_body_composition_summaries to service_role;
