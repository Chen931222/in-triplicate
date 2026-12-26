import type { Explained, PairResult, Sheet, Trace } from '../engine';
import type { Lang } from '../samples';

const list = (xs: (string | number)[], lang: Lang) => (lang === 'zh' ? xs.join('、') : xs.length < 2 ? xs.join('') : `${xs.slice(0, -1).join(', ')} and ${xs.at(-1)}`);
export const times = (r: number) => `×${(Math.round(r * 1000) / 1000).toFixed(Math.abs(r * 100 - Math.round(r * 100)) < 0.001 ? 2 : 3)}`;

export const ui = {
  en: {
    title: 'In Triplicate', other: '中文',
    ledger: { h: 'Side by side', jump: 'See all the prices side by side', item: 'Item', total: 'Total', lowest: 'lowest', none: 'not listed', noPrice: 'no price', asked: 'Not listed in red: you asked for it, and no line of that quote covers it. Ask whether it is included.', lines: (n: number) => `${n} lines`, yours: 'Your own quotes', key: 'What each firm wants for the whole job, as printed on its own quote. Small print shows how they got there.', yellow: 'Yellow: prices that line up between the two quotes you picked above.', red: 'Red: a line number both of them skip.', gap: (n: number, a: string, b: string) => `No line ${n} on ${a} or ${b}` },
    h1a: 'Three companies.', h1b: 'One typo.',
    lead: 'You asked for three quotes so that three companies would compete. Before you sign, put them on the light table.',
    sampleNote: 'These three are invented. Your own quotes work too.',
    on: 'Turn on the light', off: 'Room light', mine: 'Use my own quotes', tests: 'How it was tested',
    pair: 'On the glass', and: 'and', menu: 'Language',
    rule: 'Slide the price rule', ruleNote: (r: string, a: string) => `Every price on ${a}, ${r}`,
    lined: (n: number, of: number) => `${n} of ${of} prices line up, give or take rounding`,
    legend: ', printed on top of each other, on purpose. Identical words turn black, everything else blurs.', sum: (a: string, b: string, strong: boolean, pairs: number) => (strong ? `${a} and ${b} are the two to ask about.` : pairs > 1 ? `None of the ${pairs} pairs looks like one person\u2019s work. The two that share the most come first.` : `They don\u2019t look like one person\u2019s work.`),
    noItem: (n: number) => `No line ${n} on either sheet`, total: 'Total',
    share: (a: string, b: string, n: number) => (n === 1 ? `${a} and ${b} share one thing your request doesn\u2019t explain.` : `${a} and ${b} share ${n} things your request doesn\u2019t explain.`),
    weak: (a: string, b: string, n: number) => (n === 1 ? `Nothing here says one person wrote ${a} and ${b}. They share one small thing, and that can be chance.` : `Nothing here says one person wrote ${a} and ${b}. They share ${n} small things, and that can be chance.`),
    unread: (ids: string[]) => `Quote ${ids.join(' and ')} couldn\u2019t be read, so ${ids.length === 1 ? 'it isn\u2019t' : 'they aren\u2019t'} compared here.`, noRequest: 'You didn\u2019t paste what you sent them. What they share may simply come from you, so shared details don\u2019t count here.',
    none: (a: string, b: string) => `Nothing here says ${a} and ${b} were written by one person.`, noneNote: 'That doesn\u2019t clear them. In its last exam this page missed 14 copied sets out of 30, so ask whatever you would have asked anyway.',
    noCount: 'Shared, but doesn\u2019t count', yours: 'From the request you sent all three',
    ask: 'Ask both of them, separately', askNote: 'It is an ordinary question. Don\u2019t say why you are asking.', copy: 'Copy', copied: 'Copied',
    caution: 'This is a reason to ask, not proof. Two honest firms can share a supplier, a price list, the same quoting software, or a tape measure in the same room. In its last exam this page blamed 2 honest sets out of 30.', allKnown: (a: string, b: string) => `You can explain everything ${a} and ${b} share.`, known: 'I know why', knownBack: 'Count it',
    seen: 'Has anyone met these marks before?', seenLoading: 'Looking through other people\u2019s cases\u2026',
    seenHit: (cases: number, heads: number) => `Yes. ${cases === 1 ? 'One earlier case' : `${cases} earlier cases`}, under ${heads === 1 ? 'one other company name' : `${heads} other company names`}.`,
    seenHitOwn: (cases: number, heads: number) => `Yes. ${cases === 1 ? 'One earlier case' : `${cases} earlier cases`}, under ${heads === 1 ? 'one company name' : `${heads} company names`}. Those could include these two.`,
    seenNone: 'Not yet. You would be the first to leave them.', seenDemo: 'Those earlier cases are invented too, planted for this example.',
    seenOff: 'The shared memory can\u2019t be reached right now. Everything else on this page still works.',
    leave: 'Leave these marks for the next buyer', leaveNote: 'No names, no prices, no files. Only scrambled fingerprints of the slips.', leaving: 'Leaving\u2026', left: 'Left for the next buyer.', takeBack: 'Take them back', leaveSample: 'On your own quotes, you can leave the marks here for the next buyer.', leaveFail: 'That didn\u2019t go through. Nothing was kept. Try again in a minute.', noMarks: 'These traces belong to this job only. They can\u2019t be recognised on another one, so there is nothing to look up.',
    foolH: 'Now try to fool it', foolP: 'You are the person who typed all three. Rewrite C until the light finds nothing.',
    left3: (n: number) => (n === 0 ? 'Nothing left to find' : n === 1 ? '1 trace left' : `${n} traces left`),
    beat: 'You got it past the light. A careful forger can, and this page would have told you nothing was wrong. That is the limit of it.',
    fixTypo: 'Fix the typo', fixNo: 'Renumber the lines', fixPrice: 'Move every price a little', undo: 'Put C back',
    checkH: 'Check the reading', checkP: 'The camera can misread. Fix anything that differs from the paper and the table updates.',
    mineH: 'Your own quotes', mineP: 'Photos or PDFs, two to four of them. In a long PDF, it looks for the pages with prices.',
    slot: (id: string) => `Quote ${id}`, choose: 'Choose a file', reading: 'Reading\u2026', read: 'Read', again: 'Choose another', remove: 'Remove',
    req: 'What you sent them', reqNote: 'Paste your own request. Slips you made yourself then stop counting against anyone.', reqHold: 'e.g. Quotes wanted: repaint the shop front, 40 m2 \u2026',
    go: 'Put them on the light table', need2: 'Add at least two quotes.', back: 'Back to the example',
    keep: 'Each page goes to an AI model on AWS once, to be read, and is not stored. Nothing is kept unless you choose to leave the marks.',
    err: { big: 'That file is too large. Try a photo under 15 MB.', type: 'That file type can\u2019t be read here. Use a photo or a PDF.', busy: 'The reader is at its daily limit. The example still works, and the limit resets at midnight UTC.', fail: 'No prices could be read there. Try the page with the prices, flat and in good light.', odd: 'The reader stumbled over that one. Try it once more, or use a photo of the page.', off: 'The reader can\u2019t be reached. Check your connection and try again.' },
    howH: 'What makes the ink turn black', how: [
      ['41.6 m\u00b2', 'A number you never gave', 'Both papers say 41.6 square metres. You never measured the room for either of them.'],
      ['hingers', 'A slip of the hand', 'The same misspelling on two papers. Slips half the country makes don\u2019t count, and neither do yours.'],
      ['\u00d71.15', 'One multiplier', 'Every price on one paper is the other\u2019s times the same number.'],
      ['4 _ 6', 'The same hole', 'Both lists skip line 5. Somebody deleted a row once, then made copies.'],
      ['2+2=5', 'The same wrong sum', 'Two calculators don\u2019t forget the same line.'],
      ['Nosuch', 'A borrowed name', 'One firm\u2019s name, phone or file signature left on another firm\u2019s paper.']
    ],
    splitH: 'The model reads. Plain rules decide.', splitP: 'On Amazon Bedrock, one model copies out what is printed, mistakes included. A second sorts which lines are the same job and guesses how many honest firms would have written each shared fact. Nobody asks either of them who copied whom. That part is a few hundred lines of ordinary code, and any word a model points at has to be on the paper or it is thrown away.',
    blindH: 'What it can\u2019t see', blind: ['A forger who starts from a blank page.', 'Three real companies who agreed on a price over lunch.', 'Whether you asked for three quotes only because someone told you to.'],
    foot: 'Built on AWS Amplify. All sample companies are invented.', code: 'Lines', item: 'Item', qty: 'Qty', price: 'Price', no: 'No.', notes: 'Notes', name: 'Company'
  },
  zh: {
    title: '三聯單', other: 'English',
    ledger: { h: '三家並排', jump: '看所有價錢並排', item: '品名', total: '總計', lowest: '最低', none: '沒列', noPrice: '沒寫價錢', asked: '紅字的沒列：你有要求，但那一家沒有哪一項寫到它。問一下有沒有包在裡面。', lines: (n: number) => `${n} 項合計`, yours: '你自己的報價單', key: '每一格是那一家做完整件事要多少錢，照他們自己報價單上寫的。小字是怎麼算出來的。', yellow: '黃色：上面選的那兩家，價錢對得起來的地方。', red: '紅色：兩家都跳過的項次。', gap: (n: number, a: string, b: string) => `${a} 和 ${b} 都沒有第 ${n} 項` },
    h1a: '三家公司，', h1b: '一個錯字。',
    lead: '你要三張報價單，是為了讓三家公司真的競爭。簽名之前，先把它們放上燈桌。',
    sampleNote: '這三張是編的。你也可以放自己的。',
    on: '開燈', off: '開房間的燈', mine: '放我自己的報價單', tests: '怎麼測的',
    pair: '玻璃上的兩張', and: '和', menu: '語言',
    rule: '推一下價錢尺', ruleNote: (r: string, a: string) => `${a} 的每個單價 ${r}`,
    lined: (n: number, of: number) => `${of} 個單價，${n} 個對準了（容許湊整數）`,
    legend: '，故意疊在一起印。一樣的字會變黑，其他的會糊掉。', sum: (a: string, b: string, strong: boolean, pairs: number) => (strong ? `該問的是 ${a} 和 ${b}。` : pairs > 1 ? `${pairs} 種配對都看不出是同一個人寫的。先放最像的那兩家。` : '看不出是同一個人寫的。'),
    noItem: (n: number) => `兩張都沒有第 ${n} 項`, total: '總計',
    share: (a: string, b: string, n: number) => `${a} 和 ${b} 有 ${n} 個共同點，詢價單解釋不了。`,
    weak: (a: string, b: string, n: number) => `看不出 ${a} 和 ${b} 是同一個人寫的。有 ${n} 個小地方一樣，可能是巧合。`,
    unread: (ids: string[]) => `報價單 ${ids.join('、')} 讀不出來，下面沒有比到它。`, noRequest: '你沒有貼上當初寄給他們的內容。他們一樣的地方可能只是照你的要求寫，所以這次不算進來。',
    none: (a: string, b: string) => `看不出 ${a} 和 ${b} 是同一個人寫的。`, noneNote: '這不代表沒問題。上次考試，30 組抄來的報價單它漏掉了 14 組，你本來想問的還是要問。',
    noCount: '一樣，但不算數', yours: '你寄給三家的詢價單',
    ask: '分開問這兩家同一句話', askNote: '這是很普通的問題，不用說你為什麼問。', copy: '複製', copied: '複製好了',
    caution: '這是開口問的理由，不是證據。兩家老實的公司也可能用同一個供應商、同一份價目表、同一套報價軟體，或量過同一個房間。上次考試，30 組老實的報價單它錯怪了 2 組。', allKnown: (a: string, b: string) => `${a} 和 ${b} 的共同點，都有原因了。`, known: '我知道原因', knownBack: '算進去',
    seen: '別人遇過這些記號嗎？', seenLoading: '正在翻別人的案子…',
    seenHit: (cases: number, heads: number) => `遇過。之前有 ${cases} 個案子，掛的是另外 ${heads} 個公司名。`,
    seenHitOwn: (cases: number, heads: number) => `遇過。之前有 ${cases} 個案子，一共掛了 ${heads} 個公司名，可能包括這兩家。`,
    seenNone: '還沒有。你會是第一個留下的人。', seenDemo: '那幾個案子也是編的，為了這個示範放進去的。',
    seenOff: '現在連不上共用的記憶，這一頁其他功能都還能用。',
    leave: '把記號留給下一個買家', leaveNote: '沒有公司名、沒有價錢、沒有檔案，只有打亂過的錯字指紋。', leaving: '留下中…', left: '留給下一個買家了。', takeBack: '收回來', leaveSample: '放自己的報價單時，可以把記號留在這裡給下一個買家。', leaveFail: '沒有送出去，什麼都沒留。等一分鐘再試。', noMarks: '這幾個破綻只屬於這一案，換一個案子就認不出來，所以沒有東西可以翻。',
    foolH: '來，騙過它看看', foolP: '三張都是你打的。把 C 改到燈光照不出東西為止。',
    left3: (n: number) => (n === 0 ? '什麼都照不出來了' : `還剩 ${n} 個破綻`),
    beat: '你騙過它了。夠小心的人做得到，這一頁也會說沒問題。它的極限就在這裡。',
    fixTypo: '改掉錯字', fixNo: '重新編號', fixPrice: '每個價錢動一點', undo: '還原 C',
    checkH: '核對一下讀得對不對', checkP: '相機會看錯。跟紙上不一樣的地方直接改，燈桌會跟著變。',
    mineH: '換成自己的報價單', mineP: '照片或 PDF，兩到四張。PDF 很多頁也沒關係，會去找有價錢的那幾頁。',
    slot: (id: string) => `報價單 ${id}`, choose: '選檔案', reading: '讀取中…', read: '讀好了', again: '換一張', remove: '拿掉',
    req: '你當初寄給他們的內容', reqNote: '貼上你的詢價單，你自己打錯的字就不會算在別人頭上。', reqHold: '例如：徵求報價，店面外牆重漆，12 坪……',
    go: '放上燈桌', need2: '至少要兩張。', back: '回到範例',
    keep: '每一頁會送到 AWS 上的 AI 模型讀一次，不會存下來。除非你自己按「留下記號」，不然什麼都不會留。',
    err: { big: '檔案太大了，請用 15 MB 以下的照片。', type: '這種檔案讀不了，請用照片或 PDF。', busy: '今天的讀取額度用完了，早上八點重新計算。範例還是可以玩。', fail: '這裡讀不到價錢。換成有價錢的那一頁，拍平一點、亮一點。', odd: '這張讀到一半卡住了。再試一次，或改用那一頁的照片。', off: '連不上讀取服務，檢查一下網路再試一次。' },
    howH: '什麼時候墨水會疊成一個字', how: [
      ['41.6 m\u00b2', '你沒給過的數字', '兩張都寫 41.6 平方公尺，而你從來沒告訴他們房間多大。'],
      ['保故', '手滑', '兩張紙出現同一個錯字。很多人都會寫錯的不算，你自己寫錯的也不算。'],
      ['\u00d71.15', '同一個倍數', '一張的每個價錢，都是另一張乘上同一個數字。'],
      ['4 _ 6', '同一個洞', '兩張都跳過第 5 項。有人刪過一行，然後拿去複製。'],
      ['2+2=5', '一樣的算錯', '兩台計算機不會忘記同一行。'],
      ['子虛', '借來的名字', '一家的公司名、電話或檔案作者，出現在另一家的紙上。']
    ],
    splitH: '模型負責讀，判斷交給規則。', splitP: 'Amazon Bedrock 上有兩個模型。一個把紙上印的字原樣抄下來，包含錯字；一個整理哪幾行是同一件事，再估計一百家老實的公司裡有幾家也會這樣寫。沒有人問它們「是誰抄誰」。那一段是幾百行普通程式，而且模型指出來的每個字都要真的印在紙上，不然就丟掉。',
    blindH: '它看不到的', blind: ['從白紙重新打一份的人。', '三家真的公司，吃飯時講好了價錢。', '你要三張報價單，是不是只因為有人規定。'],
    foot: '架在 AWS Amplify 上。範例裡的公司都是編的。', code: '行', item: '品名', qty: '數量', price: '單價', no: '項次', notes: '備註', name: '公司'
  }
} as const;
export type Ui = (typeof ui)[Lang];

