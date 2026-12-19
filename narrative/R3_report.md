---
id: NAR-R3-REPORT
version: 1.0
owner: 03 Scenario Writer
updated: 2026-12-17 (JST)
---
# R3 pass: scenario report (R3-01〜16, 23〜27)

## Deliverables
- `narrative/tools/build_scenario.py`: R3 structure (backup of the pre-R3 version: /tmp only).
- `narrative/scenes/R3_lines.yaml`: new lines (diary style).
- `narrative/scenes/R3_fail_arcs.yaml`: 6 fail arcs and 31 entry cracks (Sonnet draft, reviewed).
- `narrative/tools/playthrough.mjs`: 37 runs plus 2 checks. All pass.
- `dist/index.html`: rebuilt. Not republished.

## What changed (by item)
| Item | Change |
|---|---|
| R3-01/15 | All narration is subjectless diary style (188 lines + 54 inline strings). 時計→時間. |
| R3-02/03/07 | R2P-070 is now "トンネルを出て、家に帰る". The h_home intro shows Lindsay, then the list. Before going out: the saved articles (Greenwald introduced, Poitras), I_NETWORK_IS_EVIDENCE and I_CRYPTO_REQUIRED. Contact spots unlock only after all three. |
| R3-04/26 | Leaving a spot just drives home ("家に戻る"). Days pass only through 考える→「返事を待つ（数日）」: the clock jumps to the next reply's canon date, followed by a date line and a one-line monologue. No Move changes the date anywhere. A move to a later day gets a "M月D日まで待つ" step first. A same-place move to a later day became a 考える (wait) step. playthrough asserts this on every move. |
| R3-05/25 | Every question shows only while the action it answers is selectable: automatic for all THINK_FIRST pairs, plus a RELEVANT table. Moscow: no route question at the transfer or with the suits. I_PAPERLESS appears on 6/24 after the TV and gates "stay". I_TRANSIT_TRAP appears only at the 7/12 decision. |
| R3-06/14/27a | New scene `p03_car` (3/12 night, after a fade). Takeoff: fade, pause, the flight, fade, pause, HK. Fade and pause before END_TRUE/END_PUB. |
| R3-08 | Early Lindsay scene at home. 話す「リンゼイ（出張のこと）」 after the leave request is required before the note. |
| R3-09 | 行き先の候補: 8 cards in one format. A flaw shows once its clue is in hand (Drake, partner page, research at a spot, the 5/13 news for Iceland). Monologue: "本当は、ここへ行きたい". The 5/13 news is a separate look and comes before the choice. mb8 has 8 options. 3 new IF endings: LOSS_EXTRADITED_EUROPE, LOSS_SEIZED_LATAM, LOSS_DISCREDITED. Middle East is rejected in one line. |
| R3-10 | Before the Gellman promise: the Post works with Gellman, its lawyers are careful, and the Guardian already has Greenwald and Poitras. The 72h demand stays in C2 (canon G1b, 5/24). |
| R3-11 | Articles, briefing, logs and clippings hide once read. New task "法務には問わないと決める" removes the OGC task. |
| R3-12 | 10 spots in 3 waves (4 / +3 after the Poitras contact starts / +3 after Booz Allen). Use 0: −1. Use 1: +4 "前にも来た場所だ". 2 uses = gone, and the last spot is never offered. One inbox and one send per outing; research takes the send slot. Notebook entries `COMMS_*` form the comms log. The golden path uses 11 outings with one yellow reuse (trace 4). |
| R3-13 | No think target moves the player. Decisions that change place now set a flag and offer a separate Move. |
| R3-16 | Phones once only, with a regression check. |
| R3-23 | Radio news (unsealed complaint) comes before the 6/21 Heat rise. A build lint checks every Heat rise for a visible cause. 0 remain. |
| R3-24 | No instant game over. A wrong decision leads to a crack line, then the arc scene `fa_<type>_<hi/hk/ru>` (closing in: 3 options, all worse), then the end and the original ending. 13 arc scenes, all walked by playthrough. |
| R3-27 | END_TRUE text and title rewritten ("消せないもの / What Cannot Be Buried"). The 39 days are a loop: TV news each day (required), then 「動かずに待つ（ここがいちばん安全）」 (2–3 days per step, one daily-life line and one pressure line each). The trade offer is always there (villain arc). Anchors 6/25, 7/1 Putin, 7/2 asylum replies, 7/3 Morales, 7/12 meeting. |

## Engine requests (09/10)
1. Action `{"fade":"out","ms":1200}`: fade to black; the next text or scene fades back in. Action `{"pause":1500}`: hold before the next output. Both are currently ignored without warnings.
2. Fail-arc end screen: show the decision that started the arc (`flags.fail_end` names the ending; the last choice before entering `fa_*` is the decision), then retry from the checkpoint. Arc scenes have `checkpoint:false`, so the checkpoint is the scene where the wrong choice was made.
3. Notebook: group notes whose id starts with `COMMS_` into a "通信の記録 / Comms log" page.
4. Map: spot colours from `spot_<id>_uses` (0 white, 1 yellow, 2 grey) and `last1`.
5. tests: `scenario.test.mjs` N4/N6 now fail by design (stay needs I_PAPERLESS; TV is a daily loop with stay_put). 15 `engine.test.mjs` failures read `src/data/scenario.json`, which is now the real scenario instead of the placeholder. This pass did not change those files.

## For Art (07)
No art yet for: 6 new spots (`h_spot_univ/hotel/harbor/airport/roof/town`), `p03_car` (car at night), and `fa_*` (could be black).

## For the Logic Auditor (11)
`r2_logic_audit.mjs` reports S1=3, S2=4. Its scripts predate R3:
- Loss endings now come after one arc choice.
- `depart` is a 考える step.
- mb8 has 8 options.
- DEST can no longer come before CARRY, because the Iceland flaw needs the 5/13 news.

Manual check: the "leave before carry" state offers `use:withdraw`, so it is not a soft-lock.

## Open
- Questions with no paired action, reviewed and kept as reflections on news: i_hunt_begins, i_plan_holds, i_verify_before_reacting, i_hotel_burned, i_second_document.
- caught_heat (the Heat cap) is still instant. It is engine-driven.
