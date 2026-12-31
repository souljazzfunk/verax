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
// A readable save code whose scene no longer exists is refused and leaves the current screen usable.
const loadBadCode = async () => {
  const code = await p.evaluate(() => 'SE1.' + btoa(JSON.stringify({ scenarioId: __se.sc.meta.id, scene: 'no_such_scene' })));
  await p.fill('#overlay textarea', code);
  await p.click('#overlay textarea + .se-btn');
  await p.waitForFunction(() => /could not be read/.test(document.querySelector('#toasts')?.textContent));
};
await p.click('.se-title .se-btn:has-text("Load")');
await loadBadCode();
assert.equal(await p.evaluate(() => __se.mode), 'title', 'a refused save code keeps the title mode');
await p.keyboard.press('Escape'); await p.waitForTimeout(200);
await p.keyboard.press('1'); // number keys still work on the title
await p.waitForFunction(() => __se.engine?.state.scene === __se.sc.meta.start, null, { timeout: 3000 });
{ const before = await p.evaluate(() => JSON.stringify(__se.engine.state));
  await p.click('.se-hud .se-btn:has-text("Menu")');
  await p.click('#overlay .se-btn:has-text("Load")');
  await loadBadCode();
  assert.equal(await p.evaluate(() => JSON.stringify(__se.engine.state)), before, 'a refused save code keeps the game in progress');
  await p.keyboard.press('Escape'); await p.waitForTimeout(200); }
// A damaged slot of the current build is refused the same way.
await p.evaluate(() => localStorage.setItem('snow-escape:slot:1', JSON.stringify({ savedAt: Date.now(),
  meta: { location: { ja: 'x', en: 'x' }, clock: 0, tz: 'UTC', heat: 0, build: __se.build }, state: {} })));
await p.reload();
await p.click('.se-title .se-btn:has-text("Continue")');
await p.waitForFunction(() => /could not be read/.test(document.querySelector('#toasts')?.textContent), null, { timeout: 3000 });
assert.equal(await p.evaluate(() => __se.mode), 'title', 'a damaged slot keeps the title mode');
await p.evaluate(() => localStorage.clear());
await p.reload();
await p.click('.se-title .se-btn:has-text("New game")');
// The last menu button is always a group (Think/Move) that opens a list (R2-03 object-first menu).
const lastPick = async () => String((await p.$$('#cmds .se-cmds__list > [data-pick]')).length);
const state = () => p.evaluate(() => ({ scene: __se.engine.state.scene, waiting: __se.waiting, verb: __se.verb, stall: __se.engine.state.flags.stall, clock: __se.engine.state.clock }));
const drain = async () => { for (let i = 0; i < 40 && (await state()).waiting; i++) { await p.keyboard.press('Enter'); await p.keyboard.press('Enter'); } };
await drain();
await p.waitForTimeout(500); // input lock after Next (N5)

// Complete the three files to unlock the first grouped command.
assert.doesNotMatch(await p.innerText('#cmds'), /Yokota|Back to work/);
await p.evaluate(() => {
  Object.assign(__se.engine.state.flags, { ev_bulk_phone_records: true, ev_prism_slides: true, ev_xks_training: true, ev_heartbeat_logs: true });
  __se.play([]);
});
assert.match(await p.innerText('#cmds'), /Back to work/);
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

