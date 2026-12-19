# User Flows — UX-FLOW v0.1

Owner: 06 UX Designer · Date: 2026-12-15 JST

## F1. First five minutes

```mermaid
sequenceDiagram
  participant P as Player
  participant UI
  participant E as Engine
  P->>UI: Open URL (phone or PC)
  UI->>UI: Detect language (ja/en), show Title
  P->>UI: New game
  UI->>E: start()
  E-->>UI: Chapter 1 card: Kunia, Oahu, local date/time (HST)
  UI-->>P: Scene + first message, verbs visible
  P->>UI: Pick verb (tap / key 1-9)
  UI-->>P: Target list for that verb
  P->>UI: Pick target
  UI->>E: command(verb, target)
  E-->>UI: actions (say / note / heat / time)
  UI-->>P: Message + toasts ("Notebook updated")
```

Goal: the first meaningful choice within 60 seconds; the first heat change (and its reason) within 5 minutes, so the player learns the rule by seeing it.

## F2. Command interaction (core loop)

```mermaid
stateDiagram-v2
  [*] --> Verbs
  Verbs --> Targets: pick verb
  Targets --> Verbs: Back / Esc
  Targets --> Reading: pick target
  Verbs --> Reading: verb with no targets (e.g. think)
  Reading --> Reading: Space/Enter/tap = next line
  Reading --> Choice: choice action
  Choice --> Reading: option picked
  Reading --> Verbs: messages done
  Reading --> Capture: heat >= max
  Reading --> Ending: ending action
```

Rules:
- While text is typing, tap/Space finishes the line; a second tap advances. Long press / `Ctrl` = fast-forward already-read text only.
- The last-used verb stays highlighted so repeated questioning is one tap.
- Targets show only what the engine returns as available (never greyed-out hidden items).
- "Show" (見せる) and "Use" (使う) targets come from the inventory; the list shows item thumbnails.

## F3. OPSEC on a computer (terminal panel)

1. Command such as `use → laptop` fires a `choice` with `ui: "terminal"`.
2. The panel slides up full-screen: a fake desktop prompt, the current network status line (e.g. `NET: hotel Wi-Fi · VPN: off · Tor: off`) and the options as typed-looking commands.
3. Picking an option types it out (skippable), then shows the result line. Wrong OPSEC raises heat with a reason toast.
4. `Esc` / "Close laptop" returns to the scene only if the choice allows cancel.

The network status line is driven by flags so the player can reason before choosing (no guessing).

## F4. Capture and retry

```mermaid
flowchart LR
  H[Heat reaches max] --> C[Capture card]
  C --> W[What gave you away: last 3 heat reasons]
  W --> R{Retry}
  R -->|From checkpoint| S[Restore checkpoint state]
  R -->|To title| T[Title]
```

- Capture card shows the place, local time, who caught you (agency label from data), and the last three heat reasons. That turns a fail into a lesson.
- Retry restores the last `checkpoint`; notebook *player theories* are kept (they are the player's knowledge), engine facts roll back.

## F5. Resume after days

1. Continue → Recap screen: chapter, place, local time, current objective (from latest `objective` note if present), last 5 facts.
2. "Resume" button goes straight back to S03 with the last message shown again.

## F6. Language switch mid-game

- `L` or the HUD toggle. Current message swaps language without retyping; notebook, items and toasts swap too. The choice is stored.

## Requests to other members

| To | Request |
|---|---|
| Technical Lead | `heat` action carries `reason {ja,en}`; `choice.ui` ("terminal" / "phone"); optional `objective` note type; capture ending carries `by {ja,en}` |
| Game Designer | Fixed verb set and order (proposed: 移動 Move, 見る Look, 話す Talk, 聞く Ask, 見せる Show, 取る Take, 使う Use, 連絡 Contact, 考える Think) |
| Art Director | Scene art at 16:9, safe area: keep key objects out of the top 12% (HUD overlay) and leave the right 30% calm enough for a character portrait |
| Sound Director | Cue names: `explore`, `tension`, `tension_high`, `terminal`, `capture`, `ending` |
