# Verax（ヴェラックス）

A bilingual (日本語 / English) command-select adventure game, inspired by 1980s Japanese detective adventures and optimized for the web. Based on the true story of Edward Snowden's 2013 disclosures: Hawaii, Hong Kong, and the transit zone at Sheremetyevo.

1980年代の日本のコマンド選択式アドベンチャーの雰囲気を、Web向けの操作性で再構築したゲームです。2013年のスノーデン事件（ハワイ、香港、シェレメーチエヴォ空港）を題材にしています。

## Play

Play online / ブラウザで遊ぶ: **https://verax-game.netlify.app**

Or open `dist/index.html` in a browser. It is a single self-contained file.

## Build

```sh
npm install
python3 -I narrative/tools/build_scenario.py
node tools/build.mjs narrative/build/scenario.json   # -> dist/index.html
npm test
```

## Layout

- `src/` engine (JS/CSS), `tools/` build and validation
- `narrative/` scenario YAML and build scripts, `canon/` story logic
- `assets/art/` SVG scenes, cut-ins, portraits; `assets/music/` cue data and audio previews
- `research/` fact notes, `design/` mechanics and UX, `audit/` logic audit, `playtests/` AI playtest logs

## License

Code: MIT. Original content: CC BY 4.0. Some portraits are CC BY / CC BY-SA derivatives. See [LICENSE](LICENSE) and [CREDITS.md](CREDITS.md).

This is historical fiction based on public reporting. It is not endorsed by any person or organization depicted.