// R5: wait in the break room, then return home through the actual menu.
await p.reload();
await p.click('.se-title .se-btn:has-text("New game")');
await drain();
await p.evaluate(() => {
  const e = __se.engine;
  e._enter('pr_02_break', []);
  e.state.flags.resolve = true;
  __se.shownClock = e.state.clock;
  __se.play([{ type: 'scene', scene: 'pr_02_break' }]);
});
await p.waitForTimeout(500);
await p.locator('#cmds .se-btn--group').filter({ hasText: 'Wait' }).click();
await p.locator('#cmds [data-pick]').filter({ hasText: 'restless' }).click();
await p.waitForSelector('#fade.is-on');
await p.waitForTimeout(900);
assert.equal(await p.$eval('#fade', el => getComputedStyle(el).opacity), '1');
await p.waitForFunction(() => __se.waiting);
assert.match(await p.innerText('#live'), /cold coffee/);
await drain();
await p.waitForTimeout(500);
await p.locator('#cmds .se-btn--group').filter({ hasText: 'Move' }).click();
await p.locator('#cmds [data-pick]').filter({ hasText: 'Head home' }).click();
await p.waitForFunction(() => __se.waiting);
assert.equal((await state()).scene, 'h_home');
assert.match(await p.innerText('#live'), /tunnel and home/);
await p.keyboard.press('s');
await p.waitForTimeout(500);
assert.equal(await p.locator('#cmds [data-pick]').count(), 1);
await p.locator('#cmds [data-pick]').filter({ hasText: 'Board' }).click();
assert.match(await p.evaluate(() => document.activeElement.textContent), /Choose the journalist/);
await p.keyboard.press('Enter');
assert.match(await p.innerText('#cmds'), /Greenwald/);
assert.doesNotMatch(await p.innerText('#cmds'), /leave rules|cables|Check the keys/);
// The same task survives even when a choice temporarily leaves no commands.
await p.locator('#cmds .se-obj').filter({ hasText: 'Greenwald' }).click();
await p.keyboard.press('s');
await p.waitForTimeout(500);
assert.equal(await p.evaluate(() => __se.task), 'MB1');
assert.match(await p.innerText('#cmds'), /Decide/);
await p.evaluate(() => {
  const e = __se.engine;
  Object.assign(e.state.flags, { chose_journalist: true, ev_prism_slides: true, ev_xks_training: true });
  __se.task = 'MB2';
  e._enter('h_spot_mall', []);
  e.state.pending = null;
  __se.play([{ type: 'scene', scene: 'h_spot_mall' }]);
});
await p.waitForTimeout(500);
await p.locator('#cmds .se-btn--group').filter({ hasText: 'Move' }).click();
await p.locator('#cmds [data-pick]').filter({ hasText: 'Leave' }).click();
await p.keyboard.press('s');
await p.waitForTimeout(500);
assert.equal((await state()).scene, 'h_home');
assert.equal(await p.evaluate(() => __se.task), 'MB2');
assert.match(await p.innerText('#cmds'), /Think/);
assert.equal(await p.evaluate(() => window.__ART__.cues.commands['p02_desk/look:partners'].cutin), 'ci_partners');
await p.locator('.se-hud button').filter({ hasText: /^Log$/ }).click();
assert.equal(await p.innerText('#overlay h2'), 'Log');
assert.equal(await p.locator('#overlay .se-tabs').count(), 0);
await p.keyboard.press('l');
assert.equal(await p.innerText('#overlay h2'), '会話ログ');
await p.keyboard.press('h');
assert.equal(await p.locator('#overlay').count(), 0);
// Completed tasks do not take a number. The second open task is selected directly.
await p.evaluate(() => Object.assign(__se.engine.state.flags, { clapper_done: true, x5_checked: true, x4_got: true, x6_got: true }));
await p.keyboard.press('b');
const tasks = p.locator('.se-board__task button');
assert.equal(await tasks.first().getAttribute('data-pick'), '1');
const second = await tasks.nth(1).innerText();
await p.keyboard.press('2');
assert.equal(await p.locator('#overlay').count(), 0);
assert.ok((await p.innerText('#cmds .se-cmds__head')).includes(second.slice(1).trim()));
await p.setViewportSize({ width: 390, height: 844 });
await p.locator('#dock button').filter({ hasText: '会話ログ' }).click();
assert.equal(await p.innerText('#overlay h2'), '会話ログ');
await p.keyboard.press('Escape');
await p.evaluate(() => {
  const e = __se.engine;
  e.state.flags.inf_i_true_cover = true;
  __se.play(e.act('use', 'mb7'));
});
await p.waitForTimeout(1800);
await p.keyboard.press('s');
await p.locator('#cmds [data-pick="1"]').filter({ hasText: 'てんかん' }).waitFor();
assert.match(await p.innerText('.se-hud__place'), /クニア/);
await p.keyboard.press('Escape');
assert.doesNotMatch(await p.innerText('.se-hud__place'), /クニア/);
await p.evaluate(() => {
  const e = __se.engine;
  e._enter('c3_02_laichikok', []);
  __se.play(e.act('call', 'ownphone'));
});
await p.locator('#cmds [data-pick="2"]').filter({ hasText: '発信する' }).waitFor();
await p.keyboard.press('Escape');
assert.equal((await state()).scene, 'c3_02_laichikok');
assert.equal(await p.evaluate(() => __se.engine.state.pending), null);
// A decision on SU213 must retain its background across languages and dismiss it on Esc.
await p.evaluate(() => {
  const e = __se.engine;
  e._enter('c3_07_airport', []);
  e.state.flags.boarding = true;
  __se.play(e.act('move', 'board'));
});
await p.waitForFunction(() => __se.waiting && !__se.holding);
await p.keyboard.press('s');
await p.locator('#cmds [data-pick="2"]').filter({hasText: '眠ったふり'}).waitFor();
assert.equal(await p.locator('#journey svg').count(), 1);
await p.keyboard.press('l');
assert.match(await p.innerText('#cmds'), /Pretend to sleep/);
assert.equal(await p.locator('#journey svg').count(), 1);
await p.keyboard.press('Escape');
assert.equal(await p.locator('#journey').count(), 0);
assert.equal((await state()).scene, 'c3_07_airport');
await p.setViewportSize({width: 1280, height: 800});
await p.evaluate(() => {
  const e = __se.engine;
  e._enter('c4_04_nowhere', []);
  __se.play([{type: 'scene', scene: e.state.scene}]);
});
await p.waitForTimeout(2000);
const laundry = p.locator('#scene [data-state="laundry"]').last();
await laundry.waitFor({state: 'attached'});
assert.ok(!await laundry.isVisible());
// Considering a phone offer never moves Ed out of the transit room.
for (const back of ['button', 'escape']) {
  const before = await state();
  await p.locator('#cmds button').filter({hasText: 'Offer Russia something'}).click();
  await p.locator('#cmds button').filter({hasText: 'Reconsider'}).waitFor();
  await p.waitForFunction(() => performance.now() > (__se.lockUntil || 0));
  if (back === 'escape') await p.keyboard.press('Escape');
  else await p.locator('#cmds button').filter({hasText: 'Reconsider'}).click();
  await p.locator('#cmds button').filter({hasText: 'Open my bag'}).waitFor();
  assert.equal(await laundry.count(), 1);
  const after = await state();
  assert.equal(after.scene, before.scene);
  assert.equal(after.clock, before.clock);
  assert.equal(after.stall, before.stall);
}

