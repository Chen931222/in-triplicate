import { readFileSync } from 'node:fs';
import { expect, test } from 'vitest';
import { trimSlips } from '../src/lib/server/slips';
const want = [{ written: '保故', meant: '保固' }];
test('two phrases around one wrong character become the word they share', () => {
  expect(trimSlips([{ written: '保故期', meant: '保固期' }, { written: '保故一年', meant: '保固一年' }])).toEqual(want);
  expect(trimSlips([{ written: '保故期一年', meant: '保固期一年' }, { written: '完工後保故一年', meant: '完工後保固一年' }])).toEqual(want);
});
test('an English phrase is cut to the misspelled word', () => expect(trimSlips([{ written: 'stainles bolts', meant: 'stainless bolts' }])).toEqual([{ written: 'stainles', meant: 'stainless' }]));
test('unrelated slips are left alone', () => { const l = [{ written: '按裝', meant: '安裝' }, { written: '保故期', meant: '保固期' }, { written: 'hingers', meant: 'hinges' }]; expect(trimSlips(l)).toEqual(l); });
test('the recorded exam answers do not change, so the published scores still describe this version', () => {
  for (const f of ['blind-2-clerk', 'blind-3-clerk']) for (const c of Object.values(JSON.parse(readFileSync(`bench/results/${f}.json`, 'utf8'))) as { oddities: { written: string; meant: string }[] }[]) expect(trimSlips(c.oddities)).toEqual(c.oddities);
});
