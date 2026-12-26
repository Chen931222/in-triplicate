<script lang="ts">
  import { onMount } from 'svelte';
  import { say, setLang, startLang } from '../../lib/ui/lang.svelte';
  import { ui } from '../../lib/ui/copy';
  import { story } from './story';
  let { data } = $props();
  const runs = $derived(data.runs);
  const t = $derived(story[say.lang]), u = $derived(ui[say.lang]);
  const paper = ['var(--white)', 'var(--canary)', 'var(--pink)', 'var(--white)'];
  onMount(startLang);
</script>

<svelte:head><title>{u.tests} | {u.title}</title><meta name="description" content={t.lead} /></svelte:head>

{#snippet mark(on: boolean, bad: boolean)}
  <svg viewBox="0 0 30 24" width="30" height="24" class={{ bad }}><rect x="3" y="3" width="15" height="15" fill="var(--ink-a)" /><rect x={on ? 3 : 12} y={on ? 3 : 7} width="15" height="15" fill="var(--ink-c)" /></svg>
{/snippet}

<main>
  <section class="top">
    <header class="wrap"><a class="brand" href="/">{u.title}</a><button onclick={() => setLang(say.lang === 'en' ? 'zh' : 'en')} lang={say.lang === 'en' ? 'zh-Hant' : 'en'}>{u.other}</button></header>
    <div class="wrap intro"><h1>{t.h1}</h1><p class="lead">{t.lead}</p></div>
    <dl class="wrap facts">{#each t.facts as [h, d] (h)}<div><dt>{h}</dt><dd>{d}</dd></div>{/each}</dl>
  </section>

  {#each runs as s, i (i)}
    {const passed = $derived(s.caught >= 24 && s.wrong <= 1)}
    <section class="leaf" style:--paper={paper[i]} style:--above={i ? paper[i - 1] : 'var(--mint)'}>
      <div class="wrap run">
        <div class="tell"><h2>{t.runs[i][0]}</h2><p class="verdict">{passed ? t.pass : t.fail}</p><p>{t.runs[i][1]}</p></div>
        <div class="grids">
          <figure>
            <figcaption><b>{t.caught(s.caught, s.shared)}</b> <span>{t.needed}</span></figcaption>
            <div class="marks" aria-hidden="true">{#each s.left as x, j (j)}{@render mark(x, false)}{/each}</div>
          </figure>
          <figure>
            <figcaption><b>{t.wrong(s.wrong, s.independent)}</b> <span>{t.allowed}</span></figcaption>
            <div class="marks" aria-hidden="true">{#each s.right as x, j (j)}{@render mark(x, x)}{/each}</div>
          </figure>
        </div>
      </div>
    </section>
  {/each}

  <section class="leaf" style:--paper="var(--mint)" style:--above={paper[runs.length - 1]}>
    <div class="wrap means">
      <div><h2>{t.meansH}</h2>{#each t.means as p, i (i)}<p>{p}</p>{/each}</div>
      <div><h3>{t.keptH}</h3><ul>{#each t.kept as k (k)}<li>{k}</li>{/each}</ul></div>
    </div>
    <p class="wrap back"><a href="/">{t.back}</a></p>
  </section>
</main>

<style>
  .top { padding-bottom: clamp(3rem, 6vw, 5rem); }
  header { display: flex; justify-content: space-between; align-items: center; padding-block: 1.1rem; } header button { background: none; border: 0; padding: 0.6rem 0.2rem; text-decoration: underline; text-decoration-thickness: 2px; text-underline-offset: 0.22em; }
  .brand { font: 400 1.5rem/1 var(--display); text-decoration: none; padding-block: 0.6rem; }
  .intro { display: grid; grid-template-columns: minmax(0, 1.25fr) minmax(0, 1fr); gap: 1.5rem clamp(2rem, 6vw, 6rem); align-items: end; padding-block: clamp(2rem, 6vw, 5rem) clamp(2rem, 5vw, 4rem); }
  h1 { font-size: clamp(2.5rem, 1rem + 4.6vw, 5rem); line-height: 1.04; } .lead { font-size: 1.2rem; }
  .facts { display: grid; grid-template-columns: repeat(auto-fit, minmax(min(100%, 16rem), 1fr)); gap: 1.5rem clamp(2rem, 4vw, 4rem); margin-block: 0; } .facts div { border-top: 2px solid var(--carbon); padding-top: 0.8rem; } dt { font-weight: 700; } dd { margin: 0; }
  .run { display: grid; grid-template-columns: minmax(0, 0.75fr) minmax(0, 1.25fr); gap: clamp(1.75rem, 5vw, 5rem); }
  .tell { display: grid; gap: 0.9rem; align-content: start; } .verdict { font: 700 1.25rem/1.3 var(--sans); color: #8d1710; }
  .grids { display: grid; gap: 2.25rem; } figure { margin: 0; } figcaption { display: flex; flex-wrap: wrap; gap: 0 1rem; align-items: baseline; margin-bottom: 0.7rem; } figcaption b { font-size: 1.35rem; }
  .marks { display: flex; flex-wrap: wrap; gap: 0.35rem 0.6rem; max-width: 42rem; } .marks rect { mix-blend-mode: multiply; } svg { overflow: visible; isolation: auto; } .bad { outline: 2.5px solid var(--red); outline-offset: 2px; }
  .means { display: grid; grid-template-columns: 1.4fr 1fr; gap: clamp(2rem, 6vw, 6rem); } .means p { margin-top: 1rem; } .means li { padding-block: 0.6rem; border-top: 2px solid var(--carbon); } .means h3 { margin-bottom: 0.6rem; }
  .back { margin-top: 3rem; font-weight: 700; }
  @media (max-width: 860px) { .intro, .run, .means { grid-template-columns: minmax(0, 1fr); } }
</style>
