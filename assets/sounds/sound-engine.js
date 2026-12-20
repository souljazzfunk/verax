// SNOW ESCAPE — procedural sound engine (Web Audio, no audio files)
// ID: SND-ENGINE  Version: 1.0.0  Owner: 08 Sound Director
//
// Public API (all calls are safe before unlock and when audio is unsupported):
//   Sound.unlock()                         call on the first user gesture
//   Sound.scene({ music, ambience, scene }) ids; omitted = keep, 'none' = silence;
//                                          scene = scenario scene id (enables SCENE_SOUND direction)
//   Sound.music(id) / Sound.ambience(id)
//   Sound.heat(value, max)                 drives adaptive layers + tempo + heartbeat
//   Sound.clock(ms)                        in-game time; drives 'weight' (layers only) in scenes that ask for it
//   Sound.fade('out'|'in', ms)             music + ambience follow the screen blackout; SFX stay audible
//   Sound.sfx(id)                          see SFX ids below
//   Sound.sting(id)                        discovery | danger | deduction | checkpoint
//   Sound.ending('captured'|'escaped'|'neutral')
//   Sound.setVolume('master'|'music'|'sfx'|'amb', 0..1)   persisted
//   Sound.mute(bool)                       persisted
//   Sound.state()                          snapshot for UI / tests
// The game must stay fully playable with sound off: no information is carried by audio alone.

import { CUES, AMBIENCES, SCENE_SOUND, CLIMAX_STINGS } from '../music/cues.js';

export const VERSION = '1.2.0';
const STORE_KEY = 'snowescape.sound.v1';
const LOOKAHEAD = 0.2;     // seconds scheduled ahead
const TICK_MS = 40;

