import type { Case, CaseResult, Explained, Group, Line, PairResult, RowPair, Sheet, Trace } from './types';
import { alike, isCjk, printed, squash, weight } from './text';
import { isCommonSlip, isSoftwareName, isStandardWording, isUsualExtra } from './common';

/** All the weights in one place. A hundred firms: how many would write the same? The rarer, the more it counts. */
export const W = { top: 3, single: 3.5, odd: 2, rare: 2, some: 1, few: 0.5, line: 0.5, all: 0.5, size: 1, sizes: 2, detailCap: 4, wording: 2.5, blindWording: 1.5, author: 3.5 };

const sheetText = (s: Sheet) => [...s.lines.map((l) => `${l.name} ${l.unit ?? ''}`), ...s.notes].join('\n');
const isNum = (v: unknown): v is number => typeof v === 'number' && Number.isFinite(v);

/* ---------- matching lines ---------- */

export function matchLines(a: Line[], b: Line[]): RowPair[] {
  const cand: { a: number; b: number; s: number }[] = [];
  a.forEach((x, i) =>
    b.forEach((y, j) => {
      const name = alike(x.name, y.name);
      const qty = isNum(x.qty) && isNum(y.qty) ? (x.qty === y.qty ? (x.qty === 1 ? 0.12 : 0.35) : -0.15) : 0;
      const place = 0.2 * (1 - Math.abs(i / Math.max(1, a.length - 1) - j / Math.max(1, b.length - 1)));
      const s = 0.6 * name + qty + place;
      if (s >= 0.3) cand.push({ a: i, b: j, s });
    })
  );
  cand.sort((p, q) => q.s - p.s);
  const usedA = new Set<number>(), usedB = new Set<number>(), out: RowPair[] = [];
  for (const c of cand) {
    if (usedA.has(c.a) || usedB.has(c.b)) continue;
    usedA.add(c.a); usedB.add(c.b); out.push({ a: c.a, b: c.b });
  }
  return out.sort((p, q) => p.a - q.a);
}

/** Prefer the clerk's grouping; fall back on names, quantities and order for whatever it left out. */
export function pairLines(a: Sheet, b: Sheet, groups: Group[] | undefined): RowPair[] {
  if (!groups?.length) return matchLines(a.lines, b.lines);
  const out: RowPair[] = [], ua = new Set<number>(), ub = new Set<number>();
  for (const g of groups) {
    const x = (g.lines[a.id] ?? []).filter((i) => a.lines[i] && !ua.has(i)), y = (g.lines[b.id] ?? []).filter((i) => b.lines[i] && !ub.has(i));
    for (let k = 0; k < Math.min(x.length, y.length); k++) { out.push({ a: x[k], b: y[k] }); ua.add(x[k]); ub.add(y[k]); }
  }
  const ra = a.lines.map((_, i) => i).filter((i) => !ua.has(i)), rb = b.lines.map((_, i) => i).filter((i) => !ub.has(i));
  for (const r of matchLines(ra.map((i) => a.lines[i]), rb.map((i) => b.lines[i]))) if (alike(a.lines[ra[r.a]].name, b.lines[rb[r.b]].name) >= 0.5) out.push({ a: ra[r.a], b: rb[r.b] });
  return out.sort((p, q) => p.a - q.a);
}

