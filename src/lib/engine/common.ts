import { squash } from './text';
/** Misspellings so widespread that two strangers make them independently. They never count. */
const COMMON = [
  '按裝', '帳蓬', '佈置', '連絡', '裝璜', '裝簧', '紀錄', '計劃', '烤箱漆', '矽力康', '矽力控', '磁磗', '冷器機', '燈俱', '工俱', '傢俱',
  '家俱', '既使', '因該', '在次', '在三', '匯整', '籍由', '布告欄', '週轉', '份量', '發佈', '公佈', '證照影印', '部份', '身份', '台幣', '複價',
  '垃圾子車', '油污', '水籠頭', '水龍頭頭', '消費卷', '抵用卷', '入場卷', '不銹鋼', '清洗濟', '清潔濟', '煩腦',
  'warrenty', 'guarentee', 'garantee', 'guarrantee', 'guarantie', 'seperate', 'seperately', 'recieve', 'recieved', 'reciept', 'accomodate',
  'accomodation', 'occured', 'definately', 'maintainance', 'maintenence', 'installment', 'instalation', 'installtion', 'intallation', 'equiptment',
  'equipement', 'quotaion', 'quotion', 'quotaton', 'delievery', 'delivary', 'calender', 'stationary', 'liason', 'neccessary', 'necesary',
  'payed', 'untill', 'wich', 'alot', 'commited', 'comittee', 'adress', 'refered', 'transfered', 'priviledge', 'independant', 'existance',
  'labour', 'labor', 'its', "it's", 'dependant', 'licence', 'license', 'complementary', 'compliment', 'accross', 'begining', 'enviroment',
  'goverment', 'occassion', 'publically', 'succesful', 'successfull', 'tommorow', 'truely', 'wether', 'writting', 'aluminium', 'aluminum'
];
const SET = new Set(COMMON.map(squash));
export const isCommonSlip = (written: string) => SET.has(squash(written));

/** Wording that every trade copies from everybody else. */
const STANDARD: RegExp[] = [
  /valid (for|until)/i, /validity/i, /payment (terms|due|within)/i, /\b(net|within) \d+ days/i, /(excl|incl)\w*\.? (of )?(gst|vat|tax|sales tax)/i,
  /subject to/i, /thank you/i, /please (contact|call|do not hesitate|sign)/i, /\d+% (deposit|upfront|on completion|down)/i, /deposit/i, /balance (due|on|upon)/i,
  /(warranty|guarantee)/i, /working days/i, /all prices/i, /terms (and|&) conditions/i, /bank transfer/i, /in accordance with/i, /liabilit|not (be )?(liable|responsible)/i, /manufacturer/i, /\b(BS|EN|ISO|AS|NZS|SS|ASTM)\b ?\d/, /site measure|actual measure/i, /may vary/i,
  /有效期/, /報價有效/, /含稅/, /未稅/, /稅外加/, /付款/, /訂金/, /定金/, /尾款/, /保固/, /匯款/, /驗收/, /工作天/, /簽(名|章|回)/, /另計/, /如有(疑問|問題)/, /歡迎/, /謝謝/, /人為(損壞|因素)/, /依.{0,20}(法|辦法|規定|規範|契約|標準)/, /退換|退貨/, /實際丈量|實作實算|實際數量/, /色差/, /惠顧|惠賜/, /甲方|業主提供/
];
export const isStandardWording = (s: string) => STANDARD.some((r) => r.test(s));

/** Extras that honest firms add by themselves all the time. */
const EXTRAS = /deliver|freight|shipping|dispos|rubbish|waste|skip hire|clean|clear|insur|permit|install|labou?r|call.?out|travel|parking|admin|management|supervis|sundr|misc|consumable|contingen|test|commission|set.?up|deposit|overtime|protect|運費|運送|搬運|清運|清潔|垃圾|保險|管理|監工|工資|安裝|按裝|雜項|雜費|耗材|測試|試車|規費|交通|停車|車馬|利潤|保護|設定|吊掛|五金|另料/i;
export const isUsualExtra = (s: string) => EXTRAS.test(s);
const SOFTWARE = /erp|crm|invoice|quote|xero|quickbooks|myob|sage|excel|word|acrobat|adobe|canva|libre|openoffice|google|chrome|print|pdf|software|system|suite|進銷存|系統|軟體|估價|報價|會計|列印/i;
export const isSoftwareName = (s: string) => SOFTWARE.test(s);
