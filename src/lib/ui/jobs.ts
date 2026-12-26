import type { Group, Line, Sheet } from '../engine';
import { alike } from '../engine/text';

/** One row of the side-by-side table: a piece of work, and the lines each firm gives it. */
export type Job = { name: string; bundle: boolean; asked: boolean; on: Record<string, number[]> };
type Twin = (from: string, i: number, to: string) => number | null;

const firstLine = (s: string) => s.split('\n')[0].trim();
/** Firms cut the same job up differently: one line for "electrical and gas", two at the next firm. Those are only worth comparing whole. */
export function jobs(sheets: Sheet[], groups: Group[] | undefined, twin: Twin, order: string[]): Job[] {
  const used = new Set<string>(), out: Job[] = [], by = (id: string) => sheets.find((s) => s.id === id)!;
  const add = (name: string, bundle: boolean, on: Record<string, number[]>, asked: boolean) => { for (const [id, l] of Object.entries(on)) l.forEach((i) => used.add(id + i)); out.push({ name: firstLine(name), bundle, asked, on }); };
  const own = (on: Record<string, number[]>) => { const id = order.find((o) => on[o]?.length)!; return by(id).lines[on[id][0]].name; };
  for (const g of groups ?? []) {
    const on = Object.fromEntries(sheets.map((s) => [s.id, [...new Set(g.lines[s.id] ?? [])].filter((i) => s.lines[i] && !used.has(s.id + i))]));
    const has = sheets.filter((s) => on[s.id].length), n = has.map((s) => on[s.id].length);
    if (!has.length) continue;
    const one = Object.fromEntries(sheets.map((s) => [s.id, on[s.id].slice(0, 1)]));
    if (n.every((k) => k === 1)) { add(own(one), false, one, g.asked); continue; }
    // the same number of lines, line for line the same work: keep them apart. So does a job only one firm lists.
    const f = has[0], apart = n.every((k) => k === n[0]) && on[f.id].every((i, k) => has.every((s) => alike(f.lines[i].name, s.lines[on[s.id][k]].name) >= 0.35));
    if (!apart) { add(g.item, true, on, g.asked); continue; }
    on[f.id].forEach((_, k) => { const row = Object.fromEntries(sheets.map((s) => [s.id, on[s.id].slice(k, k + 1)])); add(own(row), false, row, g.asked); });
  }
  // lines nobody has matched yet follow, so that no line of any quote goes missing
  for (const id of order) by(id).lines.forEach((_, i) => {
    if (used.has(id + i)) return;
    const on = Object.fromEntries(sheets.map((s) => { const j = s.id === id ? i : twin(id, i, s.id); return [s.id, j !== null && !used.has(s.id + j) ? [j] : []]; }));
    add(own(on), false, on, false);
  });
  const at = (j: Job) => { const k = order.findIndex((id) => j.on[id]?.length); return k * 1000 + Math.min(...j.on[order[k]]); };
  return out.sort((x, y) => at(x) - at(y));
}

export const whole = (l: Line) => l.amount ?? (l.unitPrice === null ? null : l.qty === null ? l.unitPrice : Math.round(l.qty * l.unitPrice * 100) / 100);
/** What a firm wants for the whole job. */
export function cost(s: Sheet, on: number[]): number | null {
  const v = on.map((i) => whole(s.lines[i])).filter((n): n is number => n !== null);
  return v.length ? Math.round(v.reduce((x, y) => x + y, 0) * 100) / 100 : null;
}
/** How one firm's price stands to the other's: for the whole job, or for one unit where the unit prices are what gave them away. */
export function times(a: Sheet, b: Sheet, job: Job, each = false): number | null {
  const x = job.on[a.id], y = job.on[b.id];
  if (!x.length || !y.length) return null;
  const p = each ? a.lines[x[0]].unitPrice : cost(a, x), q = each ? b.lines[y[0]].unitPrice : cost(b, y);
  return p && q ? q / p : null;
}
const model = (s: string) => new Set(s.normalize('NFKC').toLowerCase().match(/(?=[a-z\d-]*\d)(?=[a-z\d-]*[a-z])[a-z\d-]{4,}/g) ?? []);
/** What each firm calls it, when that isn't plainly the name at the start of the row. */
export function callings(sheets: Sheet[], job: Job): { id: string; name: string }[] {
  return sheets.flatMap((s) => {
    const names = job.on[s.id].map((i) => firstLine(s.lines[i].name));
    if (!names.length) return [];
    if (!job.bundle) { const m = model(names[0]), n = model(job.name), other = m.size > 0 && n.size > 0 && ![...m].some((c) => n.has(c)); if (names[0] === job.name || (!other && alike(names[0], job.name) >= 0.4)) return []; }
    return [{ id: s.id, name: names.join(' + ') }];
  });
}
