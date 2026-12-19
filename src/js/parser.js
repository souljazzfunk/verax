// Free-text command interpreter.
// Default: local keyword matcher over the commands available right now.
// An LLM intent classifier can replace `interpret` later; it must still
// return one of the available { verb, target } pairs, never a new action.

const VERB_WORDS = {
  move:  { ja: ['移動', '行く', 'いく', '向かう', '出る', '戻る'], en: ['go', 'move', 'walk', 'head', 'leave', 'enter', 'travel'] },
  look:  { ja: ['調べ', 'しらべ', '見る', 'みる', '確認', '観察', 'チェック'], en: ['look', 'examine', 'inspect', 'check', 'search', 'read', 'x'] },
  talk:  { ja: ['話', 'はなす', '声をかけ'], en: ['talk', 'speak', 'chat'] },
  ask:   { ja: ['聞', 'きく', '尋ね', '質問'], en: ['ask', 'question'] },
  show:  { ja: ['見せ', 'みせ', '提示'], en: ['show', 'present'] },
  take:  { ja: ['取', 'とる', '拾', '持'], en: ['take', 'get', 'grab', 'pick'] },
  use:   { ja: ['使', 'つかう', '起動', '開く', '接続'], en: ['use', 'open', 'boot', 'connect', 'run'] },
  call:  { ja: ['連絡', '電話', 'メール', '呼'], en: ['call', 'phone', 'contact', 'email', 'message'] },
  think: { ja: ['考え', 'かんがえ', '推理', '整理'], en: ['think', 'consider', 'reflect'] },
};

export function normalize(s) {
  return s.normalize('NFKC').toLowerCase().replace(/[\s、。,.!?！？「」]/g, ' ').trim();
}

/**
 * @param {string} input
 * @param {Array<{verb, label, targets:[{id,label,aliases}]}>} commands
 * @param {Record<string,{ja,en}>} verbLabels
 * @returns {{verb:string, target:string} | null}
 */
export function interpret(input, commands, verbLabels = {}) {
  const text = normalize(input);
  if (!text) return null;
  const words = text.split(/\s+/);
  const has = (w) => {
    const n = normalize(w);
    if (!n) return false;
    // Latin words must match whole tokens; Japanese matches substrings.
    return /^[a-z0-9 ]+$/.test(n) ? (n.includes(' ') ? text.includes(n) : words.includes(n)) : text.includes(n);
  };

  let best = null;
  for (const cmd of commands) {
    const vw = [...(VERB_WORDS[cmd.verb]?.ja || []), ...(VERB_WORDS[cmd.verb]?.en || []),
      cmd.label?.ja, cmd.label?.en, verbLabels[cmd.verb]?.ja, verbLabels[cmd.verb]?.en].filter(Boolean);
    const verbHit = vw.some(has);
    for (const tg of cmd.targets) {
      const tw = [tg.label?.ja, tg.label?.en, ...(tg.aliases?.ja || []), ...(tg.aliases?.en || [])].filter(Boolean);
      const targetHit = tw.some(has);
      if (!targetHit) continue;
      const score = 2 + (verbHit ? 3 : 0) - (cmd.verb === 'look' ? 0 : 0.5);
      if (!best || score > best.score) best = { verb: cmd.verb, target: tg.id, score };
    }
    // A verb with a single target can be triggered by the verb alone ("think").
    if (verbHit && cmd.targets.length === 1 && (!best || best.score < 1.5)) {
      best = { verb: cmd.verb, target: cmd.targets[0].id, score: 1.5 };
    }
  }
  return best ? { verb: best.verb, target: best.target } : null;
}
