-- Email alerts for new stay listings. Run after stays.sql. Safe to run more than once.
-- Each new submission gets a one-time token. The database sends only that token to the Edge Function stay-alert
-- (supabase/functions/stay-alert), which swaps it for the details, emails info@srilankatravelmap.com and marks it sent.
-- Alerts that could not be sent are tried again every 15 minutes for 7 days. Limits: 10 emails a day per account, 50 in all.
create extension if not exists pg_net;
create extension if not exists pg_cron;

create table if not exists public.stay_alerts (
  token uuid primary key default gen_random_uuid(),
  submission_id bigint not null,
  user_id uuid not null references public.profiles(id) on delete cascade,
  created_at timestamptz not null default now(),
  tried_at timestamptz,
  sent_at timestamptz
);
create index if not exists stay_alerts_user_idx on public.stay_alerts(user_id, created_at);
alter table public.stay_alerts enable row level security;
revoke all on public.stay_alerts from anon, authenticated;

create or replace function public.stay_alert_post(p_token uuid) returns void
language sql security definer set search_path = '' as $$
  select net.http_post(url := 'https://vcagxbtpwmefsvhkxzkl.supabase.co/functions/v1/stay-alert', body := jsonb_build_object('token', p_token), timeout_milliseconds := 30000);
$$;
revoke all on function public.stay_alert_post(uuid) from public, anon, authenticated;

-- A problem with the email must never stop an owner's listing from being saved
create or replace function public.stay_alert_new() returns trigger
language plpgsql security definer set search_path = '' as $$
declare t uuid;
begin
  if (select count(*) from public.stay_alerts where user_id = new.user_id and created_at > now() - interval '1 day') < 10
     and (select count(*) from public.stay_alerts where created_at > now() - interval '1 day') < 50 then
    insert into public.stay_alerts (submission_id, user_id) values (new.id, new.user_id) returning token into t;
    perform public.stay_alert_post(t);
  end if;
  return null;
exception when others then
  raise warning 'stay alert not queued: %', sqlerrm;
  return null;
end $$;
revoke all on function public.stay_alert_new() from public, anon, authenticated;
drop trigger if exists stay_alert_new on public.stay_submissions;
create trigger stay_alert_new after insert on public.stay_submissions for each row execute function public.stay_alert_new();

create or replace function public.stay_alert_claim(p_token uuid) returns jsonb
language plpgsql security definer set search_path = '' as $$
declare a public.stay_alerts; r jsonb;
begin
  update public.stay_alerts set tried_at = now() where token = p_token and sent_at is null and created_at > now() - interval '7 days'
    and (tried_at is null or tried_at < now() - interval '5 minutes') returning * into a;
  if not found then return null; end if;
  select jsonb_build_object('name', s.name, 'type', s.type, 'price_from', s.price_from, 'price_to', s.price_to, 'price_unit', s.price_unit, 'phone', s.phone, 'photos', cardinality(s.photos),
      'lat', s.lat, 'lon', s.lon, 'sender', coalesce(p.display_name, p.username), 'live', exists (select 1 from public.stay_public x where x.stay_id = s.stay_id),
      'waiting', (select count(*) from public.stay_submissions w where w.status = 'pending'))
    into r from public.stay_submissions s join public.profiles p on p.id = s.user_id where s.id = a.submission_id and s.status = 'pending';
  -- withdrawn or already reviewed: nothing to tell
  if r is null then update public.stay_alerts set sent_at = now() where token = p_token; end if;
  return r;
end $$;
revoke all on function public.stay_alert_claim(uuid) from public, authenticated;
grant execute on function public.stay_alert_claim(uuid) to anon;

create or replace function public.stay_alert_done(p_token uuid) returns void
language sql security definer set search_path = '' as $$ update public.stay_alerts set sent_at = now() where token = p_token and tried_at is not null $$;
revoke all on function public.stay_alert_done(uuid) from public, authenticated;
grant execute on function public.stay_alert_done(uuid) to anon;

create or replace function public.stay_alert_retry() returns void
language sql security definer set search_path = '' as $$
  select public.stay_alert_post(token) from (select token from public.stay_alerts where sent_at is null and created_at > now() - interval '7 days' and created_at < now() - interval '5 minutes' order by created_at limit 10) q;
$$;
revoke all on function public.stay_alert_retry() from public, anon, authenticated;
select cron.schedule('stay-alert-retry', '*/15 * * * *', 'select public.stay_alert_retry()');
