import { readdirSync, readFileSync } from 'node:fs';
import { PGlite } from '@electric-sql/pglite';
import { beforeAll, beforeEach, describe, expect, it } from 'vitest';
import { scramble, visitor } from '../src/lib/server/store';

let db: PGlite;
const one = async <T>(sql: string, args: unknown[] = []) => Object.values((await db.query<Record<string, unknown>>(sql, args)).rows[0])[0] as T;
const k = (s: string) => s.padEnd(12, '_');
const seen = (marks: string[], heads: string[], demo = false) => one<{ cases: number; heads: number }>('select public.marks_seen($1, $2, $3)', [marks.map(k), heads.map(k), demo]);
const leave = (key: string, marks: string[], heads: string[]) => one<number>('select public.marks_leave($1, $2, $3)', [k(key), marks.map(k), heads.map(k)]);
const quota = (who: string, per = 3, day = 5, ever = 8, kind = 'read') => one<boolean>('select public.take_quota($1, $2, $3, $4, $5)', [kind, who, per, day, ever]);

beforeAll(async () => {
  db = new PGlite();
  await db.exec('create role anon; create role authenticated; create role service_role bypassrls; grant usage on schema public to anon, authenticated, service_role;');
  for (const f of readdirSync('migrations').sort()) await db.exec(readFileSync(`migrations/${f}`, 'utf8'));
}, 60_000);
beforeEach(async () => { await db.exec('reset role; truncate public.marks, public.usage; set role service_role;'); });

describe('the shared memory', () => {
  it('counts other cases and other letterheads that carry a mark', async () => {
    await leave('case1', ['typo'], ['h1', 'h2']);
    await leave('case2', ['typo', 'gap'], ['h3', 'h4']);
    expect(await seen(['typo'], ['h9'])).toEqual({ cases: 2, heads: 4 });
    expect(await seen(['gap'], ['h9'])).toEqual({ cases: 1, heads: 2 });
    expect(await seen(['other'], ['h9'])).toEqual({ cases: 0, heads: 0 });
  });
  it('does not count the companies that are on the desk now', async () => {
    await leave('case1', ['typo'], ['h1', 'h2']);
    expect(await seen(['typo'], ['h1', 'h2'])).toEqual({ cases: 0, heads: 0 });
  });
  it('keeps invented cases and real ones apart', async () => {
    await db.query('select public.marks_plant_demo($1)', [JSON.stringify([{ case_key: k('d1'), head: k('dh'), mark: k('typo') }])]);
    expect(await seen(['typo'], ['h9'])).toEqual({ cases: 0, heads: 0 });
    expect(await seen(['typo'], ['h9'], true)).toEqual({ cases: 1, heads: 1 });
  });
  it('takes back one case and leaves the others', async () => {
    expect(await leave('case1', ['typo'], ['h1', 'h2'])).toBe(2);
    await leave('case2', ['typo'], ['h3']);
    expect(await one('select public.marks_take_back($1)', [k('case1')])).toBe(2);
    expect(await seen(['typo'], ['h9'])).toEqual({ cases: 1, heads: 1 });
  });
  it('leaving the same thing twice keeps one copy', async () => {
    await leave('case1', ['typo'], ['h1']);
    expect(await leave('case1', ['typo'], ['h1'])).toBe(0);
  });
  it('refuses an oversized pile of marks', async () => {
    await expect(leave('case1', Array.from({ length: 13 }, (_, i) => `m${i}`), ['h1'])).rejects.toThrow(/too many/);
  });
});

describe('the limits', () => {
  it('stops one visitor, then the day, then everything', async () => {
    expect([await quota('a'), await quota('a'), await quota('a'), await quota('a')]).toEqual([true, true, true, false]);
    expect([await quota('b'), await quota('b'), await quota('c')]).toEqual([true, true, false]);
    await db.exec("update public.usage set day = day - 1 where who = '*'");
    expect([await quota('d'), await quota('d'), await quota('d'), await quota('e')]).toEqual([true, true, true, false]);
  });
  it('counts each kind on its own', async () => {
    await quota('a', 1);
    expect(await quota('a', 1)).toBe(false);
    expect(await quota('a', 1, 5, 8, 'leave')).toBe(true);
  });
});

describe('who may touch it', () => {
  for (const role of ['anon', 'authenticated']) it(`${role} can't read, write or call anything`, async () => {
    await db.exec(`reset role; set role ${role}`);
    for (const sql of ['select * from public.marks', 'select * from public.usage', "insert into public.marks values ('12345678','12345678','12345678')", "select public.marks_seen(array['x'], array['y'], false)", "select public.take_quota('read', 'x', 1, 1, 1)", "select public.marks_take_back('x')", "select public.marks_plant_demo('[]')"]) {
      await expect(db.query(sql), sql).rejects.toThrow(/permission denied/);
    }
  });
});

describe('who is calling', () => {
  const from = (v?: string) => visitor(new Request('https://x.test', { headers: v ? { 'x-forwarded-for': v } : {} }), () => 'socket');
  it('believes only the address the proxy added last', () => {
    expect(from('6.6.6.6, 203.0.113.9')).toBe('203.0.113.9');
    expect(from('203.0.113.9, 10.0.3.4')).toBe('203.0.113.9');
    expect(from('2001:db8::7')).toBe('2001:db8::7');
    expect(from()).toBe('socket');
  });
  it('scrambles with a secret and refuses to work without one', () => {
    delete process.env.MARK_PEPPER;
    expect(() => scramble('hingers')).toThrow(/pepper/);
    process.env.MARK_PEPPER = 'one'; const a = scramble('hingers');
    process.env.MARK_PEPPER = 'two'; expect(scramble('hingers')).not.toBe(a);
    expect(a).toHaveLength(27);
  });
});
