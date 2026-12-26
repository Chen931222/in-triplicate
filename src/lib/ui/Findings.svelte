<script lang="ts">
  import { untrack } from 'svelte';
  import type { PairResult, Sheet, Trace } from '../engine';
  import { fingerprint, headOf, marksOf } from '../marks';
  import { explainedText, question, traceText, ui } from './copy';
  import { say } from './lang.svelte';
  let { pair, sheets, request, demo, focus = $bindable(null), known = $bindable([]) }: { pair: PairResult; sheets: Sheet[]; request: string; demo: boolean; focus: Trace | null; known: string[] } = $props();
  const id = (x: Trace) => `${pair.a}${pair.b}|${traceText(x, pair, 'en').join('|')}`;
  const toggle = (x: Trace) => (known = known.includes(id(x)) ? known.filter((k) => k !== id(x)) : [...known, id(x)]);
  const live = $derived(pair.traces.filter((x) => !known.includes(id(x))));
  const t = $derived(ui[say.lang]);
  const n = $derived(live.length);
  // the strong sentence needs the rules' top verdict, and still needs it after the buyer has explained some traces away
  const strong = $derived(pair.verdict === 'one-draft' && live.reduce((s, x) => s + x.points, 0) >= 3);
  const line = $derived(n === 0 ? (pair.traces.length ? t.allKnown(pair.a, pair.b) : t.none(pair.a, pair.b)) : strong ? t.share(pair.a, pair.b, n) : t.weak(pair.a, pair.b, n));
  const ask = $derived(question({ ...pair, traces: live }, sheets.find((s) => s.id === pair.b)!, say.lang));
  // the buyer's own slips, shown where the buyer wrote them
  const yours = $derived(pair.explained.flatMap((e) => {
    if (e.kind !== 'typo' || e.why !== 'request') return [];
    const text = request.split('\n').find((l) => l.toLowerCase().includes(e.written.toLowerCase())); if (!text) return [];
    const i = text.toLowerCase().indexOf(e.written.toLowerCase());
    return [[text.slice(0, i), text.slice(i, i + e.written.length), text.slice(i + e.written.length)]];
  }));
  /** One small thing that may be chance is no reason to ring anybody. */
  const worth = $derived(n > 0 && pair.verdict !== 'nothing');
  let copied = $state(false);
  async function copy() { try { await navigator.clipboard.writeText(ask); copied = true; setTimeout(() => (copied = false), 1800); } catch { /* the sentence is selectable */ } }

  type Seen = { cases: number; heads?: number } | 'loading' | 'off' | null;
  let seen = $state<Seen>(null), leaving = $state<'idle' | 'busy' | 'done' | 'fail'>('idle'), keys = $state<string[]>([]);
  const marks = $derived(marksOf({ ...pair, traces: live }).join('\n'));
  const heads = $derived(sheets.filter((s) => s.id === pair.a || s.id === pair.b).map((s) => headOf(s.letterhead)).join('\n'));
  const post = (b: object) => fetch('/api/marks', { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify(b), signal: AbortSignal.timeout(15000) });
  const hash = (s: string) => Promise.all(s.split('\n').map(fingerprint));
  $effect(() => {
    const m = marks, isDemo = demo, mine = untrack(() => keys.slice(-8)); void heads;
    leaving = 'idle';
    if (!m) { seen = null; return; }
    seen = 'loading';
    let live = true;
    const wait = setTimeout(async () => {
      try { const r = await post({ ask: 'seen', marks: await hash(m), mine, demo: isDemo }); if (!r.ok) throw 0; const j = await r.json(); if (live) seen = j; } catch { if (live) seen = 'off'; }
    }, 350);
    return () => { live = false; clearTimeout(wait); };
  });
  async function leave() {
    leaving = 'busy';
    try { const key = await fingerprint(crypto.randomUUID()); keys = [...keys, key]; const r = await post({ ask: 'leave', marks: await hash(marks), heads: await hash(heads), key }); leaving = r.ok ? 'done' : 'fail'; } catch { leaving = 'fail'; }
  }
  async function takeBack() { try { const r = await post({ ask: 'take-back', key: keys.at(-1) }); if (r.ok) leaving = 'idle'; } catch { /* stays as it is */ } }
</script>

