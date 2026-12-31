---
name: verify
description: "Verax を配布版でビルドし、ブラウザで実際に遊んで壊しにいく検証。ゲームの動作や表示に影響する変更を終える前と、公開してよいか判断するときに使う。文書やテストだけの変更には使わない。"
user-invocable: true
---

コマンドはすべてリポジトリのルートで実行する。

1. ビルド: `npm run build`。`narrative/` を変えたときは、先に `python3 -IB narrative/tools/build_scenario.py`。
2. 既存の検査: `audit/README.md` の6項目と `CHROME="Chrome の実行ファイルの絶対パス" npm run test:ui`。監査とシナリオ生成には PyYAML が要る。`ModuleNotFoundError` は環境の不足であり、ゲームの不具合ではない。
3. workflow を使って境界事例を洗い出す。`dist/index.html` をブラウザ(`playwright-core` か、使えるブラウザ操作ツール)で開き、壊しにいく: 連打、台詞や暗転の途中の Esc、同じ行動の二度押し、選択中の言語切替と再読込、別の場面でのセーブとロード、壊れたセーブコードや古い版のセーブコード、保存できない localStorage、自由入力への長文や記号、幅 390px のタッチ操作、失敗からのやり直し。
   - 変更した箇所の直前から始める。公開判断なら、序盤、香港、空港、結末のすべてを対象にする。
   - 無作為なキー入力だけでは最初の場面の推理で止まる。途中から始めるには `local-preview/index.html?point=番号` を開く。番号は `tools/preview/routes.mjs` が書き出す `routes` の添字。これは確認用の別ビルドなので、見つけた問題は `dist/index.html` で再現する。
   - `pageerror` と console のエラーを記録し、画面も見る。例外が出なくても、操作を受け付けなければ不具合とする。
4. 実行した操作と結果を伝える。不具合には再現手順を付ける。ビルドや起動に失敗したら、そのエラーを示す。公開判断なら、可否と、試していない範囲も書く。
