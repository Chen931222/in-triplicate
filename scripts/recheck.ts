// The page's second look on top of the frozen rules, over an exam that is already used up. Not a new exam: the answers were known.
// Usage: tsx scripts/recheck.ts <set number>
import { existsSync, readFileSync, writeFileSync } from 'node:fs';
import { compareCase, type CaseResult, type Group } from '../src/lib/engine';
import { judge, type Shown } from '../src/lib/judge';
import { layTable } from '../src/lib/server/model';
const n = process.argv[2], C = JSON.parse(readFileSync(`bench/set-${n}/cases.json`, 'utf8')), N = JSON.parse(readFileSync(`bench/results/${n === '3' ? 'blind' : 'practice'}-${n}-clerk.json`, 'utf8')), file = `bench/results/recheck-${n}-tables.json`;
const T: Record<string, Group[]> = existsSync(file) ? JSON.parse(readFileSync(file, 'utf8')) : {};
const of = (c: Shown & { id: string }) => ({ request: c.request, sheets: c.sheets.map((s) => ({ ...s, notes: s.notes ?? [] })), ...N[c.id] });
const todo = C.filter((c: { id: string }) => !T[c.id]), until = Date.now() + 70_000;
await Promise.all(Array.from({ length: 12 }, async () => { for (let c = todo.shift(); c && Date.now() < until; c = todo.shift()) { const { table } = await layTable(c.request, of(c).sheets); if (table.length) T[c.id] = table; } }));
writeFileSync(file, JSON.stringify(T, null, 1));
const key = (p: string[]) => [...p].sort().join(''), flags = (r: CaseResult) => r.pairs.filter((p) => p.verdict === 'one-draft').map((p) => key([p.a, p.b]));
const tally = (f: (c: Shown & { id: string }) => CaseResult) => { let caught = 0, wrong = 0; const who: string[] = []; for (const c of C) { const t = c.truth.shared.map(key), g = flags(f(c)); if (t.length) { if (t.some((x: string) => g.includes(x))) { caught++; who.push(c.id); } } else if (g.length) { wrong++; who.push('!' + c.id); } } return { caught, wrong, who }; };
const a = tally((c) => compareCase(of(c))), b = tally((c) => judge({ ...of(c), table: T[c.id] }));
console.log(`set ${n}, tables for ${Object.keys(T).length} of ${C.length}`); console.log('rules alone  caught', a.caught, 'wrong', a.wrong); console.log('second look  caught', b.caught, 'wrong', b.wrong, '| changed:', a.who.filter((x) => !b.who.includes(x)).join(' ') || 'none');
