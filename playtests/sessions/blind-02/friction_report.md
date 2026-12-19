# Friction report — blind-02 (v1.0)

Tester: 12 Blind Playtester · Played 2026-12-16 (JST) · Build: same artifact link as round 1 (updated)
Result: reached the ending **脱出成功 / 記録は残る** (8/1). Two game overs on the way.

> **Spoiler disclosure.** Before round 1, four project-memory notes were shown to me without my asking. One said the true end is leaving Sheremetyevo on 8/1 carrying no documents. This may have biased two choices (give everything to journalists, refuse the suits). I opened no project files, source, or other threads.

## Round 1 findings: re-check

| ID | Round 1 issue | Round 2 |
|---|---|---|
| F1 (S1) | Ch1 soft lock: Think→Wait auto-ran | **Fixed.** Single options open a submenu with Back, and Think shows a "材料が足りない" hint |
| F3 | Legal email failed | Not reached on this route |
| F4 | Move/Enter jumped to title | **Fixed** |
| F5 | Move loop | **Fixed** |
| F6 | No Kunia arrival text | **Partly.** Moves have narration now, but the dialogue box is still empty after many choices (see N3) |
| F7 | Placeholder art | **Partly.** Mira room, HK street, and Sheremetyevo have real art. Lai Chi Kok, Sham Shui Po, and Kennedy Town are still text placeholders |
| F8 | Stale text | Mostly fixed. Some boxes are empty instead |
| F9 | Label mismatch (同盟機関) | **Fixed** |
| F10 | HUD truncation | On phone width the HUD shows time only, with no date or place (N2) |
| F11 | Focus stuck in free text | Not seen |
| F12 | Phone size untested | Tested. Chapters 1–3 work at 489 px width |

## New findings

| ID | Sev | Where | What happened | Suggestion |
|---|---|---|---|---|
| N1 | S2 | Ch2 Mira, 5/21–6/2 | About 12 "待つ（一日）" presses. The laptop says 新着なし each time. The date shows only on the save screen (phone). I nearly quit | Collapse to one "wait for the message" step, or show the date and a countdown cue |
| N2 | S3 | Phone HUD | Time only, no date or location | Show the date at least |
| N3 | S3 | Many scenes | The dialogue box is empty after choices: Kunia arrival, phone cord, after time skips, staying in transit, arriving on 7/3 | Always print one narration line |
| N4 | S1/S2 | Ch4 6/25 | "乗り継ぎエリアに留まる" appeared only after watching the TVs in one order. In the other order, only "SU150へ向かう" was offered, which leads to game over | Make the stay option independent of order |
| N5 | S2 | Ch4, after any narration | The 次へ button turns into the verb menu at the same spot. A fast click or keypress picks an option. I picked the trade trap by accident and got game over | Add a short input lock, or don't put a trap under the 次へ position |
| N6 | S2 | Ch4 7/1 | TV stopped advancing the date (it repeated 7/1). The way forward was a new Talk option, "ハリソン（亡命申請）", with no cue | Show a "new" marker, or have the TV say "nothing new" plus a hint |
| N7 | S3 | Verbs | Time skips sit under 移動: 公開を待つ, 7月2日, 7月12日の会合へ | Use a 待つ verb, or put them under 考える |
| N8 | S3 | Dates | Option "7月2日" → HUD 7/3. Text "7月24日" → HUD 7/26. Clock oddities in Ch2/3: 19:00→05:00, 09:50 vs 十時, 04:20 vs 正午ごろ, 20:00→10:00 | Align the HUD with the text |
| N9 | S3 | Game-over screen | The listed heat causes don't match the real cause (e.g. boarding with an invalid passport, trading information) | List the deciding choice first |
| N10 | S3 | Art | Crocodile lobby uses the hotel-room art. HK airport uses the HK street art. The 7/12 meeting room uses the transit-hall art | Add art, or a caption |
| N11 | S3 | Text | キンキナトゥス vs シンシナトゥス | Pick one |
| N12 | S3 | Ch2 MacAskill | "その前は？" has no reply option. The answer comes only through Think | Add the reply option, or point to Think |
| N13 | S3 | Ch2 | The countersign text is never shown explicitly | Show it as a notebook fact |
| N14 | S3 | Ch3 | Ed mentions "二枚目の紙" before Harrison explains the Ecuador document | Reorder |
| N15 | S3 | Notebook | A fact ("HK detention years") appeared with no matching line. Read news items have no "read" marker | |
| N16 | S3 | Menu | Save export shows base64 state, a spoiler risk for curious players | Encode or compress |
| N17 | S3 | Ending | The ending is abrupt. There's no recap of my choices, no credits, and no "other endings exist" hint | Add a short epilogue screen |

## Flow where I got stuck (Ch4)

```mermaid
flowchart TD
  A[6/25 transit] -->|TV1 then TV2| B[Only SU150 option] --> GO1[Game over]
  A -->|other order| C[Stay in transit]
  C --> D[TV: 6/30, 7/1]
  D -->|TV again| D
  D -->|Talk, new option, no cue| E[Harrison: 21 applications]
  E --> F[Move: 7/2, HUD 7/3] --> G[Morales TV, deduce 'stay put']
  G --> H[7/12 meeting: asylum] --> I[7/26 letter: refuse] --> J[8/1 ending]
  C -.->|fast click on morphing button| GO2[Game over: trade]
```
