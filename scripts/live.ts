// Sends the test pages to a deployed copy and checks what comes back. Usage: tsx scripts/live.ts https://<deployment>
import { createHash, randomUUID } from 'node:crypto';
import { readFileSync } from 'node:fs';
import { compareCase, type Sheet } from '../src/lib/engine';
const base = process.argv[2].replace(/\/$/, '');
const truth = JSON.parse(readFileSync('tests/live/truth.json', 'utf8')) as Record<'zh' | 'en', Record<string, { head: string; lines: [number, string, number, number][]; notes: string[]; total: number }>>;
let bad = 0;
const ok = (yes: boolean, what: string, more = '') => { if (!yes) bad++; console.log(`${yes ? 'ok  ' : 'FAIL'} ${what}${more ? `  ${more}` : ''}`); };
const post = async (path: string, body: BodyInit, type = 'application/json', extra: Record<string, string> = {}) => { const t0 = Date.now(); const r = await fetch(base + path, { method: 'POST', headers: { 'content-type': type, origin: base, ...extra }, body }); return { status: r.status, ms: Date.now() - t0, body: await r.json().catch(() => null) }; };
/** Full or half width, spacing and punctuation marks don't count as misreadings. Characters do. */
const same = (s = '') => s.normalize('NFKC').replace(/[^\p{L}\p{N}]/gu, '');
const hex = (s: string) => createHash('sha256').update(s).digest('hex');

async function photos() {
  const sheets = await Promise.all(Object.entries(truth.zh).map(async ([k, q]) => {
    const r = await post('/api/read', readFileSync(`tests/live/zh-${k}.jpg`), 'image/jpeg');
    const s = r.body?.sheet as Sheet | undefined; if (!s) { ok(false, `photo ${k}`, JSON.stringify(r)); return null; }
    const cells = q.lines.flatMap(([no, name, n, p], i) => { const l = s.lines[i]; return [l?.no === no, same(l?.name) === same(name), l?.qty === n, l?.unitPrice === p]; });
    ok(cells.every(Boolean), `photo ${k}: ${cells.filter(Boolean).length} of ${cells.length} cells`, `${r.ms} ms`);
    ok(q.notes.every((n) => same(s.notes.join('')).includes(same(n))), `photo ${k}: notes word for word`, s.notes.join(' / ')); ok((s.total ?? s.subtotal) === q.total, `photo ${k}: total`);
    return { ...s, id: k };
  }));
  if (sheets.some((s) => !s)) return;
  const r = await post('/api/clerk', JSON.stringify({ request: '辦公室燈具更新，舊燈 6 盞拆除，新裝平板燈 12 盞，加 2 迴，換總開關箱。', sheets }));
  ok(r.status === 200, 'clerk answered', `${r.ms} ms`);
  const c = compareCase({ request: '辦公室燈具更新，舊燈 6 盞拆除，新裝平板燈 12 盞，加 2 迴，換總開關箱。', sheets: sheets as Sheet[], ...r.body });
  for (const p of c.pairs) console.log(`     ${p.a}${p.b} ${p.verdict} ${p.points} ${p.traces.map((t) => t.kind).join(', ')}`);
  const ac = c.pairs.find((p) => p.a === 'A' && p.b === 'C')!;
  ok(ac.verdict === 'one-draft' && c.top === ac, 'A and C come out on top'); ok(ac.traces.some((t) => t.kind === 'ratio' && Math.abs(t.ratio - 1.12) < 1e-6), 'the multiplier is 1.12'); ok(ac.traces.some((t) => t.kind === 'typo'), 'the slip was found');
  ok(c.pairs.filter((p) => p !== ac).every((p) => p.verdict !== 'one-draft'), 'B is left alone');
}
async function refusals() {
  const all = await Promise.all([post('/api/read', 'x'.repeat(50), 'image/jpeg'), post('/api/read', '{"text":"short"}'), post('/api/clerk', '{"sheets":[{}]}'), post('/api/marks', '{"ask":"seen","marks":["hingers"]}'), post('/api/marks', 'nonsense'), post('/api/marks', JSON.stringify({ ask: 'take-back', key: 'short' }))]);
  ok(all.every((r) => r.status === 422), 'bad input is refused', all.map((r) => r.status).join(' '));
}
async function memory() {
  const demo = await post('/api/marks', JSON.stringify({ ask: 'seen', marks: [hex('t:hingers>hinges')], demo: true }));
  ok(demo.status === 200 && demo.body.cases === 2 && demo.body.heads === 3, 'the example has earlier cases', `${JSON.stringify(demo.body)} ${demo.ms} ms`);
  const mark = hex(`t:${randomUUID()}`), heads = [hex(`h:${randomUUID()}`), hex(`h:${randomUUID()}`)], key = hex(randomUUID());
  const look = async (more: object = {}) => (await post('/api/marks', JSON.stringify({ ask: 'seen', marks: [mark], demo: false, ...more }))).body;
  const before = await look(), left = await post('/api/marks', JSON.stringify({ ask: 'leave', marks: [mark], heads, key }), 'application/json', { 'x-forwarded-for': '198.51.100.7' }), after = await look(), self = await look({ mine: [key] }), named = await look({ heads });
  const back = await post('/api/marks', JSON.stringify({ ask: 'take-back', key })), gone = await look();
  ok(before.cases === 0 && left.body?.kept === 2 && after.cases === 1 && !('heads' in after), 'a mark left by one buyer is seen by the next', JSON.stringify([before, left.body, after])); ok(self.cases === 0, 'your own case doesn\u2019t count as an earlier one'); ok(JSON.stringify(named) === JSON.stringify(after), 'naming a company doesn\u2019t change the answer'); ok(back.body?.removed === 2 && gone.cases === 0, 'taking it back removes it');
}
async function pages() {
  for (const p of ['/', '/evidence', '/favicon.svg', '/pdfjs/cmaps/UniCNS-UTF16-H.bcmap', '/pdfjs/wasm/jbig2.wasm', '/pdfjs/standard_fonts/FoxitFixed.pfb']) { const r = await fetch(base + p); ok(r.ok, `page ${p}`, `${r.status} ${(await r.arrayBuffer()).byteLength} B`); }
  const html = await (await fetch(base + '/')).text(); ok(/Three companies\./.test(html) && /Neverwas Studio Ltd/.test(html), 'the front page can be read without JavaScript');
}
await Promise.all([pages(), refusals(), memory(), photos()].map((p) => p.catch((e) => ok(false, 'crashed', String(e)))));
console.log(bad ? `${bad} failed` : 'all good'); process.exit(bad ? 1 : 0);