await p.evaluate(() => __se.play(__se.engine.act('use','bag')));
await p.keyboard.press('s');
await p.locator('#cmds [data-pick="2"]').filter({hasText: 'sink'}).waitFor();
await p.keyboard.press('l');
assert.match(await p.innerText('#cmds'), /シャツを洗う/);
await p.waitForFunction(() => performance.now() > (__se.lockUntil || 0));
await p.locator('#cmds [data-pick="2"]').filter({hasText: 'シャツを洗う'}).click();
assert.ok(await p.evaluate(() => __se.engine.state.flags.shirt_hung));
await p.keyboard.press('s');
await p.waitForFunction(() => !__se.holding && __se.waiting);
await p.keyboard.press('s');
await p.waitForTimeout(900);
if (process.env.SVO_PREVIEW) await p.screenshot({path: process.env.SVO_PREVIEW});
await laundry.waitFor({state:'visible', timeout:3000});
await p.evaluate(() => {
  const e = __se.engine;
  e.act('use','food');
  e._enter('c4_06b_holder', []);
  e.act('ask','papers');
  __se.play([{type:'scene', scene:e.state.scene}]);
});
await p.waitForTimeout(2200);
for (const item of ['supper','books']) {
  const prop = p.locator('#scene [data-state="' + item + '"]').last();
  await prop.waitFor({state:'visible', timeout:3000});
  const box = await prop.boundingBox();
  assert.ok(box.x + box.width < (await p.locator('#cmds').boundingBox()).x);
  assert.ok(box.y < (await p.locator('#msg').boundingBox()).y);
}
if (process.env.SVO_PREVIEW) await p.screenshot({path: process.env.SVO_PREVIEW + '.books.png'});
// Inspect the board task through the same buttons used by the player.
await p.evaluate(() => {
  const e = __se.engine;
  e._enter('h_home', []);
  e.state.clock = Date.parse('2013-05-01T20:00:00-10:00');
  Object.assign(e.state.flags, {clapper_done:true, mb5:true, mb8:false, ev_leak_hunt_speed:false,
    inf_i_hk_buys_time:true, ev_hk_extradition_law:true, dest_eu:false});
  __se.shownClock = e.state.clock;
  __se.prevClock = null;
  __se.task = 'MB8';
  __se.play([{type:'scene', scene:'h_home'}]);
});
await p.waitForTimeout(550);
await p.locator('#cmds .se-obj').filter({hasText:'5月13日'}).click({timeout:3000});
assert.equal(await p.locator('#fade').count(),0);
await p.keyboard.press('s');
await p.waitForTimeout(500);
await p.locator('#cmds .se-obj').filter({hasText:'8枚'}).click({timeout:3000});
assert.equal(await p.locator('.se-destinations article').count(),8);
await p.locator('.se-destinations button').first().click();
await p.keyboard.press('l');
assert.equal(await p.locator('.se-destinations .is-crossed').count(),1);
await p.keyboard.press('Escape');
await p.keyboard.press('s');
await p.waitForTimeout(500);
await p.locator('#cmds .se-obj').filter({hasText:'Choose where'}).click({timeout:3000});
await p.keyboard.press('s');
assert.equal(await p.locator('#cmds [data-pick="1"]').count(),0);
await p.locator('#cmds button').filter({hasText:'Review destination'}).click({timeout:3000});
await p.locator('.se-destinations .is-crossed button').click();
await p.keyboard.press('Escape');
assert.equal(await p.locator('#cmds [data-pick="1"]').count(),1);

