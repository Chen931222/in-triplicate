// Practice only: how the weights behave on the two used-up sets. Never run on a set that is still blind.
import { readFileSync } from 'node:fs';
import { compareCase, W } from '../src/lib/engine';
const sets = [1, 2].map((s) => ({ C: JSON.parse(readFileSync(`bench/set-${s}/cases.json`, 'utf8')), N: JSON.parse(readFileSync(`bench/results/practice-${s}-clerk.json`, 'utf8')) }));
const key = (p: string[]) => [...p].sort().join('');
const run = () => sets.map(({ C, N }) => { let hit = 0, bad = 0; for (const c of C) { const T = c.truth.shared.map(key), f = compareCase({ request: c.request, sheets: c.sheets.map((x: object) => ({ notes: [], ...x })), ...N[c.id] }).pairs.filter((p) => p.verdict === 'one-draft').map((p) => key([p.a, p.b])); if (T.length) hit += +T.some((t: string) => f.includes(t)); else bad += +(f.length > 0); } return `${hit}/${bad}`; });
console.log('as is', run().join('  '));
const base = { ...W };
for (const [k, vs] of Object.entries({ top: [2.5, 3.5, 4], single: [3, 4], rare: [1.5, 2.5], some: [0.5, 1.5], few: [0, 1], line: [0, 1], all: [0, 1], size: [0.5, 1.5], sizes: [1, 3], detailCap: [3, 5], wording: [2, 3], blindWording: [1, 2.5], author: [3] }) as [keyof typeof W, number[]][])
  for (const v of vs) { Object.assign(W, base); W[k] = v; console.log(k, v, run().join('  ')); }
