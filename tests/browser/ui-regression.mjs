// Browser regressions for blind playtest 01 (F2, F6, F8, F11).
// Needs Chrome and playwright-core: CHROME=/path/to/chrome node tests/browser/ui-regression.mjs
// Serves src/ through file:// using the single-file build, so run `npm run build` first.
import { chromium } from 'playwright-core';
import assert from 'node:assert/strict';

const page_url = new URL('../../dist/index.html', import.meta.url).href;
const browser = await chromium.launch({ executablePath: process.env.CHROME || '/usr/bin/google-chrome', args: ['--no-sandbox'] });
const p = await browser.newPage({ viewport: { width: 1280, height: 800 } });
const errors = [];
p.on('pageerror', e => errors.push(e.message));
await p.goto(page_url + '?lang=en');
await p.evaluate(() => { localStorage.clear();
  localStorage.setItem('snow-escape:slot:1', JSON.stringify({ savedAt: Date.now(), meta: { location: { ja: 'ネタバレ', en: 'SPOILER PLACE' }, clock: 0, tz: 'UTC', heat: 9, build: 'old' }, state: {} })); });
await p.reload();
// Sonnet run 2 #1: a save from another build is not offered as Continue and does not show its place.
{ const first = await p.$eval('.se-title__box .se-btn', el => el.textContent);
  assert.match(first, /New game/, 'New game is the first option: ' + first);
  await p.click('.se-title .se-btn:has-text("Load")'); await p.waitForSelector('#overlay');
  const txt = await p.$eval('#overlay', el => el.textContent);
  assert.ok(!txt.includes('SPOILER PLACE') && /earlier version/.test(txt), 'stale slot hidden: ' + txt.slice(0, 200));
  await p.click('#overlay .se-btn:has-text("Clear old-version saves")'); await p.waitForTimeout(200);
  assert.equal(await p.evaluate(() => localStorage.getItem('snow-escape:slot:1')), null);
  await p.keyboard.press('Escape'); await p.waitForTimeout(200); }
await p.click('.se-title .se-btn:has-text("New game")');
// The last menu button is always a group (Think/Move) that opens a list (R2-03 object-first menu).
const lastPick = async () => String((await p.$$('#cmds .se-cmds__list > [data-pick]')).length);
const state = () => p.evaluate(() => ({ scene: __se.engine.state.scene, waiting: __se.waiting, verb: __se.verb, clock: __se.engine.state.clock }));
const drain = async () => { for (let i = 0; i < 40 && (await state()).waiting; i++) { await p.keyboard.press('Enter'); await p.keyboard.press('Enter'); } };
await drain();
await p.waitForTimeout(500); // input lock after Next (N5)

// F2 (R2-03): groups (Think/Move) open their list first; nothing runs yet.
const verbs = await p.$$eval('#cmds [data-pick]', bs => bs.map(b => b.textContent));
const before = await state();
await p.keyboard.press(String(verbs.length));       // last verb
await p.waitForSelector('#cmds .se-btn--ghost', { timeout: 2000 }).catch(() => {});
const after = await state();
assert.ok(after.verb, 'verb selected, target list open');
assert.equal(after.clock, before.clock, 'no time passed on verb pick');
assert.ok(await p.$('#cmds .se-btn--ghost'), 'Back button present');
await p.keyboard.press('Escape');
await p.waitForTimeout(400);
assert.equal((await state()).verb, null, 'Esc closes the target list');

