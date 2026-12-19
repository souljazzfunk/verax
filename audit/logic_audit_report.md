---
id: LA-REPORT-001
owner: 11 Logic Auditor
version: 0.1.0
audited: canon v0.2.0, characters v0.2.1
date: 2026-12-16 (JST)
---

# Logic audit: canon v0.2.0 / 論理監査レポート

## Verdict / 判定

There is no S0: the structure holds. There are **2 S1** and **11 S2** findings (S3 items are minor). `validate_canon.py` passes because it compares *chapters*, not *dates*. My date-level check (`audit/tools/audit_canon.py`) shows traps the player cannot fairly reject. It also shows clues the real Snowden could not have had before a decision. All are fixable without changing the true route.

構造（史実ルート）は成立している。ただし、章単位では見えない「日付レベルの不公平」と、史実の誤り・時代錯誤がある。

| Sev | Count | IDs |
|---|---|---|
| S0 | 0 | — |
| S1 | 2 | LA-001 (Holder trap), LA-009 (Iceland trap) |
| S2 | 11 | LA-002…008, LA-010…013 |
| S3 | 7 | LA-014…020 |

Details, sources, and fixes for every item are in [contradiction_matrix.csv](contradiction_matrix.csv). The raw tool output is in [audit_canon_output_v0.2.0.tsv](audit_canon_output_v0.2.0.tsv).

## Why the validator missed these / 検出漏れの理由

```mermaid
flowchart LR
  V[validate_canon.py] -->|"chapter(clue) ≤ chapter(gate)"| P[PASS]
  A[audit_canon.py] -->|"date(clue) ≤ date(option)<br/>and clue is not the option's own result"| F[2 S1 / 8 S2]
  P -.misses.-> X1[Same-chapter clue that arrives after the gate]
  P -.misses.-> X2[Clue that only exists because you chose the trap]
  P -.misses.-> X3[One gate spanning 3 weeks]
```

## S1: the player can lose with no fair way to know

1. **LA-001 Holder's one-way passport (G12).** The only clue against it is the letter itself, which arrives 07-23/26. The historical decision (temporary asylum) is 07-16. Fix: make it a later temptation and reject it with EV_DRAKE_FILE (Espionage Act, no public-interest defence).
2. **LA-009 Iceland (G4, G11).** It is rejected by the Five Eyes document, but Iceland is not Five Eyes or EU. Snowden himself named Iceland as his first choice, so a logical player can pick it and lose. Fix: add a clue that every Hawaii→Iceland route transits the US mainland or Europe. For G11, add a clue that Iceland requires presence on its soil and has a US extradition treaty.

## S2 highlights

- **Circular clues** (LA-003/004/005). Empty seat 17A, the Post's 72-hour refusal, and the front desk saying "it's a test" are all *results* of a choice. They are used as warnings before that choice.
- **Anachronisms in Ch.3** (LA-006/007). The "James" middle-name error and HK's "request for clarification" became public on 06-23..25, after SU213 left. Snowden could not use them to decide to leave. `I_EXIT_WINDOW` still works without them.
- **G12 is three decisions** (LA-002). Havana 06-24, airspace/Russia 07-02..12, and temporary asylum 07-16 should be dated sub-gates.
- **History** (LA-011/012). Putin's 06-25 remarks were made in Naantali, Finland, not the Kremlin. The "unwanted Christmas present" line is from 07-15 (Gogland). Ecuador never offered asylum, and TL042 contradicts TL039b on when the safe-conduct died.
- **Logic** (LA-010). `I_NO_LEVERAGE` depends on the Poitras/Binney article, which has nothing to do with carrying documents.
- **Story-time** (LA-008). The January choice of Poitras "requires" the March Clapper testimony. That is fine in play order (flashback), but it rewrites his motive.

## Alternative hypotheses I tried / 別解の検討

| Gate | Player's reasonable alternative | Can canon reject it before the gate? | Note |
|---|---|---|---|
| G1 | Give everything to WikiLeaks | Not offered | Obvious to players. Add as a trap rejected by a 2011 clue (unredacted cables) |
| G4 | Iceland | **No** (LA-009) | S1 |
| G6 | Stay anonymous | Yes (EV_COLLEAGUE_SUSPICION) | But the clue is graded too high (LA-013) |
| G8 | Fight in HK court (his own 06-12 plan) | Yes (Tibbo advice, from 06-10) | Good: teaches that history changed course |
| G11 | Wait for the Icelandic private jet (06-20 offer) | **No** | Not offered, but a player will ask in free text. Needs the same clue as LA-009 |
| G12 | Russian asylum ≈ "Russian protection" | Partly | EV_SPY_NARRATIVE rejects both. Make the distinction ("carry nothing, trade nothing") explicit in `I_NO_LEVERAGE` |
| G12 | Do nothing, stay in transit | Not offered | Acceptable. The free-text parser should map it to "stall" (heat only) |

