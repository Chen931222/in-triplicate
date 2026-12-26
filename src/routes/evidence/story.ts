export const story = {
  en: {
    h1: 'It failed three exams. Here they are.',
    lead: 'Each exam is sixty invented cases, two to four quotes each. The pass line was written down before the first one and never moved.',
    facts: [
      ['Who wrote them', 'A different AI writer each time. None of them was shown the rules, the code or an earlier exam.'],
      ['What passing means', 'Catch at least 24 of 30 cases that share a draft. Flag at most 1 of 30 that don\u2019t.'],
      ['What it leaves out', 'Reading the photo, which is a separate job. And real life: no real tender has gone through this yet.']
    ],
    pass: 'Passed', fail: 'Failed',
    caught: (n: number, of: number) => `Caught ${n} of ${of}`, needed: 'needed 24', wrong: (n: number, of: number) => `Wrongly flagged ${n} of ${of}`, allowed: 'allowed 1',
    runs: [
      ['First exam', 'Two quotes both said 41.6 square metres and nobody had told them the size. The rules had no way to notice.'],
      ['Second exam', 'It read quantities now. But the same fact said in other words slipped by, and lines with identical names weren\u2019t counted at all.'],
      ['Third exam', 'A second model now lists the facts two quotes share and guesses how rare each one is. Better, still short, and much weaker in Chinese (5 of 15) than in English (11 of 15). One honest pair was blamed for using the same trade phrases, another for buying the same fence panels and counting the same gaps.']
    ] as [string, string][],
    meansH: 'So what is it good for?',
    means: ['When it points at two quotes, a phone call is worth it. In the third exam it pointed 18 times and was right 16 times. Half of those cases were copies, though, and in real life far fewer are, so expect it to be wrong more often than that.', 'When it stays quiet, that means little. It missed 14 of 30.', 'Outside the exam, on 26 December 2026, it was given three real roofing quotes that a town in Colorado had published. It could not read a single one. After a repair it reads all three and sees nothing that says two of them came from one person. Nobody has told us whether that is right.', 'So it never says who did anything. It hands you one ordinary question, and an honest firm can answer it in ten seconds.'],
    keptH: 'What is kept', kept: ['Your files: never stored.', 'Marks: only if you press the button, only as scrambled fingerprints, and you can take them back before you leave the page.', 'A scrambled visitor count per day, so that nobody can use up the reader for everyone else.'],
    back: 'Back to the light table'
  },
  zh: {
    h1: '考了三次，三次都沒過',
    lead: '每次六十個編出來的案子，一案兩到四張報價單。及格線在第一次考之前就寫好，之後沒有動過。',
    facts: [
      ['誰出題', '每次換一個 AI 出題，都沒看過規則、程式和之前的考題。'],
      ['怎樣算及格', '同一份底稿打出來的 30 案，至少抓到 24 案。真的不相干的 30 案，最多錯怪 1 案。'],
      ['沒考到的', '讀照片是另一件事，不在裡面。還有真實世界：到現在還沒有一件真的採購案放上來過。']
    ],
    pass: '及格', fail: '不及格',
    caught: (n: number, of: number) => `${of} 案抓到 ${n} 案`, needed: '及格要 24 案', wrong: (n: number, of: number) => `${of} 案錯怪 ${n} 案`, allowed: '最多 1 案',
    runs: [
      ['第一次', '兩張都寫 41.6 平方公尺，可是沒有人告訴過他們多大。那時的規則根本不會注意這件事。'],
      ['第二次', '會看數量了。可是同一件事換句話說就漏掉，品名一字不差也沒有算進去。'],
      ['第三次', '多請一個模型列出兩張紙共有的事，再估每件事有多少見。進步了，還是不夠，而且中文（15 案抓到 5 案）比英文（15 案抓到 11 案）差很多。錯怪的兩案，一案是用了同樣的行話，一案是買了同一款圍籬、數到同樣的格數。']
    ] as [string, string][],
    meansH: '所以它能拿來做什麼？',
    means: ['它指著兩張紙的時候，值得打一通電話。第三次考試它指了 18 次，16 次是對的。不過考題有一半是抄的，真實世界沒那麼多，所以實際上會比這個更常指錯。', '它沒說話的時候，不代表什麼。30 案它漏了 14 案。', '考試以外，2026 年 12 月 26 日拿三張真的屋頂工程報價單給它看，是美國科羅拉多州一個小鎮自己公開的。一張都讀不出來。修好之後三張都讀得到，看不出哪兩張是同一個人寫的。對不對，沒有人告訴過我們。', '所以它從來不說誰做了什麼，只給你一個很普通的問題。老實的公司十秒鐘就答得出來。'],
    keptH: '留下了什麼', kept: ['你的檔案：不會存。', '記號：你按了才留，留的是打亂過的指紋，離開這一頁之前都可以收回。', '每天一個打亂過的訪客計數，免得有人把大家的額度用光。'],
    back: '回到燈桌'
  }
};
