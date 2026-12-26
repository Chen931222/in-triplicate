import { json, type RequestHandler } from '@sveltejs/kit';
import { clerk, toSheet } from '../../../lib/server/model';
import { takeQuota, visitor } from '../../../lib/server/store';

export const POST: RequestHandler = async ({ request, getClientAddress }) => {
  const body = await request.json().catch(() => null);
  if (!Array.isArray(body?.sheets) || body.sheets.length < 2 || body.sheets.length > 4) return json({ error: 'two to four quotes' }, { status: 422 });
  const sheets = body.sheets.map((s: { id?: unknown }) => toSheet(s, /^[A-D]$/.test(String(s?.id)) ? String(s.id) : 'A'));
  try { if (!(await takeQuota('clerk', visitor(request, getClientAddress)))) return json({ error: 'limit' }, { status: 429 }); }
  catch (e) { console.error('quota', (e as Error).message); return json({ error: 'offline' }, { status: 503 }); }
  try {
    const { usage, ...notes } = await clerk(typeof body.request === 'string' ? body.request : '', sheets);
    console.log(JSON.stringify({ at: 'clerk', ...usage }));
    return json(notes);
  } catch (e) { console.error('clerk', (e as Error).name); return json({ error: 'reader' }, { status: 502 }); }
};