// Laiken 12/16: Move asks "Where to?".
const moveBtn = await p.$('#cmds .se-btn:has-text("Move")');
if (moveBtn) {
  await moveBtn.click(); await p.waitForTimeout(300);
  assert.match(await p.$eval('#cmds .se-cmds__head', el => el.textContent), /Where to\?/);
  await p.keyboard.press('Escape'); await p.waitForTimeout(300);
}
// Laiken 12/16: a deduction with no line of its own is said as Ed's thought, not only filed.
await p.evaluate(() => __se.play([{ type: 'note', note: { id: 't', kind: 'guess', text: { ja: '推理X', en: 'Deduced X' } } }]));
await p.waitForTimeout(300);
assert.match(await p.$eval('#msg', el => el.textContent), /\(Deduced X\)/);
await drain(); await p.waitForTimeout(500);
// Laiken 12/16: while lines play, Next shows even if a choice already waits behind them (no stale submenu).
await p.evaluate(() => { const st = __se.engine.state; st.pending = { options: [], rest: [], scene: st.scene }; __se.verb = 'look';
  __se.play([{ type: 'say', text: { ja: 'a', en: 'line before a choice' } }]); });
await p.waitForTimeout(300);
assert.ok(await p.$('#cmds .se-btn--primary'), 'Next button shown while a line plays before a choice');
assert.ok(!(await p.$('#cmds .se-cmds__list--targets')), 'no stale target list');
await p.evaluate(() => { __se.engine.state.pending = null; __se.verb = null; });
await drain(); await p.waitForTimeout(500);

// Scenario 12/16: a precaution that lowers heat shows a green toast with its reason.
await p.evaluate(() => __se.play([{ type: 'heat', delta: -2, value: 0, reason: { ja: '枕', en: 'Blocked the door gap' } }]));
await p.waitForTimeout(200);
assert.match(await p.$eval('#toasts', el => el.textContent), /−2 — Blocked the door gap/);
assert.ok(await p.$('#toasts .se-toast--ok'));

// Playtest 12/16: a number key pressed right after Esc picks from the verb menu, not the old target list.
{ const k = await lastPick(); await p.keyboard.press(k); await p.waitForTimeout(400);
await p.keyboard.press('Escape'); await p.keyboard.press(k); await p.waitForTimeout(300); }
{ const s2 = await state(); assert.ok(s2.verb && !s2.waiting, 'fast key after Esc opens a verb: ' + JSON.stringify(s2)); }
await p.keyboard.press('Escape'); await p.waitForTimeout(400);

// Sonnet run 1 #1: Enter on a terminal choice does not pick the first option.
await p.evaluate(() => { const st = __se.engine.state;
  st.pending = { options: [{ label: { ja: 'A', en: 'Option A' }, actions: [{ heat: 15 }] }, { label: { ja: 'B', en: 'Option B' }, actions: [] }], rest: [], scene: st.scene };
  __se.play([{ type: 'choice', ui: 'terminal', prompt: { ja: '?', en: 'Pick one' } }]); });
await p.waitForSelector('#terminal');
await p.keyboard.press('Enter'); await p.keyboard.press('Enter'); await p.waitForTimeout(600); await p.keyboard.press('Enter');
assert.ok(await p.evaluate(() => !!__se.engine.state.pending), 'Enter did not pick a terminal option');
await p.keyboard.press('2'); await p.waitForTimeout(300);
assert.ok(await p.evaluate(() => !__se.engine.state.pending), 'number key picks');
await drain(); await p.waitForTimeout(500);

// Sonnet run 1 #11: S skips to the next decision.
await p.evaluate(() => __se.play([1, 2, 3, 4, 5].map(n => ({ type: 'say', text: { ja: 'x' + n, en: 'line ' + n } }))));
await p.waitForTimeout(100); await p.keyboard.press('s'); await p.waitForTimeout(300);
assert.equal((await state()).waiting, false, 'S skipped all lines');
await p.waitForTimeout(500);

// Laiken 12/16: keyboard only. Arrows give a focus that stays put across Esc, Enter presses it.
await p.keyboard.press('ArrowUp'); await p.waitForTimeout(100); // wraps to the last button, a group
await p.keyboard.press('Enter'); await p.waitForTimeout(500);
assert.ok((await state()).verb, 'arrow + Enter opened a verb');
await p.keyboard.press('Escape'); await p.waitForTimeout(500);
assert.equal(await p.evaluate(() => document.activeElement?.closest('#cmds') ? 'cmds' : document.activeElement?.tagName), 'cmds', 'focus stays in the menu after Esc');
await p.mouse.click(5, 300); await p.waitForTimeout(200); // back to mouse mode

