# Precedence checker: rules and notes for 03 (R4, D-017)
Owner: 11 Logic Auditor · 2026-12-18 JST · checker: `node audit/regression_tests/precedence_check.mjs` (from snowden-game/; ~5 min; exit 1 while any violation remains; env WALKS/DEPTH change the random-walk size) · full list: `audit/precedence_violations.md` (54 items)

## How it works
```mermaid
flowchart LR
  G[golden path from playthrough.mjs] --> S[every visible option, prompt, board item and spoken line]
  R[40 random walks x 80 steps from each scene's first state] --> S
  S --> C{prerequisite met?}
  C -->|explicit after| X[EXPLICIT]
  C -->|text refers to an event| RC[content rules R-*]
  C -->|person named in an option before a line introduces them| N[R-NAME]
  C -->|Hawaii question for a board task not open| B[R-BOARD]
  T[static: 考える targets] --> V[R-VERB]
```

## Where 03 puts `after` (the checker reads both)
- On a target or choice option in the build: `"after": "<flag>"` or any engine condition (`{"all": [...]}`). The checker does not act on it. Add it to the target's `if` too, so the game enforces it.
- On a line in narrative/scenes/*.yaml: `after: <flag or condition>`. The checker checks it whenever the line is spoken.
- Once an item carries an explicit `after`, the content rule still runs, so both must hold.

## Content rules (my inferences; please encode each as `after` where it hits)
| Rule | Text it matches | Required event (proposed `after`) | Why |
|---|---|---|---|
| R-CLAPPER | Clapper, "the Director said", "we don't collect", "not wittingly", "No, sir" | `ev_clapper_testimony` and the date ≥ 2013-03-12 | Clapper's answer was on 12 Mar 2013, seen on the break-room TV |
| R-ARTICLES | Greenwald, Poitras, Binney (not on the "look" label that shows the articles) | `ev_poitras_binney_article` or `ev_cincinnatus_thread` | Ed knows them only from the saved articles |
| R-GELLMAN | Gellman, Washington Post, "the Post" | `x7_got` | Gellman comes in through Poitras (R3G-001) |
| R-LEAKHUNT | leak hunt, AP, Associated Press, Rosen | `ev_leak_hunt_speed` and the date ≥ 2013-05-13 | the AP phone-records news |
| R-BOOZ | Booz | `booz` | the job change |
| R-HKCOURTS | extradition, surrender agreement | `ev_hk_extradition_law` / `dest_cr` / `ev_drake_file` | learned on the research outing |
| R-TIBBO | Tibbo | `esc_lawyer` | first named in R2E-010 |
| R-HARRISON | Harrison | `met_harrison` | introduced in C3-05-050..052 |
| R-STORY | "the first story ran / went live / is out" | `ev_headlines` | the first Guardian story (5 Jun) |
| R-NAME | a person's name in an option or prompt | a line (or a speaker tag) that names them first | a name must not come from nowhere |
| R-BOARD | a Hawaii 考える question | its board task is open (map below) | D-017 ④ |
| R-VERB | a 考える target that waits, moves, checks or decides | move it to 待つ / 調べる / 決める | D-017 ③ |

Board map I used (03/05: confirm or correct, then put it in the data as `board: MBx` on each question): i_poitras_safe → MB1; i_crypto_required, i_network_is_evidence → MB2; check_keys, i_verify_then_send → MB2/MB3; i_let_journalists_judge → MB4; i_carry_before_leave → MB5/MB7; i_publish_after_exit → MB6; i_where_first → MB6/MB8; i_hk_buys_time → MB8; i_true_cover → MB7; i_ignorance_protects → MB9; legal, i_internal_futile → no task.

## Notes on the 54 violations
1. **The bug Laiken reported:** P-02-011 "(And the Director just said we don't collect it.)" is a line from the 12 Mar desk scene, reused in the Nov 2012 prologue under look:logs. Fix: cut it from look:logs, or replace it with a line true in Nov 2012. With it gone, the prologue still has 3 files plus logs and partners, so "only 2 examinations before the TV" is not needed.
2. **R-BOARD conflicts with R3-07.** i_network_is_evidence and i_crypto_required show while only MB1 (choose the journalist) is open. R3-07 placed them before the first outing on purpose, and the contact spots require both. So moving them behind MB2 would lock the first outing. This is a design choice for 05/03, not a text fix. Either open MB2 together with MB1 (the safe channel is needed even to write the first message), or make the first outing need only MB1's reasoning and move both questions to after `x3_sent`. I lean to the first.
3. **legal / i_internal_futile** serve no board task. Add an optional board item ("Ask inside first?"), or show them only as part of MB4/MB6.
4. **R-NAME on talk options:** MacAskill, Mr. Wong, Albert Ho, Harrison and Holder are named in a menu before any line introduces them. Clapper is named in proof options, but the TV only ever says "the Director of National Intelligence". One introducing line each (or `after` the line that introduces them) fixes it.
5. **R-STORY R2N-001** says the first story ran when c2_05_story starts, before the TV that grants ev_headlines. Either Ed knows it from the journalists (then add `after: ev_headlines` or grant it in the same onEnter), or move the line after the TV.
6. **R-VERB (37):** every "Wait until …", "Let a few days pass", "To the next morning", "Begin the interviews", "To the night of departure", "Sleep on it" and "Stay put" belongs to a 待つ verb. "Check the keys" belongs to 調べる/使う. Every "Decide…" or "Answer the letter" belongs to a 決める verb, or to `use` on the board. The engine may need a new verb (09/10).
