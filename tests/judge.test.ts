import { describe, expect, it } from 'vitest';
import { compareCase, type Case, type Sheet } from '../src/lib/engine';
import { judge } from '../src/lib/judge';
import { samples } from '../src/lib/samples';
import { tableRows } from '../src/lib/server/tidy';

const sheet = (id: string, rows: [string, number, number][], notes: string[] = []): Sheet => ({ id, letterhead: `Firm ${id}`, notes, lines: rows.map(([name, qty, unitPrice]) => ({ no: null, name, qty, unitPrice, amount: Math.round(qty * unitPrice * 100) / 100 })) });
// three roofers on one roof; two of them quote with the same software
const roof = (request: string): Case => ({ request, oddities: [], details: [{ what: 'metal roofing', in100: 20, quotes: { B: 'Metal roofing', C: 'Metal roofing' } }], sheets: [
  sheet('A', [['New roof, all in', 8, 700], ['Redeck', 29, 115]]),
  sheet('B', [['Tear off, haul and dispose of comp. shingles - Laminated', 7.68, 77.23], ['Metal roofing', 8, 752.94], ['Hip / Ridge cap - metal roofing', 33, 7.37]]),
  sheet('C', [['Tear off, haul and dispose of comp. shingles - Laminated', 7.68, 76.72], ['Metal roofing', 8, 832], ['Hip / Ridge cap - metal roofing', 33, 7.9]])
] });

describe('what the page says on top of the rules', () => {
  it('leaves the verdict alone when there is a request', () => { for (const c of [samples.en, samples.zh, roof('Please quote for a new metal roof.')]) expect(judge(c)).toEqual(compareCase(c)); });
  it('claims nothing about the request when it never saw one', () => {
    const p = judge(roof('')).pairs.find((x) => x.a === 'B' && x.b === 'C')!;
    expect(p.traces.some((t) => ['quantity', 'unasked', 'detail', 'omission'].includes(t.kind))).toBe(false);
    expect(p.verdict).not.toBe('one-draft');
  });
  it('counts a shared fax number once', () => {
    const c: Case = { request: 'Two air conditioners', oddities: [], sheets: [sheet('A', [['x', 1, 10]], ['傳真：(02)5550-3318']), sheet('B', [['y', 1, 20]], ['傳真：(02)5550-3318'])] };
    const p = judge(c).pairs[0]; expect(p.traces.map((t) => t.kind)).toEqual(['contact']); expect(p.verdict).toBe('one-draft');
  });
});

describe('rows of the table', () => {
  const two = [sheet('A', [['a', 1, 1], ['b', 1, 1]]), sheet('B', [['c', 1, 1]])];
  it('puts lines with one name in one row', () => expect(tableRows({ A: { 0: 'Sink', 1: 'sink ' }, B: { 0: 'Sink' } }, two)).toEqual([{ item: 'Sink', lines: { A: [0, 1], B: [0] } }]));
  it('gives nothing when lines were left out', () => expect(tableRows({ A: { 0: 'Sink' } }, two)).toEqual([]));
});

describe('the second look', () => {
  const kit = (id: string, mix: string) => sheet(id, [['Projector', 1, 100], ['Screen', 1, 50], [mix, 1, 30]]);
  const c: Case = { request: 'Projector, screen and speakers', oddities: [], sheets: [kit('A', 'CA-W6T wall speaker'), kit('B', 'Powered speakers, Brolga'), kit('C', 'CA-W6T speakers')],
    groups: [{ item: 'projector', asked: true, lines: { A: [0], B: [0], C: [0] } }, { item: 'screen', asked: true, lines: { A: [1], B: [1], C: [1] } }, { item: 'powered speakers', asked: true, lines: { B: [2] } }, { item: 'wall speakers', asked: false, lines: { A: [2], C: [2] } }] };
  const ac = (r: ReturnType<typeof judge>) => r.pairs.find((p) => p.a + p.b === 'AC')!.traces.map((t) => t.kind);
  it('drops “both leave it out” and “only these two” when another make is the same job', () => {
    expect(ac(judge(c))).toEqual(expect.arrayContaining(['omission', 'unasked']));
    const seen = ac(judge({ ...c, table: [{ item: 'projector', asked: true, lines: { A: [0], B: [0], C: [0] } }, { item: 'screen', asked: true, lines: { A: [1], B: [1], C: [1] } }, { item: 'speakers', asked: true, lines: { A: [2], B: [2], C: [2] } }] }));
    expect(seen).not.toContain('omission'); expect(seen).not.toContain('unasked');
  });
  it('keeps them when the table agrees', () => expect(ac(judge({ ...c, table: c.groups }))).toEqual(ac(judge(c))));
});
