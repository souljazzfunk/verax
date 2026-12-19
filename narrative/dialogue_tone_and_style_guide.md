---
id: NAR-STYLE-001
version: 0.3 (draft)
changelog: 0.3 narration person aligned to canon; minibar marked V. 0.2 fixed day counts (HK 05-21→06-23 = 33 days, SVO 06-23→08-01 = 39 days) per Character Designer OI-7
owner: 03 Scenario Writer
status: proposal — not canon
updated: 2026-12-15 22:40 JST
---

# Tone & Style Guide / トーン＆文体ガイド

## 1. North star / 基本方針

| | 日本語 | English |
|---|---|---|
| One line | 世界でいちばん大きな秘密を抱えて、静かな部屋で待つ29歳の男。香港の33日間と、モスクワの空港の39日間。 | Thirty-three days in Hong Kong, thirty-nine in a Moscow airport: a 29-year-old waiting in quiet rooms with the biggest secret in the world. |
| Genre feel | 80年代コマンド選択ADVの「間」と、ドキュメンタリーの手触り。 | The pauses of an '80s command adventure, with the texture of a documentary. |
| Tension source | 銃撃ではなく、ノック音・着信音・ニュース速報・パスポートの有効性。 | Not gunfire: a knock, a ringtone, a breaking-news ticker, whether a passport still works. |

The real story is already tighter than a spy film. The writing must **under‑play** it. No action-movie hyperbole, no invented shootouts or chases that did not happen. Danger lives in "what could have happened" (fail branches), always plausible for 2013.

実話そのものが下手なスパイ映画より緊迫している。だから文章は**抑える**。実際に起きていない銃撃戦やカーチェイスは書かない。危険は「起こり得たこと」（失敗分岐）に置き、2013年当時として妥当な範囲にとどめる。

## 2. Fact layers / 事実のレイヤー

Every line of narration or dialogue carries one of these tags in the source files (hidden from the player, visible to Logic Auditor):

| Tag | Meaning | Rule |
|---|---|---|
| `F` Fact | Documented event/detail | Cite in `narrative/sources.md` |
| `Q` Quote | Verbatim public statement | Verbatim only, with source. Translation into JA marked as our translation (拙訳). |
| `D` Dramatization | Plausible scene detail, invented dialogue | Must not contradict `F`; must not put new opinions in a real person's mouth on contested matters |
| `B` Branch | Counterfactual (fail state / alternate route) | Clearly a game "what if"; reset afterwards |

Fail-state texts end with a short epilogue line in a neutral, newsreel voice (see §6), so the player understands it is not history.

## 3. Real people / 実在人物の扱い

- **Public figures** (Snowden, Greenwald, Poitras, MacAskill, Gellman, Tibbo, Harrison, Kucherena, Clapper on TV): depicted. Their invented lines stay close to their documented positions. Contested claims (e.g., whether Snowden met Russian diplomats in HK) are shown as *rumor on TV*, never as scene fact.
- **Private individuals**, especially the asylum-seeker families who sheltered him in Hong Kong: **composited and renamed**. They are still vulnerable people; we don't need their real names to tell the story. (Proposal to Character Designer / Mystery Architect.)
- **Lindsay Mills**: appears, but only via what is public (the note, her blog-era absence, the empty house). No invented intimate scenes.
- No mocking caricature of anyone, including officials. The antagonist is a *system* plus the clock.

## 4. Protagonist voice / 主人公の声

Player controls Ed. Inner monologue is short, technical, dry, occasionally self-deprecating.

| Trait | JA | EN |
|---|---|---|
| Person | 一人称「僕」。丁寧すぎない常体。 | First person, plain, contractions OK. |
| Length | 1行15〜35字。3行以上続けない。 | 1 line ≤ ~70 chars. Max 3 lines in a row. |
| Habit | 物事をチェックリスト化する。 | Turns fear into checklists. |
| Taboo | 自分を英雄と呼ばない。 | Never calls himself a hero. |