// Laiken 12/16: switching language during an in-panel choice keeps the choice and its own heading.
await p.evaluate(() => { const st = __se.engine.state;
  st.pending = { options: [{ label: { ja: 'A', en: 'Opt A' }, actions: [] }, { label: { ja: 'B', en: 'Opt B' }, actions: [] }], rest: [], scene: st.scene, prompt: { ja: '決め手は？', en: 'What settles it?' } };
  __se.play([{ type: 'choice', prompt: { ja: '決め手は？', en: 'What settles it?' } }]); });
await p.waitForTimeout(600);
assert.match(await p.$eval('#cmds .se-cmds__head', el => el.textContent), /What settles it\?/);
await p.keyboard.press('l'); await p.waitForTimeout(400);
assert.match(await p.$eval('#cmds .se-cmds__head', el => el.textContent), /決め手は？/);
assert.equal((await state()).waiting, false, 'no Next button after the switch');
await p.keyboard.press('l'); await p.waitForTimeout(600);
await p.keyboard.press('1'); await p.waitForTimeout(300);
assert.ok(await p.evaluate(() => !__se.engine.state.pending), 'choice still answerable after switching language');
await drain(); await p.waitForTimeout(500);

// R2-03: an object with several actions opens its own action list; nothing runs until one is picked.
{ const multi = await p.$('#cmds .se-obj:has(.se-obj__verb:text-matches("/"))');
  if (multi) { const before = (await state()).clock; await multi.click(); await p.waitForTimeout(400);
    assert.match(await p.$eval('#cmds .se-cmds__head', el => el.textContent), /Do what\?/);
    assert.equal((await state()).clock, before, 'no time passed on object pick');
    await p.keyboard.press('Escape'); await p.waitForTimeout(400); } }

// F11: after a free-text command, number keys go to the menu, not the text box.
await p.fill('#free', 'zzzz');
await p.keyboard.press('Enter');
assert.notEqual(await p.evaluate(() => document.activeElement?.id), 'free', 'input lost focus');

// F6: entering a new scene clears the message window before new text.
const msgAfterScene = await p.evaluate(() => {
  document.getElementById('msg').textContent = 'STALE LINE';
  window.__se.play([{ type: 'scene', scene: window.__se.engine.state.scene }]);
  return document.getElementById('msg').textContent;
});
assert.ok(!msgAfterScene.includes('STALE'), 'stale line removed on scene entry');

// blind-02 N5: right after Next turns into the menu, a fast key press is ignored.
await p.evaluate(() => window.__se.play([{ type: 'say', text: { ja: 'テスト', en: 'Test line' } }]));
await p.keyboard.press('Enter');            // finish typing
await p.keyboard.press('Enter');            // advance: Next becomes the menu
{ const k = await lastPick();
await p.keyboard.press(k);                  // too fast: must not select
assert.equal((await state()).verb, null, 'fast key after Next is ignored');
await p.waitForTimeout(600);
await p.keyboard.press(k); }
await p.waitForTimeout(400);
assert.ok((await state()).verb, 'key works after the short lock');
await p.keyboard.press('Escape');
await p.waitForTimeout(400);

// blind-02 N6: an option that appears later carries a NEW badge.
// Scenario-agnostic (LA-055): unlock a hidden option of the current scene by setting its plain flag.
const unlocked = await p.evaluate(() => { const app = window.__se, e = app.engine, sc = app.sc.scenes[e.state.scene];
  for (const c of sc.commands || []) for (const t of c.targets || [])
    if (typeof t.if === 'string' && !t.if.startsWith('!') && !e.state.flags[t.if]) { e.state.flags[t.if] = true; app.play([]); return t.label.en; }
  return null; });
await p.waitForTimeout(150);
if (unlocked) {
  const opts = await p.$$eval('#cmds button', bs => bs.map(b => b.textContent));
  assert.ok(opts.some(t => /NEW/.test(t)), `newly unlocked "${unlocked}" is badged: ` + opts.join(','));
  await p.keyboard.press('Escape'); await p.waitForTimeout(300);
}

