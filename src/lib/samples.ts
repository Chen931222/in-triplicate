import type { Case, Line, Sheet } from './engine/types';

export type Lang = 'en' | 'zh';
type Row = [no: number, name: string, qty: number, unit: string, price: number];
const lines = (rows: Row[]): Line[] => rows.map(([no, name, qty, unit, p]) => ({ no, name, qty, unit, unitPrice: p, amount: Math.round(qty * p * 100) / 100 }));
const sheet = (id: string, letterhead: string, date: string, rows: Row[], notes: string[], cents: boolean): Sheet => {
  const l = lines(rows);
  const r = (v: number) => (cents ? Math.round(v * 100) / 100 : Math.round(v));
  const subtotal = r(l.reduce((s, x) => s + (x.amount ?? 0), 0)), tax = r(subtotal * 0.05);
  return { id, letterhead, date, lines: l, subtotal, tax, total: r(subtotal + tax), notes };
};

/* Every company, price and person below is invented. */
const en: Case = {
  request: [
    'Quotes wanted: office refit, second floor',
    '- Strip out the old wall',
    '- Suspended ceiling, 60 m2',
    '- Partion wall, both sides boarded, 40 m2',
    '- Painting, 150 m2',
    '- Vinyl floor tiles, 60 m2',
    '- 16 power and data points',
    '- 2 fire doors',
    '- Take the rubbish away'
  ].join('\n'),
  sheets: [
    sheet('A', 'Nosuch Interiors', '16 December 2026', [
      [1, 'Strip out old wall', 1, 'lot', 1400], [2, 'Suspended ceiling', 60, 'm2', 38], [3, 'Partion wall, both sides', 40, 'm2', 62],
      [4, 'Painting, two coats', 150, 'm2', 12], [6, 'Vinyl floor tiles', 60, 'm2', 44], [7, 'Power and data points', 16, 'ea', 85],
      [8, 'Fire door incl. hingers', 2, 'ea', 460], [9, 'Rubbish removal', 1, 'lot', 380]
    ], ['Price includes labour and materials.', '30% deposit, balance on completion.', 'One year warrenty.'], true),
    sheet('B', 'Nowhere & Sons', '17 December 2026', [
      [1, 'Demolition', 1, 'lot', 1250], [2, 'Suspended ceiling', 60, 'm2', 42], [3, 'Partion wall', 40, 'm2', 65],
      [4, 'Painting', 150, 'm2', 11.5], [5, 'Vinyl tiles', 60, 'm2', 46], [6, 'Power / data points', 16, 'ea', 90],
      [7, 'Fire doors, fitted', 2, 'ea', 520], [8, 'Waste removal', 1, 'lot', 450]
    ], ['About 12 working days on site.', 'Doors come with hinges and closers.', '12 months warrenty, fair wear excepted.'], true),
    sheet('C', 'Neverwas Studio Ltd', '2026/12/18', [
      [1, 'Demolition of existing wall', 1, 'lot', 1610], [2, 'Ceiling system, suspended', 60, 'm2', 43.7], [3, 'New partion wall', 40, 'm2', 71.3],
      [4, 'Wall painting works', 150, 'm2', 13.8], [6, 'Flooring, vinyl tile', 60, 'm2', 50.6], [7, 'Electrical and data outlets', 16, 'ea', 97.75],
      [8, 'Fire-rated door set', 2, 'ea', 529], [9, 'Site clearance', 1, 'lot', 437]
    ], ['Terms: 30% on signing, 70% on handover.', 'Door sets supplied with hingers and closers.', 'Warranty 12 months.'], true)
  ],
  oddities: [{ written: 'hingers', meant: 'hinges' }, { written: 'warrenty', meant: 'warranty' }, { written: 'partion', meant: 'partition' }]
};

const zh: Case = {
  request: ['徵求報價：二樓辦公室整修', '- 舊隔間拆除', '- 輕鋼架天花版 18 坪', '- 雙面輕隔間 12 坪', '- 牆面油漆 45 坪', '- 塑膠地磚 18 坪', '- 插座和網路線 16 處', '- 垃圾清運'].join('\n'),
  sheets: [
    sheet('A', '子虛工程行', '115 年 12 月 16 日', [
      [1, '原有隔間拆除', 1, '式', 28000], [2, '輕鋼架天花版', 18, '坪', 2400], [3, '雙面輕隔間', 12, '坪', 4200], [4, '牆面油漆（含批土）', 45, '坪', 680],
      [6, '塑膠地磚鋪設', 18, '坪', 1600], [7, '插座及網路線按裝', 16, '處', 1200], [8, '垃圾清運', 1, '式', 12000]
    ], ['本報價含工帶料。', '付款：訂金三成，完工付清。', '完工後保故一年。'], false),
    sheet('B', '烏有室內裝修行', '115 年 12 月 17 日', [
      [1, '拆除工程', 1, '式', 25000], [2, '輕鋼架天花版', 18, '坪', 2600], [3, '輕隔間', 12, '坪', 4500], [4, '油漆粉刷', 45, '坪', 650],
      [5, '塑膠地磚', 18, '坪', 1750], [6, '插座、網路按裝', 16, '處', 1300], [7, '廢棄物清運', 1, '式', 15000]
    ], ['以上含材料及工資。', '施工約 12 個工作天。', '保固一年，人為損壞除外。'], false),
    sheet('C', '莫須設計工程有限公司', '2026/12/18', [
      [1, '舊隔間拆除工程', 1, '式', 32200], [2, '天花版（輕鋼架）', 18, '坪', 2760], [3, '輕隔間施作', 12, '坪', 4830], [4, '壁面批土油漆', 45, '坪', 782],
      [6, '塑膠地磚工程', 18, '坪', 1840], [7, '插座／網路線按裝', 16, '處', 1380], [8, '廢料清運', 1, '式', 13800]
    ], ['付款方式：簽約 30%、驗收 70%', '工程保故一年，天災及人為因素除外'], false)
  ],
  oddities: [{ written: '保故', meant: '保固' }, { written: '按裝', meant: '安裝' }, { written: '天花版', meant: '天花板' }]
};
export const samples: Record<Lang, Case> = { en, zh };
