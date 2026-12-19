---
id: CANON-README
owner: 02 Mystery Architect
version: 0.4.4
updated: 2026-12-15 (JST)
status: Phase 1 approved by Laiken on v0.3.0 (2026-12-16). Changes after 0.3.0 are logged below.
---

# Canon / 正典 — 脱出の論理構造

推理ゲームの「犯人」に当たるのは、このゲームでは **唯一安全な脱出経路** です。
プレイヤーは証拠から「追手のルール」を推理し、誤った経路（＝捕まる道）を事前に棄却します。
史実の選択がそのまま正解ルートで、誤ったルートの結末だけが創作（grade F）です。

## Files / ファイル

| File | 内容 |
|---|---|
| `truth/case_truth.yaml` | 勝利条件、7種の敗北、プレイヤーが推理すべき11の「隠れたルール」(T01–T11)、未確定の史実 |
| `timeline/master_timeline.yaml` | 58件の史実イベント。現地時刻＋JST＋UTC、確度 A/B/C/F、章の割当 |
| `truth/knowledge_matrix.yaml` | 誰が何をいつ知ったか（NSAの3段階の気づき、香港政府、報道陣…）と章ごとの追手ロジック |
| `evidence/evidence_catalog.yaml` | 手がかり50件（見えるもの／事実／確度／入手可能日 available_from）と、もっともらしい誤信 4件 |
| `deductions/inferences.yaml` | 手がかりの組み合わせで導く推論 29件 |
| `deductions/hypothesis_matrix.yaml` | 24の分岐点（各分岐に作中日付 date）。各分岐に史実の選択 1つと、捕まる選択肢・その棄却根拠 |
| `deductions/deduction_graph.json` | 上記から自動生成したグラフ（171ノード、248エッジ。`--write` で再生成） |
| `truth/dramatization_register.yaml` | 史実でない演出（03 の D）の一覧と、その足場になる史実 |
| `deductions/foreshadowing.md` | 伏線 11本とフェアなレッドヘリング |
| `tools/validate_canon.py` | 整合性チェック。`python3 -I canon/tools/validate_canon.py`（v0.3.0から日付単位で検査） |

## Structure / 全体像

```mermaid
flowchart TD
  P[序章 3/12 故意にではなく] --> C1
  subgraph C1[第1章 ハワイ]
    G1{誰にどう渡す・鍵の照合} --> G2{どこから通信} --> G1c{何を渡すか} --> G3c{持ち出しを先に終える} --> G4{どこへ飛ぶ} --> G1d{公開の段取り} --> G3b{職場をどう離れる} --> G3{リンジーに何を}
  end
  subgraph C2[第2章 1014号室]
    G1b{ポストに託すか} --> G4b{記者との合図} --> G5{携帯} --> G5b{パスワード} --> G5c{火災報知器} --> G6{名乗り出るか} --> G7{ホテルを出るか}
  end
  subgraph C3[第3章 潜伏]
    G8{戦うか出るか} --> G9{潜伏先での行動} --> G10{資料をどうする} --> G11{出国経路} --> G11a{出国カウンター}
  end
  subgraph C4[第4章 17A席]
    G11b{ラウンジの申し出} --> G12a{6/24 ハバナ便} --> G12b{7月 庇護か脱出か} --> G12c{7/26 片道旅券}
  end
  C1 --> C2 --> C3 --> C4 --> WIN[8/1 一時庇護で空港を出る<br/>TRUE END]
  G1 -.平文/内部告発.-> L1[特定 / 黙殺]
  G1 -.鍵を照合せず送る.-> LH[ハワイで捕まる<br/>傍受・監査・足止め]
  G3c -.休職後に持ち出す.-> LH
  G1d -.出国前に公開.-> LH
  G4 -.英国/アイスランド.-> L2[逮捕]
  G7 -.留まる.-> L2
  G8 -.香港で戦う.-> L3[引渡し]
  G10 -.資料を持つ.-> L4[取引材料]
  G11b -.受け入れる.-> L4
  G12b -.大統領機.-> L5[強制着陸 / IF:END-LATAM]
  G12c -.受け入れる.-> L2
```

## How a gate is judged / 分岐の判定

