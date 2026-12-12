-- Lanka Map: traveller social features
-- Paste this whole file into Supabase > SQL Editor > New query, then press Run. Safe to run more than once.

-- Profiles (one per signed-in traveller)
create table if not exists public.profiles (
  id uuid primary key references auth.users(id) on delete cascade,
  username text unique check (username ~ '^[a-z0-9_]{3,24}$'),
  display_name text check (char_length(display_name) <= 60),
  avatar_url text,
  bio text check (char_length(bio) <= 280),
  home_town text check (char_length(home_town) <= 60),
  created_at timestamptz not null default now()
);

-- Create a profile automatically when someone signs up
create or replace function public.handle_new_user() returns trigger
language plpgsql security definer set search_path = public as $$
begin
  insert into public.profiles (id, display_name, avatar_url)
  values (new.id,
          coalesce(new.raw_user_meta_data->>'full_name', new.raw_user_meta_data->>'name', split_part(new.email, '@', 1)),
          new.raw_user_meta_data->>'avatar_url')
  on conflict (id) do nothing;
  return new;
end $$;
drop trigger if exists on_auth_user_created on auth.users;
create trigger on_auth_user_created after insert on auth.users
  for each row execute function public.handle_new_user();

-- Photo posts about a place
create table if not exists public.posts (
  id bigint generated always as identity primary key,
  user_id uuid not null references public.profiles(id) on delete cascade default auth.uid(),
  place_id text not null check (char_length(place_id) <= 20),
  caption text check (char_length(caption) <= 1000),
  photo_path text check (char_length(photo_path) <= 300),
  visited_on date,
  hidden boolean not null default false,
  created_at timestamptz not null default now()
);
create index if not exists posts_place_idx on public.posts(place_id, created_at desc);
create index if not exists posts_user_idx on public.posts(user_id, created_at desc);
create index if not exists posts_time_idx on public.posts(created_at desc);

create table if not exists public.likes (
  post_id bigint references public.posts(id) on delete cascade,
  user_id uuid references public.profiles(id) on delete cascade default auth.uid(),
  created_at timestamptz not null default now(),
  primary key (post_id, user_id)
);

create table if not exists public.comments (
  id bigint generated always as identity primary key,
  post_id bigint not null references public.posts(id) on delete cascade,
  user_id uuid not null references public.profiles(id) on delete cascade default auth.uid(),
  body text not null check (char_length(body) between 1 and 500),
  hidden boolean not null default false,
  created_at timestamptz not null default now()
);
create index if not exists comments_post_idx on public.comments(post_id, created_at);

-- "Been there" and "Saved" lists, synced across devices
create table if not exists public.visits (
  user_id uuid references public.profiles(id) on delete cascade default auth.uid(),
  place_id text not null check (char_length(place_id) <= 20),
  created_at timestamptz not null default now(),
  primary key (user_id, place_id)
);
create table if not exists public.saves (
  user_id uuid references public.profiles(id) on delete cascade default auth.uid(),
  place_id text not null check (char_length(place_id) <= 20),
  created_at timestamptz not null default now(),
  primary key (user_id, place_id)
);

-- Travellers suggest missing places (for example, the waterfalls not on the map yet)
create table if not exists public.place_suggestions (
  id bigint generated always as identity primary key,
  user_id uuid references public.profiles(id) on delete set null default auth.uid(),
  name text not null check (char_length(name) between 2 and 120),
  category text not null check (char_length(category) <= 40),
  lat double precision not null check (lat between 5.5 and 10.2),
  lon double precision not null check (lon between 79.3 and 82.2),
  note text check (char_length(note) <= 1000),
  status text not null default 'pending' check (status in ('pending','approved','rejected')),
  created_at timestamptz not null default now()
);

-- Reports for moderation
create table if not exists public.reports (
  id bigint generated always as identity primary key,
  user_id uuid references public.profiles(id) on delete set null default auth.uid(),
  post_id bigint references public.posts(id) on delete cascade,
  comment_id bigint references public.comments(id) on delete cascade,
  reason text check (char_length(reason) <= 300),
  created_at timestamptz not null default now()
);

