import { BedrockRuntimeClient, ConverseCommand, type ContentBlock } from '@aws-sdk/client-bedrock-runtime';
import { printed } from '../engine/text';
import { trimSlips } from './slips';
import { relabel, tableRows, tidy } from './tidy';
import type { Detail, Group, Line, Oddity, Sheet } from '../engine/types';

const region = process.env.EYES_BEDROCK_REGION ?? process.env.BEDROCK_REGION ?? process.env.AWS_REGION ?? 'ap-southeast-2';
/** One model reads pictures, another, cheaper one reasons about text. */
const EYES = process.env.EYES_BEDROCK_MODEL_ID ?? 'qwen.qwen3-vl-235b-a22b', CLERK_ID = process.env.CLERK_BEDROCK_MODEL_ID ?? 'openai.gpt-oss-120b-1:0';
let client: BedrockRuntimeClient | undefined;

export type Usage = { in: number; out: number };
async function ask(modelId: string, content: ContentBlock[], maxTokens: number, effort?: 'low' | 'medium'): Promise<{ text: string; usage: Usage; stop?: string }> {
  client ??= new BedrockRuntimeClient({ region, maxAttempts: Number(process.env.MODEL_TRIES ?? 3), retryMode: 'adaptive' });
  const r = await client.send(new ConverseCommand({ modelId, messages: [{ role: 'user', content }], inferenceConfig: { maxTokens, temperature: 0 }, ...(effort ? { additionalModelRequestFields: { reasoning_effort: effort } } : {}) }), { abortSignal: AbortSignal.timeout(50_000) });
  return { text: (r.output?.message?.content ?? []).map((c) => c.text ?? '').join(''), usage: { in: r.usage?.inputTokens ?? 0, out: r.usage?.outputTokens ?? 0 }, stop: r.stopReason };
}

