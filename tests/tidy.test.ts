import { describe, expect, it } from 'vitest';
import type { Line, Sheet } from '../src/lib/engine';
import { firstJson } from '../src/lib/server/model';
import { relabel, soundNumbers, tidy } from '../src/lib/server/tidy';
import { cost, jobs, times } from '../src/lib/ui/jobs';

const L = (name: string, qty: number | null, unitPrice: number | null, amount: number | null, no: number | null = null): Line => ({ no, name, qty, unitPrice, amount });
const S = (id: string, lines: Line[], notes: string[] = []): Sheet => ({ id, letterhead: id, lines, notes });
const never = () => null;

describe('what the reader answers', () => {
  it('survives a tab copied off the paper', () => expect(firstJson('{"notes":["Accepted by: ____\tDate: ____"]}')).toEqual({ notes: ['Accepted by: ____\tDate: ____'] }));
  it('survives a line break inside a name, and chatter around the answer', () => expect(firstJson('Here:\n```json\n{\n "name": "Tear off\nLaminated \\"x\\""\n}\n```')).toEqual({ name: 'Tear off\nLaminated "x"' }));
  it('still refuses an answer that stops half way', () => expect(() => firstJson('{"lines":[{"name":"a"')).toThrow('json cut short'));
});

describe('tidying a sheet', () => {
  it('drops a quantity column that was read as line numbers', () => expect(soundNumbers([L('a', 1, 1, 1, 1), L('b', 1, 1, 1, 1), L('c', 1, 1, 1, 1), L('d', 4, 1, 4, 4)]).every((l) => l.no === null)).toBe(true));
  it('keeps real numbers, even with one skipped or doubled', () => {
    const n = [1, 2, 3, 5, 6].map((x) => L('x', 2, 1, 2, x)); expect(soundNumbers(n)).toEqual(n);
    const d = [1, 2, 3, 3, 4].map((x) => L('x', 2, 1, 2, x)); expect(soundNumbers(d)).toEqual(d);
  });
  it('turns headings into remarks and keeps every price', () => {
    const s = tidy(S('A', [L('Plumbing', null, null, null), L('Tap', null, null, 90), L('Pipe', 3, 5, 15)]));
    expect(s.lines.map((l) => l.name)).toEqual(['Tap', 'Pipe']); expect(s.lines[0].unitPrice).toBe(90); expect(s.notes).toEqual(['Plumbing']);
  });
  it('keeps the fax number, once, and no row of zeros', () => expect(tidy(S('A', [L('x', 1, 2, 2)], ['Tel 02-5550-3316']), ['(02)5550-3316', '(02)5550-3318', '00000000']).notes).toEqual(['Tel 02-5550-3316', '(02)5550-3318']));
  it('gives the clerk letters that match, and takes them back', () => {
    const r = relabel([S('B', []), S('C', [])]); expect(r.shown.map((s) => s.id)).toEqual(['A', 'B']); expect(r.back({ A: 1, B: 2, C: 3 })).toEqual({ B: 1, C: 2 });
  });
});

describe('the side-by-side table', () => {
  const a = S('A', [L('Take out old worktop', 1, 120, 120), L('Supply and fit laminate', 1, 466, 466), L('Two sockets', 1, 260, 260)]);
  const b = S('B', [L('Worktop and fitting', 1, 529, 529), L('Socket', 2, 92, 184), L('Circuit', 1, 295, 295)]);
  const g = [{ item: 'worktop', asked: true, lines: { A: [0, 1], B: [0] } }, { item: 'sockets', asked: true, lines: { A: [2], B: [1, 2] } }];
  it('compares a job whole when firms cut it up differently', () => {
    const r = jobs([a, b], g, never, ['A', 'B']);
    expect(r.map((x) => x.name)).toEqual(['worktop', 'sockets']);
    expect([cost(a, r[0].on.A), cost(b, r[0].on.B), cost(b, r[1].on.B)]).toEqual([586, 529, 479]);
    expect(times(a, b, r[1])!.toFixed(2)).toBe('1.84');
  });
  it('loses no line and uses none twice', () => {
    const twice = [...g, { item: 'again', asked: false, lines: { A: [2, 9], B: [1] } }];
    const all = jobs([a, b], twice, never, ['B', 'A']).flatMap((x) => Object.entries(x.on).flatMap(([id, l]) => l.map((i) => id + i))).sort();
    expect(all).toEqual(['A0', 'A1', 'A2', 'B0', 'B1', 'B2']);
  });
  it('does not divide a price per hour by a lump sum', () => {
    const x = S('A', [L('Labour', 16, 95, 1520)]), y = S('B', [L('Labour', 1, 1800, 1800)]);
    expect(times(x, y, jobs([x, y], [{ item: 'labour', asked: false, lines: { A: [0], B: [0] } }], never, ['A', 'B'])[0])!.toFixed(2)).toBe('1.18');
  });
});
