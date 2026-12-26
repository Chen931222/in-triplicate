// Runs the rules over a set of cases and writes the result. Usage: tsx scripts/bench.ts <cases.json> <result.json> <clerk notes.json>
import { createHash } from 'node:crypto';
import { existsSync, readdirSync, readFileSync, writeFileSync } from 'node:fs';
import { compareCase } from '../src/lib/engine';
import type { Sheet } from '../src/lib/engine/types';
import { clerk, type ClerkNotes } from '../src/lib/server/model';

type Blind = { id: string; lang: 'en' | 'zh'; truth: { shared: string[][] }; why: string; request: string; sheets: Sheet[] };
const [src, out, slipsFile] = process.argv.slice(2);
const cases: Blind[] = JSON.parse(readFileSync(src, 'utf8'));
const slips: Record<string, ClerkNotes> = existsSync(slipsFile) ? JSON.parse(readFileSync(slipsFile, 'utf8')) : {};
let tin = 0, tout = 0;
const todo = cases.filter((c) => !slips[c.id]);
await Promise.all(Array.from({ length: Number(process.env.AT_ONCE ?? 5) }, async () => {
  for (let c = todo.shift(); c; c = todo.shift()) { const { usage, ...notes } = await clerk(c.request, c.sheets.map((s) => ({ ...s, notes: s.notes ?? [] }))); slips[c.id] = notes; writeFileSync(slipsFile, JSON.stringify(slips, null, 1)); tin += usage.in; tout += usage.out; }
}));
writeFileSync(slipsFile, JSON.stringify(slips, null, 1));
const key = (p: string[]) => [...p].sort().join('');
const rows = cases.map((c) => {
  const r = compareCase({ request: c.request, sheets: c.sheets.map((s) => ({ ...s, notes: s.notes ?? [] })), ...slips[c.id] });
  const flagged = r.pairs.filter((p) => p.verdict === 'one-draft').map((p) => key([p.a, p.b]));
  const truth = c.truth.shared.map(key);
  return { id: c.id, lang: c.lang, truth, flagged, hit: truth.length ? truth.some((t) => flagged.includes(t)) : null, wrong: flagged.filter((f) => !truth.includes(f)),
    odd: r.pairs.filter((p) => p.verdict === 'odd').map((p) => key([p.a, p.b])), pairs: r.pairs.map((p) => ({ pair: p.a + p.b, points: p.points, traces: p.traces.map((t) => `${t.kind}:${t.points}`) })) };
});
const shared = rows.filter((r) => r.truth.length), indep = rows.filter((r) => !r.truth.length);
const rules = createHash('sha256').update(readdirSync('src/lib/engine').sort().map((f) => readFileSync(`src/lib/engine/${f}`, 'utf8')).join('\n')).digest('hex').slice(0, 12);
const summary = { ranAt: new Date().toISOString(), rules, cases: cases.length, shared: shared.length, caught: shared.filter((r) => r.hit).length, sharedOddOnly: shared.filter((r) => !r.hit && r.truth.some((t) => r.odd.includes(t))).length,
  independent: indep.length, wronglyFlagged: indep.filter((r) => r.flagged.length).length, independentOdd: indep.filter((r) => !r.flagged.length && r.odd.length).length,
  innocentThirdPartyFlagged: shared.filter((r) => r.wrong.length).length, tokens: { in: tin, out: tout } };
writeFileSync(out, JSON.stringify({ summary, rows }, null, 1));
console.log(JSON.stringify(summary, null, 1));
