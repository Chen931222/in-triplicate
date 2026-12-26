<script lang="ts">
  import type { CaseResult, Group, PairResult, Sheet, Trace } from '../engine';
  import { ui } from './copy';
  import { hasCents, money } from './format';
  import { callings, cost, jobs, times, type Job } from './jobs';
  import { say } from './lang.svelte';
  let { sheets, groups, result, pair, focus, title }: { sheets: Sheet[]; groups?: Group[]; result: CaseResult; pair: PairResult; focus: Trace | null; title: string } = $props();
  const t = $derived(ui[say.lang].ledger);
  const cents = $derived(sheets.some(hasCents));
  const at = (id: string) => sheets.find((s) => s.id === id)!;
  /** The same job on two sheets, whichever way round the pair was compared. */
  function twin(from: string, i: number, to: string): number | null {
    for (const p of result.pairs) {
      if (p.a === from && p.b === to) return p.rows.find((r) => r.a === i)?.b ?? null;
      if (p.b === from && p.a === to) return p.rows.find((r) => r.b === i)?.a ?? null;
    }
    return null;
  }
  const inPair = (id: string) => id === pair.a || id === pair.b;
  // The first sheet of the chosen pair sets the order.
  const rows = $derived(jobs(sheets, groups, twin, [pair.a, pair.b, ...sheets.map((s) => s.id).filter((id) => !inPair(id))]));
  const ratio = $derived(pair.traces.find((x) => x.kind === 'ratio'));
  const same = $derived(pair.traces.find((x) => x.kind === 'same-price'));
  const tied = (r: Job) => !r.bundle && [ratio, same].some((x) => x && 'rows' in x && x.rows.some((q) => q.a === r.on[pair.a][0] && q.b === r.on[pair.b][0]));
  const missing = $derived(pair.traces.flatMap((x) => (x.kind === 'numbering' ? x.missing : [])));
  const no = (r: Job) => at(pair.a).lines[r.on[pair.a][0]]?.no ?? null;
  /** The gap goes where the number would have been: before the first line of sheet a that is numbered higher. */
  const gaps = $derived(rows.map((r, i) => { const n = no(r); return n === null ? [] : missing.filter((m) => m < n && rows.slice(0, i).every((q) => (no(q) ?? 0) < m)); }));
  const div = (r: Job) => { const x = times(at(pair.a), at(pair.b), r, tied(r)) ?? times(at(pair.a), at(pair.b), r); return x === null ? '' : `×${x.toFixed(2)}`; };
  /** How the sum in a cell comes about. */
  const how = (s: Sheet, r: Job) => { const on = r.on[s.id], l = s.lines[on[0]]; return on.length > 1 ? t.lines(on.length) : l && l.qty !== null && l.qty !== 1 && l.unitPrice !== null ? `${l.qty} × ${money(l.unitPrice, cents)}` : ''; };
  const total = (s: Sheet) => s.total ?? s.subtotal ?? null;
  const known = $derived(sheets.map(total).filter((n): n is number => n !== null));
  /** Totals are only worth comparing when everybody quoted the same lines. */
  const low = $derived(known.length === sheets.length && rows.every((r) => sheets.every((s) => r.on[s.id].length)) ? Math.min(...known) : null);
</script>

