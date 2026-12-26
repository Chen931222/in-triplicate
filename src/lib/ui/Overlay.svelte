<script lang="ts">
  import type { PairResult, Sheet, Trace } from '../engine';
  import { ui } from './copy';
  import { say } from './lang.svelte';
  import { amount, around, hasCents, money } from './format';
  let { a, b, pair, ratio, focus = null }: { a: Sheet; b: Sheet; pair: PairResult; ratio: number; focus?: Trace | null } = $props();
  const t = $derived(ui[say.lang]);
  const cents = $derived(hasCents(a) || hasCents(b));
  const price = (s: Sheet, i: number) => s.lines[i]?.unitPrice ?? s.lines[i]?.amount ?? null;
  type Row = { kind: 'line'; a: number | null; b: number | null } | { kind: 'gap'; n: number };
  const rows = $derived.by(() => {
    const pa = new Map(pair.rows.map((r) => [r.a, r.b])), usedB = new Set(pair.rows.map((r) => r.b));
    const num = pair.traces.find((x) => x.kind === 'numbering');
    const gaps = num?.kind === 'numbering' ? [...num.missing] : [];
    const out: Row[] = [];
    a.lines.forEach((l, i) => {
      while (gaps.length && l.no !== null && l.no > gaps[0]) out.push({ kind: 'gap', n: gaps.shift()! });
      out.push({ kind: 'line', a: i, b: pa.get(i) ?? null });
    });
    b.lines.forEach((_, i) => { if (!usedB.has(i)) out.push({ kind: 'line', a: null, b: i }); });
    return out;
  });
  const shown = (i: number | null) => { const v = i === null ? null : price(a, i); return v === null ? '' : money(cents ? Math.round(v * ratio * 100) / 100 : Math.round(v * ratio), cents); };
  const same = (x: string, y: string) => !!x && x === y;
  const strips = $derived(pair.traces.flatMap((x) => {
    const needle = x.kind === 'typo' ? [x.written, x.written] : x.kind === 'detail' ? [x.inA, x.inB] : x.kind === 'phrase' ? [x.text, x.text] : x.kind === 'reference' || x.kind === 'contact' ? [x.value, x.value] : null;
    if (!needle) return [];
    const p = around(a, needle[0]), q = around(b, needle[1]);
    return p && q ? [{ x, p, q }] : [];
  }));
  const dim = (r: Row) => {
    if (!focus) return false;
    if (focus.kind === 'numbering') return r.kind !== 'gap';
    if (focus.kind === 'ratio' || focus.kind === 'same-price') return r.kind === 'gap' || !focus.rows.some((q) => q.a === r.a);
    if (focus.kind === 'quantity') return r.kind === 'gap' || !focus.values.some((v) => v.row.a === r.a);
    if (focus.kind === 'unasked') return r.kind === 'gap' || !focus.items.some((v) => v.row.a === r.a);
    return true;
  };
</script>

<div class="glass" style:--one="var(--ink-{a.id.toLowerCase()})" style:--two="var(--ink-{b.id.toLowerCase()})">
  <div class="row top" aria-hidden="true"><span>{t.no}</span><span>{t.item}</span><span class="r">{t.qty}</span><span class="r">{t.price}</span></div>
  {#each rows as r, i (i)}
    {#if r.kind === 'gap'}
      <div class={["row gap", { dim: dim(r) }]}><span></span><span>{t.noItem(r.n)}</span></div>
    {:else}
      {const la = $derived(r.a === null ? null : a.lines[r.a])}
      {const lb = $derived(r.b === null ? null : b.lines[r.b])}
      {const pa = $derived(shown(r.a))}
      {const pb = $derived(lb ? money(price(b, r.b!), cents) : '')}
      <div class={["row", { dim: dim(r), lock: same(pa, pb) }]}>
        <span class="cell c"><i class="one">{la?.no ?? ''}</i><i class="two">{lb?.no ?? ''}</i></span>
        <span class="cell name"><i class="one">{la?.name ?? ''}</i><i class="two">{lb?.name ?? ''}</i></span>
        <span class="cell r"><i class="one">{amount(la?.qty ?? null)}</i><i class="two">{amount(lb?.qty ?? null)}</i></span>
        <span class="cell r p"><i class="one">{pa}</i><i class="two">{pb}</i></span>
      </div>
    {/if}
  {/each}
  {#each strips as s, i (i)}
    <div class={["strip", { dim: focus !== null && focus !== s.x }]}>
      {#each [['one', s.p], ['two', s.q]] as const as [k, v] (k)}
        <span class={k}><span class="before"><span>{v[0]}</span></span><span class="hit">{v[1]}</span><span class="after">{v[2]}</span></span>
      {/each}
    </div>
  {/each}
</div>

<style>
  .glass { padding: clamp(0.75rem, 2cqw, 1.5rem) clamp(0.6rem, 2.4cqw, 1.75rem) clamp(1rem, 2.6cqw, 2rem); font: 400 var(--dot, 24px)/1 var(--dots); color: #23242c; }
  .row { display: grid; grid-template-columns: 1.9em minmax(0, 1fr) 3em 5.6em; gap: 0 0.5em; align-items: center; height: 1.62em; border-bottom: 1px solid rgb(27 42 140 / 0.16); transition: opacity 0.25s; }
  .top span { white-space: nowrap; } .top { font: 700 0.875rem/1 var(--sans); height: 2.2em; grid-template-columns: calc(1.9 * var(--dot, 24px)) minmax(0, 1fr) calc(3 * var(--dot, 24px)) calc(5.6 * var(--dot, 24px)); gap: 0 calc(0.5 * var(--dot, 24px)); }
  .cell { display: grid; overflow: hidden; white-space: nowrap; }
  .cell i { grid-area: 1 / 1; font-style: normal; mix-blend-mode: multiply; padding-block: 0.12em; }
  .one { color: var(--one); } .two { color: var(--two); }
  .c { text-align: center; } .r { text-align: right; }
  .p i { transition: translate 0.25s var(--out); }
  .row:not(.lock) .p .one { translate: -2px 1px; }
  .row.lock .p { background: linear-gradient(rgb(255 225 77 / 0.75), rgb(255 225 77 / 0.75)) center / 100% 1.25em no-repeat; }
  .gap { height: 1.75em; }
  .gap span:last-child { grid-column: 2 / -1; border: 2px dashed var(--red); color: var(--red); font: 700 0.875rem/1 var(--sans); padding: 0.5em 0.75em; justify-self: start; }
  .strip { display: grid; margin-top: 0.7em; padding-top: 0.55em; transition: opacity 0.25s; overflow: hidden; }
  .strip + .strip { margin-top: 0.2em; }
  .strip > span { grid-area: 1 / 1; display: grid; grid-template-columns: minmax(0, 1fr) auto minmax(0, 1fr); mix-blend-mode: multiply; white-space: pre; padding-block: 0.2em; }
  .before { overflow: hidden; display: flex; justify-content: flex-end; } .after { overflow: hidden; }
  .hit { max-width: 70cqw; overflow: hidden; background: rgb(255 225 77 / 0.75); }
  .dim { opacity: 0.16; }
  @container (max-width: 640px) { .glass { --dot: 15px; } .row { grid-template-columns: 1.4em minmax(0, 1fr) 2.2em 4.6em; gap: 0 0.35em; } .top { grid-template-columns: calc(1.4 * 15px) minmax(0, 1fr) calc(2.2 * 15px) calc(4.6 * 15px); gap: 0 calc(0.35 * 15px); font-size: 0.78rem; } .row { height: 2em; } }
</style>
