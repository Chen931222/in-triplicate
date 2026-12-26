import type { Detail, FileInfo, Group, Oddity, Sheet } from '../engine';
import { rows, worthReading, type Item } from './pages';
export type Trouble = 'big' | 'type' | 'busy' | 'fail' | 'odd' | 'off';
export class IntakeError extends Error { constructor(public why: Trouble) { super(why); } }
/** How far into a long file to look, and how many pages of a scan to try before giving up. */
const MAX = 15 * 1024 * 1024, EDGE = 1800, FAR = 20, SCANS = 4;

async function shrink(src: CanvasImageSource, w: number, h: number): Promise<Blob> {
  const k = Math.min(1, EDGE / Math.max(w, h)), c = document.createElement('canvas');
  c.width = Math.max(1, Math.round(w * k)); c.height = Math.max(1, Math.round(h * k));
  const g = c.getContext('2d')!; g.fillStyle = '#fff'; g.fillRect(0, 0, c.width, c.height); g.drawImage(src, 0, 0, c.width, c.height);
  return new Promise((ok, no) => c.toBlob((b) => (b ? ok(b) : no(new IntakeError('fail'))), 'image/jpeg', 0.86));
}
const stamp = (d: unknown) => { const m = String(d ?? '').match(/^D:(\d{4})(\d\d)(\d\d)(\d\d)(\d\d)(\d\d)?/); return m ? `${m[1]}-${m[2]}-${m[3]}T${m[4]}:${m[5]}:${m[6] ?? '00'}` : undefined; };

type Opened = { text: string; file: FileInfo } | { scans: Blob[]; file: FileInfo };
async function openPdf(f: File): Promise<Opened> {
  const pdfjs = await import('pdfjs-dist');
  const worker = await import('pdfjs-dist/build/pdf.worker.min.mjs?url');
  pdfjs.GlobalWorkerOptions.workerSrc = worker.default;
  const task = pdfjs.getDocument({ data: new Uint8Array(await f.arrayBuffer()), cMapUrl: '/pdfjs/cmaps/', cMapPacked: true, standardFontDataUrl: '/pdfjs/standard_fonts/', wasmUrl: '/pdfjs/wasm/' });
  const doc = await task.promise;
  try {
    const info = ((await doc.getMetadata().catch(() => null))?.info ?? {}) as Record<string, unknown>;
    const file: FileInfo = { author: String(info.Author ?? '').trim() || undefined, creator: String(info.Creator ?? '').trim() || undefined, created: stamp(info.CreationDate) };
    const pages: string[][] = [];
    for (let i = 1; i <= Math.min(FAR, doc.numPages); i++) pages.push(rows((await (await doc.getPage(i)).getTextContent()).items as Item[]));
    const text = worthReading(pages);
    if (text.replace(/\s/g, '').length >= 60 && !/\uFFFD/.test(text)) return { text, file };
    const scans: Blob[] = [];
    for (let i = 1; i <= Math.min(SCANS, doc.numPages); i++) {
      const page = await doc.getPage(i), v = page.getViewport({ scale: 1 }), view = page.getViewport({ scale: EDGE / Math.max(v.width, v.height) });
      const c = document.createElement('canvas'); c.width = view.width; c.height = view.height;
      await page.render({ canvas: c, viewport: view }).promise;
      scans.push(await shrink(c, c.width, c.height));
    }
    return { scans, file };
  } finally { void task.destroy(); }
}

async function post<T>(url: string, body: BodyInit, type: string): Promise<T> {
  let r: Response;
  try { r = await fetch(url, { method: 'POST', body, headers: { 'content-type': type }, signal: AbortSignal.timeout(58_000) }); } catch { throw new IntakeError('off'); }
  if (r.ok) return (await r.json()) as T;
  throw new IntakeError(r.status === 429 ? 'busy' : r.status === 422 || r.status === 413 ? 'fail' : r.status === 502 || r.status === 504 ? 'odd' : 'off');
}
const read = (body: Blob | string) => (typeof body === 'string' ? post<{ sheet: Sheet }>('/api/read', JSON.stringify({ text: body }), 'application/json') : post<{ sheet: Sheet }>('/api/read', body, 'image/jpeg'));
export async function readFile(f: File, id: string): Promise<Sheet> {
  if (f.size > MAX) throw new IntakeError('big');
  if (f.type === 'application/pdf' || /\.pdf$/i.test(f.name)) {
    let got: Opened;
    try { got = await openPdf(f); } catch (e) { throw e instanceof IntakeError ? e : new IntakeError('fail'); }
    if ('text' in got) return { ...(await read(got.text)).sheet, id, file: got.file };
    // The first page of a scan is often only a cover: turn the page until there are prices.
    for (const [i, scan] of got.scans.entries()) {
      try { return { ...(await read(scan)).sheet, id, file: got.file }; } catch (e) { if (!(e instanceof IntakeError && e.why === 'fail') || i === got.scans.length - 1) throw e; }
    }
    throw new IntakeError('fail');
  }
  let b: ImageBitmap;
  try { b = await createImageBitmap(f, { imageOrientation: 'from-image' }); } catch { throw new IntakeError('type'); }
  const photo = await shrink(b, b.width, b.height); b.close();
  return { ...(await read(photo)).sheet, id };
}
export const askClerk = (request: string, sheets: Sheet[]) => post<{ oddities: Oddity[]; groups: Group[]; details: Detail[]; table?: Group[] }>('/api/clerk', JSON.stringify({ request, sheets: sheets.map((s) => ({ id: s.id, notes: s.notes, lines: s.lines.map(({ name, qty, unit }) => ({ name, qty, unit })) })) }), 'application/json');
