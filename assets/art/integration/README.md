---
id: ART-INTEGRATION-V03
version: 0.3.0
owner: 07 Art Director
updated: 2026-12-16 (JST)
---
# v0.3 visual cues: pictures that change with each choice

EP request (2026-12-16): the picture should change more with the player's choices. Using an item can pop up a close-up that goes away when the action ends. A choice can also move to a fully new scene picture.

## What changes on screen

```mermaid
flowchart LR
  A[Player picks a command] --> B{cues.json}
  B -->|cutin| C[Close-up card pops up over the scene<br/>stays while the lines play and during a choice<br/>closes when control returns]
  B -->|add / remove| D[Scene state changes and stays<br/>e.g. pillows at the door, bag packed]
  B -->|art| E[Full scene change until the next scene]
  F[Scene entry] --> G[cues.json scenes: art + base states<br/>+ when: scenario conditions]
```

- **Every scenario scene now has its own picture** (was 21 of 34). 11 new locations: Tunnel break room, Tunnel floor, Waipahu home, car at night, Oahu map, Honolulu airport, the alligator lounge, tenement flat, HK airport, Moscow back room, leaving the airport.
- **States**: the same room changes across scenes: journalists in 1014, TV on, camera on a tripod, fire-alarm strobe, daylight and a packed bag on checkout day; press photographers, officials, Harrison and night in Terminal F; family, child, papers, map and TV in the flat.
- **36 close-ups** (`cutins/`), cued by 71 commands and 1 choice.

## Files

| File | What |
|---|---|
| `cues.json` | The map. `scenes`, `commands` ("scene/verb:target"), `choices` ("scene/verb:target#index"). Validated against narrative/build/scenario.json: 0 missing scenes, targets, art, states or cut-ins |
| `fx/scene-fx.js`, `.css` | v0.3 runtime: `setStates([...])`, `cutin(def,{states})`, `closeCutin()` (backward compatible) |
| `scenes/<id>/scene.json` | now lists `states` |
| `cutins/<id>.svg` | 960x540, no readable text |
| `integration/v0.3_visual_cues.patch` | Engine-side change: `src/js/art.js`, `src/js/main.js`, `tools/build.mjs`. `patch -p1 --dry-run` applies cleanly on the 2026-12-16 src |
| `integration/play_check.py` | Playwright script used for the check below |

## Engine hooks in the patch (for 09/10)

1. `renderScene()` passes `sceneId`; art comes from `cues.scenes[id].art`, then states from `refreshStates(id, state, check)`.
2. `doAct()` looks up `cueFor(scene, verb, target)` and applies it before `engine.act`.
3. A choice pick looks up `choiceCueFor(...)` with the last command.
4. When `pump()` returns to idle: `closeCutin()` and `refreshStates()` (flags set by the command, such as `door_pillows`, show at once).
5. `build.mjs` inlines `cues.json`, every cut-in it names and every art scene it names. dist grows from 439 KB to about 1.1 MB.

## Check run (local copy, not the shared build)

Headless Chrome 131, dist built from narrative/build/scenario.json with the patch: no console errors. Checked: door close-up then pillows appear in the room; route map close-up stays during the route choice; red-cloth close-up on choice 2; mirror close-up; island map marks the used Wi-Fi spot; journalists, TV, camera and alarm states. Screenshots: `previews/v03_in_game.jpg`.
`npm test`: 24 pass, 2 fail in `tests/save.test.mjs` (save code prefix SE2, ending choice). Those tests are newer than the copied `src/` and do not touch art; not caused by this patch.

## Not done here

The shared `src/` and the published game are unchanged (a blind playtest is running). The engine thread applies the patch and republishes when the coordinator confirms.

## v0.3.1 (assets only, 2026-12-16 JST)
No src/ change. Copy assets/art over and rebuild (`node tools/build.mjs narrative/build/scenario.json`).
Tested on a fresh copy of current src (main.js/i18n.js 04:39Z build): 0 console errors; cues validated against narrative/build/scenario.json.
Preview: previews/v031_fixes.jpg

## v0.4 speaker portraits (2026-12-16 JST)
Laiken allowed portraits of the real cast. `cues.json` now has `portraits` (speaker id -> `portraits/<id>.svg`).

```mermaid
flowchart LR
  S[say event with speaker] --> Q{speaker in cues.portraits?}
  Q -->|yes| P[portrait card fades in above the message panel]
  Q -->|no: Ed, composites, TV| N[no card]
  C[control returns to player] --> H[card hides]
```

Engine change: `integration/v0.4_portraits.patch` (tools/build.mjs inlines portraits; src/js/art.js `setPortrait()`; src/js/main.js calls it in showSay and when control returns; src/css/style.css `.se-portrait`). `patch -p1 --dry-run` applies on the 04:5x src. Tested in headless Chrome on a fresh copy: 8 of 8 real speakers show their card, the card hides when control returns, 0 console errors. `npm test`: 25 pass, 1 fail (blind-02 N1), and the same test fails without the patch.
Previews: previews/v04_portraits_sheet.png, previews/v04_portraits_in_game.jpg

## v0.4.1 (assets only, 2026-12-16 JST)
No src/ change: copy assets/art and rebuild. Fixes: TV clipping (Mira 1014, all TV screens), car interior (hi_car_night, ci_wifi_car), art for the new scene c1_05_decide.
Tested on a fresh copy of the 08:4xZ src (already has the v0.4 portraits patch): build OK (2394 KB), 0 console errors. Previews: previews/v041_fixes.jpg, previews/v041_car_in_game.png

## v0.4.2 (assets only, 2026-12-16 JST)
Rebuild only. cues.json `portraits` now covers 19 speakers (9 real-person portraits + 10 faceless silhouettes). Removed or toned down props that looked examinable (home box and blinds, break-room note board). Tested on a fresh copy of the 08:5xZ src: Kay, Maricel, neighbor and Greenwald cards show; the card hides when control returns; 0 console errors. Preview: previews/v042_speakers.jpg

## v0.5 (assets only, 2026-12-16 JST)
Rebuild only (no src change). Hearing TV clipped, Mira curtains closed, scrambled 3D cube, all maps rebuilt, pixel-art portraits from licensed photos (credits: portraits/CREDITS.md; show them in the credits screen). Tested on a fresh copy of the 13:4xZ src: 6 portrait cards show and hide correctly, 0 console errors, build 2914 KB.
Scenario text (not art): C2-02-010 in narrative/scenes/C2_room1014.yaml says 崩したままのルービックキューブ; Laiken wants 揃っていないルービックキューブ.

## v0.6 (R2) — 2026-12-17 JST
- No src change. New scenes and cut-ins are under scenes/ and cutins/; cues.json now targets the 35 current scenario scene ids.
- Check: `python3 assets/art/tools/cuecheck.py` → missing [] stale [] cmdstale [] badstates {} fallback [].
- Built with tools/build.mjs in a fresh copy (node_modules is not on the shared mount), `node --test` 29 pass / 0 fail / 4 skipped, then copied to dist/index.html. Not republished.

## v0.7 (R3) — 2026-12-17 JST
- No src change. 11 new scenes (6 spots, hi_kunia_car, 4 shared fail-arc moods); ci_cube reverted to the v0.3 look.
- cuecheck: 55 scenes, 111 command cues, 0 missing / stale / fallback. node --test 28 pass / 0 fail / 4 skipped; narrative playthrough.mjs 39/39 ok. dist rebuilt, not republished.