/** The first complete JSON value in a reply, fences or chatter around it ignored. Tabs and line breaks copied off the paper are allowed inside its strings. */
export function firstJson(text: string): unknown {
  const start = text.search(/[[{]/);
  if (start < 0) throw new Error('no json');
  let depth = 0, str = false, esc = false, out = '';
  for (let i = start; i < text.length; i++) {
    const c = text[i];
    out += str && c < ' ' ? `\\u${c.charCodeAt(0).toString(16).padStart(4, '0')}` : c;
    if (str) { if (esc) esc = false; else if (c === '\\') esc = true; else if (c === '"') str = false; continue; }
    if (c === '"') str = true;
    else if (c === '[' || c === '{') depth++;
    else if (c === ']' || c === '}') { if (--depth === 0) return JSON.parse(out); }
  }
  throw new Error('json cut short');
}

const READ = `You are a copyist. Copy this price quote into JSON. Reply with JSON only:
{"letterhead":"name of the company that issued it, nothing else","contacts":["each phone, fax, email, web address and tax number printed for that company"],"date":"as printed or \\"\\"","lines":[{"no":number or null,"name":"","qty":number or null,"unit":"","unitPrice":number or null,"amount":number or null}],"subtotal":number or null,"tax":number or null,"total":number or null,"notes":["every other printed sentence, term or remark, one per entry"]}
Rules: copy exactly what is printed, in the language it is printed in. Keep every misspelling and wrong character; never correct anything. Copy line numbers as printed even when one is skipped or repeated; do not renumber; null when a line has no printed number, and never put a quantity there. Only something with its own quantity or price is a line; a heading is not. Use \\"\\" for a name or date that is not printed. Do not work out or repair any sum. Leave out the buyer's name and address, and long printed conditions of contract. If this is not a quote or price list, reply {"lines":[]}.`;

const num = (v: unknown): number | null => {
  if (typeof v === 'number' && Number.isFinite(v)) return v;
  if (typeof v === 'string') { const n = Number(v.replace(/[^\d.-]/g, '')); return v.replace(/\D/g, '') && Number.isFinite(n) ? n : null; }
  return null;
};
/** Now and then the model hands the form back with my own description still in it. */
const MINE = /^(name of the company that issued it.*|as printed( or.*)?)$/i;
const str = (v: unknown, max: number) => (typeof v === 'string' ? v.replace(/[\u0000-\u001f]+/g, ' ').trim().slice(0, max) : '');

export function toSheet(raw: unknown, id: string): Sheet {
  const o = (raw ?? {}) as Record<string, unknown>;
  const lines: Line[] = (Array.isArray(o.lines) ? o.lines : []).slice(0, 60).map((x) => {
    const l = (x ?? {}) as Record<string, unknown>;
    return { no: num(l.no), name: str(l.name, 160), qty: num(l.qty), unit: str(l.unit, 16), unitPrice: num(l.unitPrice), amount: num(l.amount) };
  }).filter((l) => l.name || l.unitPrice !== null || l.amount !== null);
  return {
    id, letterhead: str(o.letterhead, 120).replace(MINE, ''), date: str(o.date, 40).replace(MINE, ''), lines, subtotal: num(o.subtotal), tax: num(o.tax), total: num(o.total),
    notes: (Array.isArray(o.notes) ? o.notes : []).slice(0, 40).map((n) => str(n, 300)).filter(Boolean)
  };
}

export async function readSheet(id: string, input: { image: Uint8Array } | { text: string }): Promise<{ sheet: Sheet; usage: Usage }> {
  const content: ContentBlock[] = 'image' in input ? [{ image: { format: 'jpeg', source: { bytes: input.image } } }, { text: READ }] : [{ text: `${READ}\n\nThe quote, as text taken from its file:\n<quote>\n${input.text.slice(0, 12000)}\n</quote>` }];
  const r = await ask(EYES, content, 4000);
  const raw = firstJson(r.text), said = records(raw).contacts;
  return { sheet: tidy(toSheet(raw, id), (Array.isArray(said) ? said : []).slice(0, 12).map((c) => str(c, 120)).filter((c) => c && !/^each phone/i.test(c))), usage: r.usage };
}

const SLIPS = `Below is text copied from several price quotes. List every misspelled word or wrong character in it. Reply with JSON only: {"slips":[{"written":"exactly as it appears","meant":"the correct spelling"}]}
Rules: for Chinese, "written" is the shortest word that contains the wrong character (two to four characters). Only real mistakes: not abbreviations, brand names, company names, units, British or American variants, punctuation or odd wording. A mistake that appears several times is listed once. If there is none, reply {"slips":[]}.`;

/** Only for the table people look at. The rules never see this one. */
const TABLE = `A buyer wants to see these price quotes side by side, one row per job. Give every line of every quote the name of the row it belongs in. Reply with JSON only:
{"rows":{"A":{"0":"row name","1":"row name"},"B":{"0":"row name"}},"asked":["row names the request asks for"]}
Rules: the numbers are the ones in brackets. Every line of every quote gets a name, none is left out.
Lines share a row when they pay for the same work or for things that do the same job, however they are worded. Another make or model is still the same row: name it after what it is, not after the brand. Taking the old thing away is not the same job as supplying the new one. Rubbish removal, making good, testing and labour are jobs of their own.
When one firm prices as one line what another firm splits up (supply and fitting, sockets and their new circuit, electrics and gas), all of those lines share one row.
Row names: two to six plain words in the language of the quotes, exactly the same wording each time a row is used.`;
const SORT = `You are a filing clerk. Below are a buyer's request and the price quotes that came back. Reply with JSON only:
{"groups":[{"item":"short label","asked":true,"lines":{"A":[0],"B":[2]}}]}
Put lines that are the same piece of work or the same goods into one group, however differently they are worded or ordered. Use the line indexes shown in brackets. Every line goes into exactly one group. "asked" is true when the request asks for it, even loosely.`;

const FACTS = `Below are a buyer's request and the price quotes that came back. Reply with JSON only:
{"facts":[{"what":"short label","quotes":{"A":"exact words from quote A","B":"exact words from quote B"},"in100":number}]}
Find every fact that two or more quotes BOTH state and the request does not state, however differently they word or order it. Go through every line name, quantity and note. Same fact means the same meaning and the same value: "0.92 m" and "920mm" agree; "9U cabinet" and "12U cabinet" do not; two different remarks on one subject do not. Look especially for places and faults on the site, sizes, counts and hours, named models, colours and codes, a rate or charge, an unusual condition, an allowance, a way of splitting the work, a strange or broken sentence, and the same mistake about what the request says.
Copy the exact words, just the part that matters. "in100": picture one hundred honest firms of this trade in this country, each writing its own quote for this request without talking to anyone. How many of them would state this same fact with this same value? Ordinary terms, common materials and the obvious way to do the job: 30 to 90. A choice some firms make: 5 to 30. Something particular: 1 to 4. Never use 0.
Do not list prices of lines. At most 12 facts, the rarest first. If there are none, reply {"facts":[]}.`;

const records = (v: unknown) => (v && typeof v === 'object' && !Array.isArray(v) ? (v as Record<string, unknown>) : {});
export type ClerkNotes = { oddities: Oddity[]; groups: Group[]; details: Detail[]; table: Group[] };
const onPaper = (request: string, sheets: Sheet[]) => {
  const body = sheets.map((s) => `Quote ${s.id}\n${s.lines.map((l, i) => `[${i}] ${l.name}${l.qty !== null ? ` | ${l.qty} ${l.unit ?? ''}` : ''}`).join('\n')}\nNotes:\n${s.notes.join('\n')}`).join('\n\n');
  return `\n\n<request>\n${request.slice(0, 4000) || '(none given)'}\n</request>\n\n<quotes>\n${body.slice(0, 16000)}\n</quotes>`;
};
/** Which lines stand side by side in the table. A table that fails is an empty one: the page then falls back on the clerk's own groups. */
export async function layTable(request: string, quotes: Sheet[]): Promise<{ table: Group[]; usage: Usage }> {
  const { shown, back } = relabel(quotes);
  try {
    const r = await ask(CLERK_ID, [{ text: TABLE + onPaper(request, shown) }], 6000, 'medium'), o = records(firstJson(r.text));
    const asked = new Set((Array.isArray(o.asked) ? o.asked : []).map((v) => str(v, 80).toLowerCase()));
    return { table: tableRows(records(o.rows), shown).map((g) => ({ ...g, asked: !!request.trim() && asked.has(g.item.toLowerCase()), lines: back(g.lines) })), usage: r.usage };
  } catch (e) { console.error('table', (e as Error).name); return { table: [], usage: { in: 0, out: 0 } }; }
}
/** Paper work only: spelling, which lines are the same job, which facts recur and how common they are. It is never asked who wrote what. */
export async function clerk(request: string, quotes: Sheet[]): Promise<ClerkNotes & { usage: Usage }> {
  const { shown: sheets, back } = relabel(quotes);
  const paper = onPaper(request, sheets);
  const words = sheets.map((s) => [...s.lines.map((l) => l.name), ...s.notes].join('\n')).join('\n').slice(0, 14000);
  const [w, x, y, z] = await Promise.all([ask(EYES, [{ text: `${SLIPS}\n\n<text>\n${words}\n</text>` }], 1200), ask(CLERK_ID, [{ text: SORT + paper }], 6000, 'low'), ask(CLERK_ID, [{ text: FACTS + paper }], 8000, 'medium'), layTable(request, quotes)]);
  const open = (t: string) => { try { return records(firstJson(t)); } catch { return {} as Record<string, unknown>; } }; // the rules still run without the clerk
  const sl = open(w.text), o = open(x.text), f = open(y.text);
  const arr = (v: unknown, max: number) => (Array.isArray(v) ? v : []).slice(0, max).map(records);
  const ids = new Set(sheets.map((s) => s.id)), text = new Map(sheets.map((s) => [s.id, [...s.lines.map((l) => `${l.name} ${l.qty ?? ''} ${l.unit ?? ''}`), ...s.notes].join('\n')]));
  /** The model sometimes files a sentence under the wrong letter. The paper decides. */
  const refile = (q: Record<string, unknown>) => {
    const out: Record<string, string> = {};
    for (const [k, v] of Object.entries(q)) { const t = str(v, 240); if (!t || !ids.has(k)) continue; const id = printed(text.get(k)!, t) ? k : [...ids].find((i) => !out[i] && printed(text.get(i)!, t)) ?? k; out[id] ??= t; }
    return out;
  };
  return {
    table: z.table,
    oddities: trimSlips(arr(sl.slips, 40).map((q) => ({ written: str(q.written, 60), meant: str(q.meant, 60) })).filter((q) => q.written && q.meant && q.written !== q.meant)),
    groups: arr(o.groups, 80).map((g) => ({ item: str(g.item, 80), asked: g.asked === true, lines: back(Object.fromEntries(Object.entries(records(g.lines)).map(([k, v]) => [k, (Array.isArray(v) ? v : [v]).filter((n): n is number => Number.isInteger(n))]))) })),
    details: arr(f.facts, 12).map((d) => ({ what: str(d.what, 80), in100: typeof d.in100 === 'number' ? Math.min(100, Math.max(1, d.in100)) : 100, quotes: back(refile(records(d.quotes))) })),
    usage: { in: w.usage.in + x.usage.in + y.usage.in + z.usage.in, out: w.usage.out + x.usage.out + y.usage.out + z.usage.out }
  };
}
