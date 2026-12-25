-- Trips: itineraries a traveller saves to My trips (from the travel assistant, the quiz or a ready-made route).
-- Paste into Supabase > SQL Editor and press Run. Safe to run more than once. Run after schema.sql.

create table if not exists public.trips (
  id uuid primary key,
  user_id uuid not null references public.profiles(id) on delete cascade default auth.uid(),
  title text not null check (char_length(title) between 1 and 120),
  source text check (char_length(source) <= 30),
  days jsonb not null check (jsonb_typeof(days) = 'array' and jsonb_array_length(days) between 1 and 31 and pg_column_size(days) < 40000),
  created_at timestamptz not null default now()
);
create index if not exists trips_user_idx on public.trips(user_id, created_at desc);

alter table public.trips enable row level security;
drop policy if exists "read own trips" on public.trips;
drop policy if exists "insert own trips" on public.trips;
drop policy if exists "update own trips" on public.trips;
drop policy if exists "delete own trips" on public.trips;
create policy "read own trips" on public.trips for select to authenticated using ((select auth.uid()) = user_id);
create policy "insert own trips" on public.trips for insert to authenticated with check ((select auth.uid()) = user_id);
create policy "update own trips" on public.trips for update to authenticated using ((select auth.uid()) = user_id) with check ((select auth.uid()) = user_id);
create policy "delete own trips" on public.trips for delete to authenticated using ((select auth.uid()) = user_id);
revoke all on public.trips from anon;
grant select, insert, update, delete on public.trips to authenticated;

-- At most 100 trips per traveller
create or replace function public.trips_limit() returns trigger language plpgsql security invoker set search_path = '' as $$
begin
  if (select count(*) from public.trips where user_id = new.user_id) >= 100 then raise exception 'You can keep up to 100 trips. Delete one first.'; end if;
  return new;
end $$;
drop trigger if exists trips_limit on public.trips;
create trigger trips_limit before insert on public.trips for each row execute function public.trips_limit();
