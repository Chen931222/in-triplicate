# In Triplicate

Three companies. One typo.

**Live:** https://in-triplicate.amplify.app (no login)

**Video (2:44):** https://youtu.be/ea-5g55w1uU

**Write-up:** https://builder.aws.com/project/3O12ka7ge90JLJ3BMPrJvdTZ4xE/three-companies-one-typo-a-light-table-for-price-quotes

Made for the AWS Builder Center hackathon "Amplify Your Ideas", category Workplace efficiency.

A company asks for three quotes so that three firms compete. Sometimes one person writes all three. In Triplicate is a light table for the owner who has to sign: lay two quotes on the glass, turn on the light, and whatever is word for word the same turns black.

It never says who did anything. It counts what two quotes share that your own request doesn't explain, and gives you one ordinary question to ask both firms separately.

## Try it in a minute

1. Press **Turn on the light**. The three quotes on the desk are invented.
2. Drag the price rule. At ×1.15 every price on A lands on C.
3. Scroll to **Now try to fool it** and rewrite C until the light finds nothing. A careful forger can.
4. Put your own quotes on the pink sheet: photos or PDFs, two to four of them.

The example needs no model and no database, so it still works when both are down.

## How it decides

| Step | Who does it |
|---|---|
| Copy out what is printed, mistakes included | a vision model on Amazon Bedrock (Qwen3-VL) |
| Sort which lines are the same job, list shared facts, guess how many of 100 honest firms would write each | a reasoning model on Amazon Bedrock (gpt-oss-120b) |
| Throw away anything a model quotes that isn't on the paper | `src/lib/server/model.ts`, `src/lib/engine` |
| Decide whether two quotes share a draft | `src/lib/engine/compare.ts`, ordinary code, no model |

Mistakes that are already in your own request don't count. Mistakes that many people make don't count either.

## It failed three exams

The pass line (catch 24 of 30, wrongly flag at most 1 of 30) was written before the first exam and never moved. Each exam is 60 invented cases by a different AI writer that saw neither the rules nor the earlier exams.

| Exam | Caught | Wrongly flagged | |
|---|---|---|---|
| 1 | 7 of 30 | 1 of 30 | failed |
| 2 | 9 of 30 | 2 of 30 | failed |
| 3 | 16 of 30 | 2 of 30 | failed |

In exam 3 it did much better in English (11 of 15) than in Chinese (5 of 15). Everything is in [`bench/`](bench/PASS_LINE.md), wrong answers included. Every company and person in `bench/`, `tests/` and the example is invented; a match with a real one is a coincidence. On 26 December 2026 the live version was given its first real papers, three roofing quotes a US town had published, and could read none of them. That is repaired: it now reads all three and sees nothing that says two of them came from one person. Whether that is the right answer is not known. No buyer has used it on a live decision yet.

## What is kept

- Your pages go to Amazon Bedrock once to be read. This app does not store them.
- If you press **Leave these marks**, the slips are hashed in your browser and scrambled again with a server secret. No names, prices or files. You can take them back until you leave the page.
- A scrambled visitor count per day keeps one person from using up the reader.

## Run it

```
npm install
npm run dev        # http://localhost:5210, the example works at once
npm test           # rules, database functions, limits
npm run check
```

Reading your own pages needs an AWS account with Amazon Bedrock and an Amplify Gen 3 backend: `amplify.jsonc` and `migrations/` describe it. The server reads `MARK_PEPPER` (a secret of your own) and the two model ids that the Bedrock integrations provide.

`npx tsx scripts/live.ts https://<your deployment>` sends three test photos with known contents to a deployed copy, tries the shared memory and some bad input, and checks the answers.

## Licence

MIT. The fonts are under the SIL Open Font License.

## Where AI is used, and where it isn't

- **Building it.** Written with a coding agent (Claude Code) using the `aws-amplify` skill from the [AWS Agent Toolkit](https://github.com/aws/agent-toolkit-for-aws). The skill sits in `.claude/skills/aws-amplify`, and the app, its environment, its database migration and its deployments follow it.
- **Running it.** Two models on Amazon Bedrock. One copies the photo, slips included. The other lists misspellings, matching lines and shared facts.
- **Not AI.** Whether two quotes count as sharing a draft is decided by ordinary code in `src/lib/engine`, so the same readings always give the same answer. The table, the price rule and the "fool it" page never call a model.
