-- Lanka Map: moderation + account deletion. Safe to run more than once.
-- After running, make yourself a moderator (run separately, with your own sign-in email; don't commit it):
--   insert into public.admins (user_id) select id from auth.users where email = 'YOUR-EMAIL' on conflict do nothing;

create table if not exists public.admins (
  user_id uuid primary key references auth.users(id) on delete cascade,
  created_at timestamptz not null default now()
);
alter table public.admins enable row level security;
drop policy if exists "see own admin row" on public.admins;
create policy "see own admin row" on public.admins for select using (auth.uid() = user_id);

create or replace function public.is_admin() returns boolean
language sql stable security definer set search_path = public as $$
  select exists (select 1 from public.admins where user_id = auth.uid());
$$;

-- Moderators can read, hide and delete posts and comments
drop policy if exists "admin read posts" on public.posts;
drop policy if exists "admin update posts" on public.posts;
drop policy if exists "admin delete posts" on public.posts;
create policy "admin read posts" on public.posts for select using (public.is_admin());
create policy "admin update posts" on public.posts for update using (public.is_admin()) with check (public.is_admin());
create policy "admin delete posts" on public.posts for delete using (public.is_admin());

drop policy if exists "admin read comments" on public.comments;
drop policy if exists "admin update comments" on public.comments;
drop policy if exists "admin delete comments" on public.comments;
create policy "admin read comments" on public.comments for select using (public.is_admin());
create policy "admin update comments" on public.comments for update using (public.is_admin()) with check (public.is_admin());
create policy "admin delete comments" on public.comments for delete using (public.is_admin());

-- Moderators review reports and place suggestions
drop policy if exists "admin read reports" on public.reports;
drop policy if exists "admin delete reports" on public.reports;
create policy "admin read reports" on public.reports for select using (public.is_admin());
create policy "admin delete reports" on public.reports for delete using (public.is_admin());

drop policy if exists "admin read place_suggestions" on public.place_suggestions;
drop policy if exists "admin update place_suggestions" on public.place_suggestions;
create policy "admin read place_suggestions" on public.place_suggestions for select using (public.is_admin());
create policy "admin update place_suggestions" on public.place_suggestions for update using (public.is_admin()) with check (public.is_admin());

-- Moderators can remove any photo file
drop policy if exists "photos admin delete" on storage.objects;
create policy "photos admin delete" on storage.objects for delete to authenticated using (bucket_id = 'photos' and public.is_admin());

-- Travellers can delete their own account; everything they posted is removed with it
-- (the site removes their photo files through the Storage API first)
create or replace function public.delete_my_account() returns void
language plpgsql security definer set search_path = public as $$
begin
  if auth.uid() is null then raise exception 'not signed in'; end if;
  delete from auth.users where id = auth.uid();
end $$;
revoke all on function public.delete_my_account() from public, anon;
grant execute on function public.delete_my_account() to authenticated;

-- Totals for the Stats tab on admin.html. Runs with full read access because saves are private
-- to each traveller, so it checks for a moderator itself and returns counts, never who saved what.
create or replace function public.admin_stats() returns jsonb
language plpgsql stable security definer set search_path = '' as $$
declare week timestamptz := now() - interval '7 days';
begin
  if not public.is_admin() then raise exception 'not a moderator' using errcode = '42501'; end if;
  return jsonb_build_object(
    'profiles',    (select jsonb_build_object('total', count(*), 'week', count(*) filter (where created_at > week)) from public.profiles),
    'photos',      (select jsonb_build_object('total', count(*), 'week', count(*) filter (where created_at > week)) from public.posts where photo_path is not null),
    'posts',       (select jsonb_build_object('total', count(*), 'week', count(*) filter (where created_at > week)) from public.posts),
    'visits',      (select jsonb_build_object('total', count(*), 'week', count(*) filter (where created_at > week)) from public.visits),
    'saves',       (select jsonb_build_object('total', count(*), 'week', count(*) filter (where created_at > week)) from public.saves),
    'likes',       (select jsonb_build_object('total', count(*), 'week', count(*) filter (where created_at > week)) from public.likes),
    'comments',    (select jsonb_build_object('total', count(*), 'week', count(*) filter (where created_at > week)) from public.comments),
    'suggestions', (select jsonb_build_object('total', count(*), 'week', count(*) filter (where created_at > week)) from public.place_suggestions),
    'reports',     (select jsonb_build_object('total', count(*), 'week', count(*) filter (where created_at > week)) from public.reports),
    'newest',      (select coalesce(jsonb_agg(jsonb_build_object('name', coalesce(n.display_name, n.username, 'Traveller'), 'joined', n.created_at) order by n.created_at desc), '[]'::jsonb)
                    from (select display_name, username, created_at from public.profiles order by created_at desc limit 10) n)
  );
end $$;
revoke all on function public.admin_stats() from public, anon;
grant execute on function public.admin_stats() to authenticated;
