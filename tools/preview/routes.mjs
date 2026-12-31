// Capture reproducible inputs while the regression routes run through the real engine.
import { Engine } from '../../src/js/engine.js';
const histories = new WeakMap();
const points = new Map();
const start = Engine.prototype.start;
Engine.prototype.start = function () {
  histories.set(this, []);
  const events = start.call(this);
  remember(this, null);
  return events;
};
function remember(e, target) {
  const path = histories.get(e);
  if (!path || e.state.ending) return;
  const scene = e.scene;
  const date = new Intl.DateTimeFormat('ja-JP', { timeZone: scene.tz, month: 'numeric', day: 'numeric' }).format(e.state.clock);
  const title = [date, scene.location.ja, scene.sublocation?.ja, target?.ja || '場面の冒頭'].filter(Boolean).join('　');
  const key = [e.state.scene, date, target?.ja].join('/');
  if (!points.has(key)) points.set(key, {title, scene:e.state.scene, path:[...path], entry: !target});
}
for (const method of ['act', 'choose']) {
  const original = Engine.prototype[method];
  Engine.prototype[method] = function (...args) {
    const path = histories.get(this);
    if (!path) return original.apply(this, args); // independent assertion on a cloned state
    const before = this.state.scene;
    if (method === 'act') {
      const [verb, id] = args;
      const target = this.commands().find(c => c.verb === verb)?.targets.find(t => t.id === id);
      if (target) remember(this, target.label);
    }
    path.push(args);
    const events = original.apply(this, args);
    if (this.state.scene !== before) remember(this, null);
    return events;
  };
}
await import('../../narrative/tools/playthrough.mjs');
export const routes = [...points.values()];
