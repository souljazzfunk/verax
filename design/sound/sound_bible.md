---
id: SND-BIBLE
version: 1.2.0
owner: 08 Sound Director
updated: 2026-12-17 (JST) R3
status: draft for Executive Producer review
---

# Snow Escape サウンドバイブル / Sound Bible

## 1. 方針（確定事項）

- **音声ファイルを一切使わない**。BGM・環境音・効果音はすべて Web Audio API でブラウザ内でリアルタイム合成する（`assets/sounds/sound-engine.js`、約40KB）。読み込みが速く、スマホでも通信量ほぼゼロ、すべてオリジナル。
- **音色の軸は2オペレーターFM合成**。1980年代の国産パソコン（FM音源）の推理アドベンチャーの手触りを、現代のミックスで再構築する。既存曲のフレーズや音色プリセットの複製はしない。
- **音だけで情報を伝えない**。音を切っても完全に攻略できる。追跡度・警告・入手などは必ず画面にも表示される（UXとの合意事項）。
- **音楽で真相や証言の真偽を示唆しない**。人物ごとのテーマは作らない（犯人示唆を避けるため）。音楽は「場所」と「追跡度」にだけ反応する。
- **長時間ループに耐える**。各曲は 20〜50 秒ループ、メロディは控えめ、読解を邪魔しない音量（BGM 約 -16〜-26 dBFS RMS、環境音 約 -25〜-43 dBFS）。

## 2. メインモチーフ

`A–D–E–F（上行）→ E–D–C–D（下降）`。「外へ出ようとして、押し戻される」形。

| 使用箇所 | 扱い |
|---|---|
| `title` メインテーマ | ニ短調、96 BPM、原型 |
| `chase` 追跡 | 150 BPM、16分ベースの上で圧縮・加速 |
| `ending_escape` | ニ長調に転調。勝利ではなく「安堵」 |
| `captured` | モチーフの断片が減三和音に崩れる |

## 3. BGM一覧

| ID | 曲名 (JA / EN) | 場面 | テンポ・調 | 性格 |
|---|---|---|---|---|
| title | スノー・エスケープ / Snow Escape | タイトル | 96 / Dm | メインテーマ |
| hawaii | ワイパフの午後 / Afternoon in Waipahu | ハワイの自宅・日常 | 84 / F リディア | 温かいが空洞がある |
| facility | トンネルの中 / Inside the Tunnel | NSAハワイ（Kunia）施設 | 72 / C フリジア的 | 蛍光灯、時計、監視 |
| opsec | エアギャップ / Air Gap | ノートPC・暗号化・思考 | 112 / Am | 集中、答えは示さない |
| hk_hotel | 1014号室 / Room 1014 | ミラホテル客室 | 76 / Em9 | 疑心、時計の音 |
| hk_city | 九龍の雑踏 / Kowloon Crowds | 香港の街・隠れ家移動 | 100 / Gm ペンタ | 群衆に紛れる |
| chase | 追跡 / Pursuit | 追手・逃走 | 150 / Dm | モチーフが走る |
| transit | トランジット・ゾーン / Transit Zone | シェレメーチエヴォ | 58 / Cm | 寒さ、宙づり、39日 |
| ending_escape | 国境の向こう / Beyond the Border | 成功エンディング | 88 / D | 安堵 |
| captured | 拘束 / Detained | ゲームオーバー | 80 / 一回再生 | 断絶 |

## 4. アダプティブ音楽

```mermaid
flowchart LR
  H[追跡度 heat/max] --> L0{0–33%}
  H --> L1{34–66%}
  H --> L2{67–84%}
  H --> L3{85–100%}
  L0 --> A[第1層のみ<br/>基本の曲]
  L1 --> B[+第2層<br/>リズム・ベース]
  L2 --> C[+第3層<br/>刻み・不協和の持続音]
  L3 --> D[+心音<br/>環境音を35%まで絞る]
  H --> T[テンポ +0〜12%<br/>曲ごとに設定]
```

- 層の出入りは 0.6 秒の時定数でフェード。曲の切り替えは 1.2 秒クロスフェード、環境音は 1.5〜2 秒。
- ジングル（`sting`）は BGM を 1.2 秒間ダッキングして鳴る。
- タブが非表示になると AudioContext を一時停止（バッテリー配慮）。

## 5. 環境音（ambience）

| ID | 内容 | 取材メモ |
|---|---|---|
| hawaii_night | 風、虫、遠い波 | Waipahu の郊外住宅地 |
| office_hum | 60Hz の電源ハム（米国）、換気、時々の電子音 | Kunia 地下施設 |
| hotel_room | 50Hz ハム（香港）、空調、遠い車道、クラクション | Mira 1014号室。枕でドアの隙間をふさいだ部屋 |
| hotel_lobby | 反響する話し声、エレベーターのチャイム | ホテルのロビー |
| hk_street | 車道、群衆、香港の歩行者信号（待機中はゆっくり、青では速い連続音） | 香港特有の音として採用 |
| airport | 広い反響、案内チャイム（3音）、キャリーケース | シェレメーチエヴォのトランジット区域 |
| cabin | エンジンの広帯域ノイズ、ベルト着用サイン | SU213 機内 |
| rain | 雨と滴 | 予備 |

電源周波数（米国 60Hz、香港 50Hz）の違いは意図的な細部。

## 6. 効果音・ジングル

UI: `ui_move` `ui_select` `ui_cancel` `text_blip` `page`
進行: `item_get` `note_add` `checkpoint` `heat_up` `alert`
世界: `knock` `door` `phone_ring` `typing` `usb` `crypto_ok` `shutter` `footsteps` `plane`
ジングル: `discovery`（新事実）`deduction`（推理成立）`danger`（発覚の危機）`checkpoint`

