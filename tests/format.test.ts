import { describe, expect, it } from 'vitest';
import { existsSync, readFileSync } from 'node:fs';
import { compareCase, type Line } from '../src/lib/engine';
import { samples } from '../src/lib/samples';
import { around, linedUp } from '../src/lib/ui/format';
const list = (...v: number[]): Line[] => v.map((unitPrice) => ({ no: null, name: 'x', qty: 1, unitPrice, amount: unitPrice })), each = (n: number) => Array.from({ length: n }, (_, i) => ({ a: i, b: i }));
describe('reading a price rule', () => {
  it('a rounded copy still lands', () => expect(linedUp(list(1150, 145, 41.5), list(1370, 175, 49.39), each(3), 1.19)).toEqual({ n: 3, of: 3 }));
  it('the wrong multiplier does not', () => { expect(linedUp(list(1150, 145), list(1370, 175), each(2), 1)).toEqual({ n: 0, of: 2 }); expect(linedUp(list(0), list(0), each(1), 1)).toEqual({ n: 0, of: 0 }); });
  it('the example starts at none and ends at every line', () => { for (const c of [samples.en, samples.zh]) { const p = compareCase(c).top!, [a, b] = [p.a, p.b].map((id) => c.sheets.find((s) => s.id === id)!.lines); expect([1, 1.15].map((k) => linedUp(a, b, p.rows, k).n)).toEqual([0, p.rows.length]); } });
  it('gives the number the finding gives, in every exam case', () => {
    let seen = 0;
    for (const f of [1, 2, 3].map((n) => `bench/set-${n}/cases.json`).filter(existsSync)) for (const c of JSON.parse(readFileSync(f, 'utf8'))) {
      const sheets = c.sheets.map((s: any) => ({ ...s, notes: s.notes ?? [] }));
      for (const p of compareCase({ request: c.request, sheets, oddities: [] }).pairs) for (const t of p.traces) if (t.kind === 'ratio') {
        const [a, b] = [p.a, p.b].map((id) => sheets.find((s: any) => s.id === id).lines); seen++; expect({ id: c.id, ...linedUp(a, b, p.rows, t.ratio) }).toEqual({ id: c.id, n: t.rows.length, of: t.of });
      }
    }
    expect(seen).toBeGreaterThan(10);
  });
  it('finds a number however it is spaced', () => expect(around({ id: 'B', letterhead: '', lines: [], notes: ['傳真：(02)5550-3318 夜間可留言'] }, '0255503318')).toEqual(['傳真：', '(02)5550-3318', ' 夜間可留言']));
});
