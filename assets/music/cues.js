// SNOW ESCAPE — music cue data (original compositions by 08 Sound Director)
// ID: SND-MUSIC-CUES  Version: 1.2.0 (R3: Mira 3F, new spots, fail arcs, 39-day loop)
//
// Pattern notation (one step = one 16th note):
//   NOTE:steps      e.g. "D5:4"  (note names C..B, # or b, octave)
//   A+B+C:steps     chord
//   r:steps         rest
//   NOTE!:steps     accent
//   [ ... ]*n       repeat group n times (not nested)
// Drum tokens: k kick, s snare, h hat, o open hat, x rim/tick, t tom, c crash
//
// layer 0 always plays, layer 1 joins at heat >= 34%, layer 2 at heat >= 67%.
// heatTempo: extra tempo at full heat (0.1 = +10%).
// Every track length must divide the cue length (checked by tests).

export const CUES = {
  // ── Main theme. The motif (A-D-E-F, falling back) returns in chase and ending.
  title: {
    name: { ja: 'スノー・エスケープ（メインテーマ）', en: 'Snow Escape (Main Theme)' },
    bpm: 96, loop: true, heatTempo: 0,
    tracks: [
      { inst: 'pad', layer: 0, vol: 0.30, p:
        'D3+F3+A3+D4:16 Bb2+D3+F3+Bb3:16 C3+E3+G3+C4:16 A2+C#3+E3+A3:16 D3+F3+A3+D4:16 Bb2+D3+F3+Bb3:16 G2+Bb2+D3+G3:16 A2+C#3+E3+A3:16' },
      { inst: 'bass', layer: 0, vol: 0.55, p:
        'D2:2 D2:2 D3:2 D2:2 r:2 D2:2 D3:2 C3:2 Bb1:2 Bb1:2 Bb2:2 Bb1:2 r:2 Bb1:2 Bb2:2 A2:2 ' +
        'C2:2 C2:2 C3:2 C2:2 r:2 C2:2 C3:2 E2:2 A1:2 A1:2 A2:2 A1:2 r:2 A1:2 C#3:2 E2:2 ' +
        'D2:2 D2:2 D3:2 D2:2 r:2 D2:2 D3:2 C3:2 Bb1:2 Bb1:2 Bb2:2 Bb1:2 r:2 Bb1:2 Bb2:2 A2:2 ' +
        'G1:2 G1:2 G2:2 G1:2 r:2 G1:2 G2:2 Bb2:2 A1:2 A1:2 A2:2 A1:2 r:2 A1:2 C#3:2 E2:2' },
      { inst: 'lead', layer: 0, vol: 0.32, p:
        'A4:4 D5:4 E5:2 F5:6 E5:2 D5:2 C5:4 D5:8 G4:4 C5:4 D5:2 E5:6 F5:2 E5:2 C#5:4 A4:8 ' +
        'A4:4 D5:4 E5:2 F5:4 G5:2 A5:6 G5:2 F5:4 D5:4 Bb5:4 A5:2 G5:2 F5:4 E5:4 C#5:4 E5:4 A5:8' },
      { inst: 'drums', layer: 1, vol: 0.5, p: '[k:4 s:4 k:2 k:2 s:4]*8' },
      { inst: 'drums', layer: 1, vol: 0.25, p: '[h:2]*64' },
      { inst: 'pulse', layer: 2, vol: 0.12, p:
        '[D5:1 A4:1 F4:1 A4:1]*4 [D5:1 Bb4:1 F4:1 Bb4:1]*4 [E5:1 C5:1 G4:1 C5:1]*4 [E5:1 C#5:1 A4:1 C#5:1]*4 ' +
        '[D5:1 A4:1 F4:1 A4:1]*4 [D5:1 Bb4:1 F4:1 Bb4:1]*4 [D5:1 Bb4:1 G4:1 Bb4:1]*4 [E5:1 C#5:1 A4:1 C#5:1]*4' },
    ],
  },

  // ── Hawaii, spring 2013. Warm, lydian, but something hollow underneath.
  hawaii: {
    name: { ja: 'ワイパフの午後', en: 'Afternoon in Waipahu' },
    bpm: 84, loop: true, heatTempo: 0.05,
    tracks: [
      { inst: 'pad', layer: 0, vol: 0.22, p: 'F3+A3+C4+E4:16 G3+B3+D4+E4:16 E3+G3+B3+D4:16 A2+E3+B3+C4:16' },
      { inst: 'bell', layer: 0, vol: 0.20, p:
        'F4:2 C5:2 E5:2 A5:2 G5:2 E5:2 C5:2 A4:2 G4:2 D5:2 E5:2 B5:2 A5:2 E5:2 D5:2 B4:2 ' +
        'E4:2 B4:2 D5:2 G5:2 E5:2 D5:2 B4:2 G4:2 A3:2 E4:2 B4:2 C5:2 E5:2 C5:2 B4:2 E4:2' },
      { inst: 'bass', layer: 0, vol: 0.45, p: 'F2:6 C3:2 F2:8 G2:6 D3:2 G2:8 E2:6 B2:2 E2:8 A1:6 E2:2 A2:8' },
      { inst: 'drums', layer: 1, vol: 0.35, p: '[r:4 x:4 r:4 x:4]*4' },
      { inst: 'string', layer: 2, vol: 0.14, p: 'B4+C5:32 B4+C5+F5:32' },
    ],
  },

  // ── NSA regional facility / office. Fluorescent, procedural, watched.
  facility: {
    name: { ja: 'トンネルの中', en: 'Inside the Tunnel' },
    bpm: 72, loop: true, heatTempo: 0.08,
    tracks: [
      { inst: 'pad', layer: 0, vol: 0.22, p: 'C3+G3+Db4:32 C3+G3+D4+Eb4:32' },
      { inst: 'bass', layer: 0, vol: 0.35, p: 'C2:32 C2:16 Db2:16' },
      { inst: 'bell', layer: 0, vol: 0.16, p: 'r:8 G5:4 r:4 r:12 Ab5:4 r:8 F5:4 r:4 Eb5:8 r:8' },
      { inst: 'drums', layer: 0, vol: 0.22, p: '[x:4]*16' },
      { inst: 'drums', layer: 1, vol: 0.45, p: '[k:16]*4' },
      { inst: 'drums', layer: 2, vol: 0.22, p: '[h:2]*32' },
      { inst: 'pulse', layer: 2, vol: 0.08, p: '[C5:1 G4:1 Db5:1 G4:1]*16' },
    ],
  },

  // ── Laptop / OPSEC / thinking. Steady, focused, never tells you the answer.
  opsec: {
    name: { ja: 'エアギャップ', en: 'Air Gap' },
    bpm: 112, loop: true, heatTempo: 0.08,
    tracks: [
      { inst: 'pulse', layer: 0, vol: 0.13, p: '[A4:1 C5:1 E5:1 C5:1]*4 [A4:1 C5:1 F5:1 C5:1]*4 [G4:1 B4:1 D5:1 B4:1]*4 [G4:1 B4:1 E5:1 B4:1]*4' },
      { inst: 'bass', layer: 0, vol: 0.45, p: '[A2:2]*8 [F2:2]*8 [G2:2]*8 [E2:2]*8' },
      { inst: 'pad', layer: 1, vol: 0.18, p: 'A3+C4+E4:16 F3+A3+C4:16 G3+B3+D4:16 E3+G3+B3:16' },
      { inst: 'drums', layer: 1, vol: 0.4, p: '[k:4 x:4 k:2 k:2 x:4]*4' },
      { inst: 'drums', layer: 2, vol: 0.22, p: '[h:1 h:1 o:2]*16' },
      { inst: 'lead', layer: 2, vol: 0.16, p: 'E5:12 r:4 F5:12 r:4 D5:12 r:4 B4:8 E5:8' },
    ],
  },

  // ── Hong Kong hotel room. Towels under the door, pillows against the wall.
  hk_hotel: {
    name: { ja: '1014号室', en: 'Room 1014' },
    bpm: 76, loop: true, heatTempo: 0.06,
    tracks: [
      { inst: 'ep', layer: 0, vol: 0.30, p:
        'E3+B3+D4+F#4:8 r:4 G4:2 F#4:2 C3+G3+B3+E4:8 r:4 D4:2 E4:2 A2+G3+B3+C4:8 r:4 E4:4 B2+A3+D#4+F#4:12 r:4' },
      { inst: 'drums', layer: 0, vol: 0.18, p: '[x:4]*16' },
      { inst: 'bass', layer: 1, vol: 0.40, p: 'E2:16 C2:16 A1:16 B1:16' },
      { inst: 'drums', layer: 2, vol: 0.5, p: '[k:1 r:2 k:1 r:12]*4' },
      { inst: 'string', layer: 2, vol: 0.12, p: 'B4+C5:64' },
    ],
  },

  // ── Hong Kong streets: moving between safe flats, crowds, neon, humidity.
  hk_city: {
    name: { ja: '九龍の雑踏', en: 'Kowloon Crowds' },
    bpm: 100, loop: true, heatTempo: 0.1,
    tracks: [
      { inst: 'bass', layer: 0, vol: 0.50, p:
        'G2:2 r:1 G2:1 Bb2:2 G2:2 r:2 F2:2 G2:2 D3:2 Eb2:2 r:1 Eb2:1 G2:2 Eb2:2 r:2 D2:2 Eb2:2 Bb2:2 ' +
        'C2:2 r:1 C2:1 Eb2:2 C2:2 r:2 Bb1:2 C2:2 G2:2 D2:2 r:1 D2:1 F#2:2 D2:2 r:2 C3:2 D3:2 A2:2' },
      { inst: 'lead', layer: 0, vol: 0.26, p:
        'D5:3 F5:3 G5:2 F5:2 D5:2 C5:4 Bb4:3 C5:3 D5:2 G5:6 r:2 F5:3 D5:3 C5:2 Bb4:2 C5:2 G4:4 A4:6 C5:2 D5:8' },
      { inst: 'drums', layer: 1, vol: 0.45, p: '[k:3 k:1 s:4 k:2 k:2 s:4]*4' },
      { inst: 'drums', layer: 1, vol: 0.22, p: '[h:2]*32' },
      { inst: 'pad', layer: 2, vol: 0.16, p: 'G3+Bb3+D4+F4:16 Eb3+G3+Bb3+D4:16 C3+Eb3+G3+Bb3:16 D3+G3+A3+C4:16' },
    ],
  },

  // ── Pursuit. The main motif, running.
  chase: {
    name: { ja: '追跡', en: 'Pursuit' },
    bpm: 150, loop: true, heatTempo: 0.12,
    tracks: [
      { inst: 'bass', layer: 0, vol: 0.45, p: '[D2:1 D3:1]*8 [Bb1:1 Bb2:1]*8 [C2:1 C3:1]*8 [A1:1 A2:1]*8' },
      { inst: 'lead', layer: 0, vol: 0.28, p:
        'A4:2 D5:2 E5:2 F5:4 E5:2 D5:2 A4:2 Bb4:2 D5:2 F5:2 Bb5:4 A5:2 F5:2 D5:2 ' +
        'C5:2 E5:2 G5:2 C6:4 Bb5:2 G5:2 E5:2 C#5:4 E5:4 A5:4 G5:2 E5:2' },
      { inst: 'drums', layer: 0, vol: 0.5, p: '[k:2 h:2 s:2 h:2 k:2 k:2 s:2 h:2]*4' },
      { inst: 'pad', layer: 1, vol: 0.18, p: 'D3+F3+A3:16 Bb2+D3+F3:16 C3+E3+G3:16 A2+C#3+E3:16' },
      { inst: 'pulse', layer: 2, vol: 0.10, p: '[D6:1 A5:1]*8 [D6:1 Bb5:1]*8 [E6:1 C6:1]*8 [E6:1 C#6:1]*8' },
      { inst: 'drums', layer: 2, vol: 0.3, p: 'r:56 [s:1]*8' },
    ],
  },

  // ── Sheremetyevo transit zone: 39 days between countries.
  transit: {
    name: { ja: 'トランジット・ゾーン', en: 'Transit Zone' },
    bpm: 58, loop: true, heatTempo: 0.05,
    tracks: [
      { inst: 'pad', layer: 0, vol: 0.26, p: 'C3+G3+D4+Eb4:16 Ab2+Eb3+G3+C4:16 F2+Ab3+C4+G4:16 G2+F3+C4+D4:16' },
      { inst: 'bell', layer: 0, vol: 0.18, p: 'r:4 G5:8 r:4 r:8 Eb5:4 D5:4 C5:12 r:4 r:4 D5:4 G4:8' },
      { inst: 'bass', layer: 1, vol: 0.38, p: 'C2:16 Ab1:16 F1:16 G1:16' },
      { inst: 'drums', layer: 2, vol: 0.45, p: '[k:1 r:1 k:1 r:13]*4' },
    ],
  },

  // ── Ending: the motif in major. Not triumph, relief.
  ending_escape: {
    name: { ja: '国境の向こう', en: 'Beyond the Border' },
    bpm: 88, loop: true, heatTempo: 0,
    tracks: [
      { inst: 'pad', layer: 0, vol: 0.26, p:
        'D3+F#3+A3:16 B2+D3+F#3:16 G2+B2+D3:16 A2+C#3+E3:16 D3+F#3+A3:16 F#2+A2+C#3:16 G2+B2+D3:16 A2+C#3+E3+G3:8 D3+F#3+A3:8' },
      { inst: 'bass', layer: 0, vol: 0.40, p: 'D2:8 D2:8 B1:8 B1:8 G1:8 G1:8 A1:8 A1:8 D2:8 D2:8 F#1:8 F#1:8 G1:8 G1:8 A1:8 D2:8' },
      { inst: 'lead', layer: 0, vol: 0.30, p:
        'A4:4 D5:4 E5:2 F#5:6 E5:2 D5:2 B4:4 D5:8 G4:4 B4:4 D5:2 E5:6 F#5:2 E5:2 C#5:4 A4:8 ' +
        'A4:4 D5:4 E5:2 F#5:4 G5:2 A5:6 G5:2 F#5:4 C#5:4 B5:4 A5:2 G5:2 F#5:4 E5:4 E5:4 F#5:4 D5:8' },
      { inst: 'bell', layer: 0, vol: 0.10, p: '[r:6 A5:2]*16' },
      { inst: 'drums', layer: 0, vol: 0.3, p: '[k:8 x:8]*8' },
    ],
  },

  // ── Game over (one-shot).
  captured: {
    name: { ja: '拘束', en: 'Detained' },
    bpm: 80, loop: false, heatTempo: 0,
    tracks: [
      { inst: 'lead', layer: 0, vol: 0.30, p: 'A4:2 G#4:2 F4:2 D4:10 r:16' },
      { inst: 'pad', layer: 0, vol: 0.28, p: 'r:8 D3+F3+G#3+B3:24' },
      { inst: 'bass', layer: 0, vol: 0.5, p: 'r:8 D1:24' },
      { inst: 'drums', layer: 0, vol: 0.6, p: 'r:8 k:24' },
    ],
  },

  // ═════ R2: the four climaxes. All four state the main motif (A-D-E-F / E-D-C-D),
  // each in its own key, so they read as one arc: build-up -> moment -> quiet beat.

  // ── Climax 1 build-up: the last night in Waipahu (bgm 'hawaii_last_night').
  hawaii_last_night: {
    name: { ja: 'ワイパフ最後の夜', en: 'Last Night in Waipahu' },
    bpm: 76, loop: true, heatTempo: 0.05,
    tracks: [
      { inst: 'pad', layer: 0, vol: 0.20, p: 'F3+A3+C4:16 D3+F3+A3:16 Bb2+D3+F3:16 C3+E3+G3:16' },
      { inst: 'ep', layer: 0, vol: 0.26, p: 'r:8 A4:4 D5:4 r:8 E5:4 F5:4 r:8 E5:4 D5:4 r:8 C5:4 D5:4' },
      { inst: 'bass', layer: 0, vol: 0.32, p: '[F2:4]*4 [D2:4]*4 [Bb1:4]*4 [C2:4]*4' },
      { inst: 'drums', layer: 1, vol: 0.22, p: '[x:4]*16' },
      { inst: 'string', layer: 2, vol: 0.10, p: 'A4+D5:32 G4+C5:32' },
    ],
  },
  // ── Climax 1 moment: through the gate at Honolulu. Bittersweet, lands on F major.
  climax_hawaii: {
    name: { ja: '山場1・出発', en: 'Climax 1: Departure' },
    bpm: 72, loop: false, heatTempo: 0,
    tracks: [
      { inst: 'pad', layer: 0, vol: 0.28, p: 'Bb2+D3+F3+A3:16 C3+E3+G3+Bb3:16 F2+A2+C3+F3+A3:16' },
      { inst: 'lead', layer: 0, vol: 0.30, p: 'A4:4 D5:4 E5:4 F5:4 E5:4 D5:4 C5:4 D5:4 C5:8 r:8' },
      { inst: 'bass', layer: 0, vol: 0.40, p: 'Bb1:16 C2:16 F1:16' },
      { inst: 'bell', layer: 0, vol: 0.16, p: 'r:32 F5:4 A5:4 C6:8' },
    ],
  },
  // ── Climax 2 moment: the camera rolls and he says his name. Full motif, Picardy third.
  climax_reveal: {
    name: { ja: '山場2・名乗り出', en: 'Climax 2: The Name' },
    bpm: 84, loop: false, heatTempo: 0,
    tracks: [
      { inst: 'drums', layer: 0, vol: 0.45, p: 'c:16 r:16 r:16 k:4 k:4 k:4 c:4' },
      { inst: 'pad', layer: 0, vol: 0.30, p: 'D3+F3+A3+D4:16 Bb2+D3+F3+Bb3:16 G2+Bb2+D3+G3:16 A2+D3+F#3+A3:16' },
      { inst: 'bass', layer: 0, vol: 0.45, p: 'D2:8 D2:8 Bb1:8 Bb1:8 G1:8 G1:8 D2:16' },
      { inst: 'lead', layer: 0, vol: 0.32, p: 'A4:4 D5:4 E5:4 F5:4 E5:4 D5:4 C5:4 D5:4 Bb5:4 A5:4 G5:4 F5:4 F#5:16' },
      { inst: 'string', layer: 0, vol: 0.14, p: 'D4+A4:32 D4+G4:16 D4+F#4+A4:16' },
    ],
  },
  // ── Climax 3 moment: the exit counter at HKG. Motif a step higher (E minor), stamps, open fifth.
  climax_counter: {
    name: { ja: '山場3・出国審査', en: 'Climax 3: The Counter' },
    bpm: 96, loop: false, heatTempo: 0,
    tracks: [
      { inst: 'drums', layer: 0, vol: 0.40, p: '[k:8 x:4 x:4]*3 c:16' },
      { inst: 'pad', layer: 0, vol: 0.26, p: 'E3+G3+B3:16 C3+E3+G3:16 D3+F#3+A3:16 E3+B3+E4:16' },
      { inst: 'bass', layer: 0, vol: 0.42, p: '[E2:2]*8 [C2:2]*8 [D2:2]*8 E1:16' },
      { inst: 'lead', layer: 0, vol: 0.30, p: 'B4:4 E5:4 F#5:4 G5:4 F#5:4 E5:4 D5:4 E5:4 B5:8 A5:4 G5:4 B5:16' },
    ],
  },
  // ── Climax 4 moment: refusing the offer in the Moscow lounge. Cold C minor, bells, no drums but one.
  climax_lounge: {
    name: { ja: '山場4・ラウンジ', en: 'Climax 4: The Lounge' },
    bpm: 60, loop: false, heatTempo: 0,
    tracks: [
      { inst: 'pad', layer: 0, vol: 0.28, p: 'C3+G3+Eb4:16 Ab2+Eb3+C4:16 C3+G3+D4+Eb4:16' },
      { inst: 'bell', layer: 0, vol: 0.24, p: 'G4:4 C5:4 D5:4 Eb5:4 D5:4 C5:4 Bb4:4 C5:4 r:16' },
      { inst: 'bass', layer: 0, vol: 0.38, p: 'C2:16 Ab1:16 C2:16' },
      { inst: 'drums', layer: 0, vol: 0.45, p: 'k:16 r:32' },
    ],
  },
  // ── Quiet beat after each climax: the falling half of the motif, very soft. Loops until the next scene.
  afterglow: {
    name: { ja: '余韻', en: 'Afterglow' },
    bpm: 60, loop: true, heatTempo: 0,
    tracks: [
      { inst: 'pad', layer: 0, vol: 0.14, p: 'D3+A3+E4:32 Bb2+F3+D4:32' },
      { inst: 'bell', layer: 0, vol: 0.10, p: 'r:16 E5:4 D5:4 C5:4 D5:4 r:32' },
    ],
  },
  // ── Build-up under the 'silence' before a climax: a held D, a clock. Barely there on purpose.
  hold: {
    name: { ja: '溜め', en: 'Hold' },
    bpm: 60, loop: true, heatTempo: 0.15,
    tracks: [
      { inst: 'string', layer: 0, vol: 0.07, p: 'D3+A3:64' },
      { inst: 'bass', layer: 0, vol: 0.16, p: 'D1:64' },
      { inst: 'drums', layer: 0, vol: 0.10, p: '[x:4]*16' },
      { inst: 'drums', layer: 1, vol: 0.25, p: '[k:1 r:2 k:1 r:12]*4' },
    ],
  },
  // ═════ R3
  // ── Mira 3rd floor: hotel mall / restaurant. Public, polite, a lounge EP that pretends nothing is wrong.
  mira_mall: {
    name: { ja: 'ミラの3階', en: 'The Mira, 3rd Floor' },
    bpm: 92, loop: true, heatTempo: 0.05,
    tracks: [
      { inst: 'ep', layer: 0, vol: 0.24, p: 'F3+A3+C4+E4:8 r:4 G4:4 D3+F3+A3+C4:8 r:4 A4:4 G3+Bb3+D4+F4:8 r:4 E4:4 C3+E3+G3+Bb3:8 r:8' },
      { inst: 'bass', layer: 0, vol: 0.34, p: 'F2:4 r:2 C3:2 F2:4 A2:4 D2:4 r:2 A2:2 D2:4 F2:4 G2:4 r:2 D3:2 G2:4 Bb2:4 C2:4 r:2 G2:2 C3:4 E2:4' },
      { inst: 'drums', layer: 0, vol: 0.16, p: '[x:4 h:2 h:2]*8' },
      { inst: 'bell', layer: 1, vol: 0.10, p: 'r:12 C6:4 r:12 A5:4 r:12 D6:4 r:16' },
      { inst: 'string', layer: 2, vol: 0.08, p: 'B4+C5:64' },
    ],
  },
  // ── p03_car: 3/12 night, alone in the Kunia parking lot after the decision. Held breath, the motif's first two notes.
  night_drive: {
    name: { ja: '駐車場の夜', en: 'Parking Lot, Night' },
    bpm: 66, loop: true, heatTempo: 0.05,
    tracks: [
      { inst: 'pad', layer: 0, vol: 0.16, p: 'D3+A3+C4:32 Bb2+F3+A3:32' },
      { inst: 'ep', layer: 0, vol: 0.18, p: 'r:16 A4:4 D5:12 r:16 A4:4 C5:12' },
      { inst: 'bass', layer: 1, vol: 0.24, p: 'D2:32 Bb1:32' },
    ],
  },
  // ── Sheremetyevo, 39 days. 128-step loop (~33 s), no melody to tire of; weight (days passed) adds layers, never tempo.
  transit_days: {
    name: { ja: '39日間', en: 'Thirty-Nine Days' },
    bpm: 58, loop: true, heatTempo: 0,
    tracks: [
      { inst: 'pad', layer: 0, vol: 0.20, p: 'C3+G3+Eb4:32 Ab2+Eb3+C4:32 F2+C3+Ab3:32 G2+D3+Bb3:32' },
      { inst: 'drums', layer: 0, vol: 0.10, p: '[x:8]*16' },
      { inst: 'bell', layer: 0, vol: 0.08, p: 'r:24 G5:8 r:56 Eb5:8 r:32' },
      { inst: 'bass', layer: 1, vol: 0.30, p: 'C2:32 Ab1:32 F1:32 G1:32' },
      { inst: 'string', layer: 1, vol: 0.06, p: 'G4:64 F4:32 D4:32' },
      { inst: 'string', layer: 2, vol: 0.07, p: 'B3+C4:64 Db4+C4:64' },
      { inst: 'drums', layer: 2, vol: 0.30, p: '[k:32]*4' },
    ],
  },
  // ── Fail arcs (fa_*): "closing in". One cue per mood; they share a falling semitone (Eb-D) so failure has its own sign.
  fail_villain: {   // a deal is on the table: seductive, wrong
    name: { ja: '取引', en: 'The Offer' },
    bpm: 70, loop: true, heatTempo: 0.1,
    tracks: [
      { inst: 'ep', layer: 0, vol: 0.24, p: 'C3+Eb3+G3+B3:16 Ab2+C3+Eb3+G3:16 F2+Ab2+C3+Eb3:16 G2+B2+D3+F3:16' },
      { inst: 'bell', layer: 0, vol: 0.10, p: 'r:8 Eb5:4 D5:4 r:24 Eb5:4 D5:4 r:16' },
      { inst: 'bass', layer: 0, vol: 0.30, p: 'C2:16 Ab1:16 F1:16 G1:16' },
      { inst: 'drums', layer: 1, vol: 0.20, p: '[x:4]*16' },
    ],
  },
  fail_traced: {    // traced / buried: the signal found you, or the story died
    name: { ja: '逆探知', en: 'Traced' },
    bpm: 84, loop: true, heatTempo: 0.12,
    tracks: [
      { inst: 'pulse', layer: 0, vol: 0.08, p: '[D5:1 r:3]*16' },
      { inst: 'pad', layer: 0, vol: 0.18, p: 'D3+A3+Eb4:32 D3+G3+Eb4:32' },
      { inst: 'bass', layer: 0, vol: 0.30, p: '[D2:4]*8 [Eb2:4]*8' },
      { inst: 'drums', layer: 1, vol: 0.30, p: '[k:8 x:8]*4' },
    ],
  },
  fail_arrested: {  // arrested / extradited: footsteps, doors, no way out
    name: { ja: '包囲', en: 'Closing In' },
    bpm: 96, loop: true, heatTempo: 0.12,
    tracks: [
      { inst: 'drums', layer: 0, vol: 0.40, p: '[k:4 r:4 k:2 k:2 r:4]*4' },
      { inst: 'bass', layer: 0, vol: 0.40, p: '[D2:2 r:2]*8 [Eb2:2 r:2]*8' },
      { inst: 'string', layer: 0, vol: 0.10, p: 'D4+Eb4:64' },
      { inst: 'pad', layer: 1, vol: 0.16, p: 'D3+F3+Ab3:32 Eb3+Gb3+A3:32' },
    ],
  },
  fail_endangered: { // someone else pays: grief, not chase
    name: { ja: '巻き添え', en: 'Collateral' },
    bpm: 56, loop: true, heatTempo: 0.05,
    tracks: [
      { inst: 'pad', layer: 0, vol: 0.22, p: 'D3+F3+A3:32 Bb2+D3+G3:32' },
      { inst: 'ep', layer: 0, vol: 0.20, p: 'r:8 F4:8 Eb4:8 D4:8 r:8 D4:8 C4:8 D4:8' },
      { inst: 'bass', layer: 0, vol: 0.24, p: 'D2:32 G1:32' },
    ],
  },
  // ── Same, colder (Moscow): a held C.
  hold_cold: {
    name: { ja: '溜め（寒）', en: 'Hold (cold)' },
    bpm: 56, loop: true, heatTempo: 0.15,
    tracks: [
      { inst: 'string', layer: 0, vol: 0.07, p: 'C3+G3:64' },
      { inst: 'bell', layer: 0, vol: 0.06, p: 'r:48 G5:16' },
      { inst: 'drums', layer: 0, vol: 0.09, p: '[x:4]*16' },
    ],
  },
};

