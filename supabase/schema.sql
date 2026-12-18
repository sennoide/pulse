-- Run this entire file in Supabase Dashboard → SQL Editor.
create extension if not exists pgcrypto;

create table if not exists public.exercises (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references auth.users(id) on delete cascade,
  name text not null check (char_length(name) between 1 and 80),
  category text not null check (category in ('mobility','hiit_upper','hiit_lower','cooldown')),
  created_at timestamptz not null default now()
);

create table if not exists public.sessions (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references auth.users(id) on delete cascade,
  session_date date not null,
  mobility_done boolean not null default false,
  mobility_duration integer check (mobility_duration between 0 and 300),
  hiit_done boolean not null default false,
  hiit_split text check (hiit_split in ('UPPER','LOWER')),
  hiit_difficulty text check (hiit_difficulty in ('Easy','Moderate','Hard','Very hard')),
  hiit_exhaustion text check (hiit_exhaustion in ('Fresh','Worked','Drained','Maxed out')),
  cooldown_duration integer check (cooldown_duration between 0 and 300),
  cooldown_feeling text,
  exercise_ids uuid[] not null default '{}',
  run_done boolean not null default false,
  run_distance_km numeric(7,2) check (run_distance_km between 0 and 500),
  run_duration_minutes integer check (run_duration_minutes between 0 and 1440),
  run_elevation_m integer check (run_elevation_m between 0 and 10000),
  cognitive_played boolean not null default false,
  chess_results text[] not null default '{}',
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  unique(user_id, session_date)
);

create table if not exists public.progress_photos (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references auth.users(id) on delete cascade,
  photo_date date not null,
  storage_path text not null,
  created_at timestamptz not null default now()
);

alter table public.exercises enable row level security;
alter table public.sessions enable row level security;
alter table public.progress_photos enable row level security;

grant select, insert, update, delete on table public.exercises, public.sessions, public.progress_photos to authenticated;

drop policy if exists "Users manage own exercises" on public.exercises;
create policy "Users manage own exercises" on public.exercises for all using (auth.uid() = user_id) with check (auth.uid() = user_id);
drop policy if exists "Users manage own sessions" on public.sessions;
create policy "Users manage own sessions" on public.sessions for all using (auth.uid() = user_id) with check (auth.uid() = user_id);
drop policy if exists "Users manage own photo records" on public.progress_photos;
create policy "Users manage own photo records" on public.progress_photos for all using (auth.uid() = user_id) with check (auth.uid() = user_id);

-- Private bucket for weekly progress photos.
insert into storage.buckets (id, name, public, file_size_limit, allowed_mime_types)
values ('progress-photos', 'progress-photos', false, 12582912, array['image/jpeg','image/png','image/webp','image/heic'])
on conflict (id) do update set public = false, file_size_limit = 12582912;

drop policy if exists "Users upload own progress photos" on storage.objects;
create policy "Users upload own progress photos" on storage.objects for insert to authenticated
with check (bucket_id = 'progress-photos' and (storage.foldername(name))[1] = auth.uid()::text);
drop policy if exists "Users read own progress photos" on storage.objects;
create policy "Users read own progress photos" on storage.objects for select to authenticated
using (bucket_id = 'progress-photos' and (storage.foldername(name))[1] = auth.uid()::text);
drop policy if exists "Users delete own progress photos" on storage.objects;
create policy "Users delete own progress photos" on storage.objects for delete to authenticated
using (bucket_id = 'progress-photos' and (storage.foldername(name))[1] = auth.uid()::text);
