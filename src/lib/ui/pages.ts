/** Real quotes run to many pages: a cover, a letter, the prices, then the conditions. Only some of that is worth reading. */
export type Item = { str: string; transform: number[]; width: number };
/** Text items of a PDF page, put back into rows by their height on the page. A tab marks a gap between columns. */
export function rows(items: Item[]): string[] {
  const lines: { y: number; bits: { x: number; end: number; s: string }[] }[] = [];
  for (const it of items) {
    if (!it.str?.trim()) continue;
    const x = it.transform[4], y = it.transform[5], l = lines.find((q) => Math.abs(q.y - y) < 3);
    const bit = { x, end: x + it.width, s: it.str };
    if (l) l.bits.push(bit); else lines.push({ y, bits: [bit] });
  }
  return lines.sort((a, b) => b.y - a.y).map((l) => l.bits.sort((a, b) => a.x - b.x).reduce((s, b, i, all) => s + (i && b.x - all[i - 1].end > 6 ? '\t' : '') + b.s, ''));
}
/** A price in a column of its own. A price inside a sentence has no gap in front of it. */
const priced = (row: string) => /\t[^\t]*(?:[$£€¥]\s?\d|\d,\d{3}\b|\d\.\d\d\b|\d{3,}\s*(?:元)?$)/.test(row);
const COVER = 12, PAGES = 4, TAIL = 1500;
/** The first rows of page one, for the name, and the pages with prices. The small print after the last price is cut off. */
export function worthReading(pages: string[][]): string {
  const best = pages.map((p, i) => ({ i, n: p.filter(priced).length })).filter((p) => p.n).sort((a, b) => b.n - a.n || a.i - b.i).slice(0, PAGES).map((p) => p.i).sort((a, b) => a - b);
  if (!best.length) return pages.slice(0, 3).flat().join('\n');
  const out = best[0] === 0 ? [] : pages[0].slice(0, COVER);
  for (const i of best) {
    const last = pages[i].findLastIndex(priced);
    let left = TAIL;
    out.push(...pages[i].filter((r, k) => k <= last || (left -= r.length + 1) >= 0));
  }
  return out.join('\n');
}