```mermaid
flowchart LR
  E1[手がかり] --> I[推論<br/>手帳で結合]
  E2[手がかり] --> I
  I --> S[史実の選択<br/>推理クレジット付き]
  E3[手がかり] -. 棄却 .-> W[誤った選択<br/>敗北 / heat]
```

- 推論なしで史実の選択を選んでも進めるが、「推理クレジット」なし（ヒント提示）。05/09 への提案。
- 誤った選択肢は、必ずその分岐の作中日付より前に入手できる手がかりで棄却できる（validator が日付単位で検証。現在エラー 0。Logic Auditor の検査も S0/S1 は 0）。

## Decisions taken in canon / 正典での決定

- 章構成は Director D-001 と 03 の outline に合わせた（序章＋4章、SU213 は第3章の結び）。
- Mira のチェックインは **2013-05-21 HKT**（5/20 HST 発、日付変更線のため）。
- 匿い先の順序は **説A**（Tibbo/HKFP）：HOST_1 茘枝角 約1週 → HOST_2 深水埗 4日 → HOST_3 堅尼地城 1泊（6/21）。日数は grade C。
- 旅券失効の時刻、ロシア外交官との接触、キューバの拒否は未確定のまま、ゲーム内では食い違う発言として見せる（03 の「TVの噂」案を採用）。
- D-005（キューブは香港の合図のみ）、D-006（ミニバーは噂）、D-009（2013年モスクワは UTC+4）を反映。

## Resolved issues / 解決済み（Director 2026-12-15）

- MA-OI-1 → D-005r：キューブはハワイ回想で「警備員の前をいじりながら通る小道具」として可。カードの隠し場所にはしない。
- MA-OI-2 → D-010：6/6頃の自宅訪問は「当局者」（機関名なし、C）。6/7以降のFBIによるリンジーの聴取と24時間尾行は B。
- MA-OI-3 → D-006r：場面で分ける。Mira での記者との場面は噂（C）、弁護士との会合で携帯を冷蔵庫へは B。

## Fact-ID map for 04 Character Designer

| 04 KF | canon |
|---|---|
| KF-001 | TL011, TL016–TL019 |
| KF-002 | TL014 |
| KF-003 | TL015 |
| KF-004 | TL018 |
| KF-005 | TL025 (06-10 03:00 HKT = 06-09 London) |
| KF-006 | TL025b |
| KF-007 | TL026, TL026b |
| KF-008 | TL029, TL033 |
| KF-009 | TL032 |
| KF-010 | TL035 |
| KF-011 | TL034 (grade B/C: disputed timing) |
| KF-012 | TL035, EV_HARRISON_ROUTE |
| KF-013 | case_truth WIN_TRUE.NO_COPIES, H10_HANDOVER |
| KF-014 | TL024, TL024b |
| KF-015 | case_truth historical_unknowns[0] |

## Changelog