/** Every number written in a text, as numbers. */
const numbersIn = (t: string) => new Set([...t.normalize('NFKC').matchAll(/\d+(?:,\d{3})*(?:\.\d+)?/g)].map((m) => Number(m[0].replace(/,/g, ''))));
/** How surprising is it that two strangers write this quantity? 41.6 a lot, 52 a little, 50 not at all. */
const oddness = (q: number) => {
  const d = String(q).replace('.', '').replace(/^0+|0+$/g, '').length;
  return q < 11 && Number.isInteger(q) ? 0 : !Number.isInteger(q) ? (d >= 3 ? 2 : 1.5) : d >= 3 ? 2 : d === 2 && q % 5 !== 0 ? 1 : d === 2 ? 0.5 : 0;
};
/** Lengths written in different units are the same length: 0.92 m, 92 cm, 920mm. */
const sizesIn = (t: string) => {
  const s = t.normalize('NFKC').toLowerCase(), out = numbersIn(s);
  for (const m of s.matchAll(/(\d+(?:\.\d+)?)\s*(mm|cm|m|公分|公釐|公尺|米|吋|"|kg|g)(?![a-z²2])/g)) { const k = { mm: 1, 公釐: 1, cm: 10, 公分: 10, m: 1000, 公尺: 1000, 米: 1000, 吋: 25.4, '"': 25.4, kg: 1e6, g: 1e3 }[m[2]]!; out.add(Math.round(Number(m[1]) * k * 10) / 10 + 0.0001); }
  return out;
};
const isOnlySize = (t: string) => /\d/.test(t) && weight(t.normalize('NFKC').replace(/\d[\d.,]*\s*(mm|cm|km|m2|m²|㎡|sqm|sq\.? ?m|m|ft|lm|公分|公尺|平方公尺|平方米|米|坪|miles?)?/gi, '').replace(/approx\.?|about|約|[×x寬高長深]/gi, '')) < 1;
const MEASURED = /^(m|m2|m²|㎡|sq|sqm|sqft|sf|ft|lm|lin|坪|米|公尺|平方|才|尺|metre|meter|yd|km|公里)/i;
const RECUR = /^(month|year|visit|mo|yr|week|月|年|次|個月|quarter|time)/i;
const CODE = /\b(?=[a-z\d-]*\d)(?=[a-z\d-]*[a-z])[a-z\d]+(?:-[a-z\d]+)*\b/gi;
const codes = (t: string) => new Set([...t.normalize('NFKC').matchAll(CODE)].map((m) => m[0].toLowerCase()).filter((v) => v.replace(/\W/g, '').length >= 4 && /\d{2}/.test(v) && !/^\d+(mm|cm|m|m2|kg|gb|tb|w|kw|btu|gsm|hrs?|pcs?|days?|th|st|nd|rd|l|ml|ah|v|p|u|x\d+.*)$/.test(v)));
const REF = /(?:ref(?:erence)?|job|quote|quotation|est(?:imate)?|no|案號|單號|編號|估價?單?號?|字第|第)[\s.:#：no]*([a-z]{0,5}[-/]?\d[\da-z]*(?:[-/][\da-z]+)*)/giu;
const references = (t: string) => new Set([...t.normalize('NFKC').matchAll(REF)].map((m) => m[1].toLowerCase()).filter((v) => v.replace(/\D/g, '').length >= 3 && !/^(19|20)\d\d$/.test(v)));

/* ---------- one multiplier over the whole list ---------- */

const STEPS = [1, 5, 10, 50, 100, 500, 1000, 5000, 10000, 50000, 100000, 500000, 1000000];
/** The roundest grid a price sits on, in the smallest unit. 32,200 sits on hundreds. */
const grid = (v: number) => { let g = 1; for (const s of STEPS) if (v % s === 0) g = s; return g; };

export type RatioFit = { ratio: number; rows: RowPair[]; of: number; info: number };

/** A price as printed, or worked out from the amount when only that is printed. */
const priceOf = (l: Line) => (isNum(l.unitPrice) ? l.unitPrice : isNum(l.amount) ? (l.qty ? l.amount / l.qty : l.amount) : null);

export function fitRatio(a: Line[], b: Line[], rows: RowPair[]): RatioFit | null {
  const all = [...a, ...b].map(priceOf).filter(isNum);
  const cents = all.some((v) => Math.abs(v - Math.round(v)) > 1e-9) ? 100 : 1;
  const pts = rows
    .map((r) => ({ r, x: priceOf(a[r.a]), y: priceOf(b[r.b]) }))
    .filter((p): p is { r: RowPair; x: number; y: number } => isNum(p.x) && isNum(p.y) && p.x > 0 && p.y > 0)
    .map((p) => ({ r: p.r, x: p.x * cents, y: Math.round(p.y * cents) }));
  if (pts.length < 3) return null;
  let best: RatioFit | null = null;
  const tries = new Set<number>();
  for (const p of pts) { const q = p.y / p.x; tries.add(q); for (const d of [100, 1000]) tries.add(Math.round(q * d) / d); }
  for (const ratio of tries) {
    if (ratio < 0.5 || ratio > 2) continue;
    const hit: { r: RowPair; p: number }[] = [];
    for (const p of pts) {
      const want = p.x * ratio, g = grid(p.y), off = Math.abs(p.y - want);
      if (off > Math.max(0.51, g / 2 + 1e-6) || off / p.y > 0.02) continue;
      // chance that an honest competitor, pricing within about ±30 %, lands this close on this grid
      hit.push({ r: p.r, p: Math.min(1, Math.max(g, 2 * off) / (0.6 * p.y)) });
    }
    if (hit.length < 3) continue;
    const rarest = [...hit].sort((m, n) => m.p - n.p);
    // the first line fixes the multiplier, so it proves nothing
    let info = rarest.slice(1).reduce((s, h) => s - Math.log10(h.p), 0);
    const missed = pts.length - hit.length;
    let ways = 0; for (let k = 0; k < missed; k++) ways += Math.log10((pts.length - k) / (k + 1));
    info -= ways + Math.log10(pts.length);
    if (!best || info > best.info + 1e-9 || (Math.abs(info - best.info) < 1e-9 && String(ratio).length < String(best.ratio).length))
      best = { ratio, rows: hit.map((h) => h.r), of: pts.length, info };
  }
  return best;
}

/* ---------- numbering ---------- */

export function numberingSlips(nos: (number | null)[]) {
  const n = nos.filter(isNum);
  if (n.length < 3) return { missing: [] as number[], doubled: [] as number[] };
  const seen = new Set<number>(), doubled: number[] = [];
  for (const x of n) { if (seen.has(x)) doubled.push(x); seen.add(x); }
  const lo = Math.min(1, ...n), hi = Math.max(...n), missing: number[] = [];
  if (hi - lo > 200) return { missing: [], doubled };
  for (let x = lo; x <= hi; x++) if (!seen.has(x)) missing.push(x);
  return { missing: missing.length > n.length ? [] : missing, doubled };
}
type Asked = { no: number | null; text: string };
export function readRequest(request: string): Asked[] {
  return request.split(/\r?\n/).map((l) => l.trim()).filter(Boolean).map((l) => {
    const m = l.normalize('NFKC').match(/^(?:item|no\.?|#|第)?\s*\(?(\d{1,3})(?:\s*[.)、:\]項\-–]+\s*|\s+)(?=\D)(.+)$/i);
    return m ? { no: Number(m[1]), text: m[2] } : { no: null, text: l.replace(/^[-•*・●]\s*/, '') };
  });
}

/* ---------- arithmetic ---------- */

type Slip = { where: 'line' | 'subtotal' | 'tax' | 'total'; off: number; line?: number };
export function arithmeticSlips(s: Sheet): Slip[] {
  const out: Slip[] = [];
  const dec = s.lines.some((l) => [l.unitPrice, l.amount].some((v) => isNum(v) && !Number.isInteger(v)));
  const eps = dec ? 0.06 : 1.01;
  s.lines.forEach((l, i) => {
    if (isNum(l.qty) && isNum(l.unitPrice) && isNum(l.amount) && Math.abs(l.qty * l.unitPrice - l.amount) > eps)
      out.push({ where: 'line', off: l.amount - l.qty * l.unitPrice, line: i });
  });
  const am = s.lines.map((l) => l.amount);
  if (am.length && am.every(isNum)) {
    const sum = (am as number[]).reduce((x, y) => x + y, 0);
    if (isNum(s.subtotal)) { if (Math.abs(sum - s.subtotal) > eps) out.push({ where: 'subtotal', off: s.subtotal - sum }); }
    else if (isNum(s.total) && !isNum(s.tax) && Math.abs(sum - s.total) > eps) out.push({ where: 'total', off: s.total - sum });
  }
  if (isNum(s.subtotal) && isNum(s.tax) && isNum(s.total) && Math.abs(s.subtotal + s.tax - s.total) > eps)
    out.push({ where: 'total', off: s.total - s.subtotal - s.tax });
  return out;
}

/* ---------- names and numbers that belong to somebody ---------- */

const GENERIC = /(股份有限公司|有限公司|工程行|企業社|商行|工作室|實業|公司|設計|工程|室內|裝修|\b(ltd|limited|inc|llc|co|pty|pte|plc|company|group|services?|solutions?|the|and|of)\b)/giu;
function ownName(letterhead: string): string | null {
  const core = letterhead.normalize('NFKC').replace(GENERIC, ' ').replace(/[^\p{L}\p{N} ]+/gu, ' ').replace(/\s+/g, ' ').trim();
  if (isCjk(core)) { const c = core.replace(/\s/g, ''); return c.length >= 2 ? c : null; }
  const w = core.split(' ').slice(0, 2).join(' ');
  return w.length >= 5 ? w : null;
}
const contacts = (s: string) => {
  const out = new Set<string>();
  for (const m of s.normalize('NFKC').matchAll(/[\w.+-]+@[\w-]+\.[\w.-]+/g)) out.add(m[0].toLowerCase());
  for (const m of s.normalize('NFKC').matchAll(/\+?\d[\d\s().-]{6,}\d/g)) { const d = m[0].replace(/\D/g, ''); if (d.length >= 8 && d.length <= 16) out.add(d); }
  return out;
};
const GENERIC_AUTHOR = /^(sales|info|manager|staff|boss|reception|accounts?|estimat(?:or|ing)|quotes?|business|home|業務|會計|老闆|公司|user|admin|administrator|owner|office|microsoft.*|windows.*|pc|hp|dell|lenovo|asus|acer|canva|unknown|root|test|guest|使用者|管理員)?$/i;

const askedBest = (asked: Asked[], t: string) => asked.map((q) => q.text).sort((x, y) => alike(y, t) - alike(x, t))[0] ?? '';

/* ---------- one pair ---------- */

export function comparePair(a: Sheet, b: Sheet, c: Case): PairResult {
  const traces: Trace[] = [], explained: Explained[] = [];
  const ta = sheetText(a), tb = sheetText(b);
  const asked = readRequest(c.request);
  const rows = pairLines(a, b, c.groups);
  const others = c.sheets.filter((s) => s.id !== a.id && s.id !== b.id);

  const fit = fitRatio(a.lines, b.lines, rows);
  if (fit) {
    const share = fit.rows.length / fit.of;
    if (Math.abs(fit.ratio - 1) < 0.0005) {
      if (fit.rows.length >= 4 && share >= 0.7 && fit.info >= 5) traces.push({ kind: 'same-price', points: 1, rows: fit.rows, of: fit.of });
    } else if (((fit.rows.length >= 5 && share >= 0.7 && fit.info >= 6.5) || (fit.rows.length >= 4 && share === 1 && fit.info >= 5.5))) traces.push({ kind: 'ratio', points: 4, ratio: fit.ratio, rows: fit.rows, of: fit.of });
    else if (fit.rows.length >= 3 && share >= 0.6 && fit.info >= 3.5) traces.push({ kind: 'ratio', points: 2, ratio: fit.ratio, rows: fit.rows, of: fit.of });
  }

  const na = numberingSlips(a.lines.map((l) => l.no)), nb = numberingSlips(b.lines.map((l) => l.no));
  const nr = numberingSlips(asked.map((l) => l.no));
  const both = (x: number[], y: number[]) => x.filter((v) => y.includes(v));
  const missing = both(na.missing, nb.missing), doubled = both(na.doubled, nb.doubled);
  const missNew = missing.filter((v) => !nr.missing.includes(v)), dblNew = doubled.filter((v) => !nr.doubled.includes(v));
  if (missNew.length + dblNew.length) traces.push({ kind: 'numbering', points: missNew.length + dblNew.length > 1 ? 3 : 2, missing: missNew, doubled: dblNew });
  else if (missing.length + doubled.length) explained.push({ kind: 'numbering', why: 'request' });

  let typos = 0;
  const seen = new Set<string>();
  for (const o of c.oddities) {
    const key = squash(o.written);
    if (!key || seen.has(key) || squash(o.meant) === key) continue;
    if (!printed(ta, o.written) || !printed(tb, o.written)) continue;
    seen.add(key);
    if (isCommonSlip(o.written)) explained.push({ kind: 'typo', ...o, why: 'common' });
    else if (printed(c.request, o.written)) explained.push({ kind: 'typo', ...o, why: 'request' });
    else {
      const everywhere = c.sheets.length > 2 && c.sheets.every((s) => printed(sheetText(s), o.written));
      traces.push({ kind: 'typo', points: (everywhere && !c.request.trim()) || typos > 0 ? 1 : 2, written: o.written, meant: o.meant, everywhere });
      typos++;
    }
  }

  const sa = arithmeticSlips(a), sb = arithmeticSlips(b);
  for (const x of sa) {
    const y = sb.find((q) => {
      if (q.where !== x.where) return false;
      if (x.where === 'line') return rows.some((r) => r.a === x.line && r.b === q.line);
      if (Math.abs(q.off - x.off) <= 1.01) return true;
      // both forgot the same line: each is off by that line's own amount
      return rows.some((r) => Math.abs((a.lines[r.a].amount ?? NaN) + x.off) <= 1.01 && Math.abs((b.lines[r.b].amount ?? NaN) + q.off) <= 1.01);
    });
    if (y) { traces.push({ kind: 'arithmetic', points: x.where === 'line' || Math.abs(x.off) > 50 ? 4 : 3, where: x.where, offA: x.off, offB: y.off, row: x.where === 'line' ? { a: x.line!, b: y.line! } : undefined }); break; }
  }

  const asked2 = c.groups?.filter((g) => g.asked) ?? [];
  if (asked2.length) {
    const has = (g: Group, s: Sheet) => (g.lines[s.id] ?? []).some((i) => s.lines[i]);
    const gone = asked2.filter((g) => !has(g, a) && !has(g, b) && others.some((o) => has(g, o)));
    const kept = asked2.filter((g) => has(g, a) && has(g, b));
    if (gone.length === 1 && kept.length >= 2) traces.push({ kind: 'omission', points: 1, item: gone[0].item });
    const extra = c.groups!.filter((g) => !g.asked && has(g, a) && has(g, b) && !others.some((o) => has(g, o)))
      .map((g) => ({ g, row: { a: g.lines[a.id][0], b: g.lines[b.id][0] } }))
      .filter(({ g, row }) => c.request.trim() && !isUsualExtra(`${g.item} ${a.lines[row.a].name} ${b.lines[row.b].name}`));
    if (extra.length) traces.push({ kind: 'unasked', points: Math.min(2, extra.length), items: extra.map(({ g, row }) => ({ name: g.item, row })) });
  }
  // whole lines worded the same, which the buyer didn't dictate and nobody else wrote
  const worded = rows.filter((r) => {
    const x = a.lines[r.a].name, y = b.lines[r.b].name;
    if (weight(x) < 2.5 || !(squash(x) === squash(y) || (weight(x) >= 4 && alike(x, y) >= 0.9))) return false;
    if (printed(c.request, x) || asked.some((q) => alike(q.text, x) >= 0.6)) return false;
    return !others.some((o) => o.lines.some((l) => alike(l.name, x) >= 0.85));
  });
  const catalogue = worded.filter((r) => codes(a.lines[r.a].name).size > 0).length;
  const w = worded.length - catalogue * 0.7;
  // some trades all use the same catalogue names, so this never settles it alone, and less so when we haven't seen the request
  if (w >= 1.5) traces.push({ kind: 'wording', points: Math.min(c.request.trim() ? W.wording : W.blindWording, w >= 3.5 ? 2.5 : w >= 2 ? 2 : 1), rows: worded, of: Math.max(a.lines.length, b.lines.length) });

  const known = sizesIn(c.request);
  const qs = rows.map((r) => ({ r, q: a.lines[r.a].qty, u: a.lines[r.a].unit ?? '' }))
    .filter((x): x is { r: RowPair; q: number; u: string } => isNum(x.q) && x.q === b.lines[x.r.b].qty && oddness(x.q) > 0 && !known.has(x.q) && !(RECUR.test(x.u) && [12, 24, 26, 52].includes(x.q)))
    .filter((x) => !others.some((o) => o.lines.some((l) => l.qty === x.q)));
  const told = !!c.request.trim() || others.length > 0;
  // sizes can come from both firms measuring the same room, so on their own they never settle it
  const distinct = [...new Map(qs.map((x) => [x.q, x])).values()];
  const size = Math.min(W.sizes, distinct.filter((x) => MEASURED.test(x.u)).reduce((s, x) => s + oddness(x.q), 0));
  const mixed = size > 0 && distinct.some((x) => !MEASURED.test(x.u)); // a size and a count are two separate surprises
  const qp = Math.floor(Math.min(3, size + distinct.filter((x) => !MEASURED.test(x.u)).reduce((s, x) => s + oddness(x.q), 0)));
  if (told && qp >= 1) traces.push({ kind: 'quantity', points: qp, values: distinct.map((x) => ({ value: x.q, unit: x.u, row: x.r })) });

  let usual = 0;
  const found: (Trace & { kind: 'detail' })[] = [];
  for (const d of c.details ?? []) {
    const x = d.quotes[a.id]?.split(' | ')[0], y = d.quotes[b.id]?.split(' | ')[0];
    if (!x || !y || !printed(ta, x) || !printed(tb, y) || weight(x) < 1.5 || weight(y) < 1.5) continue;
    if (alike(c.request, x) > 0.5 || printed(c.request, x) || printed(c.request, y) || (weight(x) > 2 && alike(askedBest(asked, x), x) >= 0.6)) continue;
    const nx = [...sizesIn(x)], ny = sizesIn(y), common = nx.filter((n) => ny.has(n) && !known.has(n));
    if (nx.length && ny.size && !nx.some((n) => ny.has(n))) continue; // the same subject, but not the same fact
    if (common.some((n) => qs.some((q) => q.q === n)) || worded.some((r) => printed(a.lines[r.a].name, x) || printed(x, a.lines[r.a].name))) continue; // already counted
    const odd = Math.max(0, ...common.map((n) => oddness(Math.floor(n * 1000) / 1000))), like = alike(x, y), n100 = d.in100 ?? 10;
    if (n100 >= 25 || isStandardWording(x) || isStandardWording(y) || isUsualExtra(d.what)) { if (like >= 0.5 && usual < 3) { explained.push({ kind: 'usual', text: x }); usual++; } continue; }
    // naming the same item is weaker than saying the same thing about it, and proves nothing if the buyer asked for it
    const row = rows.find((r) => printed(a.lines[r.a].name, x) && printed(b.lines[r.b].name, y));
    if (row && odd < 1 && (c.groups ?? []).some((g) => g.asked && g.lines[a.id]?.includes(row.a))) continue;
    if (row && traces.some((t) => t.kind === 'unasked' && t.items.some((q) => q.row.a === row.a))) continue;
    const all = others.length > 0 && others.every((o) => d.quotes[o.id]);
    let pts = (n100 <= 4 ? W.rare : n100 <= 12 ? W.some : W.few) * (row && odd < 1 ? W.line : 1) * (all ? W.all : 1);
    if (odd >= 1.5) pts = Math.max(pts, W.size);
    if (isOnlySize(x) || isOnlySize(y)) { pts = Math.min(pts, W.size, Math.max(0, W.sizes - size)); if (!pts) continue; } // both may have measured the same room
    if (found.length < 5) found.push({ kind: 'detail', points: pts, what: d.what, inA: x, inB: y });
  }
  let left = W.detailCap;
  for (const t of found.sort((p, q) => q.points - p.points)) { t.points = Math.min(t.points, left); left -= t.points; if (t.points > 0) traces.push(t); }
  const kc = codes(c.request), cb2 = codes(tb);
  for (const v of codes(ta)) if (cb2.has(v) && !kc.has(v) && !others.some((o) => codes(sheetText(o)).has(v)) && !traces.some((t) => t.kind === 'detail' && codes(t.inA).has(v)) && !worded.some((r) => codes(a.lines[r.a].name).has(v))) { traces.push({ kind: 'detail', points: 1, what: v, inA: v, inB: v }); break; }
  const rb2 = references(tb), rq2 = references(c.request);
  for (const v of references(ta)) if (rb2.has(v) && !rq2.has(v) && !others.some((o) => references(sheetText(o)).has(v))) { traces.push({ kind: 'reference', points: 4, value: v }); break; }

  const items = asked.filter((q) => q.no !== null);
  if (!c.groups?.length && items.length >= 3) {
    const near = (s: Sheet, t: string) => Math.max(0, ...s.lines.map((l) => alike(l.name, t)));
    const scored = items.map((q) => ({ q, x: near(a, q.text), y: near(b, q.text) }));
    const gone = scored.filter((s) => s.x < 0.15 && s.y < 0.15);
    const kept = scored.filter((s) => s.x >= 0.4 && s.y >= 0.4);
    if (gone.length === 1 && kept.length === items.length - 1 && others.some((o) => near(o, gone[0].q.text) >= 0.4))
      traces.push({ kind: 'omission', points: 2, item: gone[0].q.text });
  }

  for (const [x, y, ty] of [[a, b, tb], [b, a, ta]] as const) {
    const n = ownName(x.letterhead);
    if (n && printed(ty, n) && !printed(c.request, n) && !squash(y.letterhead).includes(squash(n))) { traces.push({ kind: 'name-leak', points: 4, found: n, on: y.id }); break; }
  }
  const cr = contacts(c.request), cb = contacts(tb);
  for (const v of contacts(ta)) if (cb.has(v) && !cr.has(v)) { traces.push({ kind: 'contact', points: 4, value: v }); break; }

  let phrases = 0;
  const reqSquash = squash(c.request);
  for (const p of a.notes) {
    const q = b.notes.find((n) => squash(n) === squash(p) || (weight(p) >= 7 && alike(n, p) >= 0.92));
    if (!q || weight(p) < 5) continue;
    const s = squash(p);
    if (reqSquash.includes(s)) explained.push({ kind: 'phrase', text: p, why: 'request' });
    else if (isStandardWording(p) && weight(p) < 12) explained.push({ kind: 'phrase', text: p, why: 'standard' });
    else if (traces.some((t) => t.kind === 'detail' && (p.includes(t.inA) || t.inA.includes(p))) || explained.some((e) => e.kind === 'usual' && (p.includes(e.text) || e.text.includes(p)))) continue;
    else if (phrases < 2) { traces.push({ kind: 'phrase', points: weight(p) >= 9 && !isStandardWording(p) && phrases === 0 && !others.some((o) => o.notes.some((n) => alike(n, p) >= 0.9)) ? 2 : 1, text: p }); phrases++; }
  }

  if (a.file && b.file) {
    const au = a.file.author?.trim(), bu = b.file.author?.trim();
    const equal = !!au && !!bu && squash(au) === squash(bu) && !GENERIC_AUTHOR.test(au);
    const same = equal && !isSoftwareName(au!) && !(a.file.creator && squash(a.file.creator).includes(squash(au!)));
    if (equal && !same) explained.push({ kind: 'software', name: au! });
    const t = a.file.created && b.file.created ? Math.abs(Date.parse(a.file.created) - Date.parse(b.file.created)) / 60000 : NaN;
    const close = Number.isFinite(t) && t <= 15;
    if (same || close) traces.push({ kind: 'file', points: same && close ? 5 : same ? W.author : 2, author: same ? au : undefined, minutesApart: close ? Math.round(t) : undefined });
  }

  const sameQty = rows.filter((r) => isNum(a.lines[r.a].qty) && a.lines[r.a].qty === b.lines[r.b].qty && (a.lines[r.a].qty as number) > 1).length;
  if (sameQty >= 2) explained.push({ kind: 'quantities', why: c.request.trim() ? 'request' : 'job', count: sameQty });

  const points = traces.reduce((s, t) => s + t.points, 0);
  return { a: a.id, b: b.id, rows, traces: traces.sort((x, y) => y.points - x.points), explained, points, verdict: points >= (new Set(traces.map((t) => t.kind)).size + (mixed ? 1 : 0) > 1 ? W.top : W.single) ? 'one-draft' : points >= W.odd ? 'odd' : 'nothing' };
}

export function compareCase(c: Case): CaseResult {
  const pairs: PairResult[] = [];
  for (let i = 0; i < c.sheets.length; i++) for (let j = i + 1; j < c.sheets.length; j++) pairs.push(comparePair(c.sheets[i], c.sheets[j], c));
  const top = [...pairs].sort((p, q) => q.points - p.points)[0] ?? null;
  return { pairs, top };
}
