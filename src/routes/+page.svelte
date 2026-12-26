<script lang="ts">
  import { onMount, tick } from 'svelte';
  import type { Sheet, Trace } from '../lib/engine';
  import { judge, type Shown } from '../lib/judge';
  import { samples } from '../lib/samples';
  import { traceText, ui } from '../lib/ui/copy';
  import { linedUp } from '../lib/ui/format';
  import Editor from '../lib/ui/Editor.svelte';
  import Findings from '../lib/ui/Findings.svelte';
  import Intake from '../lib/ui/Intake.svelte';
  import Ledger from '../lib/ui/Ledger.svelte';
  import { say, setLang, startLang } from '../lib/ui/lang.svelte';
  import Overlay from '../lib/ui/Overlay.svelte';
  import Paper from '../lib/ui/Paper.svelte';
  import PriceRule from '../lib/ui/PriceRule.svelte';

  const t = $derived(ui[say.lang]);
  let mine = $state<Shown | null>(null), unread = $state<string[]>([]);
  let example = $state<Shown>(structuredClone(samples.en));
  let edited = $state(false), lit = $state(false), ratio = $state(1), touched = $state(false), chosen = $state<string | null>(null), editing = $state('C');
  let focus = $state.raw<Trace | null>(null), known = $state<string[]>([]), stage: HTMLElement;
  const it = $derived(mine ?? example);
  const result = $derived(judge($state.snapshot(it) as Shown));
  const pair = $derived(result.pairs.find((p) => p.a + p.b === chosen) ?? result.top ?? result.pairs[0]);
  const top = $derived(result.top ?? result.pairs[0]);
  const at = (id: string) => it.sheets.find((s) => s.id === id)!;
  const found = $derived(pair.traces.find((x) => x.kind === 'ratio'));
  const lined = $derived(linedUp(at(pair.a).lines, at(pair.b).lines, pair.rows, ratio));
  const calm = () => matchMedia('(prefers-reduced-motion: reduce)').matches;

  // when somebody switches language, the example changes with it, unless they are in the middle of forging it
  $effect(() => { const l = say.lang; if (!edited && !mine) example = structuredClone(samples[l]); });
  onMount(startLang);

  let sweep = 0;
  function goTo(target: number, wait = 0) {
    cancelAnimationFrame(sweep);
    if (calm()) { ratio = target; return; }
    const from = ratio, t0 = performance.now() + wait, ms = 1400;
    const step = (now: number) => { const k = Math.min(1, Math.max(0, (now - t0) / ms)); ratio = k === 1 ? target : Math.round((from + (target - from) * (1 - Math.pow(1 - k, 4))) * 200) / 200; if (k < 1) sweep = requestAnimationFrame(step); };
    sweep = requestAnimationFrame(step);
  }
  async function light(on: boolean) {
    lit = on; focus = null; cancelAnimationFrame(sweep); ratio = 1; touched = false;
    await tick(); stage.querySelector<HTMLElement>('.switch')?.focus({ preventScroll: true });
    if (on) { stage.scrollIntoView({ behavior: calm() ? 'auto' : 'smooth', block: 'start' }); if (found?.kind === 'ratio') goTo(found.ratio, 1500); }
  }
  function pick(id: string) { chosen = id; focus = null; const r = result.pairs.find((p) => p.a + p.b === id)?.traces.find((x) => x.kind === 'ratio'); goTo(r?.kind === 'ratio' ? r.ratio : 1); }
  $effect(() => { if (focus?.kind === 'ratio') goTo(focus.ratio); });

  function reset() { edited = false; example = structuredClone(samples[say.lang]); }
  const C = $derived(it.sheets.find((s) => s.id === editing) ?? it.sheets[it.sheets.length - 1]);
  const pairAC = $derived(result.pairs.find((p) => p.a === 'A' && p.b === 'C'));
  const slip = $derived(say.lang === 'zh' ? ['保故', '保固'] : ['hingers', 'hinges']);
  const act = { typo: () => { edited = true; C.notes = C.notes.map((n) => n.replace(slip[0], slip[1])); }, no: () => { edited = true; C.lines.forEach((l, i) => (l.no = i + 1)); },
    price: () => { edited = true; const k = [1.03, 0.96, 1.05, 0.98, 0.95, 1.04, 0.97, 1.06]; C.lines.forEach((l, i) => { const g = say.lang === 'zh' ? 10 : 0.5; l.unitPrice = Math.round((l.unitPrice! * k[i % 8]) / g) * g; l.amount = Math.round(l.unitPrice * (l.qty ?? 1) * 100) / 100; }); const s = C.lines.reduce((x, l) => x + l.amount!, 0); C.subtotal = Math.round(s * 100) / 100; C.tax = Math.round(s * 5) / 100; C.total = Math.round((C.subtotal + C.tax) * 100) / 100; } };
  async function ready(c: Shown, left: string[]) { mine = c; unread = left; known = []; chosen = null; editing = c.sheets[0].id; await light(true); }
  function back() { mine = null; chosen = null; known = []; editing = 'C'; reset(); void light(false); }
  const tint = (id: string) => `var(--${{ A: 'white', B: 'canary', C: 'pink', D: 'green' }[id] ?? 'white'})`;