Example / 例:
- JA: 「ドアの下にタオル。電話は冷蔵庫。……よし。怖いのはここからだ。」
- EN: "Towel under the door. Phones in the minibar. …Okay. Now comes the scary part."

## 5. Supporting voices (draft; Character Designer owns final) / 主要人物の口調メモ

| Character | JA | EN |
|---|---|---|
| Glenn Greenwald | 早口、断定的、法律家らしい論理の詰め。「〜だろう？」 | Fast, combative, lawyerly. Rhetorical questions. |
| Laura Poitras | 極端に寡黙。命令は短く。カメラ越しに話す。 | Very few words. Short instructions. Speaks from behind the camera. |
| Ewen MacAskill | 年長の英国紳士。穏やか、ユーモア、試すような質問。 | Older Scot, calm, dry humour, testing questions. |
| Robert Tibbo | 慎重な弁護士。選択肢を並べ、リスクを数える。 | Careful lawyer. Lists options, counts risks. |
| Sarah Harrison | 実務的。テキパキ。英国英語。 | Practical, brisk, British. |
| Composite shelter host | 温かく、生活の言葉。自分の危険は口にしない。 | Warm, everyday words. Never mentions her own risk. |

## 6. Narrator / ナレーター

**Person (aligned with CANON-TRUTH "second person"):** command results and scene descriptions are second person in EN ("You open the drawer.") and subject-less in JA (「引き出しを開けた。」— no あなた). Ed's own thoughts are a separate speaker `ed_inner`, first person 僕/I, shown in （ ）/ italics. Spoken lines follow CD-STYLE-001.

Registers:
1. **Clock line** (scene headers): `2013-06-03 10:00 HKT / 香港時間` + location. Real dates throughout. Player-facing UI may also show JST conversion in settings.
2. **Newsreel line** (fail states & chapter ends): third person, past tense, flat.
   - JA: 「その日の午後、男は空港で拘束された。文書は、誰にも読まれなかった。」
   - EN: "That afternoon, he was detained at the airport. The documents were never read."

## 7. Command-adventure conventions / コマンドADVの作法

- Standard verbs (JA/EN): 見る LOOK / 調べる EXAMINE / 話す TALK / 聞く ASK / 使う USE / 移動 MOVE / 待つ WAIT / 考える THINK.
- **WAIT is a real verb.** Much of this story is waiting; waiting at the wrong time is a fail, at the right time is the solution.
- Response to a useless command is one short in-character line, never "You can't do that."
  - JA: 「今それを調べても、心拍数が上がるだけだ。」
  - EN: "Examining that now would only raise my heart rate."
- Free-text input: NPCs answer within authorized facts only (see project NPC rules). Writer supplies 3–5 canonical variants per key answer, in both languages.

## 8. Opsec content boundary / オプセック描写の線引き

Show *habits* that are publicly documented (encryption with journalists, phones away from conversations (minibar detail is grade V; write 'away from the room/powered off', fridge only as one option), covering head and screen with a red cloth while typing a password, not using his own name online, choosing journalists over publishing everything himself). Puzzles test **judgment** (who/when/what to trust), not working technical procedures. No real exfiltration or evasion how-to. Document *selection* is a moral puzzle (journalists decide what to publish; harm minimization), not a technical one.

## 9. Bilingual rules / 二言語ルール

- Write JA and EN as **parallel originals**, not translation. Same information, same beat, natural in each.
- Each line has one ID: `S{chapter}-{scene}-{nnn}` with `ja:` and `en:` fields.
- Proper nouns: JA uses katakana + first-time English in UI tooltip (例: ミラ・ホテル / The Mira Hotel).
- Quotes (`Q`): EN verbatim; JA is 拙訳 with source ID.
- Profanity: EN mild; JA rendered by tone, not literal swear words.
- Line-length parity: JA ≈ 0.5–0.6 × EN character count; flag lines that overflow the dialog box in either language.
- Fonts in any artifact: sans-serif only.
