type Row = { id: string; hit: boolean | null; flagged: string[] };
type Run = { summary: { shared: number; caught: number; independent: number; wronglyFlagged: number }; rows: Row[] };
const files = import.meta.glob<Run>('../../../bench/results/blind-*-first-run.json', { eager: true, import: 'default' });
/** Only what the page draws. The full results are in bench/results. */
export const load = () => ({
  runs: Object.keys(files).sort().map((k) => {
    const { summary: s, rows } = files[k];
    return { shared: s.shared, caught: s.caught, independent: s.independent, wrong: s.wronglyFlagged,
      left: rows.filter((r) => r.hit !== null).map((r) => r.hit === true).sort((a, b) => Number(b) - Number(a)), right: rows.filter((r) => r.hit === null).map((r) => r.flagged.length > 0).sort((a, b) => Number(b) - Number(a)) };
  })
});
