---
id: ART-BIBLE
version: 0.7.0
owner: 07 Art Director
status: draft, awaiting EP review
changelog:
  - 0.7.0 (2026-12-17 JST): R3. ルービックキューブのクローズアップをv0.3の絵に戻した。通信場所を6か所追加（大学・ホテル・港・空港そば・屋上・別の町）、クニアの車内、失敗アーク用の共通背景4枚（取引・画面・赤青の光・扉）。
  - 0.6.0 (2026-12-17 JST): R2. 香港出国審査とモスクワ入国審査を同じ構図で対にした（香港＝通過、モスクワ＝拒否）。潜伏先3部屋を別々の絵に、雨の窓、夜の移動・窓の外・屋台・深水埗の通り、ミラ脱出（ロビーの記者・従業員通路・裏口の車）、ハワイの通信場所4か所、モスクワの取引の部屋、序章スライド4枚（自作の再構成、紋章なし）。
  - 0.3.0 (2026-12-16 JST): EP「選択に応じて絵が変わって欲しい」. 全34シーンに専用の絵、シーン状態（data-state）、クローズアップ（cut-in）36点、cues.json。詳細は integration/README.md。
  - 0.2.0 (2026-12-15 JST): EP direction "80sは雰囲気だけ、2026年の視覚効果技術で". 16色ディザ方式(v0.1)を廃止し、多層2.5D＋リアルタイム効果に変更。v0.1は v0.1_dither_noir_superseded/ に保管。
  - 0.1.0: Dither Noir (superseded)
---
# Art Bible v0.2「ネオノワール・ジオラマ / Neo-Noir Diorama」

## 1. コンセプト
**80年代アドベンチャーの「一枚絵の固定画面」という構図と緊張感だけを残し、絵は2026年のリアルタイム表現で生かす。**
画面は止まった絵ではなく、呼吸する舞台模型（ジオラマ）。雨は降り続け、ネオンはまたたき、画面の光は顔のない部屋を照らす。そして追手が近づくと、画面そのものが監視カメラ映像に変わる。

80年代から残すもの：一人称の固定構図、場面に入るときに上から一行ずつ描かれる「ペイントイン」演出、コマンド選択の間合い。
捨てるもの：色数制限、ドット、ディザ。

## 2. 表現の構成要素
| 層 | 技術 | 内容 |
|---|---|---|
| シーン絵 | SVG（グラデーション可）3層 back / mid / front | 1600x900基準、ベクターなのでどの解像度でもくっきり |
| 奥行き | パララックス（ポインタ・スマホのジャイロ）＋ゆっくり漂うカメラ | 層ごとの depth 値で移動量が変わる |
| 光 | SVG radialGradient のグロー、ブラーのブルーム、`data-flicker` / `data-pulse` / `data-blink` | ランプのゆらぎ、ネオンの接触不良、画面の明滅、窓の灯り |
| 天気・空気 | Canvas2D パーティクル | 雨、水しぶき、雷光、舞うほこり／虫 |
| 反射 | 反転＋ブラーしたネオン層 | 濡れた路面 |
| 色調 | シーンごとのカラーグレーディング層（blend mode） | 章ごとの空気感 |
| 質感 | フィルムグレイン、ビネット | 全シーン共通 |
| Heat 演出 | CSS filter + SVG filter + DOM overlay | 下表 |

### Heat（追跡の危険度）演出
| Heat | 画面 |
|---|---|
| 0 | 通常 |
| 1 | 彩度が少し落ち、コントラストが上がる |
| 2 | 監視カメラ映像化：走査線、赤いコーナーブラケット、REC＋日付時刻スタンプ |
| 3 | RGBずれ（色収差）、横方向のグリッチ、対象を追う破線の追跡枠 |
`prefers-reduced-motion` ではカメラの揺れ・明滅・グリッチを止め、静的な表示のみにする。

