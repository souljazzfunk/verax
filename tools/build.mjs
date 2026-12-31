#!/usr/bin/env node
// Builds dist/index.html: one self-contained file with the engine, UI,
// scenario, SceneFX art and the procedural sound engine inlined.
// Usage: node tools/build.mjs [scenario.json]   (needs `npm i` for esbuild)
import { build } from 'esbuild';
import { readFileSync, writeFileSync, mkdirSync, existsSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const ROOT = join(dirname(fileURLToPath(import.meta.url)), '..');
const scenarioPath = process.argv[2] || join(ROOT, 'narrative/build/scenario.json');
const scenario = JSON.parse(readFileSync(scenarioPath, 'utf8'));

// Art: SceneFX runtime plus every scene the scenario references, SVG layers inlined.
const ART = join(ROOT, 'assets/art');
const art = { scenes: {} };
if (existsSync(join(ART, 'fx/scene-fx.js'))) {
  art.js = readFileSync(join(ART, 'fx/scene-fx.js'), 'utf8');
  art.css = readFileSync(join(ART, 'fx/scene-fx.css'), 'utf8');
  // v0.3: cues.json (scene art, states, cut-ins) — inline it and every scene/cut-in it names.
  const cuesPath = join(ART, 'cues.json');
  const cues = existsSync(cuesPath) ? JSON.parse(readFileSync(cuesPath, 'utf8')) : null;
  if (cues) {
    art.cues = cues; art.cutins = {};
    for (const v of [...Object.values(cues.commands || {}), ...Object.values(cues.choices || {})]) {
      const f = v.cutin && join(ART, 'cutins', v.cutin + '.svg');
      if (f && existsSync(f)) art.cutins[v.cutin] = readFileSync(f, 'utf8');
    }
  }
  // v0.4: speaker portraits (cues.portraits: speaker id -> portraits/<file>.svg)
  art.portraits = {};
  for (const [spk, file] of Object.entries(cues?.portraits || {})) {
    const f = join(ART, 'portraits', file + '.svg');
    if (existsSync(f)) art.portraits[spk] = readFileSync(f, 'utf8');
  }
  const artIds = [...Object.values(scenario.scenes).map(s => s.art), ...Object.values(cues?.scenes || {}).map(s => s.art),
    ...Object.values(cues?.commands || {}).map(v => v.art)];
  for (const id of new Set(artIds.filter(Boolean))) {
    // Stand-ins while Art has not delivered a scene the scenario already names (R2).
    const ART_FALLBACK = { hk_airport_counter: 'hk_hkg_airport' };
    let dir = join(ART, 'scenes', id);
    if (!existsSync(join(dir, 'scene.json')) && ART_FALLBACK[id]) {
      console.warn(`warn: art scene ${id} not found, using ${ART_FALLBACK[id]}`);
      dir = join(ART, 'scenes', ART_FALLBACK[id]);
    }
    if (!existsSync(join(dir, 'scene.json'))) { console.warn(`warn: art scene ${id} not found`); continue; }
    const def = JSON.parse(readFileSync(join(dir, 'scene.json'), 'utf8'));
    def.layers = def.layers.map(l => ({ ...l, svg: readFileSync(join(dir, l.file), 'utf8') }));
    art.scenes[id] = def;
  }
}

// Sound: bundle the Sound Director's module if present.
const soundPath = join(ROOT, 'assets/sounds/sound-engine.js');
const entry = `${existsSync(soundPath) ? `import { Sound } from ${JSON.stringify(soundPath)}; window.__SOUND__ = Sound;` : ''}
import ${JSON.stringify(join(ROOT, 'src/js/main.js'))};`;

const out = await build({
  loader: { '.svg':'text' },
  stdin: { contents: entry, resolveDir: ROOT, loader: 'js' },
  bundle: true, format: 'esm', minify: true, write: false, target: 'es2020',
  logLevel: 'warning',
});
const js = out.outputFiles[0].text;
const css = readFileSync(join(ROOT, 'src/css/style.css'), 'utf8');
const html = readFileSync(join(ROOT, 'src/index.html'), 'utf8');

const esc = (s) => s.replace(/<\/script/gi, '<\\/script');
const data = `window.__SCENARIO__=${JSON.stringify(scenario)};window.__ART__=${JSON.stringify(art)};`;
const result = html
  .replace('<link rel="stylesheet" href="css/style.css">', () => `<style>\n${css}\n</style>`)
  .replace('<script type="module" src="js/main.js"></script>', () => `<script>${esc(data)}</script>\n<script type="module">${esc(js)}</script>`);

mkdirSync(join(ROOT, 'dist'), { recursive: true });
writeFileSync(join(ROOT, 'dist/index.html'), result);
console.log(`dist/index.html  ${(result.length / 1024).toFixed(0)} KB  (scenes with art: ${Object.keys(art.scenes).join(', ') || 'none'}, sound: ${existsSync(soundPath) ? 'yes' : 'no'})`);
