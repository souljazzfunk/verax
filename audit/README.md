# audit/ — Logic Auditor (11)
Only 11 writes here. Other members read the reports and run the checks.

## Pre-release gate (run from snowden-game/ before every swap/republish)
| # | Check | Command | Must be |
|---|---|---|---|
| 1 | Canon consistency | `python3 -I audit/tools/audit_canon.py` | exit 0 (no S0/S1) |
| 2 | Logic through the real engine (arcs, wrong options, heat causes, dates, trade trap) | `node audit/regression_tests/r3_logic_audit.mjs` | exit 0 (S0–S2 = 0) |
| 3 | Precedence (D-017): everything visible after its prerequisite; 考える holds questions only; no date change inside 考える | `node audit/regression_tests/precedence_check.mjs` | exit 0 (no violations) |
| 4 | Sound gets the scene id | `node --test audit/regression_tests/sound_scene_guard.test.mjs` | all pass |
| 5 | Scenario's own playthroughs | `node narrative/tools/playthrough.mjs` | all ok |
| 6 | Unit tests | `node --test tests/*.test.mjs` | 0 fail |

Status on 2026-12-18 (JST), after the R4 fixes: all six gates pass (canon exit 0; r3_logic_audit S0–S2 = 0, 7 S3; precedence 0 violations; sound guard 4/4; playthrough 39/39; unit tests 31 pass, 0 fail).

## Files
- logic_audit_report.md — every audit, newest at the bottom
- contradiction_matrix.csv — LA-xxx findings with owner and fix
- precedence_rules.md, precedence_violations.md — R4 rules and the current violation list (regenerated on each run)
- regression_tests/ — the checks above. r2_logic_audit.mjs is superseded and kept only as a record.