## Time-zone check / 時刻

All `time`/`jst`/`utc` triples in master_timeline are arithmetically correct (Moscow UTC+4, HKT +8, HST −10). I have no findings here.

## Character open items (04) / 人物の未確認事項

| OI | Auditor finding |
|---|---|
| OI-1 | Accept canon TL026b (version A, durations C). |
| OI-2 | No primary source for MacAskill's questions found. Keep the biography-consistency gate and do not script specific questions as fact. |
| OI-3 | Pillows at the door: A. Red cover: research/00 says "hood", research/04 says "blanket". Use a neutral "red cloth over head and laptop" until a single source is fixed. Mira minibar stays C (D-006r). |
| OI-4 | Host recognising him from the newspaper is reported by the hosts themselves: B, not D. |
| OI-5 | **Resolved.** Kucherena brought *Crime and Punishment* and a Chekhov book on 07-24 (research/03, confirmed). |
| OI-6 | Accept B (claim of Snowden/Harrison only). |
| OI-7 | **"38 days" is wrong for both spans.** Hong Kong: 05-21→06-23 = 33 days. Sheremetyevo: 06-23→08-01 = 39 days (TL046). Use 39日. |
| new | CH-06 lists Lindsay's exact birth date. That is a private detail under D-004 (LA-020). |

## Regression / 再実行

```
python3 -I snowden-game/audit/tools/audit_canon.py   # exit 1 while any S0/S1 remains
```

The tool reads canon read-only and never writes `deduction_graph.json`. The gate and clue dates are my model, in tables at the top of the script. When 02 adds `available_from` and `date` fields, the tool should read those fields instead.

## Sources checked

- HKSAR statement, 2013-06-23, issued 16:05 HKT: https://www.info.gov.hk/gia/general/201306/23/P201306230476.htm
- HK Secretary for Justice on the name error, 2013-06-25: https://www.doj.gov.hk/en/community_engagement/press/20130625_pr3.html
- Global Voices, "US got Snowden's name wrong", 2013-06-26: https://globalvoices.org/2013/06/26/us-got-snowdens-name-wrong-on-extradition-papers-hong-kong-says/
- AP via MPR, Putin "dubious present", 2013-07-15: https://www.mprnews.org/story/2013/07/15/news/snowden-putin-russia
- research/02_hongkong.md, research/03_moscow.md (project files)

---

## Re-audit: canon v0.3.0 (2026-12-16 JST)

Each fix for LA-001…017 was checked against the files, not the changelog. All of them are in place. `audit_canon.py` now reads `date`, `available_from` and `flashback` from canon. It reports **0 S0 / 0 S1 / 0 S2** and 4 S3 "payoff only" notes. That output is in [audit_canon_output_v0.3.0.tsv](audit_canon_output_v0.3.0.tsv). `validate_canon.py` also passes with 0 errors.

Reading the new content turned up 5 new items, including 2 S2. The tools cannot see either of them.

| ID | Sev | Finding |
|---|---|---|
| LA-021 | S2 | The new Iceland trap says "arrested in transit on 05-20". The game's own knowledge matrix says nobody is hunting him then, and there is no warrant until 06-14. A logical player can refute it. Make the loss about Iceland itself (NATO member, 1902 US extradition treaty, no separate legal system): LOSS_EXTRADITED after publication. |
| LA-022 | S2 | Time-zone date slip. The detention request became news on 06-22 **HKT**. Canon stores the EDT date (06-21), while G8 is dated 06-21 HKT. In local time, I_EXIT_WINDOW is not reachable at G8. Store dates in the player's local zone and compare local dates. |
| LA-023 | S3 | "Asia flights go direct" from Honolulu is unsupported. The HNL→HKG routing is listed as unknown. |
| LA-024 | S3 | The Iceland government is quoted on the treaty and NATO airspace. Only the on-soil rule is its stated position. |
| LA-025 | S3 | I_INTERNAL_FUTILE is now unused. |

```mermaid
flowchart LR
  v2[v0.2.0<br/>2 S1 · 11 S2] -->|02 fixes| v3[v0.3.0<br/>0 S1 · 0 S2 by tool]
  v3 -->|manual read| n[+2 S2 · 3 S3<br/>LA-021..025]
```

## Re-audit: canon v0.3.1 (2026-12-16 JST)

