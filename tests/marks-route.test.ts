import { createHash, randomUUID } from 'node:crypto';
import { readdirSync, readFileSync } from 'node:fs';
import { PGlite } from '@electric-sql/pglite';
import { beforeAll, describe, expect, it, vi } from 'vitest';

// The real route on a throwaway database in memory.
const db = new PGlite();
vi.mock('../src/lib/server/store', async (original) => ({
  ...(await original<typeof import('../src/lib/server/store')>()),
  takeQuota: async () => true,
  rpc: async (name: string, args: Record<string, unknown>) => {
    const named = Object.keys(args).map((k, i) => `${k} => $${i + 1}`).join(', ');
    return Object.values((await db.query<Record<string, unknown>>(`select public.${name}(${named})`, Object.values(args))).rows[0])[0];
  }
}));
const { POST } = await import('../src/routes/api/marks/+server');

const hash = (s: string) => createHash('sha256').update(s).digest('hex');
const key = () => hash(randomUUID());
const post = async (body: object) => (await POST({ request: new Request('https://x.test', { method: 'POST', body: JSON.stringify(body) }), getClientAddress: () => '203.0.113.9' } as never)).json();
const leave = (slip: string, firms: string[], k = key()) => post({ ask: 'leave', marks: [hash(slip)], heads: firms.map((f) => hash(`h:${f}`)), key: k });
const look = (slip: string, more: object = {}) => post({ ask: 'seen', marks: [hash(slip)], ...more });

beforeAll(async () => {
  process.env.MARK_PEPPER = 'test';
  await db.exec('create role anon; create role authenticated; create role service_role bypassrls;');
  for (const f of readdirSync('migrations').sort()) await db.exec(readFileSync(`migrations/${f}`, 'utf8'));
}, 60_000);

describe('asking whether marks were met before', () => {
  it('answers the same whether or not a guessed company is in the table', async () => {
    await leave('slip-1', ['acme', 'other']);
    expect(await look('slip-1')).toEqual({ cases: 1 });
    const guess = async (firm: string) => { const k = key(); await leave('slip-1', [firm], k); const r = await look('slip-1'); await post({ ask: 'take-back', key: k }); return r; };
    expect(await guess('acme')).toEqual(await guess('nobody'));
    expect(await look('slip-1', { heads: [hash('h:acme')] })).toEqual(await look('slip-1', { heads: [hash('h:nobody')] }));
  });
  it('stores one company differently in every case', async () => {
    const heads = async () => (await db.query<{ head: string }>('select distinct head from public.marks')).rows.length;
    const before = await heads();
    await leave('slip-2', ['same firm']); await leave('slip-2', ['same firm']);
    expect(await heads()).toBe(before + 2);
  });
  it('leaves out your own case and forgets what you take back', async () => {
    const k = key();
    expect(await leave('slip-3', ['a', 'b'], k)).toEqual({ kept: 2 });
    expect(await look('slip-3', { mine: [k] })).toEqual({ cases: 0 });
    expect(await look('slip-3')).toEqual({ cases: 1 });
    expect(await post({ ask: 'take-back', key: k })).toEqual({ removed: 2 });
    expect(await look('slip-3')).toEqual({ cases: 0 });
  });
  it('refuses anything that is not a hash', async () => {
    const good = hash('x');
    for (const b of [{ ask: 'seen', marks: ['hingers'] }, { ask: 'seen', marks: [good], mine: ['short'] }, { ask: 'leave', marks: [good], heads: ['Acme'], key: key() }, { ask: 'take-back', key: 'short' }, { ask: 'else', marks: [good] }]) expect(await post(b)).toHaveProperty('error');
  });
});
