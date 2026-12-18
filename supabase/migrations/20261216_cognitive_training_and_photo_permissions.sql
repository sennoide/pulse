-- PULSE: cognitive training fields and progress-photo permissions.
-- Run in Supabase Dashboard → SQL Editor while signed in as project owner.

-- Store whether chess was played and one W/L result per game.
alter table public.sessions
  add column if not exists cognitive_played boolean not null default false,
  add column if not exists chess_results text[] not null default '{}';

-- Table grants and RLS are separate requirements. Keep RLS enabled.
grant select, insert, update, delete on table public.progress_photos to authenticated;

-- Ensure each signed-in user can manage only their own photo metadata.
alter table public.progress_photos enable row level security;
drop policy if exists "Users manage own photo records" on public.progress_photos;
create policy "Users manage own photo records"
  on public.progress_photos
  for all
  to authenticated
  using (auth.uid() = user_id)
  with check (auth.uid() = user_id);

-- Keep the storage bucket private and allow each user to access only their own folder.
insert into storage.buckets (id, name, public, file_size_limit, allowed_mime_types)
values ('progress-photos', 'progress-photos', false, 12582912, array['image/jpeg','image/png','image/webp','image/heic'])
on conflict (id) do update
set public = false, file_size_limit = 12582912;

drop policy if exists "Users upload own progress photos" on storage.objects;
create policy "Users upload own progress photos"
  on storage.objects for insert to authenticated
  with check (bucket_id = 'progress-photos' and (storage.foldername(name))[1] = auth.uid()::text);

drop policy if exists "Users read own progress photos" on storage.objects;
create policy "Users read own progress photos"
  on storage.objects for select to authenticated
  using (bucket_id = 'progress-photos' and (storage.foldername(name))[1] = auth.uid()::text);

drop policy if exists "Users delete own progress photos" on storage.objects;
create policy "Users delete own progress photos"
  on storage.objects for delete to authenticated
  using (bucket_id = 'progress-photos' and (storage.foldername(name))[1] = auth.uid()::text);
