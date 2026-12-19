// Renders every cue/ambience/sfx offline in headless Chrome, checks levels, and writes MP3 previews.
// Usage: node assets/sounds/tools/render-and-test.mjs [--no-previews]
// Needs: playwright (Chrome), ffmpeg on PATH for MP3 output.
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import { execFileSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import { createRequire } from 'node:module';

const require = createRequire(import.meta.url);
let chromium;
try { ({ chromium } = require('playwright')); } catch { ({ chromium } = require(path.join(execFileSync('npm', ['root', '-g']).toString().trim(), 'playwright'))); }

const here = path.dirname(fileURLToPath(import.meta.url));
const root = path.resolve(here, '../../..');            // snowden-game/
const previewDir = path.join(root, 'assets/music/previews');
const makePreviews = !process.argv.includes('--no-previews');
const types = { '.js': 'text/javascript', '.mjs': 'text/javascript', '.html': 'text/html', '.json': 'application/json' };

const server = http.createServer((req, res) => {
  const p = path.join(root, decodeURIComponent(new URL(req.url, 'http://x').pathname));
  if (!p.startsWith(root) || !fs.existsSync(p) || fs.statSync(p).isDirectory()) { res.writeHead(404); return res.end(); }
  res.writeHead(200, { 'content-type': types[path.extname(p)] || 'application/octet-stream' });
  fs.createReadStream(p).pipe(res);
});
await new Promise((r) => server.listen(0, r));
const base = `http://127.0.0.1:${server.address().port}`;

const browser = await chromium.launch({ channel: 'chrome', args: ['--autoplay-policy=no-user-gesture-required'] }).catch(() => chromium.launch());
const page = await browser.newPage();
const errors = [];
page.on('pageerror', (e) => errors.push(String(e)));
page.on('console', (m) => { if (m.type() === 'error') errors.push(m.text()); });

const results = [];
const check = (name, ok, detail = '') => { results.push({ name, ok, detail }); console.log(`${ok ? 'PASS' : 'FAIL'}  ${name}${detail ? '  ' + detail : ''}`); };

// 1) Audition page loads and the live API works.
await page.goto(`${base}/assets/sounds/audition.html`);
await page.waitForTimeout(500);
const live = await page.evaluate(async () => {
  const S = window.Sound;
  const before = S.state();
  S.scene({ music: 'title', ambience: 'hk_street' }); // before unlock: remembered, silent
  const pending = S.state();
  S.unlock();
  await new Promise((r) => setTimeout(r, 600));
  const playing = S.state();
  S.heat(80, 100);
  const hot = S.state();
  const sfxOk = Object.keys(await import('./sound-engine.js').then((m) => m.SFX)).every((id) => S.sfx(id));
  const stingOk = ['discovery', 'deduction', 'danger', 'checkpoint', 'decision', 'relief', 'tension'].every((id) => S.sting(id));
  S.sfx('does_not_exist');
  S.scene({ music: 'none' });
  const stopped = S.state();
  S.ending('captured');
  const cap = S.state();
  S.scene({ music: 'hk_lobby', ambience: 'lobby' });
  const alias = S.state();
  S.scene({ music: 'no_such_cue' });
  const unknown = S.state();
  // R2 scene direction: build-up, climax, quiet beat, ambience override
  S.heat(0, 100);
  S.scene({ music: 'transit', ambience: 'airport', scene: 'c4_02_suits' });
  S.scene({ music: 'none' });
  const hold = S.state();
  S.sting('decision');
  const climax = S.state();
  await new Promise((r) => setTimeout(r, 13500));
  const after = S.state();
  S.scene({ music: 'silence', ambience: 'airport', scene: 'c3_07_airport' });
  const counter = S.state();
  S.scene({ music: 'hk_city', ambience: 'hk_flat', scene: 'c3_02_laichikok' });
  const seq = S.state();
  S.scene({ music: 'hk_city', ambience: 'hk_flat', scene: 'c3_05_paperwork' });
  const flat = S.state();
  const heartbeat = S.sfx('heartbeat');
  S.scene({ music: 'hawaii', ambience: 'hawaii_night', scene: 'p02_desk' });
  const generic = S.sting('decision') && S.state().music === 'hawaii';
  // R3
  S.scene({ music: 'hk_hotel', ambience: 'hotel_lobby', scene: 'c2_02_alligator' });
  const mall = S.state();
  S.scene({ music: 'hk_hotel', ambience: 'hotel_room', scene: 'c2_03_rules' });
  const backInRoom = S.state();
  S.scene({ music: 'hawaii', ambience: 'hawaii_night', scene: 'p03_car' });
  const car = S.state();
  S.scene({ music: 'hawaii', ambience: 'hawaii_night', scene: 'h_spot_roof' });
  const roof = S.state();
  S.scene({ music: 'silence', ambience: 'none', scene: 'fa_extradited_hk' });
  const arc = S.state();
  S.clock(Date.parse('2013-06-25T12:00:00Z'));
  S.scene({ music: 'transit', ambience: 'airport', scene: 'c4_04_nowhere' });
  const day2 = S.state();
  S.clock(Date.parse('2013-07-24T12:00:00Z'));
  const day31 = S.state();
  S.fade('out', 300);
  await new Promise((r) => setTimeout(r, 500));
  const dark = S.state();
  S.ending('escaped');
  const end = S.state();
  const tension = S.sting('tension');
  S.setVolume('music', 0.3); S.mute(true);
  const prefs = JSON.parse(localStorage.getItem('snowescape.sound.v1'));
  S.mute(false);
  return { before, pending, playing, hot, sfxOk, stingOk, stopped, cap, alias, unknown, hold, climax, after, counter, seq, flat, heartbeat, generic, mall, backInRoom, car, roof, arc, day2, day31, dark, end, tension, prefs };
});
check('state before unlock is silent', live.before.unlocked === false && live.before.music === null);
check('scene before unlock is remembered', live.pending.wanted.music === 'title' && live.pending.music === null);
check('unlock starts wanted music + ambience', live.playing.music === 'title' && live.playing.ambience === 'hk_street', live.playing.ctxState);
check('heat 80% -> layer 2', live.hot.layer === 2);
check('all sfx callable', live.sfxOk);
check('all stings callable', live.stingOk);
check("music 'none' stops music", live.stopped.music === null && live.stopped.ambience === 'hk_street');
check("ending('captured') -> captured cue, no ambience", live.cap.music === 'captured' && live.cap.ambience === null);
check('aliases resolve (hk_lobby, lobby)', live.alias.music === 'hk_hotel' && live.alias.ambience === 'hotel_lobby');
check('unknown id is silent, not an error', live.unknown.music === null);
check('R2 silence in climax scene -> build-up cue', live.hold.music === 'hold_cold' && live.hold.ambience === 'svo_lounge', JSON.stringify([live.hold.music, live.hold.ambience]));
check('R2 decision in lounge -> climax_lounge', live.climax.music === 'climax_lounge');
check('R2 after the climax -> afterglow', live.after.music === 'afterglow', live.after.music);
check('R2 counter scene: silence -> hold, ambience counter_hkg', live.counter.music === 'hold' && live.counter.ambience === 'counter_hkg');
check('R2 ambience sequence starts with night_car', live.seq.ambience === 'night_car');
check('R2 hk_flat plays', live.flat.ambience === 'hk_flat');
check('R2 heartbeat sfx', live.heartbeat === true);
check('R2 decision outside a climax is a short sting', live.generic === true);
check('R3-20 Mira 3F changes the music', live.mall.music === 'mira_mall' && live.backInRoom.music === 'hk_hotel');
check('R3 p03_car night_drive + night_car', live.car.music === 'night_drive' && live.car.ambience === 'night_car');
check('R3 new spot ambience', live.roof.ambience === 'comms_roof' && live.roof.music === 'opsec' || live.roof.ambience === 'comms_roof', live.roof.ambience);
check('R3 fail arc mood', live.arc.music === 'fail_arrested', live.arc.music);
check('R3 39 days: weight grows with the date', live.day2.music === 'transit_days' && live.day2.weight < 0.1 && live.day31.weight > 0.6 && live.day31.layer === 1 + (live.day31.weight >= 0.67 ? 1 : 0), JSON.stringify([live.day2.weight, live.day31.weight, live.day31.layer]));
check('R3 fade out marks faded; ending fades back in', live.dark.faded === true && live.end.faded === false && live.end.music === 'ending_escape');
check('R3 tension sting', live.tension === true);
check('prefs persisted', live.prefs.music === 0.3 && live.prefs.muted === true);

// 2) Offline renders: level checks + previews.
const jobs = await page.evaluate(async () => {
  const m = await import('./sound-engine.js');
  const jobs = [];
  for (const id of m.CATALOG.music) {
    const c = m.compiled(id);
    const loopSec = (c.length * 60) / c.bpm / 4;
    const sec = c.loop ? Math.min(Math.max(loopSec * 2, 20), 48) : loopSec + 2;
    jobs.push({ kind: 'music', id, sec, intensity: 0 });
    if (c.tracks.some((t) => t.layer > 0)) jobs.push({ kind: 'music', id, sec: Math.min(sec, 24), intensity: 1, suffix: '_heat' });
  }
  for (const id of m.CATALOG.ambience) jobs.push({ kind: 'ambience', id, sec: 30 });
  for (const id of m.CATALOG.sfx) jobs.push({ kind: 'sfx', id, sec: id === 'plane' ? 6.5 : 2 });
  for (const id of m.CATALOG.stings.filter((s) => !s.startsWith('climax_'))) jobs.push({ kind: 'sting', id, sec: 3 });
  return jobs;
});
if (makePreviews) fs.mkdirSync(previewDir, { recursive: true });
const tmp = fs.mkdtempSync('/tmp/snd-');
const manifestPreviews = [];
for (const j of jobs) {
  const out = await page.evaluate(async (j) => {
    const m = await import('./sound-engine.js');
    const buf = await m.renderOffline(j.kind, j.id, j.sec, { intensity: j.intensity || 0 });
    let peak = 0, sum = 0;
    const L = buf.getChannelData(0), R = buf.getChannelData(1);
    for (let i = 0; i < L.length; i++) { const a = Math.abs(L[i]); if (a > peak) peak = a; sum += L[i] * L[i]; }
    const rms = Math.sqrt(sum / L.length);
    // interleaved 16-bit PCM, base64
    const pcm = new Int16Array(L.length * 2);
    for (let i = 0; i < L.length; i++) { pcm[2 * i] = Math.max(-1, Math.min(1, L[i])) * 32767; pcm[2 * i + 1] = Math.max(-1, Math.min(1, R[i])) * 32767; }
    let bin = ''; const u8 = new Uint8Array(pcm.buffer);
    for (let i = 0; i < u8.length; i += 0x8000) bin += String.fromCharCode.apply(null, u8.subarray(i, i + 0x8000));
    return { peak, rms, b64: btoa(bin), sr: buf.sampleRate };
  }, j);
  const name = `${j.kind}_${j.id}${j.suffix || ''}`;
  const dbfs = (20 * Math.log10(out.rms || 1e-9)).toFixed(1);
  check(`render ${name}`, out.peak > 0.005 && out.peak <= 1.0, `peak=${out.peak.toFixed(3)} rms=${dbfs}dBFS`);
  if (makePreviews && (j.kind === 'music' || j.kind === 'ambience')) {
    const raw = path.join(tmp, name + '.pcm');
    fs.writeFileSync(raw, Buffer.from(out.b64, 'base64'));
    const mp3 = path.join(previewDir, name + '.mp3');
    execFileSync('ffmpeg', ['-y', '-loglevel', 'error', '-f', 's16le', '-ar', String(out.sr), '-ac', '2', '-i', raw, '-b:a', '128k', mp3]);
    manifestPreviews.push({ kind: j.kind, id: j.id, variant: j.suffix ? 'full_heat' : 'calm', file: path.relative(root, mp3), seconds: j.sec });
  }
}
check('no console errors', errors.filter((e) => !e.includes('[sound] unknown')).length === 0, errors.slice(0, 3).join(' | '));
if (makePreviews) fs.writeFileSync(path.join(previewDir, 'previews.json'), JSON.stringify(manifestPreviews, null, 2));

await browser.close();
server.close();
const failed = results.filter((r) => !r.ok);
console.log(`\n${results.length - failed.length}/${results.length} checks passed`);
process.exit(failed.length ? 1 : 0);