<div class="found">
  <h2 aria-live="polite">{line}</h2>
  {#if !demo && !request.trim()}<p class="fine">{t.noRequest}</p>{/if}
  {#if pair.traces.length}
    <ul class="traces">
      {#each pair.traces as x, i (i)}
        {const [head, body] = $derived(traceText(x, pair, say.lang))}
        <li class={{ gone: known.includes(id(x)) }}>
          <button class={{ on: focus === x }} aria-pressed={focus === x} onclick={() => (focus = focus === x ? null : x)}><b>{head}</b><span>{body}</span></button>
          <button class="why" onclick={() => toggle(x)}>{known.includes(id(x)) ? t.knownBack : t.known}</button>
        </li>
      {/each}
    </ul>
    <p class="fine">{worth ? t.caution : t.noneNote}</p>
  {:else}<p class="fine">{t.noneNote}</p>{/if}
  {#if pair.explained.length}
    <div class="no">
      <h3>{t.noCount}</h3>
      <ul>{#each pair.explained as e, i (i)}{const [w, why] = $derived(explainedText(e, say.lang))}<li><b>{w}</b><span>{why}</span></li>{/each}</ul>
      {#each yours as y, i (i)}<p class="slip"><small>{t.yours}</small>{y[0]}<mark>{y[1]}</mark>{y[2]}</p>{/each}
    </div>
  {/if}
  {#if worth}
    <div class="ask">
      <h3>{t.ask}</h3>
      <blockquote>{ask}</blockquote>
      <div class="act"><button class="stamp" onclick={copy}>{copied ? t.copied : t.copy}</button><span>{t.askNote}</span></div>
    </div>
    <div class="seen" aria-live="polite">
      <h3>{t.seen}</h3>
      {#if !marks}<p>{t.noMarks}</p>
      {:else if seen === 'loading' || seen === null}<p>{t.seenLoading}</p>
      {:else if seen === 'off'}<p>{t.seenOff}</p>
      {:else}
        <p><strong>{!seen.cases ? t.seenNone : demo ? t.seenHit(seen.cases, seen.heads ?? 0) : t.seenHitOwn(seen.cases)}</strong> {#if demo && seen.cases}{t.seenDemo}{/if}</p>
        {#if demo}<p class="fine">{t.leaveSample}</p>
        {:else if leaving === 'done'}<div class="act"><strong>{t.left}</strong><button class="stamp" onclick={takeBack}>{t.takeBack}</button></div>
        {:else}<div class="act"><button class="stamp" disabled={leaving === 'busy'} onclick={leave}>{leaving === 'busy' ? t.leaving : t.leave}</button><span>{leaving === 'fail' ? t.leaveFail : t.leaveNote}</span></div>{/if}
      {/if}
    </div>
  {/if}
</div>

<style>
  .found { display: grid; gap: 1.75rem; color: #eef3ff; --fill: var(--canary); --on: var(--night); }
  h2 { font-size: clamp(1.65rem, 1.1rem + 1.5vw, 2.35rem); line-height: 1.2; }
  h3 { font-size: 1.15rem; margin-bottom: 0.5rem; color: var(--canary); }
  .traces { display: grid; border-top: 1px solid rgb(238 243 255 / 0.3); }
  .traces li { border-bottom: 1px solid rgb(238 243 255 / 0.3); }
  .traces li { display: grid; grid-template-columns: 1fr auto; align-items: center; }
  .gone > button:first-child { opacity: 0.45; text-decoration: line-through; }
  .traces .why { width: auto; font-size: 0.9rem; text-decoration: underline; text-underline-offset: 0.2em; color: #c3cdea; white-space: nowrap; text-align: right; }
  .traces button { display: grid; gap: 0.1rem; width: 100%; text-align: left; padding: 0.8rem 0.75rem; margin: 0; background: none; border: 0; line-height: 1.45; transition: background-color 0.18s, color 0.18s; }
  .traces b { font-size: 1.125rem; }
  .traces button:hover { background: rgb(238 243 255 / 0.12); }
  .traces button.on { background: var(--canary); color: var(--night); }
  .fine { font-size: 0.95rem; color: #c3cdea; }
  .no li { display: grid; grid-template-columns: minmax(6rem, auto) 1fr; gap: 0.75rem; line-height: 1.6; } .no li b { font-weight: 400; } .no span { color: #c3cdea; text-align: right; }
  .slip { margin-top: 0.9rem; padding: 0.7rem 1rem 0.8rem; background: var(--mint); color: #23242c; font: 400 1.05rem/1.5 'Courier Prime', Iansui, monospace; rotate: -0.7deg; } .slip small { display: block; font: 400 0.875rem/1.5 var(--sans); } .slip mark { background: var(--canary); color: inherit; padding-inline: 0.15em; }
  blockquote { margin: 0 0 0.9rem; font-size: 1.3rem; line-height: 1.4; font-weight: 700; text-wrap: balance; }
  .act { display: flex; flex-wrap: wrap; align-items: center; gap: 0.6rem 1rem; } .act span { flex: 1 1 14rem; font-size: 0.95rem; color: #c3cdea; line-height: 1.45; }
  .seen { display: grid; gap: 0.6rem; } .seen h3 { margin: 0; }
</style>
