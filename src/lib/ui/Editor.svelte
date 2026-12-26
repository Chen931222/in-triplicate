<script lang="ts">
  import type { Sheet } from '../engine';
  import { ui } from './copy';
  import { say } from './lang.svelte';
  let { sheet = $bindable() }: { sheet: Sheet } = $props();
  const t = $derived(ui[say.lang]);
  const num = (v: string) => { const n = Number(v.replace(/,/g, '')); return v.trim() === '' || !Number.isFinite(n) ? null : n; };
  function set(i: number, k: 'no' | 'qty' | 'unitPrice', v: string) {
    const l = sheet.lines[i]; l[k] = num(v);
    if (k !== 'no' && l.qty !== null && l.unitPrice !== null) {
      l.amount = Math.round(l.qty * l.unitPrice * 100) / 100;
      const sub = Math.round(sheet.lines.reduce((s, x) => s + (x.amount ?? 0), 0) * 100) / 100;
      const rate = sheet.subtotal && sheet.tax ? sheet.tax / sheet.subtotal : 0;
      if (typeof sheet.subtotal === 'number') sheet.subtotal = sub;
      if (typeof sheet.tax === 'number') sheet.tax = Math.round(sub * rate * 100) / 100;
      if (typeof sheet.total === 'number') sheet.total = Math.round((sub + (sheet.tax ?? 0)) * 100) / 100;
    }
  }
</script>

<div class="edit">
  <input class="firm" aria-label={t.name} bind:value={sheet.letterhead} />
  <table>
    <thead><tr><th>{t.no}</th><th>{t.item}</th><th>{t.qty}</th><th>{t.price}</th></tr></thead>
    <tbody>
      {#each sheet.lines as l, i (i)}
        <tr>
          <td><input inputmode="numeric" aria-label={`${t.no} ${i + 1}`} value={l.no ?? ''} oninput={(e) => set(i, 'no', e.currentTarget.value)} /></td>
          <td><input aria-label={`${t.item} ${i + 1}`} bind:value={l.name} /></td>
          <td><input inputmode="decimal" aria-label={`${t.qty} ${i + 1}`} value={l.qty ?? ''} oninput={(e) => set(i, 'qty', e.currentTarget.value)} /></td>
          <td><input inputmode="decimal" aria-label={`${t.price} ${i + 1}`} value={l.unitPrice ?? ''} placeholder={l.unitPrice === null && l.amount !== null ? `= ${l.amount}` : ''} oninput={(e) => set(i, 'unitPrice', e.currentTarget.value)} /></td>
        </tr>
      {/each}
    </tbody>
  </table>
  <textarea aria-label={t.notes} rows={Math.max(2, sheet.notes.length)} value={sheet.notes.join('\n')} oninput={(e) => (sheet.notes = e.currentTarget.value.split('\n'))}></textarea>
</div>

<style>
  .edit { background: var(--tint); padding: clamp(0.9rem, 2.5vw, 1.75rem); color: #23242c; box-shadow: 0 1.4rem 2.6rem -1.2rem rgb(20 40 60 / 0.5); }
  table { width: 100%; border-collapse: collapse; margin-block: 0.75rem; }
  th { text-align: left; font-size: 0.875rem; padding: 0.3rem 0.5rem; }
  td { border: 1.5px solid #23242c; padding: 0; }
  td:nth-child(1) { width: 3rem; } td:nth-child(3) { width: 4rem; } td:nth-child(4) { width: 6.25rem; }
  input, textarea { display: block; width: 100%; min-height: 40px; border: 0; border-radius: 0; background: transparent; padding: 0.45rem 0.5rem; font: 400 1rem/1.4 'Courier Prime', 'Iansui', monospace; }
  td:nth-child(1) input { text-align: center; padding-inline: 0; } td:nth-child(3) input, td:nth-child(4) input { text-align: right; font-variant-numeric: tabular-nums; }
  input:hover, textarea:hover { background: rgb(255 255 255 / 0.45); }
  input:focus, textarea:focus { background: #fff; outline: 3px solid var(--carbon); outline-offset: 0; position: relative; }
  .firm { font-weight: 700; font-size: 1.35rem; } textarea { resize: vertical; }
  @media (max-width: 560px) { td:nth-child(1) { width: 2.1rem; } td:nth-child(3) { width: 3rem; } td:nth-child(4) { width: 4.9rem; } input, textarea { padding-inline: 0.3rem; } }
</style>
