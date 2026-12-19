# Mobile spec (R2-23) — UX-MOB v1.0

Owner: 06 UX Designer · 2026-12-17 JST · Implemented in `src/css/style.css` (section "R2-23 mobile") and `src/js/main.js` (`renderDock`, `sheetSwipe`, `countdownChip`). Screens: `wireframes/mobile_r2/`.

## Breakpoints

| Mode | Query | Layout |
|---|---|---|
| Phone portrait | `max-width: 899px` and `orientation: portrait` | Single column: HUD strip, scene, message, menu, dock |
| Phone landscape | `max-height: 500px` and `orientation: landscape` | Desktop two-column layout, slimmed |
| Desktop / tablet landscape | everything else | Unchanged |

```mermaid
flowchart TB
  subgraph Portrait["Phone portrait (390×844)"]
    H["HUD strip: clock · ⏱countdown · heat · mute"] --> S["Scene (SceneFX, focus crop)"]
    S --> M["Message box (max 32dvh, scrolls)"]
    M --> C["Menu: things full-width, Move/Think side by side (max 46dvh, scrolls)"]
    C --> D["Dock: Board · Notebook · Menu · 文A"]
  end
```

## Rules

1. **HUD (top).** Only status and mute: short clock, countdown as `⏱ 0:25` (full label in `title` and `aria-label`), heat bar and number, mute (44×44). Safe-area top/left/right insets.
2. **Dock (bottom, thumb zone).** Board (only when the board exists), Notebook, Menu, language. 60px tall, equal tabs, icon + label, safe-area bottom inset. The HUD buttons and the dock are the same actions; CSS shows one set per layout.
3. **Object-first menu, one hand.** Each thing is a full-width row (labels run to 40+ characters), the verb tag sits right. Move/Think share one row. Submenus and choices are full-width rows with Back last. Min row height 48px. The menu panel scrolls inside itself and never pushes off screen. Number keys are hidden on touch.
4. **Tap targets.** Every button, tab and input ≥ 44×44 px. Checked automatically at 390×844, 360×800 and 844×390 (`capture_check.mjs`).
5. **Long dialogue.** The message box caps at 32dvh and scrolls (`overscroll-behavior: contain`). Tap still advances; a drag scrolls.
6. **Notebook, board, menu as bottom sheets.** Full width, rounded top, grip bar, sticky title row with Close. Drag down from the grip or title to close (>90px). Tabs scroll sideways. Sheet height leaves the HUD strip visible.
7. **Laptop and counter panels.** Anchored to the bottom, scroll if tall, full-width options ≥ 48px. Laptop bezel thinned, the keyboard-deck pseudo element dropped. Counter "glass" reduced to 56px so the desk and options fit.
8. **Toasts.** Under the HUD on phones, and below sheets/panels in z-order, so they never cover Close or options.
9. **Language.** Dock tab `文A` + target language label. Switching re-renders in place.
10. **Inputs.** Free-text field at 16px so iOS does not zoom.
11. **Safe areas.** `viewport-fit=cover`; HUD, dock, sheets, panels, title-screen toggle and ending cards all pad with `env(safe-area-inset-*)`.
12. **Landscape fallback.** Keeps the desktop layout: slim HUD (all buttons, 44px min), menu column `min(42vw, 340px)`, message max 38dvh, portraits hidden, panels and sheets scroll.

## Verified (2026-12-17)

- 390×844 and 360×800, JA and EN: menu, object submenu, laptop, counter, countdown HUD, long line, board sheet. No horizontal scroll, no button under 44px, no page errors. Landscape 844×390 JA/EN same checks.
- `node --test` 28 pass / 4 skipped, playthrough 32/32, `ui-regression: ok`.
- Built with `node tools/build.mjs narrative/build/scenario.json`.

## Not covered

- Real-device testing (iOS Safari notch, Android gesture bar): emulated only.
- Swipe-to-close is touch only; mouse users use Close or Esc.