<section class="ledger" aria-labelledby="ledger-h">
  <div class="head">
    <h2 id="ledger-h">{t.h}</h2>
    <p>{title}</p>
  </div>
  <div class="scroll" role="region" aria-labelledby="ledger-h" tabindex="-1">
    <!-- the phone layout turns the table into a grid, and some browsers then forget that it is a table -->
    <!-- svelte-ignore a11y_no_redundant_roles -->
    <table role="table" style:--n={sheets.length}>
      <thead role="rowgroup">
        <tr role="row">
          <th role="columnheader" scope="col" class="what">{t.item}</th>
          {#each sheets as s (s.id)}<th role="columnheader" scope="col" class={['num', { mate: inPair(s.id) }]}><i class="tag {s.id}">{s.id}</i><span class="firm">{s.letterhead}</span></th>{/each}
          <th role="columnheader" scope="col" class="num">{pair.b} ÷ {pair.a}</th>
        </tr>
      </thead>
      <tbody role="rowgroup">
        {#each rows as r, i (i)}
          {#each gaps[i] as n (n)}<tr role="row" class={['gap', { lit: focus?.kind === 'numbering' }]}><td role="cell" colspan={sheets.length + 2}>{t.gap(n, pair.a, pair.b)}</td></tr>{/each}
          {const hit = $derived(tied(r))}
          <tr role="row" class={{ lit: hit && (focus?.kind === 'ratio' || focus?.kind === 'same-price') }}>
            <th role="rowheader" scope="row" class="what">{r.name}{#each callings(sheets, r) as o (o.id)}<small class="aka"><b>{o.id}</b> {o.name}</small>{/each}</th>
            {#each sheets as s (s.id)}<td role="cell" class={['num', { hit: hit && inPair(s.id) }]}>{#if !r.on[s.id].length}<span class={['none', { gone: r.asked }]}>{t.none}</span>{:else}{#if cost(s, r.on[s.id]) === null}<span class="none">{t.noPrice}</span>{:else}{money(cost(s, r.on[s.id]), cents)}{/if}{#if how(s, r)}<small>{how(s, r)}</small>{/if}{/if}</td>{/each}
            <td role="cell" class={['num', { hit }]}>{div(r)}</td>
          </tr>
        {/each}
      </tbody>
      <tfoot role="rowgroup"><tr role="row"><th role="rowheader" scope="row" class="what">{t.total}</th>{#each sheets as s (s.id)}<td role="cell" class="num">{money(total(s), cents)}{#if low !== null && total(s) !== null}<small>{total(s) === low ? t.lowest : `+${money(total(s)! - low, cents)}`}</small>{/if}</td>{/each}<td role="cell"></td></tr></tfoot>
    </table>
  </div>
  <p class="key">{t.key} {#if rows.some((r) => r.asked && sheets.some((s) => !r.on[s.id].length))}{t.asked}{/if} {#if rows.some(tied)}{t.yellow}{/if} {#if missing.length}{t.red}{/if}</p>
</section>

<style>
  .ledger { display: grid; grid-template-columns: minmax(0, 1fr); gap: 1rem; }
  .head { display: flex; flex-wrap: wrap; align-items: baseline; gap: 0.3rem 1.5rem; } h2 { scroll-margin-top: 1.5rem; font-size: clamp(1.65rem, 1.1rem + 1.5vw, 2.35rem); } .head p { color: #c3cdea; margin: 0; }
  .scroll { overflow-x: auto; background: var(--white); color: #1d2340; } table { width: 100%; border-collapse: collapse; }
  th, td { padding: 0.62rem 0.9rem; text-align: left; font-weight: 400; vertical-align: top; border-bottom: 1px solid #c9d5cf; line-height: 1.4; }
  thead th { font-weight: 700; border-bottom: 2.5px solid var(--carbon); vertical-align: bottom; } tbody th { min-width: 9rem; }
  .num { text-align: right; font-variant-numeric: tabular-nums; white-space: nowrap; }
  .tag { display: inline-grid; place-items: center; width: 1.8rem; height: 1.8rem; border: 1.5px solid var(--carbon); color: var(--carbon); font-style: normal; } .A { background: var(--white); } .B { background: var(--canary); } .C { background: var(--pink); } .D { background: var(--mint); }
  .firm { display: block; margin-top: 0.3rem; font-weight: 400; font-size: 0.9rem; white-space: normal; text-wrap: balance; }
  .hit { background: #ffee9c; } .lit .hit { background: var(--canary); font-weight: 700; } .none { color: #5a637f; } .none.gone { color: #a51f16; font-weight: 700; }
  .gap td { color: #a51f16; font-weight: 700; background: #fdeceb; } .gap.lit td { background: #c9271c; color: #fff; }
  tfoot th, tfoot td { font-weight: 700; border: 0; border-top: 2.5px solid var(--carbon); } 
  .key { font-size: 0.95rem; color: #c3cdea; margin: 0; max-width: none; }
  small { display: block; font-weight: 400; font-size: 0.9rem; line-height: 1.35; color: #46506e; } .aka b { color: var(--carbon); }
  /* on a phone the name gets a line of its own, with the prices under it */
  @media (max-width: 640px) {
    table, thead, tbody, tfoot { display: block; } tr { display: grid; grid-template-columns: repeat(var(--n), minmax(0, 1fr)) 3.4rem; border-bottom: 1px solid #c9d5cf; } .gap { display: block; }
    th, td { border: 0; padding: 0.3rem 0.45rem 0.55rem 0.2rem; font-size: 0.875rem; } .what { grid-column: 1 / -1; padding: 0.55rem 0.7rem 0.1rem; font-size: 1rem; } thead .what, .firm { display: none; }
    thead tr { border-bottom: 2.5px solid var(--carbon); align-items: end; } thead th { border: 0; padding-top: 0.6rem; } .gap td { display: block; padding: 0.5rem 0.7rem; } tfoot tr { border: 0; border-top: 2.5px solid var(--carbon); } tfoot th, tfoot td { border: 0; } td small { font-size: 0.8rem; }
  }
</style>
