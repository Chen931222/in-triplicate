# Pass line, written 2026-12-26 before the blind cases existed

60 blind cases: 30 with at least one shared pair, 30 fully independent. A case counts as flagged when the tool gives its top verdict to a pair.

- Caught: the right pair flagged in at least 24 of 30.
- Wrongly flagged: at most 1 of 30 independent cases.
- The first run is the result that gets published. If the rules change afterwards, the first result stays on the page next to the new one, and the new one needs new blind cases.

## What happened (2026-12-26)

- Run 1, rules `9f4f81cbb440`, blind set 1: caught 7 of 30, wrongly flagged 1 of 30. **Failed.** The rules had no way to notice quantities the buyer never gave.
- Set 1 became practice material. The rules changed. Same pass line, new blind set written by a different author who saw neither the rules nor set 1.
- Run 2, rules `441440240182`, blind set 2: caught 9 of 30, wrongly flagged 2 of 30. **Failed.** Two causes: a fact said in different words was not recognised as the same fact, and lines with identical names were not counted at all.
- Set 2 became practice material too. A reasoning model now lists the facts two quotes share and guesses how many of a hundred honest firms would write each one; the rules weigh the rare ones. On the two practice sets this gives 18/0 and 17/0. Practice results prove nothing, so set 3 is written by an author who saw none of this. Same pass line.
- Run 3, rules `2817fd3d214c`, blind set 3: caught 16 of 30, wrongly flagged 2 of 30. **Failed.** English 11 of 15, Chinese 5 of 15. Both wrong flags sat exactly on the threshold: shared trade phrases in one case, the same merchant's product names plus the same count of fence bays in the other. The rules were not changed after this run, and the author marked six cases as arguable (three-08, 14, 19, 31, 49, 57); they were scored as written.
- After run 3, a test with photos showed the model quoting the phrase around a slip instead of the word, so the same slip in two quotes didn't meet. `src/lib/server/slips.ts` cuts it back. The rules are the same, and the recorded slips of runs 2 and 3 come out unchanged (`tests/slips.test.ts`), so the published scores stand. No new score is claimed.
