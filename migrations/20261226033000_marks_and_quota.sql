-- The shared memory. A row says: this scrambled slip was on a quote under this scrambled letterhead, in this scrambled case.
-- No words, names, prices or files are stored, and nothing here can be turned back into them without the server's secret.
create table public.marks (
  case_key   text not null check (length(case_key) between 8 and 64),
  head       text not null check (length(head) between 8 and 64),
  mark       text not null check (length(mark) between 8 and 64),
  demo       boolean not null default false,
  created_on date not null default current_date,
  primary key (case_key, head, mark)
);
create index marks_by_mark on public.marks (mark, demo);

create table public.usage (
  day  date not null,
  kind text not null check (kind in ('read', 'clerk', 'leave')),
  who  text not null, -- scrambled per day; '*' is everybody
  n    integer not null default 0,
  primary key (day, kind, who)
);

alter table public.marks enable row level security;
alter table public.usage enable row level security;
revoke all on public.marks, public.usage from public, anon, authenticated;
grant select, insert, update, delete on public.marks, public.usage to service_role;

create function public.take_quota(p_kind text, p_who text, p_per_who int, p_per_day int, p_ever int)
returns boolean language plpgsql set search_path = '' as $$
declare today date := (now() at time zone 'utc')::date; mine int; everyone int; ever int;
begin
  perform pg_advisory_xact_lock(hashtext('quota:' || p_kind));
  delete from public.usage where who <> '*' and day < today - 1;
  select coalesce(sum(n), 0) into ever from public.usage where kind = p_kind and who = '*';
  select coalesce(max(n), 0) into everyone from public.usage where kind = p_kind and who = '*' and day = today;
  select coalesce(max(n), 0) into mine from public.usage where kind = p_kind and who = p_who and day = today;
  if ever >= p_ever or everyone >= p_per_day or mine >= p_per_who then return false; end if;
  insert into public.usage (day, kind, who, n) values (today, p_kind, p_who, 1), (today, p_kind, '*', 1)
  on conflict (day, kind, who) do update set n = public.usage.n + 1;
  return true;
end $$;

-- How many other cases carry one of these marks, and under how many letterheads that are not on the desk now.
create function public.marks_seen(p_marks text[], p_heads text[], p_demo boolean)
returns jsonb language sql stable set search_path = '' as $$
  select jsonb_build_object('cases', count(distinct m.case_key), 'heads', count(distinct m.head))
  from public.marks m
  where m.mark = any (p_marks) and m.demo = p_demo and not (m.head = any (p_heads));
$$;

create function public.marks_leave(p_key text, p_marks text[], p_heads text[])
returns integer language plpgsql set search_path = '' as $$
declare kept int;
begin
  if coalesce(array_length(p_marks, 1), 0) not between 1 and 12 or coalesce(array_length(p_heads, 1), 0) not between 1 and 4 then
    raise exception 'too many marks' using errcode = '22023';
  end if;
  insert into public.marks (case_key, head, mark) select p_key, h, m from unnest(p_heads) h cross join unnest(p_marks) m on conflict do nothing;
  get diagnostics kept = row_count;
  return kept;
end $$;

create function public.marks_take_back(p_key text)
returns integer language plpgsql set search_path = '' as $$
declare gone int;
begin
  delete from public.marks where case_key = p_key and not demo;
  get diagnostics gone = row_count;
  return gone;
end $$;

create function public.marks_plant_demo(p_rows jsonb)
returns integer language plpgsql set search_path = '' as $$
declare kept int;
begin
  insert into public.marks (case_key, head, mark, demo)
  select r.case_key, r.head, r.mark, true from jsonb_to_recordset(p_rows) as r(case_key text, head text, mark text) limit 50 on conflict do nothing;
  get diagnostics kept = row_count;
  return kept;
end $$;

revoke all on function public.take_quota(text, text, int, int, int), public.marks_seen(text[], text[], boolean),
  public.marks_leave(text, text[], text[]), public.marks_take_back(text), public.marks_plant_demo(jsonb) from public, anon, authenticated;
grant execute on function public.take_quota(text, text, int, int, int), public.marks_seen(text[], text[], boolean),
  public.marks_leave(text, text[], text[]), public.marks_take_back(text), public.marks_plant_demo(jsonb) to service_role;
