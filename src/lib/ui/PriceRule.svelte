<script lang="ts">
  import { times, ui } from './copy';
  import { say } from './lang.svelte';
  let { value = $bindable(1), of, lined, sheet, ontouch }: { value: number; of: number; lined: number; sheet: string; ontouch?: () => void } = $props();
  const t = $derived(ui[say.lang]);
  const LO = 0.5, HI = 2, PX = 13; // pixels per 0.01
  const ticks = Array.from({ length: Math.round((HI - LO) * 100) + 1 }, (_, i) => Math.round((LO + i / 100) * 100) / 100);
  const clamp = (v: number) => Math.min(HI, Math.max(LO, v));
  let from: { x: number; v: number } | null = null;
  function down(e: PointerEvent) { ontouch?.(); from = { x: e.clientX, v: value }; (e.currentTarget as HTMLElement).setPointerCapture(e.pointerId); }
  function move(e: PointerEvent) { if (from) value = Math.round(clamp(from.v - (e.clientX - from.x) / PX / 100) * 200) / 200; }
  function up() { from = null; }
</script>

<div class="rule">
  <label for="rule">{t.rule}</label>
  <!-- the drawn rule is for pointers; the range input underneath is for keyboards and screen readers -->
  <div class="body" role="presentation" onpointerdown={down} onpointermove={move} onpointerup={up} onpointercancel={up}>
    <input id="rule" type="range" min={LO} max={HI} step="0.01" bind:value oninput={() => ontouch?.()} aria-valuetext={`${t.ruleNote(times(value), sheet)}. ${t.lined(lined, of)}`} />
    <svg aria-hidden="true" height="66" width={(HI - LO) * 100 * PX + 40} style:transform="translateX({-(value - LO) * 100 * PX}px)">
      {#each ticks as k (k)}
        {const x = $derived((k - LO) * 100 * PX)}
        {const big = $derived(Math.round(k * 100) % 5 === 0)}
        <line x1={x} x2={x} y1="0" y2={big ? 24 : 13} />
        {#if big}<text {x} y="50" text-anchor="middle">{k.toFixed(2)}</text>{/if}
      {/each}
    </svg>
    <span class="hair" aria-hidden="true"></span>
  </div>
  <p class="out"><b>{times(value)}</b> <span>{t.lined(lined, of)}</span></p>
</div>

<style>
  .rule { display: grid; grid-template-columns: 1fr auto; gap: 0.35rem 1rem; align-items: baseline; }
  label { font-weight: 700; }
  .body { grid-column: 1 / -1; position: relative; height: 66px; overflow: hidden; background: var(--canary); color: #23242c; border-radius: 3px; cursor: grab; touch-action: pan-y; user-select: none; }
  .body:active { cursor: grabbing; }
  .body:has(input:focus-visible) { outline: 3px solid currentColor; outline-offset: 3px; outline-color: var(--canary); }
  input { position: absolute; inset: 0; width: 100%; opacity: 0; pointer-events: none; margin: 0; }
  svg { position: absolute; left: 50%; top: 0; overflow: visible; display: block; will-change: transform; }
  line { stroke: #23242c; stroke-width: 1.5; }
  text { font: 400 17px var(--sans); fill: #23242c; font-variant-numeric: tabular-nums; }
  .hair { position: absolute; inset: 0 auto 0 calc(50% - 1px); width: 2.5px; background: var(--red); }
  .hair::after { content: ''; position: absolute; inset: 0 -17px; border: 2px solid rgb(35 36 44 / 0.4); border-block: 0; background: rgb(255 255 255 / 0.22); }
  .out { grid-row: 1; grid-column: 2; text-align: right; font-variant-numeric: tabular-nums; }
  label { white-space: nowrap; }
  @media (max-width: 520px) { .out { grid-row: 3; grid-column: 1 / -1; text-align: left; } }
  .out b { font-family: var(--display); font-weight: 400; font-size: 1.5rem; margin-right: 0.4rem; }
</style>
