import { compareCase, type Case, type CaseResult, type Group, type PairResult, type Trace } from './engine';

/** A case as the page keeps it. `table` only decides which lines stand side by side; the rules never see it. */
export type Shown = Case & { table?: Group[] };
const VS_REQUEST = new Set<Trace['kind']>(['quantity', 'unasked', 'detail', 'omission']);
const digits = (s: string) => s.normalize('NFKC').replace(/\D/g, '');

/**
 * The rules, minus what they cannot know here. "You never asked for this" needs the request; without it, those traces
 * don't count. A fax number that both papers print is one trace, not also a shared sentence. And "only these two have it"
 * or "both leave it out" must survive a second look at which lines are the same job. Nothing here can add a trace.
 */
export function judge(c: Shown): CaseResult {
  const { table, ...rest } = c, r = compareCase(rest), blind = !c.request.trim();
  const rowsOf = (lines: Record<string, number[]>) => (table ?? []).filter((g) => Object.entries(lines).some(([id, l]) => l.some((i) => g.lines[id]?.includes(i))));
  const recheck = (t: Trace, p: PairResult): Trace[] => {
    if (!table?.length) return [t];
    if (t.kind === 'omission') { const g = c.groups?.find((x) => x.item === t.item); return g && rowsOf(g.lines).some((x) => x.lines[p.a]?.length || x.lines[p.b]?.length) ? [] : [t]; }
    if (t.kind === 'unasked') {
      const items = t.items.filter(({ row }) => !rowsOf({ [p.a]: [row.a], [p.b]: [row.b] }).some((x) => c.sheets.some((s) => s.id !== p.a && s.id !== p.b && x.lines[s.id]?.length)));
      return items.length === t.items.length ? [t] : items.length ? [{ ...t, items, points: Math.min(t.points, items.length) }] : [];
    }
    return [t];
  };
  const pairs = r.pairs.map((p): PairResult => {
    const same = p.traces.flatMap((t) => (t.kind === 'contact' ? [t.value] : []));
    const traces = p.traces.flatMap((t) => recheck(t, p)).filter((t) => !(blind && VS_REQUEST.has(t.kind)) && !(t.kind === 'phrase' && same.some((v) => (digits(v).length >= 7 && digits(t.text).includes(digits(v))) || t.text.toLowerCase().includes(v))));
    const points = traces.reduce((s, t) => s + t.points, 0);
    if (traces.length === p.traces.length && points === p.points) return p;
    const kinds = new Set(traces.map((t) => t.kind)).size;
    return { ...p, traces, points, verdict: p.verdict === 'one-draft' && points >= (kinds > 1 ? 3 : 3.5) ? 'one-draft' : points >= 2 ? 'odd' : 'nothing' };
  });
  return { pairs, top: [...pairs].sort((p, q) => q.points - p.points)[0] ?? null };
}