`deduction` は「推理が正しかった」時だけでなく「推理が成立した」時に鳴らす。正誤を音で漏らさないこと（Game Designer と要調整）。

## 6b. R2：4つの山場（R2-17）

```mermaid
flowchart LR
  B[溜め<br/>hold / hold_cold<br/>ほぼ無音のD・時計・心音] --> M[山場<br/>メインモチーフを全提示]
  M --> A[余韻<br/>afterglow<br/>モチーフの下降部だけ]
```

| # | 山場 | 溜め | 山場の曲 | 調 |
|---|---|---|---|---|
| 1 | ハワイ出発の夜 | hawaii_last_night → 空港で hold | climax_hawaii | Dm → F（ほろ苦い） |
| 2 | 名乗り出（カメラ） | hold | climax_reveal | Dm → D（ピカルディ終止） |
| 3 | 香港の出国カウンター | hold ＋ 心音 | climax_counter | Em（1音上・スタンプ・空虚五度） |
| 4 | モスクワのラウンジ | hold_cold | climax_lounge | Cm（鐘・冷たい） |

4曲とも同じモチーフ（A–D–E–F／E–D–C–D）を調を変えて鳴らすので、ひと続きの物語として聞こえる。香港とモスクワのカウンターは同じ構図の環境音（スタンプ・ざわめき・ホール）で、モスクワだけ低く冷たく、チャイムが3音から2音になる（R2-15 の対比）。

## 6c. R2：潜伏中の香港（R2-11）

夜の車（ワイパー・ウインカー・すれ違う車）→ 雨の隠れ家（6/10〜16、窓の雨・雷・遠い電車）→ 深水埗の通り（屋台の金属音・ミニバス・歩行者信号）→ 隠れ家（冷蔵庫・隣のテレビ・50Hzのハム）。Mira 脱出の25分は追跡曲に従業員通路の環境音（厨房・業務用エレベーター・時計）を重ねる。

## 6d. R3

- **ミラの3階（R3-20）**：1014号室を出ると `mira_mall`（ホテルのラウンジ風エレピ）に切り替わる。部屋に戻ると `hk_hotel` に戻る。
- **39日間のループ**：`transit_days`。旋律のない33秒のループで、テンポは変えない。日付が進むと層が増えていく（7/8ごろに低音、7/26ごろに不協和の持続音と遅いキック）。単調だが、日を追って重くなる。
- **失敗の流れ（fa_*）**：4つのムード（取引／逆探知・黙殺／包囲・引き渡し／巻き添え）。どれも Eb→D の半音下降を共有する。
- **暗転**：画面の暗転と同じ時間で BGM と環境音が消え、効果音は残る（暗闇で飛行機の音が聞こえる）。次の場面で1.2秒かけて戻る。END_TRUE は暗転で音が消え、エンディング画面で `ending_escape` が戻る。

## 7. 実装 API（Technical Lead と合意済み）

`Sound.unlock()` `Sound.scene({music, ambience})` `Sound.heat(v, max)` `Sound.sfx(id)` `Sound.sting(id)` `Sound.ending('captured'|'escaped'|'neutral')` `Sound.setVolume(bus, v)` `Sound.mute(bool)` `Sound.state()`

- シナリオの各シーンに `music` / `ambience` を書く。省略は継続、`"none"` は無音。
- 別名も受け付ける（例 `hk_lobby`→`hk_hotel`、`lobby`→`hotel_lobby`）。未知のIDは警告のみで無音、エラーにはしない。

## 8. 意図的な無音（提案）

- 告発の決断（記者に連絡する直前）は BGM を `none` にし、環境音だけを残す。
- `transit` の後半は、時計（環境音）だけが残る時間を作る。

## Deliverables

- `assets/sounds/sound-engine.js` 合成エンジン（BGM・環境音・効果音）
- `assets/music/cues.js` 楽曲データ（譜面）
- `assets/sounds/audition.html` 試聴ページ（JA/EN、追跡度スライダー付き）
- `assets/sounds/tools/render-and-test.mjs` オフライン描画・自動テスト・MP3書き出し
- `assets/music/previews/*.mp3` 試聴用MP3（ゲームでは使わない）
- `design/sound/music_cue_sheet.yaml` `design/sound/adaptive_music_rules.yaml` `assets/sounds/audio_manifest.json`

## Decisions
人物テーマなし。音声ファイルなし。FM合成。電源ハムで国の違いを出す。

## Assumptions
舞台はハワイ→香港→モスクワ（研究資料 research/01〜03 に基づく）。追跡度は 0〜max の数値。

## Dependencies
Technical Lead（API呼び出し）、Scenario Writer（シーンごとの music/ambience 指定）、UX（音量設定UI、音に頼らない視覚表示）。

## Risks
- iOS Safari はマナースイッチ時に Web Audio が鳴らない場合がある（仕様）。
- 低性能端末で多声部のFM合成が重い可能性。必要なら層の数を落とす。
- AIによる作曲・試聴なので、最終的な「良さ」は人間の耳で判断が必要。

## Open Issues
- 物語の正式なシーン一覧が確定したら cue sheet を更新する。
- タイトル画面でも `Sound.scene({music:'title'})` を呼んでほしい（Technical Lead に依頼済み）。

## Acceptance Criteria
- 自動テスト 122/122 合格（R3）（クリップなし、全ID呼び出し可、未解錠時は無音、設定保存）。
- 実際のゲーム画面で `hk_hotel` + `hotel_room` が鳴ることを確認済み。
- 音を切っても攻略に必要な情報が欠けない。
