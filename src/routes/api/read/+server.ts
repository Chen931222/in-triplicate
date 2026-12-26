import { json, type RequestHandler } from '@sveltejs/kit';
import { readSheet } from '../../../lib/server/model';
import { takeQuota, visitor } from '../../../lib/server/store';

export const POST: RequestHandler = async ({ request, getClientAddress }) => {
  const type = request.headers.get('content-type') ?? '';
  let input: { image: Uint8Array } | { text: string };
  if (type.startsWith('image/jpeg')) {
    const image = new Uint8Array(await request.arrayBuffer());
    if (image.length > 3_500_000) return json({ error: 'big' }, { status: 413 });
    if (image[0] !== 0xff || image[1] !== 0xd8) return json({ error: 'not a jpeg' }, { status: 422 });
    input = { image };
  } else {
    const body = await request.json().catch(() => null);
    if (typeof body?.text !== 'string' || body.text.trim().length < 20) return json({ error: 'empty' }, { status: 422 });
    input = { text: body.text };
  }
  try { if (!(await takeQuota('read', visitor(request, getClientAddress)))) return json({ error: 'limit' }, { status: 429 }); }
  catch (e) { console.error('quota', (e as Error).message); return json({ error: 'offline' }, { status: 503 }); }
  try {
    const { sheet, usage } = await readSheet('X', input);
    console.log(JSON.stringify({ at: 'read', ...usage, lines: sheet.lines.length }));
    // Headings without a single price are not a quote, whatever the model made of them.
    if (!sheet.lines.some((l) => l.unitPrice !== null || l.amount !== null)) return json({ error: 'nothing readable' }, { status: 422 });
    return json({ sheet });
  } catch (e) { console.error('read', (e as Error).name); return json({ error: 'reader' }, { status: (e as Error).message === 'no json' ? 422 : 502 }); }
};
