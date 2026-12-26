const CJK = /[\u3400-\u9fff\uf900-\ufaff]/;
export const isCjk = (s: string) => CJK.test(s);

/** Same characters, whatever the width, case, spacing or punctuation. */
export const squash = (s: string) =>
  s.normalize('NFKC').toLowerCase().replace(/[^\p{L}\p{N}%]+/gu, '');

export const words = (s: string) =>
  s.normalize('NFKC').toLowerCase().split(/[^\p{L}\p{N}%'’-]+/u).filter(Boolean);

/** Is `needle` printed in `text`? Whole words for alphabetic scripts, plain substring for CJK. */
export function printed(text: string, needle: string): boolean {
  const t = text.normalize('NFKC').toLowerCase();
  const n = needle.normalize('NFKC').toLowerCase().trim();
  if (!n) return false;
  if (isCjk(n)) return t.replace(/\s+/g, '').includes(n.replace(/\s+/g, ''));
  const esc = n.replace(/[.*+?^${}()|[\]\\]/g, '\\$&').replace(/\s+/g, '\\s+');
  return new RegExp(`(^|[^\\p{L}\\p{N}])${esc}($|[^\\p{L}\\p{N}])`, 'u').test(t);
}

function grams(s: string): Map<string, number> {
  const m = new Map<string, number>();
  const list: string[] = [];
  if (isCjk(s)) {
    const t = squash(s);
    if (t.length === 1) list.push(t);
    for (let i = 0; i < t.length - 1; i++) list.push(t.slice(i, i + 2));
  } else {
    for (const w of words(s)) {
      const p = ` ${w} `;
      for (let i = 0; i < p.length - 2; i++) list.push(p.slice(i, i + 3));
    }
  }
  for (const g of list) m.set(g, (m.get(g) ?? 0) + 1);
  return m;
}
/** 0..1, how alike two short texts are. */
export function alike(a: string, b: string): number {
  const x = grams(a), y = grams(b);
  let nx = 0, ny = 0, hit = 0;
  for (const v of x.values()) nx += v;
  for (const v of y.values()) ny += v;
  if (!nx || !ny) return 0;
  for (const [g, v] of x) hit += Math.min(v, y.get(g) ?? 0);
  return (2 * hit) / (nx + ny);
}
/** Length that treats one CJK character as roughly half a word. */
export const weight = (s: string) => (isCjk(s) ? squash(s).length / 2 : words(s).length);