## 3. 章ごとのカラースクリプト
```mermaid
flowchart LR
  A["Ch1 ハワイ・クニア<br/>夕焼けの紫〜橙、赤土<br/>美しいが閉じた楽園"] --> B["Ch2 ミラホテル1014<br/>夜の紺、画面のシアン、ランプの琥珀<br/>雷雨の密室"]
  B --> C["Ch3 香港の街<br/>ネオンのマゼンタ／シアン、濡れた黒<br/>雨と追跡"]
  C --> D["Ch4 シェレメチェヴォ<br/>蛍光灯の灰緑<br/>色の抜けた宙吊り"]
  D --> E["Epilogue<br/>白、雪"]
```
物語が進むほど彩度が下がる。

## 4. 色の約束
- シーン内のグラデーションは自由。ただし UI と意味を持つ色は固定：
  - **赤 #E0393E**：危険・監視・捕獲、そして主人公の赤いフードだけ。
  - **シアン #3FC8D6**：画面・データ・暗号。
  - **琥珀 #F2A541**：ヒント・安全な灯り。
- UIの色トークンは UX (06) の design tokens が正本。

## 5. 絵とUIの分担
- **絵の中に読める文字を描かない**。看板は抽象的な光の形、出発案内板は光の帯。文字はUI層でサンセリフ（Inter / Noto Sans JP）描画し、JA/ENを切り替える。
- **セーフエリア**（UX v0.3）：デスクトップは全面表示でカバー切り抜き、各辺4%は切れてもよい余白。下30%と右27%はガラスパネルが重なるため、調べられる物品・伏線は**左上の明るい領域（x 4〜73%、y 12〜70%）**に置く。上12%はHUD。
- スマホ（幅390px）でも判別できる大きさ：ホットスポット物品は1600x900基準で最小100px角。

## 6. 実在人物と出典の扱い（decision_log D-004）
- 主人公の顔は描かない（一人称）。実在人物は写実的な似顔にしない。シルエット・髪型の形・持ち物・アクセント色で識別する。
- 仮名の登場人物（香港の協力者など）は、実在の私人に似せない。
- NSA の紋章を描かない。『Citizenfour』のカメラ構図、オリバー・ストーン監督作の演出を写さない。写真のトレースや img2img の参照に使わない。
- 画像生成AIで素材を作る場合も、最終的にSVG化または本書のパレットに合わせて手直しし、プロンプトを `tools/` に記録する。

## 7. 取材に基づく美術ディテール（research/ より）
- **クニア**：赤土のパイナップル畑、芝の丘、地上の小さな入口棟。地下は窓のない廊下と蛍光灯（実際の構造は再現せず印象のみ）。
- **ミラホテル1014**：九龍公園に面した窓、ドア下の枕、複数のPCとケーブル、ルームサービスのトレイ、薄暗いランプ、赤いフード。6/10〜11は雷雨。
- **彌敦道**：6/23 は曇りとにわか雨、濡れた路面と低い雲。ネオン看板は文字なしの抽象形。
- **シェレメチェヴォ Terminal F**：低い天井、丸い照明、古い照明器具、乗継区域の座席列、出発案内板、監視カメラ。

## 8. ファイル構成
```
assets/art/
├── art_bible.md            本書
├── asset_manifest.json
├── fx/scene-fx.js, scene-fx.css   シーン描画ランタイム（ライブラリ不要）
├── scenes/<scene_id>/back.svg, mid.svg, front.svg, scene.json
├── style_demo/index.html   単体で動くデモ（4場面、Heat 0〜3、JA/EN）
├── tools/                  scenes.py（シーン生成）, build.py（デモ組み立て）, shot.py（スクリーンショット）
├── previews/               スクリーンショット
└── v0.1_dither_noir_superseded/
```
エンジン(10)への受け渡し：`new SceneFX(el).load(sceneDef)`、`setHeat(n)`、`paintIn()`、`setReducedMotion(b)`。scene.json の layers[].depth がパララックス量。

