---
id: NAR-OUTLINE-001
version: 0.1 (draft)
owner: 03 Scenario Writer
status: proposal — awaiting Mystery Architect canon (case_truth / master_timeline)
updated: 2026-12-15 22:45 JST
---

# Story Outline / ストーリー概要 — working title「SNOW ESCAPE / スノー・エスケープ」

## Logline / ログライン
- **JA**: 2013年、ハワイの地下施設で働く29歳の技術者が、国家の大規模監視を世界に知らせると決める。記者に会うこと、記事が出ること、そして捕まらずに国境を越えること。一手でも誤れば、真実は誰にも届かない。
- **EN**: 2013. A 29-year-old technologist in an underground facility in Hawaii decides the world must learn about mass surveillance. Reach the journalists, get the story out, cross borders without being caught. One wrong move and the truth reaches no one.

## Why this slice / この範囲にした理由
User allowed widening or narrowing. Proposal: **March 12 – August 1, 2013** (Clapper testimony → asylum leaves Sheremetyevo). It contains the decision, the secure contact, the Hong Kong hotel (the "locked room"), the hiding, the flight, and the airport limbo. Earlier career (CIA Geneva, Yokota) appears as **flashback evidence** the player unlocks, which explains *why* and adds Japan-related scenes for JA players.

## Structure / 構成

```mermaid
flowchart TD
  P[Prologue / 序章<br/>2013-03-12 Kunia 'The Tunnel'<br/>Clapper on TV] --> C1
  C1[Ch.1 Hawaii / ハワイ<br/>Mar–May 2013<br/>Contact journalists securely<br/>Leave without suspicion] --> C2
  C2[Ch.2 Room 1014 / 1014号室<br/>May 20–Jun 10<br/>Rubik's cube rendezvous<br/>Interviews, publication, the reveal] --> C3
  C3[Ch.3 Kowloon underground / 九龍潜伏<br/>Jun 10–23<br/>Hide among refugees<br/>Lawyer, extradition race, exit] --> C4
  C4[Ch.4 Transit zone / 乗り継ぎエリア<br/>Jun 23–Aug 1<br/>Passport revoked, Havana seat<br/>Asylum choice] --> E
  E[Epilogue / 終章<br/>2013-08-01 leaving Sheremetyevo]
  C1 -. fail .-> F1[Detained before leaving]
  C2 -. fail .-> F2[Source exposed before story runs]
  C3 -. fail .-> F3[Arrest / extradition]
  C4 -. fail .-> F4[Rendition en route]
  FB[(Flashbacks / 回想<br/>Geneva 2007, Yokota 2009)] -. unlocks motive evidence .-> C1
  FB -.-> C2
```

## Chapter beats / 章ごとのビート (draft)

### Prologue — "Not wittingly" / 序章「故意にではなく」
- F: 2013-03-12, Senate hearing; DNI Clapper answers Sen. Wyden on TV in the break room of the Kunia facility.
- Player's first 5 minutes: LOOK around the Tunnel (pineapple fields above, badge gates below), LOOK at the TV, THINK. The only correct "action" is THINK → the decision.
- Emotional beat: quiet, then a cold click of resolve.

### Ch.1 Hawaii — "Cincinnatus" / 第1章「キンキナトゥス」
- Goals: (a) establish an encrypted channel to a journalist; (b) find a second, more responsive journalist (Poitras) when the first won't set up encryption; (c) take leave with a believable reason; (d) leave home without endangering Lindsay.
- Puzzles (judgment, not technique): choose whom to contact and through what intermediary; decide what *not* to tell Lindsay; choose the destination (why Hong Kong in 2013: free-speech reputation, independent courts, reachable).
- Pursuer pressure: workplace suspicion meter (colleagues, audits). Fail if he raises suspicion before leaving.
- Ending beat: the note on the kitchen counter; flight 2013-05-20.

### Ch.2 Hong Kong, the Mira — "Room 1014" / 第2章「1014号室」
- A locked-room chapter: almost everything happens in one hotel room.
- Rendezvous puzzle: the mall restaurant, the plastic alligator, the Rubik's cube, the phrase about the restaurant opening and the bad food. Wrong phrase/time → he walks away (soft fail, retry next day as in history: first attempt failed).
- Trust puzzle: MacAskill's questions; Ed must prove who he is with what he has (badge-era evidence), without over-sharing.
- Opsec routines as interaction: phones to the minibar, pillows/towels at the door, hood over the laptop when typing a password, fire-alarm test interrupting an interview (F, Citizenfour).
- Publication rhythm via TV/laptop: Jun 5 (phone records order), Jun 6 (PRISM), Jun 8 (Boundless Informant). Decision: reveal identity on video (Jun 9) — the game frames it as his choice to protect colleagues from suspicion.
- Pursuer pressure: press hordes find the hotel; checkout timing (Jun 10). Fail if he stays too long or leaves through the lobby carelessly.

### Ch.3 Kowloon — "The ones who had nothing" / 第3章「何も持たない人々」
- Lawyers (Tibbo) move him through small apartments of asylum seekers (composited/renamed). Theme pivot: the refugee who hides the "world's most wanted man" is herself stateless.
- Puzzles: disguise and route between safe flats; reading news to infer what the US has filed; deciding to leave HK vs. fight extradition in court; securing an Ecuadorian travel document via Harrison.
- Pursuer pressure: provisional arrest warrant clock (charges unsealed Jun 21); media; police.
- Ending: 2013-06-23, Aeroflot SU213 with Sarah Harrison.

### Ch.4 Sheremetyevo — "Seat 17A" / 第4章「17A席」
- F: passport revoked in transit; Havana flight leaves with reporters and an empty seat.
- Puzzles: the map of routes to Latin America (no direct flights; overflight risk); Morales plane incident (Jul 2–3) as a world event that *teaches* the player why that route fails; 21 asylum applications; Jul 12 meeting with rights groups.
- Fail branches: try to fly via a route requiring Western airspace → rendition fail.
- Ending: Aug 1, temporary asylum, leaving the airport in a taxi.

### Epilogue / 終章
- Newsreel montage of consequences (court rulings, USA FREEDOM Act) — F only, sourced.
- Unlocked "what was real" gallery: every F/Q line with its source.

## Central questions for the player / プレイヤーの中心的な疑問
1. 誰を信じるか / Whom can I trust?
2. いつ動き、いつ待つか / When to move, when to wait?
3. 何を公開し、何を記者に委ねるか / What to reveal, and what to leave to the journalists?

## Open issues / 未解決
- Pursuer mechanics, suspicion meters, and route logic belong to Mystery Architect (02) and Game Designer (05). This outline will follow their canon.
- Whether Ch.3 HK consulate rumors appear at all (contested). Recommend: TV rumor only.
- Need final roster from Character Designer (04) for composites.
