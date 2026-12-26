<script lang="ts">
  import type { Sheet } from '../engine';
  import type { Shown } from '../judge';
  import { ui } from './copy';
  import { askClerk, IntakeError, readFile, type Trouble } from './intake';
  import { say } from './lang.svelte';
  let { onready }: { onready: (c: Shown, unread: string[]) => void } = $props();
  const t = $derived(ui[say.lang]);
  type Slot = { id: string; state: 'empty' | 'busy' | 'ok' | 'bad'; name: string; sheet?: Sheet; why?: Trouble };
  let slots = $state<Slot[]>(['A', 'B', 'C', 'D'].map((id) => ({ id, state: 'empty', name: '' })));
  let request = $state(''), going = $state(false), oops = $state<string | null>(null), over = $state<string | null>(null);
  const shown = $derived(slots.filter((s, i) => i < 3 || slots.slice(0, 3).every((q) => q.state !== 'empty')));
  const good = $derived(slots.filter((s) => s.state === 'ok'));
  const busy = $derived(slots.some((s) => s.state === 'busy') || going);
  async function take(slot: Slot, f?: File | null) {
    if (!f) return;
    Object.assign(slot, { state: 'busy', name: f.name, sheet: undefined, why: undefined }); oops = null;
    try { slot.sheet = await readFile(f, slot.id); slot.state = 'ok'; } catch (e) { slot.state = 'bad'; slot.why = e instanceof IntakeError ? e.why : 'fail'; }
  }
  function many(files: FileList | null | undefined, at: Slot) {
    const all = [...(files ?? [])], free = [at, ...slots.filter((s) => s !== at && s.state === 'empty')];
    all.slice(0, free.length).forEach((f, i) => void take(free[i], f));
  }
  const clear = (s: Slot) => Object.assign(s, { state: 'empty', name: '', sheet: undefined, why: undefined });
  async function go() {
    if (good.length < 2) { oops = t.need2; return; }
    going = true; oops = null;
    const sheets = good.map((s) => $state.snapshot(s.sheet!) as Sheet);
    try { onready({ request, sheets, ...(await askClerk(request, sheets)) }, slots.filter((s) => s.state === 'bad').map((s) => s.id)); } catch (e) { oops = t.err[e instanceof IntakeError ? e.why : 'fail']; }
    going = false;
  }
</script>

<div class="slots">
  {#each shown as s (s.id)}
    <div class={["slot", { over: over === s.id }]} data-id={s.id} style:--tint={`var(--${{ A: "white", B: "canary", C: "mint", D: "white" }[s.id]})`} role="group" aria-label={t.slot(s.id)} ondragover={(e) => { e.preventDefault(); over = s.id; }} ondragleave={() => (over = null)} ondrop={(e) => { e.preventDefault(); over = null; many(e.dataTransfer?.files, s); }}>
      <b>{s.id}</b>
      <div aria-live="polite">
        {#if s.state === 'empty'}<p>{t.slot(s.id)}</p>
        {:else if s.state === 'busy'}<p class="busy"><span>{t.reading}</span><small>{s.name}</small></p>
        {:else if s.state === 'ok'}<p><strong>{s.sheet?.letterhead || t.read}</strong><small>{s.sheet?.lines.length} {t.code}</small></p>
        {:else}<p class="bad">{t.err[s.why ?? 'fail']}</p>{/if}
      </div>
      <div class="acts">
        <label class="stamp"><input type="file" accept="image/*,application/pdf" multiple disabled={s.state === 'busy'} onchange={(e) => { many(e.currentTarget.files, s); e.currentTarget.value = ''; }} />{s.state === 'empty' ? t.choose : t.again}</label>
        {#if s.state === 'ok' || s.state === 'bad'}<button class="plain" onclick={() => clear(s)}>{t.remove}</button>{/if}
      </div>
    </div>
  {/each}
</div>
<div class="req">
  <label for="req"><strong>{t.req}</strong><span>{t.reqNote}</span></label>
  <textarea id="req" rows="4" maxlength="4000" placeholder={t.reqHold} bind:value={request}></textarea>
</div>
<div class="go">
  <button class="stamp solid" disabled={busy || good.length < 2} onclick={go}>{going ? t.reading : t.go}</button>
  <p role="status">{oops ?? t.keep}</p>
</div>

<style>
  .slots { display: flex; flex-wrap: wrap; gap: 1.25rem; margin-block: 2.25rem 1.75rem; }
  .slot { flex: 1 1 15rem; min-height: 15rem; display: grid; grid-template-rows: auto 1fr auto; gap: 0.75rem; padding: 1.25rem; background: var(--tint); color: #23242c; border: 2.5px dashed #23242c; transition: transform 0.2s var(--out); }
  .slot.over { transform: translateY(-6px); border-style: solid; }
  .slot b { font: 400 3rem/1 var(--display); }
  small { display: block; font-size: 0.9rem; overflow-wrap: anywhere; }
  .acts { display: flex; gap: 1rem; align-items: center; flex-wrap: wrap; }
  label.stamp { position: relative; cursor: pointer; --fill: #23242c; } label.stamp input { position: absolute; inset: 0; opacity: 0; cursor: pointer; font-size: 0; }
  label.stamp:has(input:focus-visible) { outline: 3px solid currentColor; outline-offset: 3px; }
  .plain { background: none; border: 0; padding: 0.7rem 0.2rem; text-decoration: underline; text-underline-offset: 0.2em; }
  .busy span { display: inline-block; background: linear-gradient(90deg, transparent 0 40%, rgb(35 36 44 / 0.25) 50%, transparent 60%) 0 0 / 250% 100%; animation: pass 1.3s linear infinite; }
  @keyframes pass { from { background-position: 125% 0; } to { background-position: -25% 0; } }
  .bad { color: #8d1710; font-weight: 700; }
  .req { display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 2fr); gap: 0.75rem 2rem; } .req span { display: block; }
  textarea { width: 100%; padding: 0.8rem 0.9rem; background: var(--white); border: 2.5px solid currentColor; border-radius: 3px; color: #23242c; resize: vertical; } textarea::placeholder { color: #5d6070; }
  .go { display: flex; flex-wrap: wrap; align-items: center; gap: 0.8rem 1.5rem; margin-top: 1.75rem; } .go p { flex: 1 1 18rem; }
  @media (max-width: 760px) { .req { grid-template-columns: 1fr; } .slot { min-height: 0; } }
</style>