export function traceText(t: Trace, p: PairResult, lang: Lang): [head: string, body: string] {
  const zh = lang === 'zh', { a, b } = p;
  switch (t.kind) {
    case 'ratio': return zh ? [`單價都差 ${times(t.ratio)}`, `${t.of} 項裡有 ${t.rows.length} 項，${b} 的單價剛好是 ${a} 的 ${times(t.ratio).slice(1)} 倍。`] : [`One multiplier, ${times(t.ratio)}`, `On ${t.rows.length} of ${t.of} lines, ${b}\u2019s price is ${a}\u2019s ${times(t.ratio)}.`];
    case 'same-price': return zh ? ['單價一模一樣', `${t.rows.length} 項單價完全相同。有公開牌價的東西常常這樣。`] : ['Identical prices', `${t.rows.length} lines cost exactly the same. Common for goods with a list price.`];
    case 'numbering': {
      const bits = [t.missing.length ? (zh ? `都沒有第 ${list(t.missing, lang)} 項` : `Both skip line ${list(t.missing, lang)}`) : '', t.doubled.length ? (zh ? `第 ${list(t.doubled, lang)} 項都出現兩次` : `Both print line ${list(t.doubled, lang)} twice`) : ''].filter(Boolean);
      return [bits.join(zh ? '，' : '. '), zh ? '你的詢價單沒有這樣編號。' : 'Your request isn\u2019t numbered that way.'];
    }
    case 'typo': return zh ? [`都把「${t.meant}」寫成「${t.written}」`, t.everywhere ? '每一張都有，先查是不是你自己的詢價單寫錯。' : '你的詢價單裡沒有這個字，也不是常見的錯。'] : [`Both write \u201c${t.written}\u201d for \u201c${t.meant}\u201d`, t.everywhere ? 'It is on every quote, so check your own request first.' : 'It isn\u2019t in your request, and it isn\u2019t a common slip.'];
    case 'arithmetic': return zh ? ['算錯的地方一樣', `兩張在${{ line: '同一行', subtotal: '小計', tax: '稅金', total: '總計' }[t.where]}都算錯。`] : ['The same wrong sum', `Both papers slip at the ${{ line: 'same line', subtotal: 'subtotal', tax: 'tax', total: 'total' }[t.where]}.`];
    case 'omission': return zh ? [`都漏了「${t.item}」`, '你有列，別家也有報。'] : [`Both leave out \u201c${t.item}\u201d`, 'You asked for it, and someone else priced it.'];
    case 'quantity': {
      const v = t.values.map((x) => `${x.value}${x.unit ? (zh ? ` ${x.unit}` : ` ${x.unit}`) : ''}`);
      return zh ? ['你沒給過的數字，兩張一樣', `都寫 ${list(v, lang)}，你的詢價單沒有。`] : ['The same number you never gave them', `Both write ${list(v, lang)}. Your request doesn\u2019t.`];
    }
    case 'unasked': { const v = t.items.map((x) => (zh ? `「${x.name}」` : `\u201c${x.name}\u201d`)); return zh ? ['都多報了你沒要的東西', `${list(v, lang)}，只有這兩張有。`] : ['The same thing nobody asked for', `${list(v, lang)}, on these two only.`]; }
    case 'detail': return zh ? ['同一個細節', `一張寫「${t.inA}」，一張寫「${t.inB}」。你沒提過。`] : ['The same small detail', `\u201c${t.inA}\u201d on one, \u201c${t.inB}\u201d on the other. You never mentioned it.`];
    case 'reference': return zh ? ['同一個單號', `兩張都印著 ${t.value}。`] : ['The same reference number', `Both papers print ${t.value}.`];
    case 'wording': return zh ? [`${t.rows.length} 項品名一字不差`, '別家都不這樣寫。'] : [`${t.rows.length} items named word for word the same`, 'Nobody else words them so.'];
    case 'name-leak': return zh ? [`${t.on} 的紙上有另一家的名字`, `「${t.found}」出現在 ${t.on} 的內容裡。`] : [`Another firm\u2019s name on ${t.on}`, `\u201c${t.found}\u201d appears in ${t.on}\u2019s text.`];
    case 'contact': return zh ? ['同一個電話、信箱或帳號', `兩張都印著 ${t.value}。`] : ['The same phone, email or account', `Both papers print ${t.value}.`];
    case 'phrase': return zh ? ['同一句少見的話', `「${t.text}」`] : ['The same unusual sentence', `\u201c${t.text}\u201d`];
    case 'file': return zh ? ['檔案出自同一個人', [t.author ? `作者都是「${t.author}」。` : '', t.minutesApart !== undefined ? `相隔 ${t.minutesApart} 分鐘存檔。` : ''].join('')] : ['The files share a signature', [t.author ? `Both name \u201c${t.author}\u201d as author. ` : '', t.minutesApart !== undefined ? `Saved ${t.minutesApart} minutes apart.` : ''].join('').trim()];
  }
}
export function explainedText(e: Explained, lang: Lang): [string, string] {
  const zh = lang === 'zh';
  switch (e.kind) {
    case 'typo': return e.why === 'common' ? (zh ? [e.written, '很多人都會寫錯'] : [e.written, 'a very common slip']) : zh ? [e.written, '你的詢價單先寫錯的'] : [e.written, 'you wrote it first'];
    case 'usual': return zh ? [e.text, '這一行多半都這樣寫'] : [e.text, 'most firms in the trade write that'];
    case 'software': return zh ? [`檔案作者「${e.name}」`, '是軟體的名字'] : [`File author \u201c${e.name}\u201d`, 'that is the software'];
    case 'numbering': return zh ? ['編號跳號', '跟你的詢價單一樣'] : ['The gap in the numbering', 'copied from your request'];
    case 'quantities': return zh ? [`${e.count} 項數量相同`, e.why === 'request' ? '是你開的數量' : '同一個工程本來就一樣'] : [`${e.count} equal quantities`, e.why === 'request' ? 'you set them' : 'same job, same amounts'];
    case 'phrase': return [e.text, e.why === 'request' ? (zh ? '照抄你的詢價單' : 'copied from your request') : zh ? '大家都這樣寫' : 'everybody writes that'];
  }
}
/** One ordinary question that an honest firm answers in a second. */
export function question(p: PairResult, b: Sheet, lang: Lang): string {
  const zh = lang === 'zh';
  const num = p.traces.find((t) => t.kind === 'numbering');
  if (num?.kind === 'numbering' && num.missing.length) return zh ? `你們的報價單沒有第 ${num.missing[0]} 項，那一項原本是什麼？` : `Your quote has no line ${num.missing[0]}. What was it?`;
  const ar = p.traces.find((t) => t.kind === 'arithmetic');
  if (ar) return zh ? '可以麻煩你們把總計重新加一次，附上算式給我嗎？' : 'Could you add up your total again and send me the working?';
  const ra = p.traces.find((t) => t.kind === 'ratio' || t.kind === 'same-price');
  if (ra && 'rows' in ra) {
    const top = [...ra.rows].sort((x, y) => (b.lines[y.b].amount ?? 0) - (b.lines[x.b].amount ?? 0))[0];
    return zh ? `「${b.lines[top.b].name}」這一項的單價是怎麼算出來的？材料和工錢各多少？` : `How did you arrive at the price for \u201c${b.lines[top.b].name}\u201d? What is material and what is labour?`;
  }
  return zh ? '這張報價單是誰做的？我想直接請教他一個細節。' : 'Who prepared this quote? I\u2019d like to ask them about one detail.';
}
