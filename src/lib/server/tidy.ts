import type { Line, Sheet } from '../engine/types';

/** Line numbers are only worth something when they count. A column of quantities read as line numbers doesn't: 1, 1, 1, 4, 1.5. */
export function soundNumbers(lines: Line[]): Line[] {
  const n = lines.flatMap((l) => (l.no === null ? [] : [l.no]));
  const counts = n.length * 2 > lines.length && n.every((v) => Number.isInteger(v) && v >= 0) && new Set(n).size * 3 > n.length * 2 && !(n.length >= 3 && lines.every((l) => l.no === null || l.no === l.qty));
  return counts ? lines : lines.map((l) => ({ ...l, no: null }));
}
const digits = (s: string) => s.normalize('NFKC').replace(/\D/g, '');
/** What a lump sum covers is a remark, not a line. A single price is a price, whichever column it was printed in. Who issued the paper belongs to the paper. */
export function tidy(sheet: Sheet, contacts: string[] = []): Sheet {
  const bare = (l: Line) => l.qty === null && l.unitPrice === null && l.amount === null;
  const some = sheet.lines.some((l) => !bare(l));
  const lines = soundNumbers(sheet.lines.filter((l) => !some || !bare(l))).map((l) => (l.unitPrice === null && l.amount !== null && (l.qty === null || l.qty === 1) ? { ...l, unitPrice: l.amount } : l));
  const notes = [...sheet.notes, ...(some ? sheet.lines.filter(bare).map((l) => l.name).filter(Boolean) : [])];
  // a row of zeros is a blank that nobody filled in, not a number two firms share
  for (const c of contacts) { const d = digits(c); if (/^(\d)\1{5,}\d?\d?$/.test(d)) continue; const said = notes.some((n) => n.includes(c) || (d.length >= 7 && digits(n).includes(d))); if (!said) notes.push(c); }
  return { ...sheet, lines, notes };
}
/** The clerk is shown quotes A, B and C whatever they are called here. When only B and C could be read, it used to answer for A and B. */
export function relabel(sheets: Sheet[]): { shown: Sheet[]; back: <T>(q: Record<string, T>) => Record<string, T> } {
  const name = (i: number) => String.fromCharCode(65 + i), was = new Map(sheets.map((s, i) => [name(i), s.id]));
  return { shown: sheets.map((s, i) => ({ ...s, id: name(i) })), back: (q) => Object.fromEntries(Object.entries(q).flatMap(([k, v]) => (was.has(k) ? [[was.get(k)!, v]] : []))) };
}
/** One name per line, turned into rows. Nothing at all unless nearly every line got a name: half a table hides what a firm quoted. */
export function tableRows(named: Record<string, unknown>, sheets: Sheet[]): { item: string; lines: Record<string, number[]> }[] {
  const rows = new Map<string, { item: string; lines: Record<string, number[]> }>(); let got = 0, all = 0;
  for (const s of sheets) {
    const said = (named[s.id] && typeof named[s.id] === 'object' ? named[s.id] : {}) as Record<string, unknown>;
    s.lines.forEach((_, i) => {
      all++; const item = typeof said[i] === 'string' ? (said[i] as string).trim().slice(0, 80) : ''; if (!item) return;
      got++; const key = item.toLowerCase(), row = rows.get(key) ?? { item, lines: {} }; rows.set(key, row); (row.lines[s.id] ??= []).push(i);
    });
  }
  return got >= all * 0.8 ? [...rows.values()] : [];
}
