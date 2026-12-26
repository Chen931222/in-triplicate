import { readFileSync } from 'node:fs';
import { compareCase } from '../src/lib/engine';
const [cases, notes, res, mode] = process.argv.slice(2);
const C = JSON.parse(readFileSync(cases, 'utf8')), N = JSON.parse(readFileSync(notes, 'utf8')), R = JSON.parse(readFileSync(res, 'utf8')).rows;
for (const r of R) {
  const c = C.find((x: { id: string }) => x.id === r.id);
  const pick = mode === 'wrong' ? r.wrong.length : mode === 'miss' ? r.truth.length && !r.hit : !r.truth.length && !r.flagged.length && r.odd.length;
  if (!pick) continue;
  const out = compareCase({ request: c.request, sheets: c.sheets.map((s: object) => ({ notes: [], ...s })), ...N[r.id] });
  console.log(`\n${r.id} ${r.lang} truth=${r.truth} ${c.why.slice(0, 200)}`);
  for (const p of out.pairs) if (p.points >= 1 && (mode !== 'miss' || r.truth.includes(p.a + p.b))) console.log(`  ${p.a}${p.b} ${p.points}`, p.traces.map((t) => { const { kind, points, ...x } = t as Record<string, unknown> & { kind: string; points: number }; delete (x as Record<string, unknown>).rows; return `${kind}:${points} ${JSON.stringify(x).replace(/"row":\{[^}]*\},?/g, '').slice(0, 230)}`; }).join('\n        '));
}
