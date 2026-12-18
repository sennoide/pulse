-- Apply this migration to an existing PULSE Supabase project.
-- Run in Supabase Dashboard → SQL Editor.
-- HIIT is no longer tied to weekdays; the app accepts a session on any date.
-- Optional running metrics can be recorded on training days or rest days.
alter table public.sessions
  add column if not exists run_done boolean not null default false,
  add column if not exists run_distance_km numeric(7,2),
  add column if not exists run_duration_minutes integer,
  add column if not exists run_elevation_m integer;

alter table public.sessions
  drop constraint if exists sessions_run_distance_km_check,
  drop constraint if exists sessions_run_duration_minutes_check,
  drop constraint if exists sessions_run_elevation_m_check;

alter table public.sessions
  add constraint sessions_run_distance_km_check check (run_distance_km is null or run_distance_km between 0 and 500),
  add constraint sessions_run_duration_minutes_check check (run_duration_minutes is null or run_duration_minutes between 0 and 1440),
  add constraint sessions_run_elevation_m_check check (run_elevation_m is null or run_elevation_m between 0 and 10000);
