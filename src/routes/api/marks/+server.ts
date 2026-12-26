import { json, type RequestHandler } from '@sveltejs/kit';
import { plantDemo, rpc, scramble, takeQuota, visitor } from '../../../lib/server/store';

const HEX = /^[0-9a-f]{64}$/;
const hexes = (v: unknown, max: number) => (Array.isArray(v) && v.length > 0 && v.length <= max && v.every((x) => typeof x === 'string' && HEX.test(x)) ? (v as string[]).map(scramble) : null);
const down = (e: unknown) => { console.error('marks', (e as Error).message); return json({ error: 'offline' }, { status: 503 }); };

/** { ask: 'seen', marks, heads, demo } or { ask: 'leave' , marks, heads, key } or { ask: 'take-back', key }. Everything arrives already hashed. */
export const POST: RequestHandler = async ({ request, getClientAddress }) => {
  const b = await request.json().catch(() => null);
  try {
    if (b?.ask === 'take-back') { const k = hexes([b.key], 1); return k ? json({ removed: await rpc('marks_take_back', { p_key: k[0] }) }) : json({ error: 'bad key' }, { status: 422 }); }
    const marks = hexes(b?.marks, 12), heads = hexes(b?.heads, 4);
    if (!marks || !heads) return json({ error: 'bad request' }, { status: 422 });
    if (b.ask === 'seen') {
      const look = () => rpc<{ cases: number; heads: number }>('marks_seen', { p_marks: marks, p_heads: heads, p_demo: b.demo === true });
      let seen = await look();
      if (b.demo === true && seen.cases === 0) { await plantDemo(); seen = await look(); }
      return json(seen);
    }
    if (b.ask === 'leave') {
      const key = hexes([b.key], 1);
      if (!key) return json({ error: 'bad key' }, { status: 422 });
      if (!(await takeQuota('leave', visitor(request, getClientAddress)))) return json({ error: 'limit' }, { status: 429 });
      return json({ kept: await rpc('marks_leave', { p_key: key[0], p_marks: marks, p_heads: heads }) });
    }
    return json({ error: 'bad request' }, { status: 422 });
  } catch (e) { return down(e); }
};
