-- PULSE · Fitdays body-composition history
-- Run in Supabase SQL Editor as project owner. RLS remains enabled.

create table if not exists public.body_composition_measurements (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references auth.users(id) on delete cascade,
  source text not null default 'fitdays',
  source_record_key text not null,
  measured_at timestamptz not null,
  weight_kg numeric,
  bmi numeric,
  body_fat_pct numeric,
  muscle_mass_kg numeric,
  skeletal_muscle_pct numeric,
  body_water_pct numeric,
  protein_pct numeric,
  bone_mass_kg numeric,
  bmr_kcal numeric,
  body_age_years numeric,
  heart_rate_bpm numeric,
  impedance_ohms numeric,
  raw_payload jsonb not null default '{}'::jsonb,
  imported_at timestamptz not null default now(),
  created_at timestamptz not null default now(),
  constraint body_composition_source_record_unique unique (user_id, source, source_record_key)
);

create index if not exists body_composition_user_measured_idx
  on public.body_composition_measurements (user_id, measured_at desc);

alter table public.body_composition_measurements enable row level security;

grant select, insert, update, delete on public.body_composition_measurements to authenticated;

drop policy if exists "Users manage own body composition measurements" on public.body_composition_measurements;
create policy "Users manage own body composition measurements"
  on public.body_composition_measurements
  for all to authenticated
  using (auth.uid() = user_id)
  with check (auth.uid() = user_id);