// ───────────────────────── notation ─────────────────────────
const SEMI = { C: 0, D: 2, E: 4, F: 5, G: 7, A: 9, B: 11 };
export function noteFreq(name) {
  const m = /^([A-G])([#b]?)(-?\d)$/.exec(name);
  if (!m) throw new Error('bad note ' + name);
  const midi = 12 * (+m[3] + 1) + SEMI[m[1]] + (m[2] === '#' ? 1 : m[2] === 'b' ? -1 : 0);
  return 440 * Math.pow(2, (midi - 69) / 12);
}

export function parsePattern(src) {
  let s = src;
  const group = /\[([^\[\]]*)\]\*(\d+)/;
  while (group.test(s)) s = s.replace(group, (_, body, n) => Array(+n).fill(body.trim()).join(' '));
  const events = [];
  let t = 0;
  for (const tok of s.trim().split(/\s+/)) {
    if (!tok) continue;
    const [rawBody, d] = tok.split(':');
    const dur = d ? parseFloat(d) : 1;
    if (!(dur > 0)) throw new Error('bad duration in ' + tok);
    let body = rawBody, acc = false;
    if (body.endsWith('!')) { acc = true; body = body.slice(0, -1); }
    if (body !== 'r') events.push({ t, dur, notes: body.split('+'), acc });
    t += dur;
  }
  return { events, length: t };
}

function compileCue(cue) {
  const tracks = cue.tracks.map((tr) => {
    const { events, length } = parsePattern(tr.p);
    const byStep = new Map();
    for (const ev of events) {
      if (!Number.isInteger(ev.t)) throw new Error('fractional step');
      if (tr.inst !== 'drums') ev.freqs = ev.notes.map(noteFreq);
      if (!byStep.has(ev.t)) byStep.set(ev.t, []);
      byStep.get(ev.t).push(ev);
    }
    return { ...tr, length, byStep };
  });
  const length = Math.max(...tracks.map((t) => t.length));
  return { ...cue, tracks, length };
}
const COMPILED = {};
export function compiled(id) {
  if (!CUES[id]) return null;
  return (COMPILED[id] ||= compileCue(CUES[id]));
}

// ───────────────────────── shared resources ─────────────────────────
const noiseCache = new WeakMap();
function noise(ctx) {
  let b = noiseCache.get(ctx);
  if (!b) {
    b = ctx.createBuffer(1, ctx.sampleRate * 2, ctx.sampleRate);
    const d = b.getChannelData(0);
    for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1;
    noiseCache.set(ctx, b);
  }
  return b;
}
const brownCache = new WeakMap();
function brownNoise(ctx) {
  let b = brownCache.get(ctx);
  if (b) return b;
  b = ctx.createBuffer(1, ctx.sampleRate * 4, ctx.sampleRate);
  const d = b.getChannelData(0);
  let last = 0;
  for (let i = 0; i < d.length; i++) { last = (last + 0.02 * (Math.random() * 2 - 1)) / 1.02; d[i] = last * 3.5; }
  brownCache.set(ctx, b);
  return b;
}
function impulse(ctx, seconds = 2.6, decay = 2.8) {
  const len = Math.floor(ctx.sampleRate * seconds);
  const b = ctx.createBuffer(2, len, ctx.sampleRate);
  for (let c = 0; c < 2; c++) {
    const d = b.getChannelData(c);
    for (let i = 0; i < len; i++) d[i] = (Math.random() * 2 - 1) * Math.pow(1 - i / len, decay);
  }
  return b;
}
function noiseSrc(ctx, t, dur, buf) {
  const s = ctx.createBufferSource();
  s.buffer = buf || noise(ctx);
  s.loop = true;
  s.start(t, Math.random() * 1.5);
  s.stop(t + dur + 0.05);
  return s;
}
function env(g, t, { a = 0.005, peak = 1, d = 0.1, s = 0.5, dur = 0.3, r = 0.2 }) {
  const p = g.gain;
  p.setValueAtTime(0.0001, t);
  p.exponentialRampToValueAtTime(Math.max(peak, 0.0002), t + a);
  p.exponentialRampToValueAtTime(Math.max(peak * s, 0.0001), t + a + d);
  const end = Math.max(t + a + d, t + dur);
  p.setValueAtTime(Math.max(peak * s, 0.0001), end);
  p.exponentialRampToValueAtTime(0.0001, end + r);
  return end + r;
}

// ───────────────────────── instruments ─────────────────────────
// 2-operator FM voice: the house sound, a nod to 1980s home-computer sound chips.
function fmVoice(ctx, out, t, f, dur, vel, o) {
  const car = ctx.createOscillator();
  car.type = o.wave || 'sine';
  car.frequency.value = f;
  const mod = ctx.createOscillator();
  mod.frequency.value = f * o.ratio;
  const mg = ctx.createGain();
  mg.gain.setValueAtTime(f * o.index * vel, t);
  mg.gain.exponentialRampToValueAtTime(Math.max(f * o.index * o.indexEnd, 0.01), t + o.idecay);
  mod.connect(mg).connect(car.frequency);
  if (o.vibrato) {
    const lfo = ctx.createOscillator(); lfo.frequency.value = 5.2;
    const lg = ctx.createGain(); lg.gain.setValueAtTime(0, t); lg.gain.linearRampToValueAtTime(f * 0.006, t + 0.4);
    lfo.connect(lg).connect(car.frequency); lfo.start(t); lfo.stop(t + dur + o.r + 0.1);
  }
  const g = ctx.createGain();
  const end = env(g, t, { a: o.a, peak: vel, d: o.d, s: o.s, dur, r: o.r });
  car.connect(g).connect(out);
  car.start(t); mod.start(t); car.stop(end + 0.02); mod.stop(end + 0.02);
}
const FM = {
  lead: { ratio: 1, index: 2.2, indexEnd: 0.5, idecay: 0.25, a: 0.01, d: 0.2, s: 0.55, r: 0.18, wave: 'sine', vibrato: true },
  bass: { ratio: 1, index: 3.0, indexEnd: 0.4, idecay: 0.12, a: 0.004, d: 0.15, s: 0.5, r: 0.06 },
  ep:   { ratio: 1, index: 1.4, indexEnd: 0.1, idecay: 0.6, a: 0.004, d: 0.8, s: 0.25, r: 0.6 },
  bell: { ratio: 3.5, index: 2.5, indexEnd: 0.05, idecay: 1.2, a: 0.002, d: 1.2, s: 0.08, r: 1.2 },
};
function padVoice(ctx, out, t, f, dur, vel, string) {
  const lp = ctx.createBiquadFilter();
  lp.type = 'lowpass';
  lp.frequency.setValueAtTime(string ? 900 : 600, t);
  lp.frequency.linearRampToValueAtTime(string ? 2400 : 1500, t + Math.min(dur, 3));
  lp.Q.value = 0.7;
  const g = ctx.createGain();
  const a = string ? 0.35 : 0.6;
  const end = env(g, t, { a, peak: vel, d: 0.3, s: 0.85, dur, r: string ? 0.5 : 1.2 });
  lp.connect(g).connect(out);
  for (const det of [-7, 6]) {
    const o = ctx.createOscillator();
    o.type = 'sawtooth'; o.frequency.value = f; o.detune.value = det;
    o.connect(lp); o.start(t); o.stop(end + 0.02);
  }
}
function pulseVoice(ctx, out, t, f, dur, vel) {
  const o = ctx.createOscillator();
  o.type = 'square'; o.frequency.value = f;
  const g = ctx.createGain();
  const end = env(g, t, { a: 0.002, peak: vel, d: 0.06, s: 0.4, dur: Math.min(dur, 0.12), r: 0.05 });
  o.connect(g).connect(out); o.start(t); o.stop(end + 0.02);
}
function drum(ctx, out, t, kind, vel) {
  if (kind === 'k') {
    const o = ctx.createOscillator(); o.frequency.setValueAtTime(140, t); o.frequency.exponentialRampToValueAtTime(42, t + 0.12);
    const g = ctx.createGain(); env(g, t, { a: 0.002, peak: vel * 1.2, d: 0.18, s: 0.01, dur: 0.2, r: 0.05 });
    o.connect(g).connect(out); o.start(t); o.stop(t + 0.3);
  } else if (kind === 's' || kind === 'x' || kind === 'h' || kind === 'o' || kind === 'c') {
    const cfg = { s: [1800, 'bandpass', 0.18, 0.8], x: [3200, 'bandpass', 0.03, 0.5], h: [8000, 'highpass', 0.04, 0.35], o: [7000, 'highpass', 0.22, 0.3], c: [5000, 'highpass', 1.2, 0.45] }[kind];
    const src = noiseSrc(ctx, t, cfg[2] + 0.1);
    const f = ctx.createBiquadFilter(); f.type = cfg[1]; f.frequency.value = cfg[0]; f.Q.value = kind === 'x' ? 6 : 0.9;
    const g = ctx.createGain(); env(g, t, { a: 0.001, peak: vel * cfg[3], d: cfg[2], s: 0.01, dur: cfg[2], r: 0.03 });
    src.connect(f).connect(g).connect(out);
    if (kind === 's') {
      const o = ctx.createOscillator(); o.frequency.setValueAtTime(220, t); o.frequency.exponentialRampToValueAtTime(160, t + 0.08);
      const og = ctx.createGain(); env(og, t, { a: 0.001, peak: vel * 0.4, d: 0.08, s: 0.01, dur: 0.08, r: 0.02 });
      o.connect(og).connect(out); o.start(t); o.stop(t + 0.15);
    }
  } else if (kind === 't') {
    const o = ctx.createOscillator(); o.frequency.setValueAtTime(180, t); o.frequency.exponentialRampToValueAtTime(90, t + 0.25);
    const g = ctx.createGain(); env(g, t, { a: 0.002, peak: vel, d: 0.3, s: 0.01, dur: 0.3, r: 0.05 });
    o.connect(g).connect(out); o.start(t); o.stop(t + 0.4);
  }
}
function playInst(ctx, out, inst, t, ev, dur, vol) {
  const vel = vol * (ev.acc ? 1.25 : 1);
  if (inst === 'drums') { for (const n of ev.notes) drum(ctx, out, t, n, vel); return; }
  const per = ev.freqs.length > 1 ? vel / Math.sqrt(ev.freqs.length) : vel;
  for (const f of ev.freqs) {
    if (FM[inst]) fmVoice(ctx, out, t, f, dur * 0.92, per, FM[inst]);
    else if (inst === 'pad') padVoice(ctx, out, t, f, dur, per, false);
    else if (inst === 'string') padVoice(ctx, out, t, f, dur, per, true);
    else if (inst === 'pulse') pulseVoice(ctx, out, t, f, dur, per);
  }
}

// ───────────────────────── music playback (adaptive) ─────────────────────────
export function layerForIntensity(i) { return i >= 0.67 ? 2 : i >= 0.34 ? 1 : 0; }

export class MusicPlayback {
  constructor(ctx, dest, id, startTime, getIntensity, getLayerLevel) {
    this.ctx = ctx; this.id = id; this.cue = compiled(id);
    this.getIntensity = getIntensity || (() => 0);
    this.getLayerLevel = getLayerLevel || this.getIntensity;
    this.out = ctx.createGain();
    this.out.gain.setValueAtTime(0.0001, startTime);
    this.out.gain.exponentialRampToValueAtTime(1, startTime + 0.8);
    this.out.connect(dest);
    this.layers = [0, 1, 2].map(() => { const g = ctx.createGain(); g.connect(this.out); return g; });
    this.step = 0; this.next = startTime; this.done = false;
    this.applyIntensity(startTime, true);
  }
  applyIntensity(t, immediate) {
    const L = layerForIntensity(this.getLayerLevel());
    this.layers.forEach((g, i) => {
      const target = i <= L ? 1 : 0.0001;
      if (immediate) g.gain.setValueAtTime(target, t); else g.gain.setTargetAtTime(target, t, 0.6);
    });
    this.activeLayer = L;
  }
  stepDur() {
    const bpm = this.cue.bpm * (1 + (this.cue.heatTempo || 0) * this.getIntensity());
    return 60 / bpm / 4;
  }
  pump(until) {
    if (this.done) return;
    while (this.next < until) {
      if (!this.cue.loop && this.step >= this.cue.length) { this.done = true; return; }
      const sd = this.stepDur();
      for (const tr of this.cue.tracks) {
        if (tr.layer > this.activeLayer) continue;
        const evs = tr.byStep.get(this.step % tr.length);
        if (evs) for (const ev of evs) playInst(this.ctx, this.layers[tr.layer], tr.inst, this.next, ev, ev.dur * sd, tr.vol);
      }
      this.step++; this.next += sd;
    }
  }
  stop(t, fade = 1.2) {
    this.done = true;
    this.out.gain.cancelScheduledValues(t);
    this.out.gain.setValueAtTime(Math.max(this.out.gain.value, 0.0001), t);
    this.out.gain.exponentialRampToValueAtTime(0.0001, t + fade);
    setTimeout(() => { try { this.out.disconnect(); } catch {} }, (fade + LOOKAHEAD + 0.5) * 1000);
  }
}

// ───────────────────────── ambience ─────────────────────────
const rnd = (a, b) => a + Math.random() * (b - a);
function bedNoise(ctx, out, t, dur, { type = 'lowpass', freq = 400, q = 0.7, gain = 0.2, lfoRate = 0, lfoDepth = 0, brown = false }) {
  const s = noiseSrc(ctx, t, dur, brown ? brownNoise(ctx) : null);
  const f = ctx.createBiquadFilter(); f.type = type; f.frequency.value = freq; f.Q.value = q;
  const g = ctx.createGain(); g.gain.value = gain;
  if (lfoRate) {
    const l = ctx.createOscillator(); l.frequency.value = lfoRate;
    const lg = ctx.createGain(); lg.gain.value = gain * lfoDepth;
    l.connect(lg).connect(g.gain); l.start(t); l.stop(t + dur);
  }
  s.connect(f).connect(g).connect(out);
  return [s];
}
function hum(ctx, out, t, dur, base, gain) {
  const nodes = [];
  [1, 2, 3].forEach((h, i) => {
    const o = ctx.createOscillator(); o.frequency.value = base * h;
    const g = ctx.createGain(); g.gain.value = gain / (i + 1.5);
    o.connect(g).connect(out); o.start(t); o.stop(t + dur); nodes.push(o);
  });
  return nodes;
}
function tone(ctx, out, t, f, dur, vel, type = 'sine', a = 0.005, r = 0.1) {
  const o = ctx.createOscillator(); o.type = type; o.frequency.value = f;
  const g = ctx.createGain(); const end = env(g, t, { a, peak: vel, d: 0.05, s: 0.8, dur, r });
  o.connect(g).connect(out); o.start(t); o.stop(end + 0.02);
  return o;
}
// Events: each returns nothing; they schedule at time t.
const AMB_EVENTS = {
  cricket(ctx, out, t) {
    const f = rnd(4200, 5200);
    for (let i = 0; i < 3 + Math.floor(Math.random() * 3); i++) tone(ctx, out, t + i * 0.055, f, 0.025, 0.018, 'sine', 0.004, 0.02);
  },
  surf(ctx, out, t) {
    const s = noiseSrc(ctx, t, 5); const f = ctx.createBiquadFilter(); f.type = 'lowpass'; f.frequency.value = 700;
    const g = ctx.createGain(); g.gain.setValueAtTime(0.0001, t); g.gain.exponentialRampToValueAtTime(0.06, t + 1.8); g.gain.exponentialRampToValueAtTime(0.0001, t + 5);
    s.connect(f).connect(g).connect(out);
  },
  beep(ctx, out, t) { tone(ctx, out, t, 2093, 0.08, 0.012, 'square'); },
  horn(ctx, out, t) {
    const f = rnd(330, 420), d = rnd(0.15, 0.5);
    const lp = ctx.createBiquadFilter(); lp.type = 'lowpass'; lp.frequency.value = 1200; lp.connect(out);
    tone(ctx, lp, t, f, d, 0.025, 'sawtooth'); tone(ctx, lp, t, f * 1.26, d, 0.02, 'sawtooth');
  },
  // Hong Kong pedestrian crossing: slow tick while waiting, rapid ticking on green.
  crossing(ctx, out, t) {
    let tt = t;
    for (let i = 0; i < 6; i++) { tone(ctx, out, tt, 1600, 0.01, 0.03, 'square', 0.001, 0.02); tt += 0.9; }
    for (let i = 0; i < 40; i++) { tone(ctx, out, tt, 1600, 0.01, 0.03, 'square', 0.001, 0.02); tt += 0.09; }
  },
  pa_chime(ctx, out, t) {
    [784, 988, 1175].forEach((f, i) => FM_ONESHOT(ctx, out, t + i * 0.45, f, 0.9, 0.05, FM.bell));
  },
  train(ctx, out, t) {
    const s = noiseSrc(ctx, t, 9, brownNoise(ctx)); const f = ctx.createBiquadFilter(); f.type = 'lowpass'; f.frequency.value = 220;
    const g = ctx.createGain(); g.gain.setValueAtTime(0.0001, t); g.gain.exponentialRampToValueAtTime(0.25, t + 3.5); g.gain.exponentialRampToValueAtTime(0.0001, t + 9);
    s.connect(f).connect(g).connect(out);
  },
  thunder(ctx, out, t) {
    const s = noiseSrc(ctx, t, 7, brownNoise(ctx)); const f = ctx.createBiquadFilter(); f.type = 'lowpass'; f.frequency.value = 160;
    const g = ctx.createGain(); g.gain.setValueAtTime(0.0001, t); g.gain.exponentialRampToValueAtTime(0.45, t + 0.4); g.gain.exponentialRampToValueAtTime(0.12, t + 1.6); g.gain.exponentialRampToValueAtTime(0.0001, t + 7);
    s.connect(f).connect(g).connect(out);
  },
  indicator(ctx, out, t) { for (let i = 0; i < 8; i++) { const tt = t + i * 0.36; noiseHit(ctx, out, tt, { type: 'bandpass', freq: i % 2 ? 1800 : 2400, q: 8, dur: 0.012, vel: 0.12 }); } },
  wiper(ctx, out, t) { for (let i = 0; i < 6; i++) noiseHit(ctx, out, t + i * 1.3, { type: 'bandpass', freq: 1400, q: 1.2, dur: 0.45, vel: 0.035, a: 0.2 }); },
  passing(ctx, out, t) {
    const s = noiseSrc(ctx, t, 3); const f = ctx.createBiquadFilter(); f.type = 'bandpass'; f.frequency.value = 600; f.Q.value = 0.6;
    const g = ctx.createGain(); g.gain.setValueAtTime(0.0001, t); g.gain.exponentialRampToValueAtTime(0.09, t + 1.2); g.gain.exponentialRampToValueAtTime(0.0001, t + 2.8);
    if (ctx.createStereoPanner) { const p = ctx.createStereoPanner(); const d = Math.random() < 0.5 ? -1 : 1; p.pan.setValueAtTime(-0.9 * d, t); p.pan.linearRampToValueAtTime(0.9 * d, t + 2.8); s.connect(f).connect(g).connect(p).connect(out); }
    else s.connect(f).connect(g).connect(out);
  },
  clatter(ctx, out, t) { for (let i = 0; i < 3; i++) FM_ONESHOT(ctx, out, t + i * rnd(0.05, 0.15), rnd(1800, 3200), 0.1, 0.012, FM.bell); },
  stamp(ctx, out, t) { noiseHit(ctx, out, t, { type: 'lowpass', freq: 700, dur: 0.06, vel: 0.18 }); sweep(ctx, out, t, 160, 80, 0.07, 0.18); },
  chime2(ctx, out, t) { [587, 440].forEach((f, i) => FM_ONESHOT(ctx, out, t + i * 0.6, f, 1.2, 0.05, FM.bell)); },
  clink(ctx, out, t) { FM_ONESHOT(ctx, out, t, rnd(2600, 3400), 0.3, 0.015, FM.bell); },
  jet(ctx, out, t) {
    const s = noiseSrc(ctx, t, 12); const f = ctx.createBiquadFilter(); f.type = 'lowpass'; f.frequency.setValueAtTime(300, t); f.frequency.linearRampToValueAtTime(900, t + 6); f.frequency.linearRampToValueAtTime(250, t + 12);
    const g = ctx.createGain(); g.gain.setValueAtTime(0.0001, t); g.gain.exponentialRampToValueAtTime(0.06, t + 5); g.gain.exponentialRampToValueAtTime(0.0001, t + 12);
    s.connect(f).connect(g).connect(out);
  },
  pages(ctx, out, t) { noiseHit(ctx, out, t, { type: 'highpass', freq: 2500, dur: 0.2, vel: 0.08, a: 0.04 }); },
  tick(ctx, out, t) { for (let i = 0; i < 8; i++) noiseHit(ctx, out, t + i, { type: 'bandpass', freq: 3200, q: 6, dur: 0.01, vel: 0.05 }); },
  creak(ctx, out, t) { const o = ctx.createOscillator(); o.type = 'sawtooth'; o.frequency.setValueAtTime(rnd(90, 140), t); o.frequency.linearRampToValueAtTime(rnd(60, 90), t + 0.6);
    const f = ctx.createBiquadFilter(); f.type = 'bandpass'; f.frequency.value = 600; f.Q.value = 3; const g = ctx.createGain(); env(g, t, { a: 0.1, peak: 0.03, d: 0.3, s: 0.5, dur: 0.6, r: 0.2 });
    o.connect(f).connect(g).connect(out); o.start(t); o.stop(t + 1); },
  shiphorn(ctx, out, t) { const lp = ctx.createBiquadFilter(); lp.type = 'lowpass'; lp.frequency.value = 500; lp.connect(out);
    tone(ctx, lp, t, 98, 2.5, 0.05, 'sawtooth', 0.3, 0.8); tone(ctx, lp, t, 123.5, 2.5, 0.035, 'sawtooth', 0.3, 0.8); },
  dog(ctx, out, t) { for (let i = 0; i < 2 + Math.floor(Math.random() * 2); i++) { const tt = t + i * 0.35; const o = ctx.createOscillator(); o.type = 'sawtooth';
    o.frequency.setValueAtTime(520, tt); o.frequency.exponentialRampToValueAtTime(300, tt + 0.12); const f = ctx.createBiquadFilter(); f.type = 'bandpass'; f.frequency.value = 900; f.Q.value = 1.5;
    const g = ctx.createGain(); env(g, tt, { a: 0.005, peak: 0.012, d: 0.1, s: 0.3, dur: 0.12, r: 0.05 }); o.connect(f).connect(g).connect(out); o.start(tt); o.stop(tt + 0.3); } },
  lift_ding(ctx, out, t) { FM_ONESHOT(ctx, out, t, 1318, 0.8, 0.04, FM.bell); },
  seatbelt(ctx, out, t) { FM_ONESHOT(ctx, out, t, 1046, 1.2, 0.05, FM.bell); },
  suitcase(ctx, out, t) {
    const s = noiseSrc(ctx, t, 3); const f = ctx.createBiquadFilter(); f.type = 'bandpass'; f.frequency.value = 300; f.Q.value = 2;
    const g = ctx.createGain(); g.gain.setValueAtTime(0.0001, t); g.gain.exponentialRampToValueAtTime(0.03, t + 0.8); g.gain.exponentialRampToValueAtTime(0.0001, t + 3);
    const p = ctx.createStereoPanner ? ctx.createStereoPanner() : null;
    if (p) { p.pan.setValueAtTime(-0.8, t); p.pan.linearRampToValueAtTime(0.8, t + 3); s.connect(f).connect(g).connect(p).connect(out); }
    else s.connect(f).connect(g).connect(out);
  },
  drip(ctx, out, t) {
    const o = ctx.createOscillator(); o.frequency.setValueAtTime(rnd(900, 1400), t); o.frequency.exponentialRampToValueAtTime(2200, t + 0.04);
    const g = ctx.createGain(); env(g, t, { a: 0.001, peak: 0.02, d: 0.04, s: 0.01, dur: 0.04, r: 0.02 });
    o.connect(g).connect(out); o.start(t); o.stop(t + 0.1);
  },
};
function FM_ONESHOT(ctx, out, t, f, dur, vel, preset) { fmVoice(ctx, out, t, f, dur, vel, preset); }

const AMB_DEFS = {
  hawaii_night: { beds: [{ freq: 500, gain: 0.05, lfoRate: 0.07, lfoDepth: 0.6, brown: true }], events: [['cricket', 0.15, 0.6], ['surf', 6, 11]] },
  office_hum:   { hum: [60, 0.01], beds: [{ type: 'bandpass', freq: 220, q: 0.8, gain: 0.08 }, { type: 'highpass', freq: 6000, gain: 0.004 }], events: [['beep', 9, 25]] },
  hotel_room:   { hum: [50, 0.004], beds: [{ freq: 180, gain: 0.12, brown: true }, { freq: 700, gain: 0.02, lfoRate: 0.05, lfoDepth: 0.8 }], events: [['horn', 8, 20]] },
  hk_street:    { beds: [{ freq: 300, gain: 0.2, brown: true, lfoRate: 0.1, lfoDepth: 0.4 }, { type: 'bandpass', freq: 900, q: 0.5, gain: 0.03, lfoRate: 0.3, lfoDepth: 0.5 }], events: [['horn', 2, 7], ['crossing', 14, 26]] },
  airport:      { reverb: true, beds: [{ type: 'bandpass', freq: 600, q: 0.4, gain: 0.05, lfoRate: 0.2, lfoDepth: 0.4 }, { freq: 120, gain: 0.08, brown: true }], events: [['pa_chime', 18, 40], ['suitcase', 5, 12]] },
  hotel_lobby:  { reverb: true, beds: [{ type: 'bandpass', freq: 700, q: 0.5, gain: 0.04, lfoRate: 0.15, lfoDepth: 0.5 }, { freq: 150, gain: 0.06, brown: true }], events: [['lift_ding', 12, 30], ['horn', 15, 35]] },
  // ── R2
  hk_flat:          { hum: [50, 0.006], beds: [{ type: 'bandpass', freq: 120, q: 2, gain: 0.05 }, { type: 'bandpass', freq: 850, q: 1.5, gain: 0.012, lfoRate: 0.45, lfoDepth: 0.9 }, { freq: 250, gain: 0.04, brown: true }], events: [['train', 25, 50], ['horn', 20, 45]] },
  hk_flat_rain:     { hum: [50, 0.005], beds: [{ type: 'bandpass', freq: 120, q: 2, gain: 0.04 }, { type: 'highpass', freq: 1800, gain: 0.05 }, { type: 'bandpass', freq: 600, q: 0.5, gain: 0.05, lfoRate: 0.08, lfoDepth: 0.5 }], events: [['drip', 0.2, 1.2], ['thunder', 30, 70], ['train', 30, 60]] },
  night_car:        { beds: [{ freq: 140, gain: 0.3, brown: true }, { type: 'bandpass', freq: 500, q: 0.5, gain: 0.04 }, { type: 'highpass', freq: 2000, gain: 0.02 }], events: [['wiper', 7.8, 7.8], ['passing', 3, 9], ['indicator', 12, 25]] },
  hk_street_rain:   { beds: [{ freq: 300, gain: 0.16, brown: true, lfoRate: 0.1, lfoDepth: 0.4 }, { type: 'highpass', freq: 1500, gain: 0.07 }, { type: 'bandpass', freq: 900, q: 0.5, gain: 0.02, lfoRate: 0.3, lfoDepth: 0.5 }], events: [['horn', 4, 10], ['passing', 3, 8], ['drip', 0.3, 1.5]] },
  ssp_street:       { beds: [{ freq: 280, gain: 0.15, brown: true }, { type: 'bandpass', freq: 1000, q: 0.5, gain: 0.05, lfoRate: 0.35, lfoDepth: 0.6 }], events: [['clatter', 1.5, 5], ['horn', 4, 12], ['crossing', 18, 30], ['passing', 4, 10]] },
  mira_service:     { hum: [50, 0.01], beds: [{ type: 'bandpass', freq: 250, q: 0.8, gain: 0.11 }], events: [['clatter', 3, 8], ['lift_ding', 15, 30], ['tick', 8, 8]] },
  comms_mall:       { reverb: true, beds: [{ type: 'bandpass', freq: 220, q: 0.8, gain: 0.06 }, { type: 'bandpass', freq: 800, q: 0.5, gain: 0.04, lfoRate: 0.2, lfoDepth: 0.5 }, { type: 'highpass', freq: 3000, gain: 0.012 }], events: [['clatter', 6, 14]] },
  comms_residential:{ hum: [60, 0.004], beds: [{ type: 'bandpass', freq: 180, q: 1.5, gain: 0.05 }, { freq: 400, gain: 0.03, brown: true, lfoRate: 0.06, lfoDepth: 0.6 }], events: [['cricket', 0.2, 0.7], ['passing', 15, 40]] },
  comms_beach:      { beds: [{ freq: 600, gain: 0.08, brown: true, lfoRate: 0.09, lfoDepth: 0.7 }, { type: 'highpass', freq: 3000, gain: 0.006, lfoRate: 0.05, lfoDepth: 0.8 }], events: [['surf', 4, 8], ['surf', 6, 11]] },
  comms_library:    { hum: [60, 0.008], beds: [{ type: 'bandpass', freq: 200, q: 1, gain: 0.07 }, { type: 'bandpass', freq: 900, q: 0.6, gain: 0.008, lfoRate: 0.2, lfoDepth: 0.6 }], events: [['tick', 8, 8], ['pages', 4, 12]] },
  counter_hkg:      { reverb: true, hum: [50, 0.004], beds: [{ type: 'bandpass', freq: 650, q: 0.5, gain: 0.04, lfoRate: 0.2, lfoDepth: 0.4 }, { freq: 140, gain: 0.06, brown: true }], events: [['stamp', 3, 7], ['pa_chime', 20, 40], ['suitcase', 8, 16]] },
  counter_svo:      { reverb: true, hum: [50, 0.004], beds: [{ type: 'bandpass', freq: 450, q: 0.5, gain: 0.035, lfoRate: 0.15, lfoDepth: 0.4 }, { freq: 100, gain: 0.07, brown: true }], events: [['stamp', 3, 7], ['chime2', 20, 40], ['suitcase', 8, 16]] },
  comms_univ:       { beds: [{ freq: 500, gain: 0.05, brown: true, lfoRate: 0.05, lfoDepth: 0.5 }, { type: 'highpass', freq: 2500, gain: 0.012 }], events: [['cricket', 0.4, 1.2], ['drip', 0.6, 2], ['passing', 20, 45]] },
  comms_hotel:      { reverb: true, beds: [{ type: 'bandpass', freq: 700, q: 0.5, gain: 0.05, lfoRate: 0.15, lfoDepth: 0.5 }, { freq: 150, gain: 0.05, brown: true }], events: [['lift_ding', 10, 25], ['clink', 4, 10]] },
  comms_harbor:     { beds: [{ freq: 400, gain: 0.08, brown: true, lfoRate: 0.12, lfoDepth: 0.6 }], events: [['surf', 5, 9], ['creak', 4, 10], ['shiphorn', 35, 70]] },
  comms_airport:    { beds: [{ freq: 300, gain: 0.08, brown: true }, { type: 'bandpass', freq: 900, q: 0.4, gain: 0.015 }], events: [['jet', 14, 30], ['passing', 8, 18]] },
  comms_roof:       { beds: [{ freq: 700, gain: 0.1, brown: true, lfoRate: 0.11, lfoDepth: 0.8 }, { type: 'bandpass', freq: 110, q: 2, gain: 0.05 }], hum: [60, 0.005], events: [['horn', 12, 30], ['passing', 15, 35]] },
  comms_town:       { beds: [{ freq: 450, gain: 0.04, brown: true, lfoRate: 0.07, lfoDepth: 0.5 }], events: [['cricket', 0.15, 0.5], ['dog', 15, 40], ['passing', 25, 60]] },
  svo_lounge:       { reverb: true, beds: [{ type: 'bandpass', freq: 500, q: 0.6, gain: 0.025, lfoRate: 0.12, lfoDepth: 0.4 }, { freq: 120, gain: 0.05, brown: true }], events: [['clink', 3, 9], ['jet', 25, 50], ['tick', 8, 8]] },
  cabin:        { beds: [{ freq: 380, gain: 0.35, brown: true }, { type: 'bandpass', freq: 1200, q: 0.3, gain: 0.015 }], events: [['seatbelt', 25, 60]] },
  rain:         { beds: [{ type: 'highpass', freq: 1500, gain: 0.05 }, { freq: 400, gain: 0.08, brown: true }], events: [['drip', 0.3, 1.5]] },
};

export class AmbiencePlayback {
  constructor(ctx, dest, id, t, reverbSend) {
    this.ctx = ctx; this.id = id; this.def = AMB_DEFS[id];
    this.out = ctx.createGain();
    this.out.gain.setValueAtTime(0.0001, t);
    this.out.gain.exponentialRampToValueAtTime(AMB_LEVEL, t + 2);
    this.out.connect(dest);
    if (this.def.reverb && reverbSend) this.out.connect(reverbSend);
    this.bedUntil = t; this.sources = [];
    this.nextEv = (this.def.events || []).map(([name, a, b]) => ({ name, a, b, at: t + rnd(a * 0.2, b * 0.6) }));
    this.done = false;
  }
  pump(until) {
    if (this.done) return;
    const ctx = this.ctx;
    // beds are scheduled in 8 s chunks so they can be stopped cleanly
    while (this.bedUntil < until) {
      const t = this.bedUntil, dur = 8.1;
      for (const b of this.def.beds || []) this.sources.push(...bedNoise(ctx, this.out, t, dur, b));
      if (this.def.hum) this.sources.push(...hum(ctx, this.out, t, dur, this.def.hum[0], this.def.hum[1]));
      this.bedUntil += 8;
      if (this.sources.length > 60) this.sources.splice(0, this.sources.length - 60);
    }
    for (const e of this.nextEv) {
      while (e.at < until) { AMB_EVENTS[e.name](ctx, this.out, e.at); e.at += rnd(e.a, e.b); }
    }
  }
  stop(t, fade = 1.5) {
    this.done = true;
    this.out.gain.cancelScheduledValues(t);
    this.out.gain.setValueAtTime(Math.max(this.out.gain.value, 0.0001), t);
    this.out.gain.exponentialRampToValueAtTime(0.0001, t + fade);
    for (const s of this.sources) { try { s.stop(t + fade + 0.1); } catch {} }
    setTimeout(() => { try { this.out.disconnect(); } catch {} }, (fade + 0.6) * 1000);
  }
}

// ───────────────────────── SFX and stings ─────────────────────────
function sweep(ctx, out, t, f0, f1, dur, vel, type = 'sine') {
  const o = ctx.createOscillator(); o.type = type;
  o.frequency.setValueAtTime(f0, t); o.frequency.exponentialRampToValueAtTime(f1, t + dur);
  const g = ctx.createGain(); env(g, t, { a: 0.003, peak: vel, d: dur * 0.5, s: 0.5, dur, r: 0.05 });
  o.connect(g).connect(out); o.start(t); o.stop(t + dur + 0.1);
}
function noiseHit(ctx, out, t, { type = 'bandpass', freq = 1000, q = 1, dur = 0.1, vel = 0.3, a = 0.002 }) {
  const s = noiseSrc(ctx, t, dur + 0.1);
  const f = ctx.createBiquadFilter(); f.type = type; f.frequency.value = freq; f.Q.value = q;
  const g = ctx.createGain(); env(g, t, { a, peak: vel, d: dur, s: 0.01, dur, r: 0.03 });
  s.connect(f).connect(g).connect(out);
}
export const SFX = {
  ui_move:   (c, o, t) => tone(c, o, t, 1318, 0.02, 0.06, 'square', 0.001, 0.02),
  ui_select: (c, o, t) => { tone(c, o, t, 1318, 0.03, 0.07, 'square', 0.001, 0.02); tone(c, o, t + 0.05, 1760, 0.05, 0.07, 'square', 0.001, 0.04); },
  ui_cancel: (c, o, t) => { tone(c, o, t, 880, 0.03, 0.06, 'square', 0.001, 0.02); tone(c, o, t + 0.05, 660, 0.05, 0.06, 'square', 0.001, 0.04); },
  text_blip: (c, o, t) => tone(c, o, t, rnd(980, 1040), 0.012, 0.03, 'square', 0.001, 0.01),
  page:      (c, o, t) => noiseHit(c, o, t, { type: 'highpass', freq: 2500, dur: 0.18, vel: 0.12, a: 0.03 }),
  item_get:  (c, o, t) => [1046, 1318, 1568, 2093].forEach((f, i) => fmVoice(c, o, t + i * 0.07, f, 0.15, 0.12, FM.bell)),
  note_add:  (c, o, t) => { noiseHit(c, o, t, { type: 'bandpass', freq: 3500, q: 2, dur: 0.12, vel: 0.08, a: 0.01 }); noiseHit(c, o, t + 0.14, { type: 'bandpass', freq: 3000, q: 2, dur: 0.1, vel: 0.07, a: 0.01 }); },
  checkpoint:(c, o, t) => [784, 1175].forEach((f, i) => fmVoice(c, o, t + i * 0.12, f, 0.4, 0.12, FM.bell)),
  heat_up:   (c, o, t) => { sweep(c, o, t, 110, 70, 0.35, 0.35); noiseHit(c, o, t, { type: 'lowpass', freq: 300, dur: 0.3, vel: 0.2 }); },
  alert:     (c, o, t) => { for (let i = 0; i < 3; i++) { tone(c, o, t + i * 0.22, 1480, 0.1, 0.08, 'square'); tone(c, o, t + i * 0.22, 1568, 0.1, 0.06, 'square'); } },
  // Same uneven caster squeal on the first evening and during the CNN broadcast.
  trolley: (c, o, t) => {
    noiseHit(c, o, t, { freq: 330, q: 1, dur: 1.3, vel: 0.14, a: 0.14 });
    [0, 0.43, 0.92].forEach((d, i) => {
      sweep(c, o, t + d, 985, 1240, 0.07, 0.056 - i * 0.009);
      sweep(c, o, t + d + 0.07, 1240, 870, 0.06, 0.03);
    });
  },
  compressor: (c, o, t) => {
    noiseHit(c, o, t, { freq: 700, dur: 0.045, vel: 0.24 });
    sweep(c, o, t + 0.04, 155, 100, 0.19, 0.16);
    for (const f of [100, 201]) tone(c, o, t + 0.14, f, 1.45, 0.075, 'triangle', 0.12, 0.52);
  },
  ice: (c, o, t) => {
    for (const d of [0, 0.14, 0.21]) {
      noiseHit(c, o, t + d, { freq: 2600, dur: 0.035, vel: 0.15 });
      tone(c, o, t + d, 1830 - 500 * d, 0.055, 0.055, 'sine', 0.002, 0.16);
    }
  },
  knock:     (c, o, t) => [0, 0.22, 0.44].forEach((d) => { sweep(c, o, t + d, 180, 90, 0.08, 0.5); noiseHit(c, o, t + d, { type: 'lowpass', freq: 900, dur: 0.05, vel: 0.3 }); }),
  door:      (c, o, t) => { noiseHit(c, o, t, { type: 'bandpass', freq: 400, q: 3, dur: 0.5, vel: 0.12, a: 0.1 }); sweep(c, o, t + 0.5, 120, 60, 0.15, 0.4); },
  // Hotel room phone: classic dual-tone ring, two bursts.
  phone_ring:(c, o, t) => { for (const b of [0, 0.6]) for (let i = 0; i < 10; i++) { tone(c, o, t + b + i * 0.04, 440, 0.02, 0.06, 'square', 0.001, 0.01); tone(c, o, t + b + i * 0.04 + 0.02, 480, 0.02, 0.06, 'square', 0.001, 0.01); } },
  typing:    (c, o, t) => { let tt = t; for (let i = 0; i < 12; i++) { noiseHit(c, o, tt, { type: 'bandpass', freq: rnd(2500, 4500), q: 4, dur: 0.02, vel: rnd(0.08, 0.16) }); tt += rnd(0.06, 0.16); } },
  usb:       (c, o, t) => { noiseHit(c, o, t, { type: 'bandpass', freq: 3000, q: 5, dur: 0.03, vel: 0.2 }); [523, 784].forEach((f, i) => tone(c, o, t + 0.25 + i * 0.1, f, 0.08, 0.06, 'triangle')); },
  crypto_ok: (c, o, t) => [523, 659, 784, 1046].forEach((f, i) => tone(c, o, t + i * 0.06, f, 0.05, 0.05, 'triangle')),
  shutter:   (c, o, t) => { noiseHit(c, o, t, { type: 'highpass', freq: 3000, dur: 0.02, vel: 0.3 }); noiseHit(c, o, t + 0.08, { type: 'bandpass', freq: 2000, q: 2, dur: 0.04, vel: 0.25 }); },
  footsteps: (c, o, t) => { for (let i = 0; i < 6; i++) noiseHit(c, o, t + i * 0.42, { type: 'lowpass', freq: rnd(400, 600), dur: 0.08, vel: 0.25 }); },
  heartbeat: (c, o, t) => { for (let i = 0; i < 5; i++) { const tt = t + i * 0.8; drum(c, o, tt, 'k', 0.45); drum(c, o, tt + 0.22, 'k', 0.3); } },
  plane:     (c, o, t) => { const s = noiseSrc(c, t, 6); const f = c.createBiquadFilter(); f.type = 'lowpass'; f.frequency.setValueAtTime(200, t); f.frequency.exponentialRampToValueAtTime(1500, t + 4); const g = c.createGain(); g.gain.setValueAtTime(0.0001, t); g.gain.exponentialRampToValueAtTime(0.3, t + 3.5); g.gain.exponentialRampToValueAtTime(0.0001, t + 6); s.connect(f).connect(g).connect(o); },
};
// Loudness trim per effect (measured with tools/render-and-test.mjs).
const SFX_GAIN = { heartbeat: 1.3, note_add: 3, typing: 2.5, footsteps: 2.2, shutter: 1.6, text_blip: 1.5, page: 1.5, usb: 1.6, crypto_ok: 1.6, ui_move: 1.6, ui_select: 1.4, ui_cancel: 1.4, plane: 1.5 };
function playSfx(ctx, dest, id, t) {
  const g = ctx.createGain(); g.gain.value = SFX_GAIN[id] || 1; g.connect(dest);
  SFX[id](ctx, g, t);
  setTimeout(() => { try { g.disconnect(); } catch {} }, 8000);
}
const MASTER_LEVEL = 0.6;
const AMB_LEVEL = 1.6;

export const STINGS = {
  discovery: (c, o, t) => [587, 880, 1175, 1480].forEach((f, i) => fmVoice(c, o, t + i * 0.09, f, 0.8, 0.12, FM.bell)),
  deduction: (c, o, t) => { [293.7, 370, 440, 587.3].forEach((f) => padVoice(c, o, t, f, 1.4, 0.08, true)); fmVoice(c, o, t, 1175, 1.2, 0.12, FM.bell); },
  danger:    (c, o, t) => { drum(c, o, t, 'k', 0.9); [73.4, 77.8, 110, 116.5].forEach((f) => padVoice(c, o, t, f, 1.6, 0.1, true)); noiseHit(c, o, t, { type: 'lowpass', freq: 500, dur: 1.2, vel: 0.3 }); },
  checkpoint:(c, o, t) => SFX.checkpoint(c, o, t),
  // A choice that cannot be taken back: the first three notes of the motif.
  decision:  (c, o, t) => { [440, 587.3, 659.3].forEach((f, i) => fmVoice(c, o, t + i * 0.32, f, 0.9, 0.12, FM.bell)); padVoice(c, o, t, 146.8, 2.2, 0.08, true); padVoice(c, o, t, 220, 2.2, 0.06, true); },
  // Something just got worse (R3 scenario uses it ~20 times): low Eb-D semitone, no melody.
  tension:   (c, o, t) => { drum(c, o, t, 'k', 0.5); padVoice(c, o, t, 77.8, 1.6, 0.09, true); padVoice(c, o, t + 0.5, 73.4, 1.8, 0.09, true); noiseHit(c, o, t, { type: 'lowpass', freq: 400, dur: 0.9, vel: 0.12 }); },
  // Danger passes: the motif's falling tail, softly.
  relief:    (c, o, t) => { [659.3, 587.3, 523.3, 587.3].forEach((f, i) => fmVoice(c, o, t + i * 0.28, f, 0.8, 0.08, FM.ep)); padVoice(c, o, t, 146.8, 2.4, 0.06, false); padVoice(c, o, t, 370, 2.4, 0.04, false); },
};

// Alternative ids used by writers resolve here; unknown ids are ignored with a warning (never an error).
export const ALIASES = {
  music: { hk_lobby: 'hk_hotel', hong_kong: 'hk_city', moscow: 'transit', sheremetyevo: 'transit', laptop: 'opsec', thinking: 'opsec', pursuit: 'chase', nsa: 'facility', kunia: 'facility', ending: 'ending_escape', gameover: 'captured' },
  ambience: { lobby: 'hotel_lobby', mira: 'hotel_room', street: 'hk_street', office: 'office_hum', tunnel: 'office_hum', terminal: 'airport', plane: 'cabin', night: 'hawaii_night' },
};
function resolve(kind, id, table) {
  if (!id) return null;
  const r = table[id] ? id : table[ALIASES[kind][id]] ? ALIASES[kind][id] : null;
  if (!r && typeof console !== 'undefined') console.warn(`[sound] unknown ${kind} id "${id}"`);
  return r;
}

// ───────────────────────── mixer / controller ─────────────────────────
function loadPrefs() {
  const def = { master: 0.8, music: 0.7, sfx: 0.8, amb: 0.6, muted: false };
  try { return { ...def, ...JSON.parse(localStorage.getItem(STORE_KEY) || '{}') }; } catch { return def; }
}

class SoundController {
  constructor() {
    this.ctx = null; this.prefs = loadPrefs();
    this.want = { music: null, ambience: null };
    this.cur = { music: null, ambience: null };
    this.intensity = 0; this.timer = null; this.heartbeatNext = 0;
    this.sceneId = null; this.dir = {}; this.ambTimer = null; this.after = null;
    this.weight = 0; this.clockMs = null;
  }
  get supported() { return typeof window !== 'undefined' && !!(window.AudioContext || window.webkitAudioContext); }
  unlock() {
    if (!this.supported) return false;
    if (!this.ctx) {
      const AC = window.AudioContext || window.webkitAudioContext;
      this.ctx = new AC({ latencyHint: 'interactive' });
      this.build();
      this.timer = setInterval(() => this.tick(), TICK_MS);
      document.addEventListener('visibilitychange', () => {
        if (!this.ctx) return;
        if (document.hidden) this.ctx.suspend(); else this.ctx.resume();
      });
    }
    if (this.ctx.state === 'suspended') this.ctx.resume();
    this.sync();
    return true;
  }
  build() {
    const c = this.ctx;
    this.master = c.createGain();
    const comp = c.createDynamicsCompressor();
    comp.threshold.value = -14; comp.ratio.value = 4; comp.attack.value = 0.005; comp.release.value = 0.2;
    this.master.connect(comp).connect(c.destination);
    this.reverb = c.createConvolver(); this.reverb.buffer = impulse(c);
    const rvReturn = c.createGain(); rvReturn.gain.value = 0.35;
    this.reverb.connect(rvReturn);
    this.bus = {};
    this.fader = c.createGain(); this.fader.connect(this.master);
    for (const k of ['music', 'sfx', 'amb']) { this.bus[k] = c.createGain(); this.bus[k].connect(k === 'sfx' ? this.master : this.fader); }
    rvReturn.connect(this.fader);
    this.musicDuck = c.createGain(); this.musicDuck.connect(this.bus.music);
    const send = c.createGain(); send.gain.value = 0.5; this.musicDuck.connect(send).connect(this.reverb);
    this.ambSend = c.createGain(); this.ambSend.gain.value = 0.6; this.ambSend.connect(this.reverb);
    this.applyVolumes();
  }
  applyVolumes() {
    if (!this.ctx) return;
    const t = this.ctx.currentTime, p = this.prefs;
    this.master.gain.setTargetAtTime(p.muted ? 0 : p.master * MASTER_LEVEL, t, 0.05);
    // ambience ducks a little as heat rises so the music carries the tension
    this.bus.music.gain.setTargetAtTime(p.music, t, 0.05);
    this.bus.sfx.gain.setTargetAtTime(p.sfx, t, 0.05);
    this.bus.amb.gain.setTargetAtTime(p.amb * (1 - 0.35 * this.intensity), t, 0.3);
  }
  save() { try { localStorage.setItem(STORE_KEY, JSON.stringify(this.prefs)); } catch {} }
  setVolume(bus, v) { if (!(bus in this.prefs) || bus === 'muted') return; this.prefs[bus] = Math.max(0, Math.min(1, +v || 0)); this.save(); this.applyVolumes(); }
  mute(m = true) { this.prefs.muted = !!m; this.save(); this.applyVolumes(); }

  scene({ music, ambience, scene } = {}) {
    if (scene !== undefined && scene !== this.sceneId) {
      this.sceneId = scene; this.dir = SCENE_SOUND[scene] || {};
      clearTimeout(this.ambTimer); this.ambTimer = null;
      this.after = null;
    }
    if (music !== undefined) {
      this.want.music = music === 'none' || music === 'silence' || music === null ? null : music;
      if (this.want.music && this.dir.music) this.want.music = this.dir.music;
    }
    this.updateWeight();
    if (ambience !== undefined) {
      this.want.ambience = ambience === 'none' || ambience === null ? null : ambience;
      const dirAmb = this.dir.ambience;
      if (dirAmb && this.want.ambience) {
        if (Array.isArray(dirAmb)) this.runAmbienceSequence(dirAmb, this.sceneId);
        else this.want.ambience = dirAmb;
      }
    }
    this.sync();
  }
  runAmbienceSequence(seq, sceneId, i = 0) {
    const step = seq[i];
    if (Array.isArray(step)) {
      this.want.ambience = step[0];
      this.ambTimer = setTimeout(() => { if (this.sceneId === sceneId) { this.runAmbienceSequence(seq, sceneId, i + 1); this.sync(); } }, step[1] * 1000);
    } else this.want.ambience = step;
  }
  // R3: 'weight' = how far through a long stay (e.g. the 39 days) we are; adds layers, never tempo.
  clock(ms) { if (typeof ms === 'number') this.clockMs = ms; this.updateWeight(); }
  updateWeight() {
    const w = this.dir.weight;
    let v = 0;
    if (w && this.clockMs != null) {
      const a = Date.parse(w[0]), b = Date.parse(w[1]);
      v = 0.75 * Math.max(0, Math.min(1, (this.clockMs - a) / (b - a)));
    }
    if (v !== this.weight) { this.weight = v; if (this.ctx) this.cur.music?.applyIntensity(this.ctx.currentTime); }
  }
  layerLevel() { return Math.max(this.intensity, this.weight); }
  // R3: music and ambience follow the screen fade; SFX (e.g. the plane in the dark) stay audible.
  fade(dir, ms = 1200) {
    this.faded = dir === 'out';
    if (!this.ctx) return;
    const t = this.ctx.currentTime, g = this.fader.gain;
    g.cancelScheduledValues(t); g.setValueAtTime(Math.max(g.value, 0.0001), t);
    if (this.faded) g.exponentialRampToValueAtTime(0.0001, t + Math.max(0.1, ms / 1000));
    else g.exponentialRampToValueAtTime(1, t + 1.2);
  }
  getVolume(bus) { return bus in this.prefs ? this.prefs[bus] : 1; }
  music(id) { this.scene({ music: id }); }
  ambience(id) { this.scene({ ambience: id }); }
  sync() {
    if (!this.ctx) return;
    const t = this.ctx.currentTime + 0.05;
    // silence inside a climax scene becomes its build-up cue
    const m = this.want.music ? resolve('music', this.want.music, CUES) : (this.dir.hold || null);
    if ((this.cur.music?.id || null) !== m || (this.cur.music?.done && CUES[m]?.loop)) {
      this.cur.music?.stop(t);
      this.cur.music = m ? new MusicPlayback(this.ctx, this.musicDuck, m, t + 0.1, () => this.intensity, () => this.layerLevel()) : null;
    }
    const a = resolve('ambience', this.want.ambience, AMB_DEFS);
    if ((this.cur.ambience?.id || null) !== a) {
      this.cur.ambience?.stop(t);
      this.cur.ambience = a ? new AmbiencePlayback(this.ctx, this.bus.amb, a, t, this.ambSend) : null;
    }
  }
  heat(value, max = 100) {
    const i = Math.max(0, Math.min(1, max > 0 ? value / max : 0));
    this.intensity = i;
    if (!this.ctx) return;
    this.cur.music?.applyIntensity(this.ctx.currentTime);
    this.applyVolumes();
  }
  tick() {
    if (!this.ctx || this.ctx.state !== 'running') return;
    const until = this.ctx.currentTime + LOOKAHEAD;
    if (this.cur.music && !this.cur.music.done) this.cur.music.pump(until);
    // a one-shot (climax, game over) has finished scheduling: hand over to its quiet beat
    if (this.cur.music?.done && this.after && this.cur.music.next <= this.ctx.currentTime + 0.05) {
      const then = this.after; this.after = null;
      this.want.music = then; this.sync();
    }
    this.cur.ambience?.pump(until);
    // heartbeat when the net is closing in (>= 85% heat)
    if (this.intensity >= 0.85) {
      if (this.heartbeatNext < this.ctx.currentTime) this.heartbeatNext = this.ctx.currentTime + 0.05;
      while (this.heartbeatNext < until) {
        drum(this.ctx, this.bus.sfx, this.heartbeatNext, 'k', 0.35);
        drum(this.ctx, this.bus.sfx, this.heartbeatNext + 0.22, 'k', 0.22);
        this.heartbeatNext += 60 / (80 + 40 * (this.intensity - 0.85) / 0.15);
      }
    }
  }
  duck(t, depth = 0.35, hold = 1.2) {
    const g = this.musicDuck.gain;
    g.cancelScheduledValues(t); g.setValueAtTime(g.value, t);
    g.linearRampToValueAtTime(depth, t + 0.05); g.setValueAtTime(depth, t + hold); g.linearRampToValueAtTime(1, t + hold + 0.8);
  }
  sfx(id) {
    if (!this.ctx || !SFX[id]) return false;
    playSfx(this.ctx, this.bus.sfx, id, this.ctx.currentTime + 0.01);
    return true;
  }
  sting(id) {
    if (!this.ctx) return false;
    id = this.dir.stings?.[id] || id;
    const climax = CLIMAX_STINGS[id];
    if (climax) {
      // the moment: replaces the music, then the quiet beat
      this.want.music = climax.cue;
      const t = this.ctx.currentTime + 0.05;
      this.cur.music?.stop(t, 0.3);
      this.cur.music = new MusicPlayback(this.ctx, this.musicDuck, climax.cue, t + 0.05, () => 0);
      this.after = climax.then;
      return true;
    }
    if (!STINGS[id]) return false;
    const t = this.ctx.currentTime + 0.01;
    this.duck(t);
    STINGS[id](this.ctx, this.bus.music, t);
    return true;
  }
  ending(type) {
    const map = { captured: ['captured', 'none'], escaped: ['ending_escape', 'none'], neutral: ['transit', 'airport'] };
    const [m, a] = map[type] || map.neutral;
    this.intensity = 0; this.weight = 0;
    this.sceneId = null; this.dir = {}; this.after = null; clearTimeout(this.ambTimer);
    this.fade('in');
    if (type === 'captured') this.sting('danger');
    this.scene({ music: m, ambience: a });
  }
  state() {
    return {
      version: VERSION, supported: this.supported, unlocked: !!this.ctx, ctxState: this.ctx?.state || null,
      music: this.cur.music?.id || null, ambience: this.cur.ambience?.id || null, scene: this.sceneId,
      wanted: { ...this.want }, intensity: this.intensity, weight: +this.weight.toFixed(3), faded: !!this.faded,
      layer: layerForIntensity(this.layerLevel()), prefs: { ...this.prefs },
    };
  }
}

export const Sound = new SoundController();
export const CATALOG = {
  music: Object.keys(CUES), ambience: Object.keys(AMBIENCES),
  sfx: Object.keys(SFX), stings: [...Object.keys(STINGS), ...Object.keys(CLIMAX_STINGS)],
};

// Offline rendering (used by tools/render-previews and tests): returns an AudioBuffer.
export async function renderOffline(kind, id, seconds, { intensity = 0, sampleRate = 44100 } = {}) {
  const ctx = new OfflineAudioContext(2, Math.ceil(seconds * sampleRate), sampleRate);
  const master = ctx.createGain(); master.gain.value = 0.8 * MASTER_LEVEL;
  const comp = ctx.createDynamicsCompressor(); comp.threshold.value = -14; comp.ratio.value = 4;
  master.connect(comp).connect(ctx.destination);
  const rv = ctx.createConvolver(); rv.buffer = impulse(ctx);
  const rr = ctx.createGain(); rr.gain.value = 0.35; rv.connect(rr).connect(master);
  const send = ctx.createGain(); send.gain.value = 0.5; send.connect(rv);
  const bus = ctx.createGain(); bus.connect(master); bus.connect(send);
  if (kind === 'music') {
    const pb = new MusicPlayback(ctx, bus, id, 0, () => intensity);
    pb.pump(seconds);
  } else if (kind === 'ambience') {
    const pb = new AmbiencePlayback(ctx, bus, id, 0, send);
    pb.pump(seconds);
  } else if (kind === 'sfx') playSfx(ctx, bus, id, 0.05);
  else if (kind === 'sting') STINGS[id](ctx, bus, 0.05);
  return ctx.startRendering();
}