LA-021…025 are fixed and checked in the files. `audit_canon.py`: 0 S0 / 0 S1 / 0 S2, 5 S3 "payoff only" notes ([output](audit_canon_output_v0.3.1.tsv)). `validate_canon.py`: 0 errors. **Canon is logically clear for the Phase 1 gate.** LA-018 (Director, research note) and LA-020 (04, Lindsay's birth date) are still open. One note for Game Design: I_EXIT_WINDOW can now be reached from Tibbo's advice plus the C1 law comparison alone. That is fair, but the "papers not yet accepted" idea becomes optional for the player.

---

## Scenario audit: narrative v0.4 vs canon v0.3.1 (2026-12-16 JST)

Scope: `narrative/scenes/*.yaml` and `narrative/build/scenario.json`. I traced every clue grant against its scene clock (local time) and canon `available_from`. I checked gate options against canon, verified every Q line against sources, and checked every ending's label.

**Result: 0 S0, 0 S1, 6 S2, 5 S3** (LA-026…036 in the CSV). Every canon clue is granted somewhere. All 19 loss endings carry the "this ending did not happen" label in both languages.

| ID | Sev | In short |
|---|---|---|
| LA-026 | S2 | Ch.3 shows the US detention request as news on 6/14–15. It was public only from 6/22 HKT, and the "fight or leave" decision depends on it. |
| LA-027 | S2 | The Ecuadorian safe-conduct (dated 6/22) is handed over on 6/19–20. The exit-route decision is dated 6/21, while canon says 6/22. |
| LA-028 | S2 | A Q line attributed to Snowden's 7/12 statement is not in the statement. |
| LA-029 | S2 | END_PUB is a fictional variant with no "what if" label. |
| LA-030 | S2 | The Sheremetyevo approach lines are tagged B (= counterfactual). It is a real, grade-B *claim*. |
| LA-031 | S2 | The lounge Q lines match Snowden's account in substance, but the exact wording is unverified. |

Quotes confirmed verbatim: Clapper/Wyden (P), Obama "29-year-old hacker" (6/27), Snowden "home in paradise" (7/12), and "Exile is an endless layover" (*Permanent Record*, per NPR 2019).

```mermaid
flowchart LR
  Y[scenes/*.yaml] --> B[scenario.json]
  B -->|clue-date trace| A1[2 anachronisms<br/>LA-026, 027]
  B -->|endings| A2[END_PUB unlabelled<br/>LA-029]
  Y -->|Q lines vs sources| A3[1 non-verbatim, 2 unverified<br/>LA-028, 031]
  Y -->|tags| A4[B tag on a real claim<br/>LA-030]
```

### Scenario sources checked
- Snowden 7/12 statement, full text: https://boingboing.net/2013/07/12/edward-snowdens-statement-a.html
- NPR 2019 interview transcript (Sheremetyevo approach): https://www.npr.org/transcripts/761918152
- NPR 2019, "Exile is an endless layover": https://www.npr.org/2019/09/13/759833071/in-permanent-record-edward-snowden-makes-his-case-against-mass-surveillance
- Hosts reached Canada 2019 / Sept 2021 (END_TRUE is correct): https://www.nbcnews.com/news/world/refugees-who-sheltered-edward-snowden-hong-kong-are-granted-asylum-n1280431

## Scenario re-check after 03's fixes (2026-12-16 JST)

LA-026…035 are verified in the files. The only remaining items are S3 (accepted, no player impact):
- The clue-date trace shows 3 grants within 1–2 days of their dates: Lindsay's note (one day early), the UK airline alert (granted at scene start, 06-12), and the alligator protocol (05-21). The protocol was arranged by encrypted chat before the meeting, so canon's 06-01 is conservative.
- C4-02-010 (Snowden's refusal) is tagged F, but its wording is dramatized. D with grade B would be more precise.
- The fire alarm scene is dated 06-07, and canon G5c is dated 06-05. No source dates the alarm, so either date is acceptable. Canon could mark it "~06-05..07".

**Scenario status: 0 S0 / 0 S1 / 0 S2.**

---

## Re-audit: canon v0.4.0 (R2) (2026-12-16 JST)

Both tools pass: `audit_canon.py` gives 0 S0 / 0 S1 / 0 S2 ([output](audit_canon_output_v0.4.0.tsv)), and `validate_canon.py` gives 0 errors. Reading the 4 new gates, 4 clues and 7 inferences turned up **3 S2 and 2 S3** that the tools cannot see (LA-037…041):

| ID | Sev | In short |
|---|---|---|
| LA-037 | S2 | The fire-alarm lesson is "check" at G5c but "don't check" at the new departure-counter gate G11a. It uses the same clue and the same inference, so the player is punished for learning it. |
| LA-038 | S2 | The new "finish carrying before leave" gate rests on an invented (grade F) clearance rule. That breaks the fidelity policy for a *historical* choice. |
| LA-039 | S2 | "He gave only public-interest documents" is graded A, but it is his disputed claim (B). |
| LA-040 | S3 | One clue in I_LET_JOURNALISTS_JUDGE argues the opposite way. |
| LA-041 | S3 | The 3 new Hawaii losses are missing from the knowledge matrix. |

The new history checks out: AP phone-records seizure 05-13 (A); unredacted cables Sept 2011 condemned by partner papers (A); Poitras key via an intermediary (B).

**v0.4.1 re-check (2026-12-16 JST):** LA-037…041 are verified in the files. Both tools are clean. **Canon status: 0 S0 / 0 S1 / 0 S2.**

## R2-18 re-audit: canon v0.4.2 + deductions v0.3.0 + R2 build (2026-12-17 JST)

**Result: 0 S0, 0 S1, 6 S2 (LA-042..047), 7 S3 (LA-049..055; LA-048 not used).** The game can be finished, the true ending is reachable only by the historical choices, and no wrong option earns deduction credit. The S2s are fairness problems: some decisions come before the deduction that should justify them, and some wrong choices cost nothing.

Method (rerunnable): `node audit/regression_tests/r2_logic_audit.mjs` from `snowden-game/` (real engine on `narrative/build/scenario.json`; about 3 min; exit 1 while any S2 or worse is open). Static canon: `python3 -I audit/tools/audit_canon.py` (0 S0/S1/S2).

```mermaid
flowchart LR
  A[canon v0.4.2] -->|audit_canon.py| B[0 S0-S2]
  C[build scenario.json] -->|r2_logic_audit.mjs| D[golden path + dates]
  C --> E[34 deduction questions]
  C --> F[720 Hawaii orders + 3000 random walks]
  D --> G[LA-046 credit after decision]
  F --> H[LA-042 soft-lock]
```

### The five checks the Director asked for
| # | Check | Result |
|---|---|---|
| 1 | No wrong option counts as correct, earns credit or reaches END_TRUE | Pass. Every wrong claim and proof in all 34 questions sets only `mis_*`. 3000 random walks from the Hawaii board never reached END_TRUE. Gaps: LA-043, LA-044 (wrong choices that cost nothing). |
| 2 | Every Hawaii order mistake is catchable and leads to the right loss | Partly. Out-of-order steps are refused (the step stays unavailable) and can be redone later, which is fine. Leaving before carrying gives one warning and then a soft-lock (LA-042). No order skips a constraint: no leave-before-carry order ever reached the departure. |
| 3 | No question gives away the answer in its label; the board does not leak the order | Pass for labels and board. But the right conclusion is the longest option in 22 of 34 questions (LA-050). |
| 4 | Every true choice can earn credit before its gate | Fail for 8 gates (LA-046). |
| 5 | Dates and times are in order and match canon | Clock never goes back. Four clues appear more than 2 days before canon allows (LA-047). Nine decision dates are off canon by 4 to 13 days (LA-049). |

### Findings
- **LA-042 S2 G3c_CARRY soft-lock (owner 03 + 05).** Repro: file leave (mb7) before carrying (mb5). The game warns once (R2T-045/046, "better not"). After that, mb5 can never finish and departure never unlocks, and no ending fires unless the player repeats the fatal step. Fix: after the warning, either end with LOSS_HAWAII_AUDIT at once or let the player cancel the leave request.
- **LA-043 S2 G1d_PLAN (owner 03).** "Leave it to the journalists" is HEAT_UP in canon but costs nothing (heat 11 to 10). The notebook then records the correct plan ("stories run after you leave…") whatever the player chose, and plan_identity early or never is not shown either. Fix: apply canon's +15, and write the notebook line from `plan_when` and `plan_identity`.
- **LA-044 S2 G1_CHANNEL (owner 03 + 05; 02 if canon changes).** Sending unverified with Key A (a coin flip) adds only trace +10, while canon H1_SEND_UNVERIFIED is LOSS_HAWAII_INTERCEPT. A guess wins half the time. Fix: any unverified send ends in the intercept loss (the second key can stay as a warning), or canon makes it a heat penalty for both keys.
- **LA-045 S2 I_CARRY_BEFORE_LEAVE (owner 03).** This reopens LA-038 in the build: credit is given on EV_LEAVE_ACCESS_REVIEW (grade F) alone. Canon all_of is EV_HEARTBEAT_LOGS. Fix: require heartbeat logs as the proof and show the briefing only as support.
- **LA-046 S2 deduction credit comes after the decision (owner 03, with 05).** For these gates, the think question unlocks only after the choice is made on the golden path:

  | Gate (in-game date) | Inference | Why it is late |
  |---|---|---|
  | G2_NETWORK "Which machine?" (2012-11-28) | I_NETWORK_IS_EVIDENCE | needs heartbeat logs and Five Eyes doc, granted 2013-03-12 (canon has them from 2012-08-01) |
  | G1_CHANNEL (2013-01-24) | I_INTERNAL_FUTILE | build also needs EV_CLAPPER_TESTIMONY (2013-03-12); canon needs only EV_DRAKE_FILE |
  | G1d_PLAN (2013-05-10) | I_PUBLISH_AFTER_EXIT | EV_LEAK_HUNT_SPEED granted 2013-05-16 |
  | G3b_LEAVE (2013-05-17) | I_TRUE_COVER | EV_EPILEPSY_RECORD granted in the same scene, after the choice |
  | G3_LINDSAY (2013-05-19) | I_IGNORANCE_PROTECTS | EV_LINDSAY_NOTE granted after the choice |
  | G4b_RENDEZVOUS (2013-05-24) | I_RECOGNITION | think exists only in c2_02_alligator, after the choice |
  | G9_HOSTS (2013-06-10) | I_HOSTS_AT_RISK | EV_HELPERS_STATUS granted at the gate |
  | G8_HK_STRATEGY (2013-06-12) | I_EXIT_WINDOW | think exists only in c3_05_paperwork, after the choice |

  Fix, per gate: grant the clue before the gate at its canon date, or match the build's `if` to canon all_of, or put the think step before the choice. If the design means "decide, then reflect", decide it explicitly, and stop counting those as deductions in the gate model.
- **LA-047 S2 clues shown before canon allows (owner 02 to sync canon, or 03).** EV_BULK_PHONE_RECORDS and EV_LOVEINT are granted 2012-11-26 (canon 2013-03-12), EV_CINCINNATUS_THREAD 2012-12-04 (canon 12-15), and EV_ALLIGATOR_PROTOCOL 2013-05-24 (canon 06-01). The first three fit the new Nov 2012 operations-floor prologue, and Ed would set the protocol before the meeting. So the likely fix is to move canon available_from, not the scenes.
- **LA-049 S3 decision dates off canon (owner 03; 02 if canon moves):** G1 01-24 vs 01-11, G1c 04-25 vs 04-15, G3c 04-25 vs 05-01, G1d 05-10 vs 05-15, G4b 05-24 vs 06-03, G8 06-12 vs 06-21, G12b 07-12 vs 07-16. Clues one day early: Lindsay note, NSA police visit, "James" error, Holder letter (07-24 vs 07-26).
- **LA-050 S3 answer by length (owner 05 + 03).** The right conclusion is the longest option in 22 of 34 questions. Fix: even out lengths, or make a wrong option the longest in about half.
- **LA-051 S3 one proof accepted where canon has all_of (owner 03).** 11 inferences give credit for a single item: I_CRYPTO_REQUIRED, I_VERIFY_THEN_SEND, I_PUBLISH_AFTER_EXIT, I_WHERE_FIRST, I_PUBLISH_ON_TIME, I_PHONES_ARE_MICS, I_HUNT_BEGINS, I_EXIT_WINDOW, I_AIRSPACE, I_TRANSIT_TRAP. This is acceptable as a design simplification if 02 marks those all_of as "any one suffices".
- **LA-052 S3 G6_REVEAL has no clear decision moment, and G12b has no H12b_RUSSIA_TRADE option (owner 03).**
- **LA-053 S3 MacAskill "I can't say" sets `mac_ok` like the right answer (owner 03).**
- **LA-054 S3 "23 runs" vs 27/27 (owner 05, 01).** playthrough.mjs now has 27 runs, and all 27 pass (`node narrative/tools/playthrough.mjs`). "23/23" is the old count, still written in design/mechanics/deduction_system.md:52 and decision_log D-011, which is likely where Sound got it. Fix: update both docs.
- **LA-055 S3 ui-regression "new Contact option is badged" is a stale test (owner 09+10).** R2 removed the `online` flag and the "Contact" verb. No "Contact" label is left in scenario.json, so the test sets a flag that unlocks nothing. The NEW badge code (src/js/main.js:371-418) was not changed. Fix: unlock a current R2 target (for example a Hawaii comms spot) and assert its NEW badge. I did not run the browser test here: the container has no Playwright browser.

Also checked: dist/index.html (built 19:32Z) is newer than scenario.json (18:59Z), and the sampled labels match. `node --test tests/*.test.mjs` gives 28 pass, 0 fail, 4 skipped.

## R2 re-check after fixes: canon v0.4.3 + think-first build (2026-12-17 JST)

**Result: 0 S0, 0 S1, 2 S2 (LA-046 residual for G4b, new LA-056), S3 list below.** Fixed and verified: LA-042, LA-043, LA-044, LA-045, LA-047, LA-053, LA-054, LA-055, and LA-046 for 7 of 8 gates.

Script update (`audit/regression_tests/r2_logic_audit.mjs`): the Hawaii board blocks now start with the reasoning step that unlocks each task, as in the build's own H2 script. A reasoning step already solved is skipped rather than counted as blocked. The G3c check now follows the withdraw path. A new check (1b) tries every single wrong option on the golden path and plays the rest of the golden path. Output: `audit/r2_logic_audit_output_R2fix.txt`. Other runs: playthrough.mjs 30/30 ok, `node --test tests/*.test.mjs` 28 pass / 0 fail / 4 skipped.

```mermaid
flowchart LR
  A[mb7 leave first] --> B[mb5 carry: warning]
  B --> C[withdraw leave +5 heat, 1 day]
  C --> D[mb5 carry]
  D --> E[mb7 leave again]
  E --> F[depart unlocked]
  B -->|mb5 again| G[LOSS_HAWAII_AUDIT]
```

### Verified fixed
- LA-042: after leave before carry, `use:withdraw` appears after the warning, and the path then reaches the departure. Repeating carry still ends in LOSS_HAWAII_AUDIT.
- LA-043: "Leave it to the journalists" now adds heat (11 to 20), and the notebook says "left to the journalists. No one knows when the first story runs".
- LA-044: both unverified keys end in LOSS_HAWAII_INTERCEPT.
- LA-045: I_CARRY_BEFORE_LEAVE no longer gives credit on grade-F evidence alone.
- LA-046: G2, G1, G1d, G3b, G3, G9 and G8 can now be deduced before their choice.
- LA-047: no clue is granted more than 2 days before canon allows.
- LA-053: MacAskill "I can't say" no longer sets `mac_ok`. LA-054: decision_log D-011 updated. LA-055: the NEW-badge test no longer depends on a scenario verb (not run here: no browser).

### Check 1: does any wrong option count as correct?
No deduction does. In all 35 questions, every wrong claim and proof sets only `mis_*`, never `inf_*` or `credit_*`. 3000 random walks never reach END_TRUE.

Story choices are different. 35 single wrong choices still end in END_TRUE (list in the output file). Most are intended: canon marks them HEAT_UP or SOFT_FAIL, and they cost heat, trace or disclosure. Two groups are not intended:

- **LA-056 S2 G2_NETWORK (owner 03 + 05, or 02 if canon changes).** "The work terminal" and "Your everyday laptop" are LOSS_TRACED in canon. In the build they add heat and trace +12 and the game carries on. By the end the heat is the same as the golden path (51), so the mistake leaves no trace. Fix: end with LOSS_TRACED, or change canon to HEAT_UP and make the cost last.
- **LA-046 residual S2 G4b_RENDEZVOUS (owner 02 + 03).** "Where should the meeting be?" comes in the invite at c2_01_room. The I_RECOGNITION reasoning needs the alligator protocol, which this choice creates, so it can only come after. Fix: in canon, drop requires_inference I_RECOGNITION from the place choice (the in-line reasoning about being watched is enough), or move the recognition reasoning to the signal and passphrase step.

### S3 (list only)
| ID | Owner | Item |
|---|---|---|
| LA-049 | 03 (02 if canon moves) | Dates off canon: G3c 04-25 vs 05-01, G4b 05-24 vs 06-03, G8 06-12 vs 06-21, G12b 07-12 vs 07-16. Clues 1 to 2 days early: Lindsay note, NSA police visit, "James" error, Holder letter. |
| LA-050 | 05 + 03 | The right conclusion is still the longest option in 23 of 35 questions. |
| LA-051 | 03 + 02 | One proof is accepted where canon all_of lists more: I_CRYPTO_REQUIRED, I_VERIFY_THEN_SEND, I_PUBLISH_AFTER_EXIT, I_WHERE_FIRST, I_PUBLISH_ON_TIME, I_PHONES_ARE_MICS, I_HUNT_BEGINS, I_EXIT_WINDOW, I_AIRSPACE, I_TRANSIT_TRAP. Either require all, or mark them "any one suffices" in canon. |
| LA-052 | 03 | G6_REVEAL has no clear decision moment. |
| LA-057 | 03 | These cost nothing: "When does your name come out?" set to Never or With the first story; card sorting, where tearing up cards 1–3 or giving card 4 (a stranger's photo) costs no heat, only disclosure, and still ends in END_TRUE; "The gap under the door?" set to Leave it. At least the photo should cost something, since it harms a private person. |
| LA-058 | 03 + 02 | At the HKG counter (c3_07) canon's LOSS_EXTRADITED option "Step out of the line" is missing. At the SVO arrival (c4_01), which has no canon gate, every option, "Step out of the line" included, ends with the same heat. |
| LA-059 | 03 | Prologue search box: typing an address costs +5/+8 heat, but by the end the heat matches the golden path. Fine for a tutorial; just confirming. |

## R3 re-check: canon v0.4.4 + R3 build (2026-12-17 JST)

**Result: 0 S0, 0 S1, 1 S2 (LA-061, found by reading), 12 S3.** The checker finds no S0, S1 or S2.

**Checker:** `node audit/regression_tests/r3_logic_audit.mjs`, run from `snowden-game/`. It takes about 3 minutes and exits 1 while an S0, S1 or S2 is open. It replaces `r2_logic_audit.mjs`, whose Hawaii block scripts predate R3. The new checker follows the build's own golden path from `playthrough.mjs`, so it moves with the scenario. It does not hard-code Hawaii orders. The output of this run is in `audit/r3_logic_audit_output.txt`.

**Other runs:** playthrough.mjs 37/37 plus its 2 checks; `node --test tests/*.test.mjs`: 27 pass, 0 fail, 4 skipped.

**Guard test:** I added `audit/regression_tests/sound_scene_guard.test.mjs` (4 tests, all pass). It checks four things:
- the scene handler in main.js passes `scene: app.engine.state.scene` to Sound.scene;
- the built dist/index.html still does;
- the sound.js adapter forwards the key;
- every SCENE_SOUND key is a real scene.

Engine (09/10): please copy it into tests/.

```mermaid
flowchart LR
  W[wrong decision] --> K[crack line]
  K --> A["fa_* arc: 3 options, all worse"]
  A --> E[loss ending]
  E -->|retry| CP[checkpoint before the decision]
  A -.never.-> T[END_TRUE]
```

### The six checks
| # | Check | Result |
|---|---|---|
| 1 | No wrong option reaches END_TRUE or earns credit; arcs never escape | **Pass.** I tried 98 single wrong choices on the golden path. 22 lead into an arc. All 13 arcs end in their loss and never reach END_TRUE or leave `fa_*`. Retry always lands outside the arc. No wrong claim or proof in the 32 questions sets `inf_` or `credit_`. The wrong choices that still reach END_TRUE are canon HEAT_UP or SOFT_FAIL choices with a cost. One problem: some arc options echo lessons the game teaches as correct (LA-061). |
| 2 | Each reasoning step appears only when its action is selectable, and never moves the player | **Pass, with S3 notes.** I probed 74 reasoning steps. None changes the place. 13 change the scene, but each stays in the same place while time passes (Room 1014, Lai Chi Kok, the transit zone, home to the last night at home). 3 steps can be asked a little before their action opens (LA-062). |
| 3 | Every heat rise has a visible cause right before it | **Pass.** Every rise carries a reason. Rises from the player's own choice show that choice as the cause. Only one passive rise has no line before it, just the toast (LA-063). |
| 4 | Destinations get equal information; each elimination rests on clues | **Pass, with S3 notes.** There are 8 cards in one format: upside, then a flaw once its clue is in hand. mb8 can't be chosen until all of the flaw clues are in hand: the Drake file (prologue), the Five Eyes doc, the 5/13 leak-hunt news, and the research run, which strikes Europe, Latin America/Africa and China/Russia and grants EV_HK_EXTRADITION_LAW. Notes in LA-064. |
| 5 | Dates stay in order, and no Move changes the date | **Pass.** The clock never goes back. One Move changes the date: boarding the HK flight (5/20 HST to 5/21 HKT) (LA-065). Five clues come 1–2 days before canon allows (LA-049). |
| 6 | The trade trap can always be refused from clues | **Pass.** "Offer Russia something" is offered on every day of the 39-day loop (6/25 to 7/12). Every offer comes after I_NO_LEVERAGE is deduced, because the lounge answer needs it. The 7/12 decision then needs I_TRANSIT_TRAP. |

### Findings
- **LA-061 S2: arc options echo lessons the game teaches as correct (owner 03).** Each arc offers 3 options, all of them worse. But three of them repeat the game's own right answers, so a player reads them as the escape and then sees them fail:
  - FA-ARRESTED-O3 "Just wait" (used in Moscow too, where "stay put and wait" is the true answer);
  - FA-ENDANGERED-O1 "Tell them to say they know nothing" (the game teaches I_IGNORANCE_PROTECTS);
  - FA-VILLAIN-O3 "Stay silent and watch" (the HKG and SVO counters teach "wait in silence").

  This is the same kind of clash as LA-037. Fix: reword these three into options that are plainly panicked or compromised, for example "Wait for someone to tell you it's fine". Or give each arc a first line saying every road now looks the same.
- **LA-062 S3 (owner 03):** i_crypto_required and i_network_is_evidence show before the saved article that the contact spots also need. i_reveal_on_own_terms shows before `slept`, which talk:poitras needs. These are acceptable, since the reasoning comes just before its action, but they are not exactly what R3-05 asks for.
- **LA-063 S3 (owner 03):** c2_01_room think:wait2 adds +5 "Leave ran on with no word from me" with no line before it. Add one line, for example a missed call from work.
- **LA-064 S3 (owner 03 + 01):** Card 7 (Middle East) is struck without a clue ("no need to think twice"). Europe, Latin America/Africa and China/Russia are struck by a single research line, not by a clue the player can examine. The Hong Kong card lists three upsides where the others list one, which hints at the answer. Fix: give each card one upside and one flaw of similar length, and make the research produce a readable item, such as an extradition precedent note.
- **LA-065 S3 (owner 03):** `move:board` at h_airport changes the date (5/20 to 5/21 across the date line). It reads naturally after the takeoff fade. Either accept it as the one exception to D-015/R3-26, or turn it into a think step ("the flight").
- **LA-066 S3 (owner 02):** I_SECOND_DOCUMENT accepts EV_PASSPORT_WARNING, which is grade F connective dialogue. The fact it carries (TL034 revocation) is grade A. Show it with its confidence mark.
- **LA-056 resolved:** the wrong machine at G2 is now refused once with no cost and leads to the LOSS_TRACED arc if chosen again (playthrough "work terminal twice"). The free first refusal is acceptable as a warning.
- **Still open S3:** LA-049 (5 clues 1–2 days early; owner 03/02), LA-050 (the right answer is the longest option in 20 of 32 questions; owner 05+03), LA-051 (single proof accepted; owner 03+02), LA-052 (G6 has no clear decision moment; owner 03), LA-057 (name timing, door gap and card choices end the game with golden-path heat; owner 03), LA-058 (the SVO arrival choices have no consequence; owner 03+02).

## R4: precedence checker (2026-12-18 JST)
I built `audit/regression_tests/precedence_check.mjs` (D-017). It walks the golden path and 40 random walks × 80 steps from each scene's first state, records every visible option, prompt, board item and spoken line, and checks each against its prerequisite: explicit `after`, content rules, name introduction, board scope, and 考える-as-action. It exits 1 while violations remain. **It found 54 violations:** 1 R-CLAPPER (the reported bug, P-02-011), 1 R-HARRISON, 1 R-STORY, 10 R-NAME, 4 R-BOARD and 37 R-VERB. The rules, the inferences behind them, and notes for 03 are in `audit/precedence_rules.md`. The full list is in `audit/precedence_violations.md`. Owners: 03 (content and `after`), 05 (the board conflict with R3-07), 09/10 (a 待つ/決める verb if needed).

## R4 re-check after fixes (2026-12-18 JST)
I updated the checker in two ways:
- It reads `board` and `after` from the raw scenario targets, because the engine's command view drops them. That is why the earlier run never saw 03's explicit `after`.
- An explicit `after` now takes precedence over my content inference.

I also added rule R-THINKDATE: a 考える step, together with its answers, must not change the date.

| Check | Result |
|---|---|
| r3_logic_audit.mjs | exit 0. 0 S0, 0 S1, 0 S2, 7 S3. Golden path reaches END_TRUE. |
| precedence_check.mjs | **exit 1, 8 open.** Of the original 54, 52 are cleared, plus legal and i_internal_futile, which are now tagged MB4. |
| dist vs scenario | Every target label in scenario.json is present in dist/index.html (built 08:02Z). |
| 考える targets (41) | None waits, moves, checks or decides (R-VERB = 0). The only flags they set are motives (resolve, ogc_idea, rv_lindsay) and reasoning results. |

Open (owner 03, and 09/10 for the second option):
1. **R-BOARD** h_home/think:i_carry_before_leave is tagged `board: MB7`. It also unlocks mb5 (carry). In the leave-first path (MB7 done, MB5 open), it then looks unrelated to the board. Fix: `board: [MB5, MB7]`.
2. **R-THINKDATE ×7.** Deductions add 10–20 minutes. Late at night, that crosses midnight in random walks: i_crypto_required, i_network_is_evidence, i_poitras_safe, i_let_journalists_judge, i_true_cover, i_where_first and i_hosts_at_risk. None of these happens on the golden path. Fix: either drop `time` from deductions, or have the engine never let a 考える step pass midnight. The engine fix is cleaner.

## R4 final re-run (2026-12-18 JST)
After 03 tagged i_carry_before_leave with `board: [MB5, MB7]` and removed time from every 考える target (strip_think_time):
- precedence_check.mjs: **0 violations, exit 0**
- r3_logic_audit.mjs: exit 0 (S0–S2 = 0, 7 S3)
- audit_canon.py: exit 0
- sound guard: 4/4

All six pre-release gates in audit/README.md pass.

## Precedence checker v2: code names and pronoun order (2026-12-18 JST)
I added two rules after Laiken found two more problems:
- **R-CODENAME:** for Citizenfour, Cincinnatus, Verax, PRISM, LOVEINT, XKeyscore, Boundless Informant, Tempora, MUSCULAR and BULLRUN, the first line that mentions the name must define it ("Signed: X", "a program called X", "a name for it: X"). A future reference such as "not yet signed X" never counts as a definition. Any mention before the definition is a violation, whether in a line or a menu.
- **R-ANAPHOR (heuristic):** within one action's lines, a pronoun or a phrase like "another article" or "the same …" must not come before the line that introduces the person it refers to.

A built-in self-test confirms that both of the 12/18 bugs are caught. I read and accepted one suspect: in C2-08-090, "he" is Ed in the newsreel voice. The result on the current build: **0 violations, exit 0.**
