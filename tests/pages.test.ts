import { expect, test } from 'vitest';
import { rows, worthReading } from '../src/lib/ui/pages';
const cover = ['Nobody Roofing', 'Quote', '2 October'], letter = ['Hello,', 'We would pay you $500 back if we were late.'], prices = ['Item\tQty\tPrice', 'Metal roof\t8\t$700.00\t$5,600.00', 'New boards\t29\t$115.00\t$3,335.00', 'Total\t$8,935.00'];
const terms = Array.from({ length: 80 }, (_, i) => `${i}. The owner agrees to pay $100 for anything that this long sentence describes in the usual way.`);
test('the prices are found on the fourth page, and the name on the first', () => {
  const t = worthReading([cover, letter, ['Photos'], prices, terms, terms]);
  expect(t).toContain('Nobody Roofing'); expect(t).toContain('New boards'); expect(t).not.toContain('We would pay'); expect(t).not.toContain('long sentence');
});
test('small print after the last price is cut, notes are kept', () => {
  const t = worthReading([[...prices, 'Good for 30 days.', ...terms]]);
  expect(t).toContain('Good for 30 days.'); expect(t.length).toBeLessThan(1800);
});
test('prices split over two pages both count, in order', () => {
  const t = worthReading([['Nobody Roofing', ...prices.slice(0, 2)], [prices[2], prices[3]]]);
  expect(t.indexOf('Metal roof')).toBeLessThan(t.indexOf('New boards')); expect(t.match(/Nobody Roofing/g)).toHaveLength(1);
});
test('without any price column the first three pages are read as before', () => { expect(worthReading([cover, letter, ['c'], ['d']])).toBe([...cover, ...letter, 'c'].join('\n')); });
test('Chinese quotes with whole numbers are prices too', () => { expect(worthReading([['封面'], ['冷氣安裝\t2 台\t18,500'], ['備註很多']])).toBe('封面\n冷氣安裝\t2 台\t18,500'); });
test('a gap between columns becomes a tab', () => { expect(rows([{ str: 'Tap', transform: [1, 0, 0, 1, 10, 50], width: 20 }, { str: '95.00', transform: [1, 0, 0, 1, 200, 51], width: 30 }])).toEqual(['Tap\t95.00']); });
