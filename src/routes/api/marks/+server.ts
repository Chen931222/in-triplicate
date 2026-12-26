import { json, type RequestHandler } from '@sveltejs/kit';
import { plantDemo, rpc, scramble, takeQuota, visitor } from '../../../lib/server/store';

const HEX = /^[0-9a-f]{64}$/;
const hexes = (v: unknown, max: number) => (Array.isArray(v) && v.length > 0 && v.length <= max && v.every((x) => typeof x === 'string' && HEX.test(x)) ? (v as string[]).map(scramble) : null);
const down = (e: unknown) => { console.error('marks', (e as Error).message); return json({ error: 'offline' }, { status: 503 }); };

let planted = false; // the invented cases need putting in once, not on every odd question

/** { ask: 'seen', marks, mine, demo } or { ask: 'leave' , marks, heads, key } or { ask: 'take-back', key }. Everything arrives already hashed. */
export const POST: RequestHandler = async ({ request, getClientAddress }) => {
  const b = await request.json().catch(() => null);
  try {
    if (b?.ask === 'take-back') { const k = hexes([b.key], 1); return k ? json({ removed: await rpc('marks_take_back', { p_key: k[0] }) }) : json({ error: 'bad key' }, { status: 422 }); }
    const marks = hexes(b?.marks, 12);
    if (!marks) return json({ error: 'bad request' }, { status: 422 });
    if (b.ask === 'seen') {
      // Company names are never part of this question: an answer that changed with them would tell a stranger which companies are in the table.
      const demo = b.demo === true, mine = Array.isArray(b.mine) && b.mine.length ? hexes(b.mine, 8) : [];
      if (!mine) return json({ error: 'bad key' }, { status: 422 });
      if (!demo && !(await takeQuota('seen', visitor(request, getClientAddress)))) return json({ error: 'limit' }, { status: 429 });
      const look = () => rpc<{ cases: number; heads: number }>('marks_met', { p_marks: marks, p_mine: mine, p_demo: demo });
      let seen = await look();
      if (demo && seen.cases === 0 && !planted) { await plantDemo(); planted = true; seen = await look(); }
      return json(seen);
    }
    if (b.ask === 'leave') {
      const key = hexes([b.key], 1), heads = hexes(b.heads, 4);
      if (!key || !heads) return json({ error: 'bad key' }, { status: 422 });
      if (!(await takeQuota('leave', visitor(request, getClientAddress)))) return json({ error: 'limit' }, { status: 429 });
      return json({ kept: await rpc('marks_leave', { p_key: key[0], p_marks: marks, p_heads: heads }) });
    }
    return json({ error: 'bad request' }, { status: 422 });
  } catch (e) { return down(e); }
};
