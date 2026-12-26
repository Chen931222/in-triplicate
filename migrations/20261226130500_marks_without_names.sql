-- Looking up marks used to take the company names on the desk, so that those two weren't counted. Whoever could ask could also swap names in and out
-- and learn from the change whether a guessed company was in the table. The new look-up never hears a name: it leaves out your own case by its random key.
create function public.marks_met(p_marks text[], p_mine text[], p_demo boolean)
returns jsonb language sql stable set search_path = '' as $$
  select jsonb_build_object('cases', count(distinct m.case_key), 'heads', count(distinct m.head))
  from public.marks m
  where m.mark = any (p_marks) and m.demo = p_demo and not (m.case_key = any (p_mine));
$$;
revoke all on function public.marks_met(text[], text[], boolean) from public, anon, authenticated;
grant execute on function public.marks_met(text[], text[], boolean) to service_role;

-- Looking is counted per visitor now, like everything else.
alter table public.usage drop constraint usage_kind_check;
alter table public.usage add constraint usage_kind_check check (kind in ('read', 'clerk', 'leave', 'seen'));
