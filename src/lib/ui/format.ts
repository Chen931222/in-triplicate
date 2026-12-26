import type { Line, RowPair, Sheet } from '../engine';
export const hasCents = (s: Sheet) => s.lines.some((l) => [l.unitPrice, l.amount].some((v) => typeof v === 'number' && !Number.isInteger(v)));
export const money = (v: number | null | undefined, cents: boolean) => (typeof v !== 'number' ? '' : v.toLocaleString('en-US', { minimumFractionDigits: cents ? 2 : 0, maximumFractionDigits: cents ? 2 : 0 }));
export const amount = (v: number | null) => (typeof v !== 'number' ? '' : String(v));
const priceOf = (l: Line) => l.unitPrice ?? (l.amount === null ? null : l.qty ? l.amount / l.qty : l.amount);
/** How many of A's prices land on B's when multiplied, allowing for the round number the second one was rounded to. Same allowance as `fitRatio`, so the rule and the finding beside it give one number. */
export function linedUp(a: Line[], b: Line[], rows: RowPair[], ratio: number): { n: number; of: number } {
  const k = [...a, ...b].some((l) => { const v = priceOf(l); return v !== null && Math.abs(v - Math.round(v)) > 1e-9; }) ? 100 : 1; let n = 0, of = 0;
  for (const r of rows) {
    const x = priceOf(a[r.a]), y = Math.round((priceOf(b[r.b]) ?? 0) * k); if (!x || x < 0 || y <= 0) continue;
    let g = 1; for (const s of [5, 10, 50, 100, 500, 1000, 5000, 10000, 50000, 100000, 500000, 1000000]) if (y % s === 0) g = s;
    const off = Math.abs(x * k * ratio - y); of++; if (off <= Math.max(0.51, g / 2 + 1e-6) && off / y <= 0.02) n++;
  }
  return { n, of };
}
/** Where on the sheet a piece of text is printed, split around it. A phone number is found however its digits are spaced. */
export function around(s: Sheet, needle: string): [string, string, string] | null {
  const n = needle.toLowerCase(), all = [...s.notes, ...s.lines.map((l) => l.name)];
  for (const t of all) { const i = t.toLowerCase().indexOf(n); if (i >= 0) return [t.slice(0, i), t.slice(i, i + needle.length), t.slice(i + needle.length)]; }
  if (/^\d{7,}$/.test(needle)) for (const t of all) { const m = t.match(new RegExp(`[(+]?${[...needle].join('[\\s().+-]*')}`)); if (m) return [t.slice(0, m.index), m[0], t.slice(m.index! + m[0].length)]; }
  return null;
}