// Closing a sheet or switching language never loses the open choice or the ending behind it.
const check = async (name, fn) => { try { await fn(); } catch (e) { failures.push(name + ': ' + e.message.split('\n')[0]); } };
const failures = [];
const freshGame = async () => {
  await p.evaluate(() => localStorage.clear()); await p.goto(page_url + '?lang=en');
  await p.click('.se-title .se-btn:has-text("New game")'); await drain(); await p.waitForTimeout(500);
};
const options = () => p.$$eval('#cmds [data-pick]', bs => bs.map(b => b.textContent.replace(/^\d/, '')));
const press = async (...keys) => { for (const k of keys) { await p.keyboard.press(k); await p.waitForTimeout(250); } };
await freshGame();
await p.evaluate(() => { const st = __se.engine.state, prompt = { ja: 'どちら？', en: 'Which?' };
  st.pending = { options: [{ label: { ja: '甲', en: 'Opt A' }, actions: [] }, { label: { ja: '乙', en: 'Opt B' }, actions: [] }], rest: [], scene: st.scene, prompt };
  __se.play([{ type: 'choice', prompt }]); });
await check('choice after notebook, close, language', async () => { await press('n', 'Escape', 'l'); assert.deepEqual(await options(), ['甲', '乙']); });
await check('choice after log, close, language', async () => { await press('h', 'h', 'l'); assert.deepEqual(await options(), ['Opt A', 'Opt B']); });
await check('choice after language inside the notebook', async () => { await press('n', 'l');
  assert.ok(await p.$('#overlay'), 'notebook stays open'); await press('Escape'); assert.deepEqual(await options(), ['甲', '乙']); });

await freshGame();
await p.evaluate(() => { const e = __se.engine, id = Object.keys(__se.sc.endings).find(k => __se.sc.endings[k].type === 'escaped');
  e.state.pending = { options: [{ label: { ja: '終', en: 'End' }, actions: [{ ending: id }] }], rest: [], scene: e.state.scene };
  __se.play(e.choose(0)); });
await p.waitForSelector('#ending');
const endingShown = async () => { await p.waitForSelector('#ending', { timeout: 1500 }); assert.equal(await p.locator('#ending').count(), 1); };
await check('ending after closing Load', async () => { await p.click('#ending .se-btn:has-text("Load")'); await press('Escape'); await endingShown(); });
await check('ending follows the language after Credits', async () => { await p.click('#ending .se-epi__credits .se-btn', { timeout: 1500 }); await press('Escape', 'l');
  await endingShown(); assert.match(await p.innerText('#ending'), /タイトルへ/); await press('l'); });
await check('Continue after an ending', async () => { await p.goto(page_url + '?lang=en'); await p.click('.se-title .se-btn:has-text("Continue")'); await endingShown(); });

// A full browser storage never stops the story, and a save that failed is not reported as saved.
await freshGame();
await p.evaluate(() => { Storage.prototype.setItem = () => { throw new DOMException('full', 'QuotaExceededError'); }; });
await check('story goes on when storage is full', async () => {
  await p.evaluate(() => { try { __se.play([{ type: 'checkpoint' }, { type: 'say', text: { ja: '続き', en: 'Still going' } }]); } catch { /* seen below */ } });
  await p.waitForTimeout(300); assert.match(await p.innerText('#live'), /Still going/);
  assert.match(await p.innerText('#toasts'), /Could not save/); await drain(); await p.waitForTimeout(500); });
await check('failed manual save says so', async () => { await p.evaluate(() => document.querySelector('#toasts').replaceChildren());
  await p.click('.se-hud .se-btn:has-text("Menu")'); await p.click('#overlay .se-btn:text-is("Save")'); await p.click('#overlay .se-slot');
  await p.waitForTimeout(200); const t = await p.innerText('#toasts'); assert.match(t, /Could not save/); assert.doesNotMatch(t, /^Saved/m); await press('Escape'); });
await check('language switches when storage is full', async () => { await press('l'); assert.equal(await p.evaluate(() => document.documentElement.lang), 'ja'); });
assert.deepEqual(failures, []);
assert.deepEqual(errors, []);
await browser.close();
console.log('ui-regression: ok');
