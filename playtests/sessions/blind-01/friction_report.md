# Friction report – blind playtest 01

Build: https://claude.ai/artifact/J4n7tHiGqyQm4aUoZmEX2X · Desktop Chrome · EN + JA · played up to Chapter 1, 2013-07-01 (Kunia). Not finished.

Severity: **S1** blocks progress, **S2** strong confusion or unfair, **S3** polish.

| # | Sev | Where | What happened | Why it hurts |
|---|-----|-------|---------------|--------------|
| F1 | S1 | Ch1, 3/15 Oahu | If you Think before reading all 3 clues (mail, video, Poitras article), Think holds only "Wait" and runs it at once with no submenu. A week passes, Think disappears for good, autosave is overwritten. The Poitras deduction can no longer be made. Free text ("ポイトラスに連絡する", "考える") is not understood. Only exit: send plaintext on purpose to get a game over and retry. | Soft lock. A normal player restarts the whole game or quits. |
| F2 | S2 | Everywhere | A verb whose submenu has only one option executes it at once (Think → Wait, Think → 2nd deduction, Use → legal email, Move). | Irreversible actions with no confirmation; the deduction text is skipped and only a toast shows. |
| F3 | S2 | Ch1, 7/1 Kunia | After I deduced "internal channels get you crushed", Use offered only "email the legal department" and it led straight to the "Failure: Ignored" ending. | Feels like the game punished me for the only action it offered, right after I reasoned the opposite. |
| F4 | S2 | Prologue, EN | Pressing 3 (Move) and once Enter sent me back to the Title screen. Continue + recap restored it. | Looked like a crash. |
| F5 | S2 | Ch1 Oahu map | Each Move silently skips 5 days, no narration, no visible goal. I went library → hotel → library and the date reached **July 1 in Hawaii**. A neighbour said he saw my car at the mall although I never chose the mall. | Can't learn the rule; dates contradict the title span and (for anyone who knows the story) the real timeline. |
| F6 | S2 | Ch1 Kunia, 7/1 | Arriving at Kunia shows the previous line ("…the mall is burned") and the time 21:00 with no arrival text. | Context lost. |
| F7 | S3 | Waipahu home, Oahu | Background is only a big location label (placeholder). | Expected for a draft; Kunia art looks good. |
| F8 | S3 | Use → "send in plaintext?" → Cancel | Dialogue box keeps showing "平文のまま送る？" after cancelling. | Minor. |
| F9 | S3 | Kunia Examine | Menu label "同盟機関のページ" but content was the legal-department email. | Label/content mismatch (or my misclick; recheck). |
| F10 | S3 | HUD | Location name truncated ("Kunia "Tu…", "オアフ島 2013年…"). | Hard to read at desktop width too. |
| F11 | S3 | Keyboard | After typing in free text, number keys go into the text box, not the menu. Two keypresses ended up as typed text. | Needs a clear focus exit (Esc). |
| F12 | info | Phone size | Could not test: browser window did not resize. Needs a real-device pass. | — |

## Where I wanted to quit
- 3/22 after F1, when Think vanished and autosave had already saved the dead end.

## Where I was bored
- Oahu Move loop (F5): repeated identical menus, no text.

## Fix ideas (player's view, not a spec)
- Never auto-run a single-option submenu; always show it with Back.
- Keep "Wait" behind a confirm that says time will pass and what you may miss.
- If a deduction is still possible, don't let time skip past it, or keep Think available.
- Give each Move one line of narration and a visible "places used" list.
