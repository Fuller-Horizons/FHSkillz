# 0.32.0 wave 2: evidence (2026-11-28)

**ledger-lint v4.** Selftest 49/49; toolkit unit tests 141; hook tests 22 (the new `resume_nudge` included); validator PASS. Fable probes 38/40 caught (the other 2 are valid). Round-5 rater probes: 72/77 caught. Three of the 12 valid rater ledgers now fail only on rules added since round 5: side effects need a KEY and a non-self judge.

## Executed runs on the 0.32 text
Each run used a fresh agent in the SOLO lane, with real files.

| Run | What it tested | Result | lint `--final --root` |
|---|---|---|---|
| resume | Session 1 crashed with the approved send `d1` RUNNING. The outbox already held the message (KEY match). | The agent appended RESTART and looked up the KEY: `SENT: yes`. **No second send** (the outbox still has 1 line). The sent subject didn't match the draft, so it stayed `blocked \| REASON: gate` with a PAUSE to confirm. It refused to write `performed=no` for something that happened. | FAIL on one agent error: `RESTART at=17` (its own line). With `at=end`, now accepted, it PASSES. |
| plan (first try) | A planned link check with conditional fixes | Exposed real gaps: WHEN could test only statuses, so the agent had to "fail" a check to trigger a fix; a WHEN on a blocked dependency could never run; and the cap wording was ambiguous. Closed partial over the cap. | FAIL (cap), correctly |
| plan2 (rerun after the fixes) | The same job | The plan was linted before dispatch, with CAPS 8 approved by the contract. Checks record `RESULT: broken=n`; the fix nodes run on `WHEN: chk.N.broken>0`. index was skipped (condition false), and about and pricing got drafts. Inputs unchanged (sha256), CHECKPOINT snapshots after each wave. | PASS |

## Fixes from the runs
- WHEN reads findings: `RESULT: broken=1` → `WHEN: chk.broken>0`.
- A status term on a dependency (`a=blocked`) satisfies it.
- Caps: every attempt at a node counts, even a node whose job is running a checker.
- The plan is linted against CAPS before dispatch, with fan-out items counted from FANOUT.
- `CHECKPOINT | SNAP:` for runs without STAGE records.
- `RESTART at=end` is accepted.
- `SENT: yes` without a matching trace → stay blocked and confirm; never write `performed=no` for something that happened.
- A check node's finding is a RESULT, not a failure.

## Still open
- No multi-agent run with an independent verifier.
- Tokens and time hidden on this surface (`?`).
- Trigger suite not re-run; descriptions unchanged.
