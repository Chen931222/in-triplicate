// Lists the Chinese characters in headings that the display font can't draw. Usage: tsx scripts/glyphs.ts
import { readFileSync } from 'node:fs';
import { ui } from '../src/lib/ui/copy';
import { story } from '../src/routes/evidence/story';
const css = readFileSync('node_modules/@fontsource/dela-gothic-one/400.css', 'utf8');
const has = [...css.matchAll(/unicode-range:\s*([^;]+);/g)].flatMap((m) => m[1].split(',').map((r) => { const [a, b] = r.trim().replace(/^U\+/i, '').split('-'); return [parseInt(a, 16), parseInt(b ?? a, 16)]; }));
const z = ui.zh, s = story.zh;
const heads = [z.title, z.h1a, z.h1b, z.share('A', 'C', 3), z.weak('A', 'C', 2), z.none('A', 'C'), z.allKnown('A', 'C'), z.foolH, z.checkH, z.mineH, z.howH, s.h1, s.meansH, ...s.runs.map((r) => r[0])];
let bad = 0;
for (const h of heads) { const miss = [...h].filter((c) => !has.some(([a, b]) => c.codePointAt(0)! >= a && c.codePointAt(0)! <= b)); if (miss.length) { bad++; console.log(h, '->', miss.join('')); } }
console.log(bad ? `${bad} headings need other words` : 'every heading can be drawn');
