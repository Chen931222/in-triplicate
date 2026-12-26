<script lang="ts">
  import type { Sheet } from '../engine';
  import { ui } from './copy';
  import { say } from './lang.svelte';
  import { amount, hasCents, money } from './format';
  let { sheet, skin = 'desk' }: { sheet: Sheet; skin?: 'desk' | 'studio' } = $props();
  const t = $derived(ui[say.lang]);
  const cents = $derived(hasCents(sheet));
</script>

<div class="paper {skin}" data-id={sheet.id}>
  <div class="in">
    <div class="head"><span class="firm">{sheet.letterhead}</span><span class="kind">{say.lang === 'zh' ? '報價單' : 'Quotation'}</span><span class="date">{sheet.date}</span></div>
    <table>
      <thead><tr><th class="c">{t.no}</th><th>{t.item}</th><th class="r">{t.qty}</th><th class="r">{t.price}</th></tr></thead>
      <tbody>{#each sheet.lines as l, i (i)}<tr><td class="c">{l.no ?? ''}</td><td>{l.name}</td><td class="r">{amount(l.qty)}</td><td class="r">{money(l.unitPrice ?? l.amount, cents)}</td></tr>{/each}</tbody>
      <tfoot><tr><td></td><td colspan="2" class="r">{t.total}</td><td class="r">{money(sheet.total, cents)}</td></tr></tfoot>
    </table>
    <ul>{#each sheet.notes as n, i (i)}<li>{n}</li>{/each}</ul>
  </div>
</div>

<style>
  .paper { container-type: inline-size; color: #23242c; background: var(--tint); box-shadow: 0 1.2em 2.4em -0.8em rgb(20 40 60 / 0.45), 0 0.15em 0.3em rgb(20 40 60 / 0.2); }
  .in { padding: 6cqw 5.5cqw 5cqw; font: 400 3.25cqw/1.45 'Courier Prime', 'Iansui', monospace; }
  .head { display: grid; grid-template-columns: 1fr auto; align-items: baseline; gap: 0 1em; margin-bottom: 3.4cqw; }
  .firm { font-weight: 700; font-size: 1.35em; }
  .kind { font-size: 1.15em; }
  .date { grid-column: 1 / -1; font-size: 0.92em; }
  table { width: 100%; border-collapse: collapse; }
  th { text-align: left; font-weight: 700; background: rgb(60 120 190 / 0.2); }
  td, th { border: 0.28cqw solid rgb(35 36 44 / 0.65); padding: 0.75cqw 1.2cqw; vertical-align: baseline; }
  .c { text-align: center; } .r { text-align: right; } th.c, th.r { white-space: nowrap; }
  td.r { white-space: nowrap; font-variant-numeric: tabular-nums; }
  tfoot td { font-weight: 700; }
  li { margin-top: 1.2cqw; }
  .studio .in { padding: 0 0 5cqw; font: 400 3cqw/1.5 'Schibsted Grotesk', 'Chocolate Classical Sans', sans-serif; }
  .studio .head { margin: 0 0 3cqw; padding: 4.6cqw 5.5cqw 4cqw; background: #23242c; color: #fdfefb; }
  .studio table { width: calc(100% - 11cqw); margin-inline: 5.5cqw; }
  .studio td, .studio th { border-width: 0 0 0.25cqw; padding: 1.05cqw 0.6cqw; }
  .studio th { background: none; border-bottom-width: 0.6cqw; }
  .studio tfoot td { border: 0; font-size: 1.15em; }
  .studio ul { padding-inline: 5.5cqw; }
</style>
