-- Owner listings for the accommodation finder (stays/). Paste into Supabase > SQL Editor and press Run. Safe to run more than once.
-- Run after schema.sql and admin.sql.
-- Owners send stay_submissions (private). A moderator approves one with review_stay(), which copies it to stay_public,
-- the only table the site shows. Nothing an owner sends or edits is public before that.

create table if not exists public.stay_submissions (
  id bigint generated always as identity primary key,
  user_id uuid not null references public.profiles(id) on delete cascade default auth.uid(),
  stay_id text not null check (stay_id ~ '^([nwr][0-9]{1,12}|new-[0-9a-f-]{36})$'),
  name text not null check (char_length(name) between 2 and 80),
  type text not null check (type in ('hotel','villa','guest','homestay','hostel','camp','eco','boutique')),
  lat double precision not null check (lat between 5.7 and 10.0),
  lon double precision not null check (lon between 79.4 and 82.1),
  price_from integer check (price_from between 300 and 5000000),
  price_to integer check (price_to between 300 and 5000000),
  price_unit text not null default 'room' check (price_unit in ('room','bed','place','tent','person')),
  facilities text[] not null default '{}' check (facilities <@ array['wifi','pool','beach','ac','food','access','parking','breakfast','hotwater','kitchen','family']),
  phone text check (phone ~ '^\+[0-9]{9,15}$'),
  website text check (website ~* '^https?://[^\s"''<>\\]+$' and char_length(website) <= 200),
  about text check (char_length(about) <= 500),
  photos text[] not null default '{}' check (cardinality(photos) <= 5),
  proof text not null check (char_length(proof) between 5 and 500),
  status text not null default 'pending' check (status in ('pending','approved','rejected')),
  review_note text check (char_length(review_note) <= 300),
  created_at timestamptz not null default now(),
  reviewed_at timestamptz,
  check (price_to is null or (price_from is not null and price_to >= price_from))
);
create index if not exists stay_submissions_status_idx on public.stay_submissions(status, created_at);
create unique index if not exists stay_submissions_one_pending on public.stay_submissions(user_id, stay_id) where status = 'pending';

create table if not exists public.stay_public (
  stay_id text primary key,
  owner_id uuid not null references public.profiles(id) on delete cascade,
  name text not null, type text not null, lat double precision not null, lon double precision not null,
  price_from integer, price_to integer, price_unit text not null, facilities text[] not null, phone text, website text, about text, photos text[] not null,
  updated_at timestamptz not null default now()
);
create index if not exists stay_public_owner_idx on public.stay_public(owner_id);

alter table public.stay_submissions enable row level security;
alter table public.stay_public enable row level security;

drop policy if exists "read own or moderate submissions" on public.stay_submissions;
drop policy if exists "insert own submissions" on public.stay_submissions;
drop policy if exists "delete own submissions" on public.stay_submissions;
create policy "read own or moderate submissions" on public.stay_submissions for select to authenticated using ((select auth.uid()) = user_id or (select public.is_admin()));
create policy "insert own submissions" on public.stay_submissions for insert to authenticated
  with check ((select auth.uid()) = user_id and status = 'pending' and review_note is null and reviewed_at is null);
create policy "delete own submissions" on public.stay_submissions for delete to authenticated using ((select auth.uid()) = user_id);
revoke all on public.stay_submissions from anon, authenticated;
grant select, insert, delete on public.stay_submissions to authenticated;

drop policy if exists "read published stays" on public.stay_public;
create policy "read published stays" on public.stay_public for select using (true);
-- owner_id is left out on purpose: visitors never see which account manages a stay
revoke all on public.stay_public from anon, authenticated;
grant select (stay_id, name, type, lat, lon, price_from, price_to, price_unit, facilities, phone, website, about, photos, updated_at) on public.stay_public to anon, authenticated;

-- Photos: files are served by their random name; only the owner and moderators can list them
insert into storage.buckets (id, name, public, file_size_limit, allowed_mime_types)
values ('stays', 'stays', true, 2097152, array['image/jpeg'])
on conflict (id) do update set public = true, file_size_limit = 2097152, allowed_mime_types = array['image/jpeg'];

-- A photo name can be used once, so an approved photo can't be swapped for another later. At most 80 files per account.
create or replace function public.stay_photo_ok(p_name text) returns boolean
language sql stable security definer set search_path = '' as $$
  select p_name ~ '^[0-9a-f-]{36}(-t)?\.jpg$'
    and not exists (select 1 from public.stay_submissions where replace(p_name, '-t.jpg', '.jpg') = any(photos))
    and not exists (select 1 from public.stay_public where replace(p_name, '-t.jpg', '.jpg') = any(photos))
    and (select count(*) from storage.objects where bucket_id = 'stays' and owner_id = (select auth.uid())::text) < 80;
$$;
revoke all on function public.stay_photo_ok(text) from public, anon;
grant execute on function public.stay_photo_ok(text) to authenticated;