// blind-02 N3: a silent time skip still prints where/when we are.
const narr = await p.evaluate(() => { window.__se.play([{ type: 'time', minutes: 30 }]); return document.querySelector('#msg .se-msg__text--narr')?.textContent || ''; });
assert.match(narr, /—.*\d/, 'time skip narrated: ' + narr);

// blind-02 N9 + N17: capture screen names the deciding choice and shows the epilogue stats.
// Scenario-agnostic (LA-055/R3): a wrong turn that sets fail_end and ends in a failed ending.
const decider = await p.evaluate(() => {
  const app = window.__se, e = app.engine;
  const id = Object.keys(app.sc.endings).find(k => ['failed', 'captured'].includes(app.sc.endings[k].type));
  const found = { label: { ja: '試験の誤り', en: 'Test wrong turn' }, actions: [{ set: { fail_end: id } }, { ending: id }] };
  delete e.state.failedAt;
  e.state.pending = { options: [found], rest: [], scene: e.state.scene, prompt: null, ui: null, status: null, cancel: false };
  app.waiting = false; app.queue = [];
  app.play(e.choose(0));
  return found.label.en;
});
await p.waitForSelector('#ending', { timeout: 3000 });
const endText = await p.$eval('#ending', el => el.textContent);
assert.ok(endText.includes(decider) && /Where it went wrong/.test(endText), `ending names where it went wrong "${decider}"`);
assert.match(endText, /\d+\/\d+ endings/);

// Sonnet run 2 #2: the current line is exposed in a live region for assistive tech.
await p.evaluate(() => __se.play([{ type: 'say', text: { ja: 'x', en: 'Readable line' } }]));
await p.waitForTimeout(200);
assert.match(await p.$eval('#live', el => el.textContent), /Readable line/);
await drain();

// R3-17: Esc never leaves focus on <body>; after closing any sheet with real key presses, number keys,
// arrows and Enter still reach the menu.
for (const open of ['n', 'Notebook', 'Menu']) {
  await p.evaluate(() => { document.querySelector('#overlay')?.remove(); __se.kbNav = false; });
  if (open === 'n') await p.keyboard.press('n'); else await p.click(`.se-hud .se-btn:has-text("${open}")`);
  await p.waitForTimeout(300);
  assert.ok(await p.$('#overlay'), `${open} opened a sheet`);
  await p.keyboard.press('Escape'); await p.waitForTimeout(300);
  assert.ok(!(await p.$('#overlay')), `Esc closed ${open}`);
  assert.notEqual(await p.evaluate(() => document.activeElement?.tagName), 'BODY', `focus kept after closing ${open}`);
  assert.ok(await p.evaluate(() => !!document.activeElement?.closest('#app, #cmds, #terminal, #ending')), 'focus is inside the game');
}
await p.keyboard.press('ArrowDown'); await p.waitForTimeout(100);
assert.ok(await p.evaluate(() => !!document.activeElement?.closest('#cmds, #terminal, #ending')), 'arrows still move focus after Esc');
await p.keyboard.press('Escape'); await p.waitForTimeout(200);

// R2-22: mute button in the HUD, M toggles it, and the choice survives a reload.
await p.evaluate(() => document.querySelector('#overlay')?.remove());
assert.match(await p.$eval('.se-btn--mute', b => b.getAttribute('aria-label')), /Mute sound/);
await p.keyboard.press('m'); await p.waitForTimeout(100);
assert.equal(await p.$eval('.se-btn--mute', b => b.getAttribute('aria-pressed')), 'true');
assert.equal(await p.evaluate(() => localStorage.getItem('snow-escape:pref:mute')), '1');
await p.click('.se-btn--mute');
assert.equal(await p.$eval('.se-btn--mute', b => b.getAttribute('aria-pressed')), 'false');

assert.deepEqual(errors, []);
await browser.close();
console.log('ui-regression: ok');
