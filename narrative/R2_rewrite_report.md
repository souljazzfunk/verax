# NAR-R2-REPORT v0.1 — R2 rewrite of all chapters (03 Scenario Writer)

Date: 2026-12-17 (JST). Inputs: `production/milestones/revision_R2_plan.md`, `design/mechanics/R2_mechanics_spec.md`, canon v0.4.1, Laiken's feedback of 2026-12-16 (R2 list and R2-19 prologue).

## Deliverables
- `narrative/tools/build_scenario.py` — all chapters rewritten in time order (35 scenes, 25 endings).
- `narrative/scenes/R2_prologue_hawaii.yaml` (R2P/R2H/R2S/R2X/R2C/R2T/R2D lines) and `narrative/scenes/R2_hongkong_moscow.yaml` (R2W/R2I/R2N/R2R/R2E/R2K/R2Z/R2A/R2M lines). Every line has JA and EN and a tag (F/B/D/Q).
- `narrative/tools/playthrough.mjs` — rewritten for the R2 flow: golden path plus one path to every ending (27 runs).
- `narrative/build/scenario.json` and `chapter_{P,C1,C2,C3,C4}.json`.

## Flow

```mermaid
flowchart LR
  P[Prologue Nov 2012<br/>3 pillars + Drake] --> H[Hawaii board<br/>spots, exchanges 1-8]
  H --> CL[3/12 Clapper<br/>Boundless Informant]
  CL --> H2[cards, carry, destination,<br/>plan, leave, Lindsay]
  H2 --> X1((Climax 1<br/>departure night))
  X1 --> W[HK wait 5/21-6/2<br/>Post 72h, invite + protocol]
  W --> M[6/3 alligator<br/>room rules]
  M --> I[Interviews 1-3<br/>MacAskill]
  I --> N[6/6 story 1, 6/7 PRISM<br/>think after each]
  N --> F[6/7 fire alarm]
  F --> R[6/8-6/9 reveal struggle]
  R --> X2((Climax 2<br/>the camera))
  X2 --> E[Mira escape<br/>25 min, Tibbo]
  E --> S[Safe flats<br/>a reason for each move]
  S --> D[6/22 disposal]
  D --> X3((Climax 3<br/>HKG counter))
  X3 --> V[SVO counter<br/>same layout, refused]
  V --> X4((Climax 4<br/>the lounge))
  X4 --> T[Transit zone to Aug 1]
```

## Decisions
- Fully chronological. The prologue is Nov–Dec 2012 and ends on first contact (12/1). The 3/12 Clapper hearing with Boundless Informant became a climax inside Hawaii that unlocks the collection tasks.
- Each climax has a build-up (music cut to silence, short lines), the moment, and a quiet beat after (R2-17).
- The news follows the player's own plan. If `plan_when` is after_meet, Ed says "right on plan" (heat −5). Otherwise heat +15 and "too soon". I_HUNT_BEGINS follows story 1. I_PLAN_HOLDS follows PRISM and is offered only when the plan was right.
- The reveal needs at least one consideration (Lindsay, Greenwald, TV), then a night's sleep, then the deduction. Filming is the 6/9 climax and the video goes live at 03:00 on 6/10 (TL025).
- Mira escape: 25 minutes counted in flag `esc`. The lobby fills at 10 and 18 minutes. There are two safe solutions: leave early through the lobby, or check out by phone and use the service exit.
- Disposal: three choices (cards, laptop, who does it). Only cards destroyed + laptop not kept as-is gives `carry_nothing`/`handover_all`.
- HKG and SVO counters use the same prompts with `ui:'counter'`. In Moscow every choice leads to the suits.
- LOSS_BURIED stays reachable: after the optional OGC reply, "keep pushing inside" ends there.
- Hub tasks that jump the calendar now print the new date (for example "―― 2013年5月1日 ――") when the clock moves forward.

## Proof (run 2026-12-17)
- `node narrative/tools/playthrough.mjs`: 27/27 ok, no engine warnings, no backwards clock, no unexplained time jumps.
- Golden path heat: 30 → about 2 at departure → 0 during the HK wait → 35 after the reveal → 51 in Moscow. END_TRUE with trace 0 and disclosure 60.
- `node tools/validate.mjs narrative/build/scenario.json --max-states=4000`: OK. The full BFS is truncated as before, so the playthroughs are the reachability proof. The per-chapter files validate OK.

## Canon facts for 02 (to list, not yet added)
| Item | Grade (proposed) | Use |
|---|---|---|
| Section 215 bulk phone records, 90-day FISC renewals | A | prologue pillar 1 (generic order, not the 4/25/2013 Verizon order) |
| PRISM, 9 companies and join years | A | pillar 2 |
| XKEYSCORE search by address (reported 7/31/2013) | A | pillar 3 |
| LOVEINT cases (NSA IG letter, 2013) | A | pillar 3 |
| Boundless Informant ~97bn records in 30 days to March 2013 | A | 3/12 climax |
| Metadata-puzzle person | D (fictional) | pillar 1 |
| Yokota "pattern of life" | B | optional hook |
| Key-fingerprint decoy (key B) | D | Hawaii puzzle |
| Checked into the Mira under his own name | B | HK wait |
| Lindsay questioned and tailed (TL024b) | B | reveal day 2 |
| Greenwald alerted him; he left 15–20 min ahead (TL025b) | B | escape |
| Tibbo first named during the escape | D (timing) | R2-12 |
| Caretaker question before the Sham Shui Po move; Kennedy Town chosen for the airport road | D | move reasons |
| New ids in the builder: EV_BULK_PHONE_RECORDS, EV_LOVEINT, EV_BOUNDLESS_INFORMANT | — | need canon entries |
| EV_PHONE_MIC gap for I_PHONES_ARE_MICS | — | still open |

## Dependencies
- 06 UX / 09-10 Tech: `ui:'laptop'` (spot opsec), `ui:'counter'` (HKG and SVO), the scene field `countdown` on `c2_08_escape`, `sfx:'heartbeat'`, `music:'silence'`, and art keys `hk_airport_counter` and ambience `hk_flat` (fallbacks needed until 07 and 08 deliver).
- 05: questions for I_HUNT_BEGINS, I_PLAN_HOLDS, I_VERIFY_THEN_SEND, I_CARRY_BEFORE_LEAVE, I_PUBLISH_AFTER_EXIT and I_WHERE_FIRST use the one-step fallback until `deductions.yaml` has them.

## Risks and open issues
- The golden-path heat is very low through Hawaii and the HK wait. This follows Laiken's rule that precautions lower heat, but the meter may feel idle there. 05 may want to tune it.
- The reveal is set on 6/9. Canon fixes only the 6/10 release (TL025), so the filming date is D.
- 11 Logic Auditor should re-check all branches (R2-18).

## Acceptance criteria
- Every Hawaii order mistake can be caught before capture: carry after leave warns once (R2T-045), publishing before exit warns once (R2T-062).
- Exchanges ①–⑧ finish from any spot order. Repeating a spot costs trace only.
- The Mira escape has at least two safe solutions.
- HKG and SVO use the same prompts and layout.
- The disposal result controls the lounge (LOSS_COMPROMISED when carrying) and END_TRUE (`handover_all`).