// Which ambience suits which place (the scenario may override per scene).
export const AMBIENCES = {
  hawaii_night: { ja: 'ハワイの夜（虫の声・風）', en: 'Hawaii night (insects, wind)' },
  office_hum:   { ja: '施設（換気・蛍光灯）', en: 'Facility (ventilation, fluorescent hum)' },
  hotel_room:   { ja: 'ホテルの部屋（空調・遠い車道）', en: 'Hotel room (AC, distant traffic)' },
  hk_street:    { ja: '香港の街路（車・群衆・横断歩道）', en: 'HK street (traffic, crowd, crossing signal)' },
  airport:      { ja: '空港ターミナル（反響・チャイム）', en: 'Airport terminal (reverb hall, chimes)' },
  hotel_lobby:  { ja: 'ホテルのロビー（ざわめき・エレベーター）', en: 'Hotel lobby (murmur, lift chime)' },
  cabin:        { ja: '機内（エンジン・ベルト着用サイン）', en: 'Aircraft cabin (engines, seatbelt chime)' },
  rain:         { ja: '雨', en: 'Rain' },
  // R2
  hk_flat:          { ja: '香港の隠れ家（冷蔵庫・隣のテレビ・遠い電車）', en: 'HK safe flat (fridge, neighbour TV, distant train)' },
  hk_flat_rain:     { ja: '隠れ家・雨の窓（6/10〜16）', en: 'Safe flat, rain on the windows (Jun 10-16)' },
  night_car:        { ja: '夜の車内（エンジン・ワイパー・ウインカー）', en: 'Night car (engine, wipers, indicator)' },
  hk_street_rain:   { ja: '雨の九龍', en: 'Kowloon in the rain' },
  ssp_street:       { ja: '深水埗の通り（屋台・ミニバス・信号）', en: 'Sham Shui Po street (stalls, minibus, crossing)' },
  mira_service:     { ja: 'ミラ・従業員通路（厨房・業務用エレベーター）', en: 'Mira service corridor (kitchen, service lift)' },
  comms_mall:       { ja: 'ショッピングモール（空調・噴水・人波）', en: 'Shopping mall (HVAC, fountain, crowd)' },
  comms_residential:{ ja: '住宅街の夜（室外機・虫）', en: 'Residential street at night (AC units, insects)' },
  comms_beach:      { ja: '夜の海岸（波・風）', en: 'Beach at night (surf, wind)' },
  comms_library:    { ja: '図書館（静寂・時計・ページ）', en: 'Library (quiet, clock, pages)' },
  counter_hkg:      { ja: '香港空港・出国審査（スタンプ・3音チャイム）', en: 'HKG departure control (stamps, 3-tone chime)' },
  counter_svo:      { ja: 'シェレメチェボ・入国審査（同じ構図・低い2音チャイム）', en: 'SVO passport control (same layout, low 2-tone chime)' },
  comms_univ:       { ja: '大学キャンパス（夜の中庭・噴水・自転車）', en: 'University campus (night quad, fountain, bikes)' },
  comms_hotel:      { ja: 'ワイキキのホテルロビー（ざわめき・ピアノの遠音・チャイム）', en: 'Waikiki hotel lobby (murmur, lift chime)' },
  comms_harbor:     { ja: '港（波止場・ロープのきしみ・汽笛）', en: 'Harbor (pier, creaking ropes, ship horn)' },
  comms_airport:    { ja: '空港の駐車場（ジェット・シャトルバス）', en: 'Airport lot (jets, shuttle bus)' },
  comms_roof:       { ja: '屋上（風・空調機・遠い街）', en: 'Rooftop (wind, condensers, distant city)' },
  comms_town:       { ja: '田舎町（虫・犬・遠い車）', en: 'Country town (insects, dog, distant car)' },
  svo_lounge:       { ja: 'シェレメチェボのラウンジ（カップ・遠いジェット）', en: 'SVO lounge (cups, distant jets)' },
};

