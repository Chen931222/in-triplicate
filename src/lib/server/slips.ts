import { isCjk } from '../engine/text';
import type { Oddity } from '../engine/types';

/** Where two spellings of the same length differ, if that is exactly one character. */
const oneOff = (q: Oddity) => {
  const w = [...q.written], m = [...q.meant];
  if (w.length !== m.length) return null;
  const at = w.flatMap((c, i) => (c === m[i] ? [] : [i]));
  return at.length === 1 ? { w, m, i: at[0] } : null;
};
/**
 * The model is asked for the misspelled word but sometimes quotes the phrase around it, and a different phrase from each quote:
 * 保故期 from one, 保故一年 from the other. Cut back to the part they share, 保故, or the same slip never meets itself.
 */
export function trimSlips(list: Oddity[]): Oddity[] {
  const out = list.flatMap((q): Oddity[] => {
    if (!isCjk(q.written)) {
      const w = q.written.split(/\s+/), m = q.meant.split(/\s+/);
      return w.length > 1 && w.length === m.length ? w.flatMap((x, i) => (x === m[i] ? [] : [{ written: x, meant: m[i] }])) : [q];
    }
    const a = oneOff(q); if (!a) return [q];
    let best: Oddity | null = null, size = Infinity;
    for (const o of list) {
      const b = o === q ? null : oneOff(o); if (!b || a.w[a.i] !== b.w[b.i] || a.m[a.i] !== b.m[b.i]) continue;
      let l = 0, r = 0;
      while (a.i - l > 0 && b.i - l > 0 && a.w[a.i - l - 1] === b.w[b.i - l - 1]) l++;
      while (a.i + r + 1 < a.w.length && b.i + r + 1 < b.w.length && a.w[a.i + r + 1] === b.w[b.i + r + 1]) r++;
      if (l + r > 0 && l + r + 1 < size) { size = l + r + 1; best = { written: a.w.slice(a.i - l, a.i + r + 1).join(''), meant: a.m.slice(a.i - l, a.i + r + 1).join('') }; }
    }
    return [best ?? q];
  });
  return out.filter((q, i) => out.findIndex((o) => o.written === q.written) === i);
}
