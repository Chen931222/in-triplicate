import { readFileSync } from 'node:fs';
const [cases, notes] = process.argv.slice(2);
const C = JSON.parse(readFileSync(cases, 'utf8')), N = JSON.parse(readFileSync(notes, 'utf8'));
for (const t of [true, false]) for (const c of C) {
  const T = c.truth.shared.map((p: string[]) => [...p].sort().join('')); if (!!T.length !== t) continue;
  console.log(`${t ? 'S' : 'I'} ${c.id.slice(-2)} ${T} ` + N[c.id].details.filter((d: { quotes: object }) => Object.keys(d.quotes).length > 1).map((d: { in100: number; quotes: Record<string, string> }) => `${d.in100}{${Object.entries(d.quotes).map(([k, v]) => `${k}:${v.slice(0, 24)}`).join('=')}}`).join(' '));
}