drop policy if exists "stay photos list own" on storage.objects;
drop policy if exists "stay photos upload" on storage.objects;
drop policy if exists "stay photos delete" on storage.objects;
create policy "stay photos list own" on storage.objects for select to authenticated using (bucket_id = 'stays' and (owner_id = (select auth.uid())::text or (select public.is_admin())));
create policy "stay photos upload" on storage.objects for insert to authenticated with check (bucket_id = 'stays' and owner_id = (select auth.uid())::text and public.stay_photo_ok(name));
create policy "stay photos delete" on storage.objects for delete to authenticated using (bucket_id = 'stays' and (owner_id = (select auth.uid())::text or (select public.is_admin())));

-- Checks a new submission: photos must be the sender's own uploads, and one account can't flood the review list
create or replace function public.stay_submission_check() returns trigger
language plpgsql security definer set search_path = '' as $$
begin
  if exists (select 1 from unnest(new.photos) f where not exists
      (select 1 from storage.objects o where o.bucket_id = 'stays' and o.name = f and o.owner_id = new.user_id::text)) then
    raise exception 'A photo did not finish uploading. Remove it and add it again.';
  end if;
  if (select count(*) from public.stay_submissions where user_id = new.user_id and status = 'pending') >= 10 then
    raise exception 'You have 10 listings waiting for review. Please wait until we have checked them.';
  end if;
  new.created_at := now();
  return new;
end $$;
revoke all on function public.stay_submission_check() from public, anon, authenticated;
drop trigger if exists stay_submission_check on public.stay_submissions;
create trigger stay_submission_check before insert on public.stay_submissions for each row execute function public.stay_submission_check();

-- Moderator: approve (publish) or reject. Approving for a stay another account manages needs p_replace.
create or replace function public.review_stay(p_id bigint, p_ok boolean, p_note text default null, p_replace boolean default false) returns void
language plpgsql security definer set search_path = '' as $$
declare s public.stay_submissions;
begin
  if not public.is_admin() then raise exception 'not a moderator' using errcode = '42501'; end if;
  select * into s from public.stay_submissions where id = p_id and status = 'pending' for update;
  if not found then raise exception 'This listing was already reviewed or withdrawn.'; end if;
  if p_ok then
    if not p_replace and exists (select 1 from public.stay_public where stay_id = s.stay_id and owner_id <> s.user_id) then
      raise exception 'Another account already manages this stay.';
    end if;
    insert into public.stay_public (stay_id, owner_id, name, type, lat, lon, price_from, price_to, price_unit, facilities, phone, website, about, photos, updated_at)
    values (s.stay_id, s.user_id, s.name, s.type, s.lat, s.lon, s.price_from, s.price_to, s.price_unit, s.facilities, s.phone, s.website, s.about, s.photos, now())
    on conflict (stay_id) do update set owner_id = excluded.owner_id, name = excluded.name, type = excluded.type, lat = excluded.lat, lon = excluded.lon,
      price_from = excluded.price_from, price_to = excluded.price_to, price_unit = excluded.price_unit, facilities = excluded.facilities, phone = excluded.phone,
      website = excluded.website, about = excluded.about, photos = excluded.photos, updated_at = now();
  end if;
  update public.stay_submissions set status = case when p_ok then 'approved' else 'rejected' end, review_note = nullif(left(trim(p_note), 300), ''), reviewed_at = now() where id = p_id;
end $$;
revoke all on function public.review_stay(bigint, boolean, text, boolean) from public, anon;
grant execute on function public.review_stay(bigint, boolean, text, boolean) to authenticated;

-- Owner or moderator: take a published listing off the site
create or replace function public.unpublish_stay(p_stay text) returns void
language plpgsql security definer set search_path = '' as $$
begin
  delete from public.stay_public where stay_id = p_stay and (owner_id = auth.uid() or public.is_admin());
  if not found then raise exception 'That listing is not published by this account.'; end if;
end $$;
revoke all on function public.unpublish_stay(text) from public, anon;
grant execute on function public.unpublish_stay(text) to authenticated;

-- Which stays this account manages (owner_id itself is not readable)
create or replace function public.my_stays() returns setof text
language sql stable security definer set search_path = '' as $$ select stay_id from public.stay_public where owner_id = auth.uid() $$;
revoke all on function public.my_stays() from public, anon;
grant execute on function public.my_stays() to authenticated;

-- Moderator: does somebody else already manage the stay of a waiting submission?
create or replace function public.stay_conflicts() returns setof bigint
language sql stable security definer set search_path = '' as $$
  select s.id from public.stay_submissions s join public.stay_public p using (stay_id) where s.status = 'pending' and p.owner_id <> s.user_id and public.is_admin() $$;
revoke all on function public.stay_conflicts() from public, anon;
grant execute on function public.stay_conflicts() to authenticated;