// R2: per-scene sound direction, keyed by scenario scene id (the game passes scene: id).
// ambience: overrides the scene's ambience. A list plays each [id, seconds] in turn, then the last id.
// hold:     the cue that plays when the scenario asks for silence in this scene (the build-up).
// stings:   remaps a generic sting id to a climax in this scene.
export const SCENE_SOUND = {
  h_spot_mall: { ambience: 'comms_mall' },
  h_spot_res: { ambience: 'comms_residential' },
  h_spot_beach: { ambience: 'comms_beach' },
  h_spot_lib: { ambience: 'comms_library' },
  h_spot_univ: { ambience: 'comms_univ' },
  h_spot_hotel: { ambience: 'comms_hotel' },
  h_spot_harbor: { ambience: 'comms_harbor' },
  h_spot_airport: { ambience: 'comms_airport' },
  h_spot_roof: { ambience: 'comms_roof' },
  h_spot_other: { ambience: 'comms_town' },
  h_spot_town: { ambience: 'comms_town' },
  p03_car: { music: 'night_drive', ambience: 'night_car' },
  c2_02_alligator: { music: 'mira_mall' },                 // R3-20: leaving 1014 changes the music
  // 39 days: weight rises with the in-game date (0 on 6/24 to 0.75 on 7/31). Layers only, tempo stays.
  c4_03_seat: { music: 'transit_days', weight: ['2013-06-24', '2013-07-31'] },
  c4_04_nowhere: { music: 'transit_days', weight: ['2013-06-24', '2013-07-31'] },
  c4_05_morales: { music: 'transit_days', weight: ['2013-06-24', '2013-07-31'] },
  c4_06_meeting: { music: 'transit_days', weight: ['2013-06-24', '2013-07-31'] },
  c4_06b_holder: { music: 'transit_days', weight: ['2013-06-24', '2013-07-31'] },
  fa_villain_hi: { hold: 'fail_villain' }, fa_villain_hk: { hold: 'fail_villain' }, fa_villain_ru: { hold: 'fail_villain' },
  fa_traced_hi: { hold: 'fail_traced' }, fa_traced_hk: { hold: 'fail_traced' }, fa_buried_hi: { hold: 'fail_traced' },
  fa_arrested_hi: { hold: 'fail_arrested' }, fa_arrested_hk: { hold: 'fail_arrested' }, fa_arrested_ru: { hold: 'fail_arrested' },
  fa_extradited_hi: { hold: 'fail_arrested' }, fa_extradited_hk: { hold: 'fail_arrested' },
  fa_endangered_hi: { hold: 'fail_endangered' }, fa_endangered_hk: { hold: 'fail_endangered' },
  h_airport: { hold: 'hold', stings: { relief: 'climax_hawaii' } },
  p02_desk: {},
  c2_07_reveal: { hold: 'hold', stings: { decision: 'climax_reveal' } },
  c2_08_escape: { ambience: 'mira_service' },
  c3_01_lawyer: { ambience: 'hk_street_rain' },
  c3_02_laichikok: { ambience: [['night_car', 28], 'hk_flat_rain'] },
  c3_03_fight: { ambience: 'hk_flat_rain' },
  c3_04_shamshuipo: { ambience: [['ssp_street', 35], 'hk_flat'] },
  c3_05_paperwork: { ambience: 'hk_flat' },
  c3_06_thirty: { ambience: 'hk_flat' },
  c3_07_airport: { ambience: 'counter_hkg', hold: 'hold', stings: { relief: 'climax_counter' } },
  c4_01_transfer: { ambience: 'counter_svo', hold: 'hold' },
  c4_02_suits: { ambience: 'svo_lounge', hold: 'hold_cold', stings: { decision: 'climax_lounge' } },
};

// Stings that play a whole cue, then hand over to another cue (the quiet beat).
export const CLIMAX_STINGS = {
  climax_hawaii: { cue: 'climax_hawaii', then: 'afterglow' },
  climax_reveal: { cue: 'climax_reveal', then: 'afterglow' },
  climax_counter: { cue: 'climax_counter', then: 'afterglow' },
  climax_lounge: { cue: 'climax_lounge', then: 'afterglow' },
};
