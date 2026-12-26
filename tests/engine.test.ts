import { describe, expect, it } from 'vitest';
import { arithmeticSlips, compareCase, fitRatio, matchLines, numberingSlips, printed, type Case, type Sheet } from '../src/lib/engine';
import { samples } from '../src/lib/samples';

const clone = <T>(x: T): T => structuredClone(x);
const pair = (c: Case, a: string, b: string) => compareCase(c).pairs.find((p) => p.a === a && p.b === b)!;
const kinds = (c: Case, a: string, b: string) => pair(c, a, b).traces.map((t) => t.kind).sort();
const sheet = (id: string, prices: number[], extra: Partial<Sheet> = {}): Sheet => ({
  id, letterhead: `Firm ${id}`, lines: prices.map((p, i) => ({ no: i + 1, name: `${id === 'A' ? 'work item' : 'job no'} ${'abcdefghij'[i]}`, qty: 1, unitPrice: p, amount: p })), notes: [], ...extra });

describe.each(['en', 'zh'] as const)('sample, %s', (lang) => {
  const c = samples[lang];
  it('A and C share a draft; B stands alone', () => {
    const r = compareCase(c);
    expect(r.top).toMatchObject({ a: 'A', b: 'C', verdict: 'one-draft' });
    expect(kinds(c, 'A', 'C')).toEqual(['numbering', 'ratio', 'typo']);
    expect(pair(c, 'A', 'B').verdict).toBe('nothing');
    expect(pair(c, 'B', 'C').verdict).toBe('nothing');
  });
  it('finds ×1.15 on every line', () => {
    const t = pair(c, 'A', 'C').traces.find((x) => x.kind === 'ratio')!;
    expect(t).toMatchObject({ ratio: 1.15, of: c.sheets[0].lines.length });
    expect(t.kind === 'ratio' && t.rows.length).toBe(c.sheets[0].lines.length);
  });
  it('sets aside the slip everybody makes and the slip the buyer made', () => {
    const e = pair(c, 'A', 'C').explained.filter((x) => x.kind === 'typo');
    const all = compareCase(c).pairs.flatMap((p) => p.explained).filter((x) => x.kind === 'typo');
    expect(e.some((x) => x.kind === 'typo' && x.why === 'request')).toBe(true);
    expect(all.some((x) => x.kind === 'typo' && x.why === 'common')).toBe(true);
  });
  it('goes dark once every trace is cleaned up', () => {
    const d = clone(c), C = d.sheets[2];
    C.lines.forEach((l, i) => { l.no = i + 1; l.unitPrice = Math.round((l.unitPrice ?? 0) * [1, 1.09, 0.93, 1.12, 0.96, 1.07, 0.91, 1.05][i]); l.amount = l.unitPrice * (l.qty ?? 1); l.name = l.name.replace('保故', '保固'); });
    C.notes = C.notes.map((n) => n.replace('hingers', 'hinges').replace('保故', '保固'));
    expect(pair(d, 'A', 'C').verdict).toBe('nothing');
  });
  it('a clean request does not excuse the buyer\u2019s copied slip', () => {
    const d = clone(c); d.request = '';
    const t = pair(d, 'A', 'C').traces.filter((x) => x.kind === 'typo');
    expect(t.some((x) => x.kind === 'typo' && x.everywhere && x.points === 1)).toBe(true);
  });
});

describe('prices', () => {
  it('independent round prices do not make a multiplier', () => {
    const a = sheet('A', [20000, 5000, 12000, 8000, 30000, 1500]), b = sheet('B', [22000, 5500, 11000, 9000, 28000, 1800]);
    const f = fitRatio(a.lines, b.lines, matchLines(a.lines, b.lines));
    expect(!f || f.info < 3.5 || f.rows.length / f.of < 0.6).toBe(true);
  });
  it('still sees the multiplier when one line was nudged', () => {
    const p = [1830, 2475, 960, 3140, 715, 5260], q = p.map((v) => Math.round(v * 1.08)); q[3] = 3300;
    const a = sheet('A', p), b = sheet('B', q);
    const t = pair({ request: '', sheets: [a, b], oddities: [] }, 'A', 'B').traces;
    expect(t[0]).toMatchObject({ kind: 'ratio', of: 6 });
  });
  it('identical list prices are only a weak trace', () => {
    const p = [1299, 459, 89, 2190, 35];
    const r = pair({ request: '', sheets: [sheet('A', p), sheet('B', p)], oddities: [] }, 'A', 'B');
    expect(r.verdict).toBe('nothing'); expect(r.traces[0].kind).toBe('same-price');
  });
  it('random honest markets: under 1 in 200 pairs reach the top verdict on price alone', () => {
    let s = 7; const rnd = () => ((s = (s * 48271) % 2147483647) / 2147483647);
    let bad = 0; const N = 3000;
    for (let k = 0; k < N; k++) {
      const n = 4 + Math.floor(rnd() * 9), g = [1, 5, 10, 50, 100, 500][Math.floor(rnd() * 6)];
      const base = Array.from({ length: n }, () => 200 * Math.pow(60, rnd()));
      const mk = (id: string) => { const lvl = 0.85 + rnd() * 0.3; return sheet(id, base.map((v) => Math.max(g, Math.round((v * lvl * (0.85 + rnd() * 0.3)) / g) * g))); };
      if (pair({ request: '', sheets: [mk('A'), mk('B')], oddities: [] }, 'A', 'B').verdict === 'one-draft') bad++;
    }
    expect(bad / N).toBeLessThan(0.005);
  });
});