-- Feed with counts
create or replace view public.feed with (security_invoker = true) as
select p.id, p.place_id, p.caption, p.photo_path, p.visited_on, p.created_at, p.user_id,
       pr.username, pr.display_name, pr.avatar_url,
       (select count(*) from public.likes l where l.post_id = p.id) as like_count,
       (select count(*) from public.comments c where c.post_id = p.id and not c.hidden) as comment_count
from public.posts p join public.profiles pr on pr.id = p.user_id
where not p.hidden;

-- Leaderboard: who has been to the most places
create or replace view public.leaderboard with (security_invoker = true) as
select pr.id, pr.username, pr.display_name, pr.avatar_url, count(v.place_id) as places_visited
from public.profiles pr join public.visits v on v.user_id = pr.id
group by pr.id order by places_visited desc limit 100;

-- Row level security: everyone can read, people can only change their own things
alter table public.profiles enable row level security;
alter table public.posts enable row level security;
alter table public.likes enable row level security;
alter table public.comments enable row level security;
alter table public.visits enable row level security;
alter table public.saves enable row level security;
alter table public.place_suggestions enable row level security;
alter table public.reports enable row level security;

do $$ declare t text; begin
  foreach t in array array['profiles','posts','likes','comments','visits','saves','place_suggestions','reports'] loop
    execute format('drop policy if exists "read %1$s" on public.%1$I', t);
    execute format('drop policy if exists "insert own %1$s" on public.%1$I', t);
    execute format('drop policy if exists "update own %1$s" on public.%1$I', t);
    execute format('drop policy if exists "delete own %1$s" on public.%1$I', t);
  end loop;
end $$;

create policy "read profiles" on public.profiles for select using (true);
create policy "update own profiles" on public.profiles for update using (auth.uid() = id) with check (auth.uid() = id);
create policy "insert own profiles" on public.profiles for insert with check (auth.uid() = id);

create policy "read posts" on public.posts for select using (not hidden or auth.uid() = user_id);
create policy "insert own posts" on public.posts for insert with check (auth.uid() = user_id);
create policy "update own posts" on public.posts for update using (auth.uid() = user_id) with check (auth.uid() = user_id);
create policy "delete own posts" on public.posts for delete using (auth.uid() = user_id);

create policy "read likes" on public.likes for select using (true);
create policy "insert own likes" on public.likes for insert with check (auth.uid() = user_id);
create policy "delete own likes" on public.likes for delete using (auth.uid() = user_id);

create policy "read comments" on public.comments for select using (not hidden or auth.uid() = user_id);
create policy "insert own comments" on public.comments for insert with check (auth.uid() = user_id);
create policy "delete own comments" on public.comments for delete using (auth.uid() = user_id);

create policy "read visits" on public.visits for select using (true);
create policy "insert own visits" on public.visits for insert with check (auth.uid() = user_id);
create policy "delete own visits" on public.visits for delete using (auth.uid() = user_id);

create policy "read saves" on public.saves for select using (auth.uid() = user_id);
create policy "insert own saves" on public.saves for insert with check (auth.uid() = user_id);
create policy "delete own saves" on public.saves for delete using (auth.uid() = user_id);

create policy "read place_suggestions" on public.place_suggestions for select using (auth.uid() = user_id);
create policy "insert own place_suggestions" on public.place_suggestions for insert with check (auth.uid() = user_id);

create policy "insert own reports" on public.reports for insert with check (auth.uid() = user_id);

-- Photo storage: anyone can view, signed-in travellers upload into their own folder (max 8 MB, images only)
insert into storage.buckets (id, name, public, file_size_limit, allowed_mime_types)
values ('photos', 'photos', true, 8388608, array['image/jpeg','image/png','image/webp'])
on conflict (id) do update set public = true, file_size_limit = 8388608, allowed_mime_types = array['image/jpeg','image/png','image/webp'];

drop policy if exists "photos public read" on storage.objects;
drop policy if exists "photos own upload" on storage.objects;
drop policy if exists "photos own delete" on storage.objects;
create policy "photos public read" on storage.objects for select using (bucket_id = 'photos');
create policy "photos own upload" on storage.objects for insert to authenticated
  with check (bucket_id = 'photos' and (storage.foldername(name))[1] = auth.uid()::text);
create policy "photos own delete" on storage.objects for delete to authenticated
  using (bucket_id = 'photos' and (storage.foldername(name))[1] = auth.uid()::text);
