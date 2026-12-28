-- Limits for the "Ask about a room" form that emails info@srilankatravelmap.com (supabase/functions/stay-enquiry).
-- The enquiry itself is never stored here. This only remembers a scrambled form of the sender's address for a day, to stop spam:
-- 5 enquiries a day from one address, 80 a day in all. Only the Edge Function can call it. Safe to run more than once.
create table if not exists public.stay_enquiry_log (
  id bigint generated always as identity primary key,
  sender text not null check (length(sender) <= 64),
  at timestamptz not null default now()
);
create index if not exists stay_enquiry_log_at_idx on public.stay_enquiry_log(at);
alter table public.stay_enquiry_log enable row level security;
revoke all on public.stay_enquiry_log from anon, authenticated;

create or replace function public.stay_enquiry_allow(p_sender text) returns boolean
language plpgsql security definer set search_path = '' as $$
begin
  perform pg_advisory_xact_lock(7305201);
  delete from public.stay_enquiry_log where at < now() - interval '1 day';
  if (select count(*) from public.stay_enquiry_log where sender = p_sender) >= 5 or (select count(*) from public.stay_enquiry_log) >= 80 then return false; end if;
  insert into public.stay_enquiry_log (sender) values (p_sender);
  return true;
end $$;
revoke all on function public.stay_enquiry_allow(text) from public, anon, authenticated;
grant execute on function public.stay_enquiry_allow(text) to service_role;