describe('paperwork', () => {
  it('numbering', () => {
    expect(numberingSlips([1, 2, 3, 4, 6, 7])).toEqual({ missing: [5], doubled: [] });
    expect(numberingSlips([1, 2, 2, 3])).toEqual({ missing: [], doubled: [2] });
    expect(numberingSlips([null, null, null])).toEqual({ missing: [], doubled: [] });
    expect(numberingSlips([10, 20, 30, 40]).missing).toEqual([]);
  });
  it('a gap copied from the request is explained', () => {
    const rq = '1. alpha beta\n2. gamma delta\n4. epsilon zeta';
    const mk = (id: string, k: number): Sheet => ({ id, letterhead: id, notes: [], lines: [1, 2, 4].map((no, i) => ({ no, name: ['alpha beta', 'gamma delta', 'epsilon zeta'][i], qty: 1, unitPrice: [310, 470, 820][i] * k + i * 13, amount: null })) });
    const r = pair({ request: rq, sheets: [mk('A', 1), mk('B', 1.1)], oddities: [] }, 'A', 'B');
    expect(r.traces.some((t) => t.kind === 'numbering')).toBe(false);
    expect(r.explained.some((t) => t.kind === 'numbering')).toBe(true);
  });
  it('the same wrong sum on both papers', () => {
    const a = sheet('A', [100, 250, 340]), b = sheet('B', [121, 263, 377]);
    a.subtotal = 440; b.subtotal = 498; // both left the 250 / 263 line out
    expect(arithmeticSlips(a)).toEqual([{ where: 'subtotal', off: -250 }]);
    expect(pair({ request: '', sheets: [a, b], oddities: [] }, 'A', 'B').traces.some((t) => t.kind === 'arithmetic')).toBe(true);
  });
  it('one firm\u2019s name or phone left on another firm\u2019s paper', () => {
    const a = sheet('A', [100, 200, 300], { letterhead: 'Bluebottle Roofing Ltd', notes: ['Call 02-5550-1234'] });
    const b = sheet('B', [130, 210, 290], { letterhead: 'Marzipan Works', notes: ['Bluebottle Roofing will start in May'] });
    expect(kinds({ request: '', sheets: [a, b], oddities: [] }, 'A', 'B')).toEqual(['name-leak']);
    b.notes = ['Tel 0255501234'];
    expect(kinds({ request: '', sheets: [a, b], oddities: [] }, 'A', 'B')).toEqual(['contact']);
  });
  it('standard wording and generic file authors do not count', () => {
    const n = ['Prices exclude GST.', 'Quote valid for 30 days.', 'Payment within 14 days of invoice.'];
    const a = sheet('A', [110, 260, 330], { notes: n, file: { author: 'User' } }), b = sheet('B', [125, 240, 365], { notes: n, file: { author: 'user' } });
    expect(pair({ request: '', sheets: [a, b], oddities: [] }, 'A', 'B').traces).toEqual([]);
  });
  const said = (what: string, inA: string, inB: string, in100: number, request = 'Paint the shop, 3 rooms') => pair({ request, oddities: [], groups: [], details: [{ what, in100, quotes: { A: inA, B: inB } }],
    sheets: [sheet('A', [110, 260, 330], { notes: [inA] }), sheet('B', [125, 240, 365], { notes: [inB] })] }, 'A', 'B');
  it('the same rare fact in other words is a trace; the same common fact is not', () => {
    expect(said('missing page', 'We note p.4 of the second annex is missing.', 'Annex 2 page 4 appears to be missing from the scan.', 2).traces.map((t) => t.kind)).toEqual(['detail']);
    const usual = said('warranty', 'One year warranty on all work.', 'All work has a 1 year warranty.', 70);
    expect(usual.traces).toEqual([]); expect(usual.verdict).toBe('nothing');
  });
  it('a fact the model quotes but the paper does not say is thrown away', () => {
    const c: Case = { request: 'x', oddities: [], groups: [], details: [{ what: 'cat', in100: 1, quotes: { A: 'beware of the cat', B: 'beware of the cat' } }], sheets: [sheet('A', [110, 260, 330]), sheet('B', [125, 240, 365])] };
    expect(pair(c, 'A', 'B').traces).toEqual([]);
  });
  it('a fact the buyer already gave is not a trace', () => expect(said('ladder', 'Ladder kept in the rear yard shed.', 'The ladder is in the rear yard shed.', 1, 'Paint the shop. The ladder is in the rear yard shed.').traces).toEqual([]));
  it('two firms measuring the same room is never enough by itself', () => expect(said('size', '12.8m', 'approx 12.8m', 2).verdict).not.toBe('one-draft'));
  it('identical item names count, but never settle it alone', () => {
    const l = ['Strip and re-felt garage roof', 'Rebed loose ridge tiles', 'Clear moss from valley', 'Fit bird guard to eaves', 'Seal flue collar'].map((name, i) => ({ no: i + 1, name, qty: 1, unitPrice: 100 + i * 37, amount: 100 + i * 37 }));
    const r = pair({ request: 'Garage roof repairs', oddities: [], sheets: [{ ...sheet('A', []), lines: l }, { ...sheet('B', []), lines: l.map((x, i) => ({ ...x, unitPrice: [140, 122, 201, 260, 199][i], amount: [140, 122, 201, 260, 199][i] })) }] }, 'A', 'B');
    expect(r.traces.map((t) => t.kind)).toEqual(['wording']); expect(r.verdict).toBe('odd');
  });
  it('a proposed misspelling that is not on the paper is ignored', () => {
    const c = clone(samples.en); c.oddities.push({ written: 'cieling', meant: 'ceiling' });
    expect(JSON.stringify(compareCase(c))).not.toContain('cieling');
    expect(printed('the hinges', 'hinge')).toBe(false);
  });
});
