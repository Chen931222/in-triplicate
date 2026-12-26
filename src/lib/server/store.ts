import { createHash, createHmac } from 'node:crypto';
import { isIPv6 } from 'node:net';
import { createClient } from '@aws-amplifygen3/backend-client-js';
import { fromNodeProviderChain } from '@aws-sdk/credential-providers';
import { squash } from '../engine/text';

type Rpc = (name: string, args: Record<string, unknown>) => PromiseLike<{ data: unknown; error: { message: string } | null }>;
let db: { rpc: Rpc } | undefined;
function client() {
  const url = process.env.AMPLIFY_BACKEND_URL;
  if (!url) throw new Error('no backend');
  return (db ??= createClient(url, { awsCredentialsProvider: fromNodeProviderChain() }) as unknown as { rpc: Rpc });
}
export async function rpc<T>(name: string, args: Record<string, unknown>): Promise<T> {
  const r = await Promise.race([client().rpc(name, args), new Promise<never>((_, no) => setTimeout(() => no(new Error('slow backend')), 12_000))]);
  if (r.error) throw new Error(r.error.message);
  return r.data as T;
}
/** Everything is scrambled with a secret before it is stored, so the table is useless on its own. */
export function scramble(s: string): string {
  const pepper = process.env.MARK_PEPPER;
  if (!pepper) throw new Error('no pepper');
  return createHmac('sha256', pepper).update(s).digest('base64url').slice(0, 27);
}
/** One household or office owns a whole /64 of IPv6 addresses, so all of those count as one visitor. */
export function network(ip: string): string {
  const a = ip.split('%')[0], four = /^::ffff:(\d+\.\d+\.\d+\.\d+)$/i.exec(a);
  if (four) return four[1];
  if (!isIPv6(a)) return ip;
  const [h, t] = a.replace(/\d+\.\d+\.\d+\.\d+$/, '0:0').split('::'), head = h ? h.split(':') : [], tail = t ? t.split(':') : [];
  return [...head, ...Array(Math.max(0, 8 - head.length - tail.length)).fill('0'), ...tail].slice(0, 4).map((x) => parseInt(x, 16).toString(16)).join(':') + '::/64';
}
/** The proxy adds the caller to the end of x-forwarded-for; anything before that was typed by the caller. */
export function visitor(request: Request, fallback: () => string): string {
  const via = request.headers.get('x-forwarded-for')?.split(',').map((s) => s.trim()).filter(Boolean).map(network) ?? [];
  const outside = via.filter((ip) => !/^(10\.|127\.|192\.168\.|172\.(1[6-9]|2\d|3[01])\.|169\.254\.|0:0:0:0::|f[cd])/i.test(ip));
  return outside.at(-1) ?? via.at(-1) ?? network(fallback());
}
/** Per visitor, per day and for ever: the bill can't run away even if somebody tries. */
export async function takeQuota(kind: 'read' | 'clerk' | 'leave' | 'seen', ip: string): Promise<boolean> {
  const day = new Date().toISOString().slice(0, 10);
  const lim = { read: [24, 200, 3000], clerk: [24, 200, 3000], leave: [10, 100, 5000], seen: [40, 5000, 2_000_000_000] }[kind]; // looking costs no model call, so it has no lifetime
  const ask = () => rpc<boolean>('take_quota', { p_kind: kind, p_who: scramble(`${day}|${ip}`), p_per_who: lim[0], p_per_day: lim[1], p_ever: lim[2] });
  // the first call after a quiet spell sometimes finds the door still closed; at worst the second try counts double
  return (await ask().catch(async () => { await new Promise((r) => setTimeout(r, 900)); return ask(); })) === true;
}

/** Second edition: marks kept before 26 December 2026 could include the author named in a file, so none of those can be matched any more. */
export const scrambleMark = (hash: string) => scramble(`2|${hash}`);
/** A company is scrambled together with its case, so nobody, not even we, can tell that two cases share a company. */
export const scrambleHead = (key: string, hash: string) => scramble(`${key}|${hash}`);

/** Invented earlier cases behind the example on the front page. Kept apart from real ones by the demo flag. */
const DEMO: [key: string, head: string, mark: string][] = [
  ['demo-1', 'Nonesuch Kitchens', 't:hingers>hinges'], ['demo-1', 'Nemo & Daughters', 't:hingers>hinges'], ['demo-2', 'Notatall Joinery', 't:hingers>hinges'],
  ['demo-3', '亡是工程行', 't:保故>保固'], ['demo-3', '無是設計', 't:保故>保固'], ['demo-4', '某某室內裝修', 't:保故>保固']
];
export async function plantDemo(): Promise<void> {
  const hex = (v: string) => createHash('sha256').update(v.normalize('NFKC')).digest('hex');
  await rpc('marks_plant_demo', { p_rows: DEMO.map(([k, head, mark]) => ({ case_key: scramble(hex(k)), head: scrambleHead(hex(k), hex(`h:${squash(head)}`)), mark: scrambleMark(hex(mark)) })) });
}