## Report
- **Deliverables**: 4場面の3層シーン、シーン描画ランタイム、動作デモ、プレビュー。
- **Decisions**: 多層2.5D＋リアルタイム効果、Heat=監視カメラ化、文字はUI層、ペイントイン演出。
- **Assumptions**: シーン一覧は暫定（03/05 確定待ち）。WebGL は使わず Canvas2D/SVG に留め、低性能スマホでも動かす。
- **Dependencies**: 03 シーン一覧、04 人物確定、05 ホットスポット仕様、06 レイアウト、10 統合。
- **Risks**: SVG ブラーは古いスマホで重い可能性 → 端末で計測し、重い場合はブラー層をPNG化。
- **Open Issues**: 人物の立ち絵の様式（v0.1 のシルエット方式を v0.2 の光の表現に合わせて作り直す）。
- **Acceptance Criteria**: デモがエラーなしで動く（Chrome headless で確認済み）／セーフエリア外に重要物品がない／絵の中に可読文字がない／実在人物の似顔がない。

## 9. v0.3 選択で変わる絵
- **3つの変化**：①クローズアップ（コマンド中だけ表示、終わると元の場面に戻る）②シーン状態（`data-state` の要素が条件で出入りし、その訪問中は残る）③場面全体の切り替え。
- クローズアップは 960x540、絵の中に文字なし。カードはセーフエリア（左上）に出る。主人公の顔は鏡でも描かない（帽子と外した眼鏡で表す）。
- 状態名は scene.json の `states` に列挙。cues.json が scenario のシーンとコマンドに対応づける。

- **0.5.0 (2026-12-16 JST)**: full-play fixes. Hearing TV clipped; Mira curtains closed (gap only); scrambled 3D Rubik cube; every map rebuilt (raised land, coast glow, great-circle routes, Oahu from Natural Earth 10m). Real-person portraits are now pixel art made from licensed Wikimedia Commons photos (credits in portraits/CREDITS.md and asset_manifest). Rule: a likeness must come from a public-domain or CC photo with recorded credit; without one, use an original non-face card.
- **0.4.2 (2026-12-16 JST)**: faceless silhouette cards for fictional and pseudonymous speakers (Kay, supervisor, neighbor, front desk, suits, Mr. Wong, the HK host family). Props that look clickable but are not commands are toned down: home box removed, blinds dimmed, break-room note board desaturated. Rule: only props that the scenario can examine may carry strong contrast or saturated color.
- **0.4.1 (2026-12-16 JST)**: playtest fixes: no figure overlaps or leaves a TV frame (TV pictures are clipped; Mira TV on a wall mount); car interior redrawn as an unmistakable driver-seat view; c1_05_decide gets the Waipahu home art.
- **0.4.0 (2026-12-16 JST)**: Laiken allowed portraits of the real people involved (13:44 JST), replacing the old "no likeness" rule for them. 9 stylized portraits (Greenwald, Poitras, MacAskill, Gellman, Harrison, Kucherena, Tibbo, Albert Ho, Lindsay Mills) appear as a card while they speak. Rules kept: stylized, not photo-realistic, public appearance only, dignified (no caricature mockery), Lindsay never sexualized; the hero's face is still never drawn; composite and pseudonymous characters stay non-identifying and get no portrait. Map coastlines simplified (build -165 KB).
- **0.3.1 (2026-12-16 JST)**: playtest fixes. Maps (Five Eyes, route sketch, Morales airspace) rebuilt from Natural Earth public-domain coastlines. Five distinct newspaper close-ups replace the shared ci_newspaper. New scene hi_oahu_day (open-air café by day) for "Oahu, May 16" so it no longer reuses the Waipahu home. Assets only; engine needs just a rebuild.

### 人物画の参照資料

リンゼイ・ミルズ、グレン・グリーンウォルド、ローラ・ポイトラスの外見の参考には、映画『Citizenfour』の[授賞式写真と人物説明（ABC News）](https://abcnews.com/Entertainment/oscars-2015-edward-snowdens-girlfriend-makes-appearance/story?id=29154983)と[作品のプレス資料](https://docimpacthi5.org/files/citizenfour.pdf#page=36)を使用。ゲーム用の衣服、照明、構図は別に設計し、写真は同梱しない。