- **0.4.4** D-013：G4b の史実選択から I_RECOGNITION を外す（合図はこの選択で作られるため。推論は事後の振り返り）。G11a の「列を離れる」（LOSS_EXTRADITED、F）に棄却推論 I_EXIT_WINDOW を明記。分岐の構成は不変。
- **0.4.3** LA-047：序章が2012年11月の作業フロアから始まるのに合わせ、available_from を同期。EV_BULK_PHONE_RECORDS と EV_LOVEINT は 2012-11-26（LOVEINT は2013年9月まで非公開の内部知識）、EV_CINCINNATUS_THREAD は 2012-12-04、EV_ALLIGATOR_PROTOCOL は 2013-05-24（香港での招待が決まる日）。序章の期間を 2012-11-26〜2013-03-12 に。分岐・結末の変更なし。
- **0.4.2** R2 追補（03 の Canon facts for 02）。手がかり5件追加：序章の柱 EV_BULK_PHONE_RECORDS／EV_LOVEINT／EV_BOUNDLESS_INFORMANT（A）、I_PHONES_ARE_MICS の根拠 EV_PHONE_MIC（2006年 FBI の roving bug、A）、I_WHERE_FIRST の根拠 EV_FOUR_TO_SIX_WEEKS（4月にポイトラスへ「4〜6週間」、A。返答の文面は F）。PRISM 9社と参加年を EV_PRISM_SLIDES に。年表に TL004b、TL012b、TL015c（本名でチェックイン、B）。演出一覧 dramatization_register.yaml を新設。分岐・結末の変更なし。
- **0.4.1** LA-037〜041：I_VERIFY_BEFORE_REACTING を「自分を晒さない経路で確かめる。恐怖では動かない」に改め、H11a_ASK の棄却根拠を仮拘束の要請に変更。H3c の史実選択は Heartbeat ログ（B）を必須、F の説明会は補助に。H1c_CURATE を B に。I_LET_JOURNALISTS_JUDGE から EV_POST_PRACTICE を外す。C1 の敗北一覧にハワイの3種を追加。分岐・結末の変更なし。
- **0.4.0（2026-12-16, 改訂R2）** 05 の R2 仕様 §9 を反映。分岐 4 つ追加（G1c_SELECTION 4/15頃、G3c_CARRY 5/1頃、G1d_PLAN 5/15頃、G11a_COUNTER 6/23）。G1 に「鍵を照合せず送る」選択肢を追加。ハワイの敗北 3 種（LOSS_HAWAII_INTERCEPT / AUDIT / SUSPECT、すべて創作 F）。手がかり 4 件（EV_LEAVE_ACCESS_REVIEW は F、EV_LEAK_HUNT_SPEED は A＝5/13 AP通話記録押収報道、EV_KEY_FINGERPRINT は B、EV_CABLEGATE_LESSON は A）。推論 7 件。手帳の「段取り」は証拠ではなく player_state（PS_PUBLICATION_PLAN）。G4_DESTINATION の日付を 5/10 に前倒し、G3b_LEAVE を 5/17 に後ろ倒し（R2 の順序：持ち出し→行き先→段取り→休職→リンジー）。G6 の史実選択に I_HUNT_BEGINS を追加。ハワイで決めるのは「行き先は着いてから伝える／合図の方式／出国前は公開しない」だけで、香港での面会の招待と日時は 5/24 頃の C2（史実）。
- **0.3.2** G1b_POST を C2（1014号室、5/24）へ移動。ポストの拒否は香港で届いたため（03 の指摘）。 あわせて G5c と EV_FIRE_ALARM を 6/7（概算）に、TL033 の誕生日ピザを弁護士宅（B）に修正し、TL002b（Tunnel は1942〜44年の航空機組立工場、A）を追加。
- **0.3.1** LA-021〜025：アイスランドの敗北は「経由地で逮捕」ではなく、アイスランド自体（NATO加盟、1902年の米国との引渡し条約、独立した法制度がない）による「引渡し」に変更。根拠の手がかりは香港とアイスランドの法制度の比較（C1）。仮逮捕請求のニュースは香港時間 6/22 に修正。EV_HNL_DEPARTURES を削除。I_INTERNAL_FUTILE を再接続。
- **0.3.0（2026-12-15）** Logic Auditor の指摘 LA-001〜017 を反映。
  - S1 LA-001：G12 を日付つきの3分岐（G12a 6/24 ハバナ便、G12b 7月の庇護、G12c 7/26 ホルダー書簡）に分割。片道旅券は C1 から持っている手がかり（ドレイク、クラッパー）で棄却できる。
  - S1 LA-009：アイスランドの本当の罠を教える手がかりを追加（0.3.1 で改訂：EV_HK_EXTRADITION_LAW に香港とアイスランドの比較、EV_ICELAND_JET：申請は国内でのみ）。
  - S2：循環した手がかりを解消（ポストの72時間拒否は新しい5月の分岐 G1b、火災報知器はフロントの答えを伏せる、17A席は後日談のみ）。「James」の誤記と香港の照会は 6/23以降の公開なので C4 に移動。I_NO_LEVERAGE は新しい手がかり EV_CARRY_RISK に。プーチン 6/25 はフィンランドのナーンタリ、クリスマスの比喩は 7/15。TL042 のエクアドルの誤りを削除。
  - 証拠に `available_from`、分岐に `date` を追加し、validator を日付単位にした。
- **0.2.1** Director の D-005r / D-006r / D-010 を反映。