</script>

<svelte:head>
  <title>{t.title}: {t.h1a} {t.h1b}</title>
  <meta name="description" content={t.lead} />
</svelte:head>

<main>
  <section class={["room", { lit }]} bind:this={stage}>
    <header class="wrap">
      <span class="brand"><svg viewBox="0 0 34 34" width="34" height="34" aria-hidden="true"><rect x="2" y="2" width="21" height="26" fill="#fdfefb" /><rect x="6" y="4" width="21" height="26" fill="#ffe14d" /><rect x="10" y="6" width="21" height="26" fill="#f7a9c0" /><path d="M14 13h13M14 18h13M14 23h8" stroke="#1b2a8c" stroke-width="2.4" /></svg>{t.title}</span>
      <nav><a href="/evidence">{t.tests}</a><button onclick={() => setLang(say.lang === 'en' ? 'zh' : 'en')} lang={say.lang === 'en' ? 'zh-Hant' : 'en'}>{t.other}</button></nav>
    </header>

    {#if !lit}
      <div class="wrap desk">
        <div class="words">
          <h1><span class="ink" data-t={t.h1a}>{t.h1a}</span> <span class="ink" data-t={t.h1b}>{t.h1b}</span></h1>
          <p class="lead">{t.lead}</p>
          <div class="start">
            <button class="switch" onclick={() => light(true)}><span class="plate" aria-hidden="true"><span class="rocker"></span></span><span>{t.on}</span></button>
            <a class="own" href="#mine">{t.mine}</a>
          </div>
          {#if !mine}<p class="small">{t.sampleNote}</p>{/if}
        </div>
        <div class="pile">
          {#each it.sheets as s, i (s.id)}<div class="put n{i}" style:--tint={tint(s.id)}><Paper sheet={s} skin={s.id === 'C' || s.id === 'D' ? 'studio' : 'desk'} /></div>{/each}
        </div>
      </div>
    {:else}
      <h1 class="vh">{t.h1a} {t.h1b}</h1>
      {#if mine}<div class="wrap sum"><p>{t.sum(top.a, top.b, top.verdict === 'one-draft', result.pairs.length)}</p>{#if unread.length}<p class="unread"><strong>{t.unread(unread)}</strong></p>{/if}</div>{/if}
      <div class="wrap table">
        <div class="left">
          <div class="bar">
            <div class="pairs" role="group" aria-label={t.pair}>
              {#each result.pairs as p (p.a + p.b)}
                <button aria-pressed={p === pair} onclick={() => pick(p.a + p.b)}><span class="chip" aria-hidden="true"><i style:background="var(--ink-{p.a.toLowerCase()})"></i><i style:background="var(--ink-{p.b.toLowerCase()})"></i></span>{p.a} {t.and} {p.b}{#if p.traces.length}<b class="n">{p.traces.length}</b>{/if}</button>
              {/each}
            </div>
            <button class="switch down" onclick={() => light(false)}><span class="plate" aria-hidden="true"><span class="rocker"></span></span><span>{t.off}</span></button>
          </div>
          <p class="legend"><span style:color="var(--on-{pair.a.toLowerCase()})">{pair.a}</span> {t.and} <span style:color="var(--on-{pair.b.toLowerCase()})">{pair.b}</span>{t.legend}</p>
          <div class="lamp">
            {#key pair.a + pair.b + (mine ? 'm' : 'e')}<Overlay a={at(pair.a)} b={at(pair.b)} {pair} {ratio} {focus} />{/key}
          </div>
          {#if lined.of >= 2 && (!mine || found)}<PriceRule bind:value={ratio} of={lined.of} lined={lined.n} sheet={pair.a} ontouch={() => { touched = true; cancelAnimationFrame(sweep); }} />{/if}
          <a class="jump" href="#ledger-h">{t.ledger.jump}</a>
        </div>
        <Findings {pair} sheets={it.sheets} request={it.request} demo={!mine} bind:focus bind:known />
      </div>
      <div class="wrap below"><Ledger sheets={it.sheets} groups={it.table?.length ? it.table : it.groups} {result} {pair} {focus} title={mine ? t.ledger.yours : it.request.split('\n')[0]} /></div>
    {/if}
  </section>

  <section class="leaf" id="fool" style:--paper="var(--canary)" style:--above={lit ? 'var(--night)' : 'var(--mint-deep)'}>
    <div class="wrap forge">
      <div>
        <h2>{mine ? t.checkH : t.foolH}</h2>
        <p>{mine ? t.checkP : t.foolP}</p>
        {#if mine}
          <div class="tabs" role="group" aria-label={t.checkH}>{#each it.sheets as s (s.id)}<button class={["stamp", { solid: editing === s.id }]} aria-pressed={editing === s.id} onclick={() => (editing = s.id)}>{s.id}</button>{/each}</div>
          <button class="stamp" onclick={back}>{t.back}</button>
        {:else if pairAC}
          <p class="count" aria-live="polite"><b>{pairAC.traces.length}</b><span>{t.left3(pairAC.traces.length)}</span></p>
          <ul class="left-over">{#each pairAC.traces as x, i (i)}<li>{traceText(x, pairAC, say.lang)[0]}</li>{/each}</ul>
          <div class="tabs">
            <button class="stamp" onclick={act.typo}>{t.fixTypo}</button><button class="stamp" onclick={act.no}>{t.fixNo}</button><button class="stamp" onclick={act.price}>{t.fixPrice}</button>
            {#if edited}<button class="stamp solid" onclick={reset}>{t.undo}</button>{/if}
          </div>
          {#if pairAC.traces.length === 0}<p class="beat">{t.beat}</p>{/if}
        {/if}
      </div>
      <div style:--tint={tint(C.id)} oninput={() => (edited = true)}>{#key C.id + (mine ? 'm' : say.lang)}<Editor sheet={C} />{/key}</div>
    </div>
  </section>

  <section class="leaf" id="mine" style:--paper="var(--pink)" style:--above="var(--canary)">
    <div class="wrap"><h2>{t.mineH}</h2><p>{t.mineP}</p><Intake onready={ready} /></div>
  </section>

  <section class="leaf" style:--paper="var(--white)" style:--above="var(--pink)">
    <div class="wrap how">
      <h2>{t.howH}</h2>
      <dl>{#each t.how as [mark, h, d] (h)}<div><span class="specimen" aria-hidden="true"><i>{mark}</i><i>{mark}</i></span><dt>{h}</dt><dd>{d}</dd></div>{/each}</dl>
      <div class="two">
        <div><h3>{t.splitH}</h3><p>{t.splitP}</p></div>
        <div><h3>{t.blindH}</h3><ul>{#each t.blind as b (b)}<li>{b}</li>{/each}</ul></div>
      </div>
    </div>
  </section>
  <footer class="wrap"><p>{t.foot}</p><a href="/evidence">{t.tests}</a></footer>
</main>

<style>
  .room { min-height: 100svh; background: linear-gradient(to top, var(--mint-deep) 0 118px, var(--carbon) 118px 123px, var(--mint) 123px); transition: background-color 0.4s; display: flex; flex-direction: column; }
  .room.lit { background: var(--night); color: #eef3ff; --on-a: #8fb0ff; --on-b: #57d9a0; --on-c: #ff8f84; --on-d: #d79bf0; }
  header { display: flex; justify-content: space-between; align-items: center; padding-block: 1.1rem; }
  .brand { display: flex; align-items: center; gap: 0.6rem; font: 400 1.5rem/1 var(--display); }
  nav { display: flex; gap: 1.5rem; align-items: center; white-space: nowrap; } nav button { background: none; border: 0; padding: 0.6rem 0.2rem; text-decoration: underline; text-decoration-thickness: 2px; text-underline-offset: 0.22em; } nav a { padding-block: 0.6rem; }
  .desk { flex: 1; display: grid; grid-template-columns: minmax(0, 0.92fr) minmax(0, 1.08fr); gap: clamp(1.5rem, 4vw, 4rem); align-items: center; padding-block: 1rem 8.5rem; }
  .pile { margin-bottom: -4.5rem; }
  h1 { font-size: clamp(2.7rem, 1rem + 5.2vw, 5.6rem); line-height: 1.02; letter-spacing: -0.01em; }
  :global(:lang(zh-Hant)) h1 { font-size: clamp(3.1rem, 1rem + 6.6vw, 7rem); line-height: 1.12; letter-spacing: 0; } :global(:lang(zh-Hant)) .ink::after { translate: 0.032em 0.024em; }
  .ink { display: block; position: relative; width: fit-content; color: var(--ink-a); mix-blend-mode: multiply; }
  .ink::after { content: attr(data-t); position: absolute; inset: 0; color: var(--ink-c); mix-blend-mode: multiply; translate: 0.055em 0.04em; transition: translate 0.5s var(--out); }
  .desk:has(.switch:hover) .ink::after, .desk:has(.switch:focus-visible) .ink::after { translate: 0 0; }
  .lead { font-size: clamp(1.1rem, 1rem + 0.5vw, 1.35rem); line-height: 1.5; margin-top: 1.5rem; max-width: 34ch; } :global(:lang(zh-Hant)) .lead { max-width: 22em; }
  .start { display: flex; align-items: center; flex-wrap: wrap; gap: 1rem 2rem; margin-top: 2rem; } .own { padding-block: 0.6rem; font-weight: 700; } .small { margin-top: 1rem; font-size: 1rem; }
  .switch { display: inline-flex; align-items: center; gap: 1rem; background: none; border: 0; padding: 0; font-weight: 700; font-size: 1.2rem; text-align: left; }
  .plate { display: grid; place-items: center; width: 62px; height: 88px; background: #f6f1df; border-radius: 6px; box-shadow: inset 0 0 0 1.5px #cfc6a8, 0 6px 14px -6px rgb(20 40 60 / 0.55); }
  .rocker { width: 28px; height: 46px; border-radius: 4px; background: linear-gradient(#fffdf4 0 48%, #ddd4b6 52%); box-shadow: inset 0 0 0 1.5px #b9ae8a; transition: background 0.15s; }
  .switch:hover .rocker { background: linear-gradient(#efe7ca 0 48%, #fffdf4 52%); } .switch:active .rocker, .down .rocker { background: linear-gradient(#ddd4b6 0 48%, #fffdf4 52%); }
  .down { font-size: 1rem; gap: 0.7rem; } .down .plate { width: 36px; height: 50px; } .down .rocker { width: 16px; height: 27px; }
  .pile { position: relative; aspect-ratio: 1 / 0.86; }
  .put { position: absolute; width: 58%; transition: translate 0.5s var(--out), rotate 0.5s var(--out); } .put:hover { translate: 0 -10px; }
  .n0 { left: 0; top: 1%; rotate: -3.5deg; } .n1 { left: 40%; top: -3%; rotate: 2.6deg; } .n2 { left: 20%; top: 35%; rotate: -0.8deg; } .n3 { left: 44%; top: 42%; rotate: 3deg; }
  .table { display: grid; grid-template-columns: minmax(0, 1.55fr) minmax(0, 1fr); gap: clamp(1.75rem, 3.5vw, 3.5rem); align-items: start; padding-block: 0.5rem 3rem; }
  .left { display: grid; grid-template-columns: minmax(0, 1fr); gap: 1.1rem; }
  @media (min-width: 941px) and (min-height: 800px) { .left { position: sticky; top: 1rem; } }
  .bar { display: flex; justify-content: space-between; align-items: center; gap: 1rem; flex-wrap: wrap; }
  .pairs { display: flex; flex-wrap: wrap; gap: 0.5rem; } .pairs button { display: flex; align-items: center; gap: 0.6rem; min-height: 46px; padding: 0.4rem 0.9rem; background: none; border: 2px solid rgb(238 243 255 / 0.35); border-radius: 3px; font-weight: 700; }
  .pairs .n { min-width: 1.5rem; padding: 0 0.35rem; border-radius: 1rem; background: var(--canary); color: var(--night); font-size: 0.9rem; line-height: 1.5rem; text-align: center; }
  .sum { display: grid; gap: 0.8rem; padding-bottom: 1.25rem; } .sum p { margin: 0; max-width: none; font-size: 1.3rem; line-height: 1.4; font-weight: 700; } .unread strong { display: inline-block; padding: 0.7rem 1rem; background: var(--canary); color: var(--night); font-size: 1.15rem; line-height: 1.4; }
  .pairs button:hover { border-color: #eef3ff; } .pairs button[aria-pressed='true'] { background: var(--glass); border-color: var(--glass); color: var(--night); }
  .chip { position: relative; width: 26px; height: 20px; background: var(--glass); } .chip i { position: absolute; width: 14px; height: 14px; top: 1px; left: 2px; mix-blend-mode: multiply; } .chip i + i { top: 5px; left: 9px; }
  .lamp { container-type: inline-size; background: var(--glass); box-shadow: 0 0 0 10px #232c5c, 0 0 90px 10px rgb(255 250 214 / 0.34); margin: 10px; animation: warm 0.9s linear; }
  @keyframes warm { 0% { filter: brightness(0.12); } 12% { filter: brightness(0.9); } 20% { filter: brightness(0.25); } 38% { filter: brightness(1.05); } 46% { filter: brightness(0.6); } 100% { filter: none; } }
  .lamp :global(.one) { animation: from-left 1.1s var(--out) backwards; } .lamp :global(.two) { animation: from-right 1.1s var(--out) backwards; }
  @keyframes from-left { from { transform: translateX(-2.2em); } } @keyframes from-right { from { transform: translateX(2.2em); } }
  .below { padding-bottom: clamp(3.5rem, 6vw, 5.5rem); } .jump { justify-self: start; padding-block: 0.6rem; font-weight: 700; }
  .legend { font-size: 1rem; } .legend span { font-weight: 700; }
  .forge { display: grid; grid-template-columns: minmax(0, 0.8fr) minmax(0, 1.2fr); gap: clamp(1.75rem, 5vw, 5rem); align-items: start; } .forge > div:first-child { display: grid; gap: 1.1rem; justify-items: start; }
  .count { display: flex; align-items: center; gap: 1rem; font-weight: 700; } .count b { font: 400 clamp(5rem, 3rem + 7vw, 9rem)/0.9 var(--display); color: var(--red); font-variant-numeric: tabular-nums; }
  .left-over { width: 100%; } .left-over li { padding-block: 0.45rem; border-top: 2px solid var(--carbon); font-weight: 700; } .left-over li:last-child { border-bottom: 2px solid var(--carbon); }
  .tabs { display: flex; flex-wrap: wrap; gap: 0.6rem; } .beat { font-size: 1.15rem; font-weight: 700; }
  .how { display: grid; gap: clamp(2rem, 4vw, 3.5rem); } dl { margin: 0; display: grid; grid-template-columns: repeat(auto-fit, minmax(min(100%, 19rem), 1fr)); gap: clamp(2.25rem, 4vw, 3.75rem) clamp(2rem, 5vw, 4.5rem); }
  .specimen { display: grid; width: fit-content; font: 400 clamp(3.4rem, 2rem + 3.4vw, 5.25rem)/1.15 var(--dots); margin-bottom: 0.4rem; white-space: pre; } .specimen i { grid-area: 1 / 1; font-style: normal; mix-blend-mode: multiply; color: var(--ink-a); transition: translate 0.45s var(--out); } .specimen i + i { color: var(--ink-c); translate: 0.09em 0.06em; } dl div:hover .specimen i + i { translate: 0 0; } dt { font-weight: 700; font-size: 1.3rem; line-height: 1.35; } dd { margin: 0.2rem 0 0; max-width: 46ch; }
  .two { display: grid; grid-template-columns: 1.3fr 1fr; gap: clamp(2rem, 5vw, 5rem); } .two h3 { margin-bottom: 0.6rem; font-size: 1.3rem; } .two li { padding-block: 0.55rem; border-top: 2px solid var(--carbon); }
  footer { display: flex; flex-wrap: wrap; justify-content: space-between; gap: 0.5rem 2rem; padding-block: 2rem; }
  @media (max-width: 940px) {
    .desk, .table, .forge, .two { grid-template-columns: minmax(0, 1fr); }
    .desk { align-content: start; padding-top: 1.5rem; } .lamp { margin-inline: 6px; box-shadow: 0 0 0 6px #232c5c, 0 0 50px 6px rgb(255 250 214 / 0.3); }
  }
  @media (max-width: 520px) { .brand { font-size: 1.05rem; gap: 0.4rem; white-space: nowrap; } .brand svg { width: 26px; height: 26px; } nav { gap: 0.8rem; font-size: 0.9rem; }
    .bar { flex-wrap: nowrap; gap: 0.6rem; } .pairs { flex-wrap: nowrap; gap: 0.35rem; } .pairs button { padding: 0.35rem 0.6rem; font-size: 0.95rem; white-space: nowrap; } .chip { display: none; } .down > span:last-child { position: absolute; clip-path: inset(50%); width: 1px; height: 1px; overflow: hidden; white-space: nowrap; } .pile { aspect-ratio: 1 / 1.02; } .put { width: 72%; } .n1 { left: 28%; top: 12%; } .n2 { left: 6%; top: 38%; } }
</style>
