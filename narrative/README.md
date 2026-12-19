---
id: NAR-README
version: 0.4
owner: 03 Scenario Writer
updated: 2026-12-16 02:35 JST
---

# Narrative / シナリオ

Bilingual (JA/EN) scenario for Snow Escape, written against canon v0.3.x
(Mystery Architect), character canon v0.2.2 (Character Designer), GD-PZL/GD-INT (Game Designer)
and TECH-DATA-FORMAT v0.3.0 (Tech Lead).

## Files

| File | What |
|---|---|
| `dialogue_tone_and_style_guide.md` | NAR-STYLE-001: tone, narration person, fact tags F/Q/D/B, bilingual rules |
| `story_outline.md`, `chapter_structure.yaml` | Outline (v0.1, superseded in detail by scenes/) |
| `sources.md` | Fact ledger for F/Q lines |
| `scenes/*.yaml` | **Source of truth for every line.** One id per line, `ja` + `en`, tag, source |
| `tools/build_scenario.py` | Builds the engine JSON from the YAML lines + scene structure |
| `tools/playthrough.mjs` | Scripted runs through the real engine: golden path + one path to every ending |
| `build/scenario.json` | Full game for the engine (34 scenes, 22 endings) |
| `build/chapter_*.json` | Per-chapter files for `tools/validate.mjs` (full-game BFS is too large) |
| `build/snow_escape_full_draft.html` | Single-file playable build of the draft |

## Pipeline

```mermaid
flowchart LR
  Y[scenes/*.yaml<br/>bilingual lines] --> B[build_scenario.py]
  C[(canon evidence +<br/>inferences)] -.ids.-> B
  B --> J[build/scenario.json]
  J --> V[validate.mjs lint]
  J --> P[playthrough.mjs<br/>23 scripted runs]
  J --> H[tools/build.mjs<br/>single HTML]
```

```
python3 -I narrative/tools/build_scenario.py
node tools/validate.mjs narrative/build/scenario.json --max-states=1   # lint only
node narrative/tools/playthrough.mjs                                    # all endings
```

## Engine mapping

- Evidence = flag `ev_<name>` + notebook fact (confidence from canon grade).
- Inference = THINK target, visible only when its canon `all_of`/`any_of` evidence flags are set; sets `inf_<id>` and writes a notebook hunch.
- Gates = `choice` actions; wrong options end in the canon loss type (fiction, labelled "what if" in the ending text).
- TRACE audits (`heatFrom`) at departure (×0.3), first story (×0.3), reveal (×0.8), charges (×0.5).
- END_TRUE needs handover_all + revealed + disclosure ≥ 10 + trace < 40; otherwise END_PUB.

## Open requests

1. Done: every scene has `clockAt` (UTC) and `clockMode: set`, so each scene opens on its canon date, flashbacks included. The builder drops a `time` that comes right before a `goto`. `playthrough.mjs` fails if the engine reports any warning, or if the clock runs backwards anywhere except at the flashback.
2. **Logic Auditor:** please audit `build/scenario.json` + `scenes/*.yaml` (tags, sources, gate fairness).
3. **Not browser-tested** in this session (no headless browser here). Engine logic is proven by playthrough.mjs.

## Risk model (Laiken feedback 2026-12-16, builder v0.4)
- Heat starts at 30. A real, documented precaution lowers it at once with `safe(n)`. A missed or wrong precaution raises it at once with `trace(n, …, hs)`; the same call adds to the `trace` tally that the true ending reads. Story beats push it up whatever you do with `pursuit(n)`: absence, first story, police visit, reveal, charges, revoked passport. There are no delayed `heatFrom` audits any more.
- Hindsight: `trace(..., hs='key')` sets `hs_<key>`. At the next scene, Ed says the hedged line HS-<key> once (scenes/Z_feedback_laiken01.yaml). The lines never claim an outcome.
- Golden path heat: 30 → 8 when leaving Hawaii → 35 after the reveal → 55 at the end. The sloppy run hits 100.
- New scene c1_05_decide (who / when). The rendezvous sign is the player's choice (the Rubik's cube is correct, the others are penalised once each). After nobody shows at 10:00, the player decides; the protocol note carries the 10:20 fallback.

## R2 flow (2026-12-17)
Chronological rewrite of all chapters. See `R2_rewrite_report.md` for the flow chart, decisions, proof and open items.
New line files: `scenes/R2_prologue_hawaii.yaml`, `scenes/R2_hongkong_moscow.yaml`. Old C1 scenes (c1_*, p03) are gone; C2–C4 scenes were rebuilt in place.
New engine hints: `ui:'counter'` (HKG/SVO counters), scene field `countdown` (Mira escape), hubs use `keep_clock=True` (no clockAt), and hub date stamps print only when the clock moves forward.
