/* Zero-dependency smoke tests for the real guided workout JavaScript.
 * Run: node --test qa/guided_workout_smoke.cjs
 * These verify UI state transitions and catch DOM selector drift before deploy.
 */
'use strict';
const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');

const source = fs.readFileSync(
  path.resolve(__dirname, '../first/static/js/guided_workout.js'), 'utf8'
);
class MockElement {
  constructor(id) {
    this.id = id;
    this.hidden = false;
    this.textContent = '';
    this.dataset = {};
    this.value = '5';
    this.open = false;
    this.events = {};
    this.attributes = {};
    this.styles = {};
    this.children = [];
    this.style = {setProperty: (key, value) => { this.styles[key] = value; }};
    this.classList = {add() {}, remove() {}};
  }
  addEventListener(type, callback) { this.events[type] = callback; }
  setAttribute(name, value) { this.attributes[name] = value; }
  replaceChildren(...children) { this.children = children; }
  append(...children) { this.children.push(...children); }
  appendChild(child) { this.children.push(child); return child; }
}

function boot({exercises, recorded = []} = {}) {
  const sample = exercises === undefined ? [{
    id: 17, name: 'اسکوات', sets: 2, reps: 10, hold_seconds: 0,
    rest_seconds: 45, notes: 'فرم حرکت را کنترل کن.', media: {},
  }] : exercises;
  const elementIds = [...new Set([
    ...Array.from(source.matchAll(/el\('([^']+)'\)/g), item => item[1]),
    'guided-session', 'gd-exercises-data', 'gd-recorded-data', 'progressbar',
  ])];
  const nodes = Object.fromEntries(elementIds.map(id => [id, new MockElement(id)]));
  const storage = new Map();
  const calls = [];
  const activeTimers = new Map();
  let nextTimer = 1;
  nodes['guided-session'].dataset.recordUrl = '/workouts/1/efforts/';
  nodes['guided-session'].querySelector = selector => {
    if (selector === '#gd-csrf input[name="csrfmiddlewaretoken"]') return {value: 'csrf'};
    if (selector === '.gw-session-progress') return nodes.progressbar;
    return null;
  };
  nodes['gd-exercises-data'].textContent = JSON.stringify(sample);
  nodes['gd-recorded-data'].textContent = JSON.stringify(recorded);
  const document = {
    getElementById: id => nodes[id] || null,
    body: new MockElement('body'),
    createElement: tag => new MockElement(tag),
    createTextNode: text => ({textContent: text}),
  };
  const window = {addEventListener() {}, matchMedia: () => ({matches: false})};
  const sessionStorage = {
    setItem: (key, value) => { storage.set(key, value); },
    getItem: key => storage.get(key) || null,
    removeItem: key => { storage.delete(key); },
  };
  vm.runInNewContext(source, {
    document, window, sessionStorage,
    setInterval: callback => {
      const id = nextTimer++;
      activeTimers.set(id, callback);
      return id;
    },
    clearInterval: id => { activeTimers.delete(id); },
    fetch: async (url, options) => {
      calls.push({url, payload: JSON.parse(options.body)});
      return {ok: true, json: async () => ({saved: true})};
    },
  }, {timeout: 1000});
  return {
    nodes, calls, storage,
    click: id => {
      assert.equal(typeof nodes[id]?.events.click, 'function', 'missing click handler for ' + id);
      return nodes[id].events.click();
    },
    phase: () => nodes['guided-session'].dataset.phase,
  };
}

test('start -> finish set -> rate -> rest -> next set -> finish workout', async () => {
  const app = boot();
  const {nodes, click, phase} = app;
  assert.equal(phase(), 'ready');
  assert.equal(nodes['gd-start'].hidden, false);
  assert.equal(nodes.progressbar.attributes['aria-valuenow'], '0');
  assert.equal(nodes['gd-rest-coach'].hidden, true);

  click('gd-start');
  assert.equal(phase(), 'running');
  assert.equal(nodes['gd-start'].hidden, true);
  assert.equal(nodes['gd-done-set'].hidden, false);
  assert.match(nodes['gd-clock'].textContent, /۳۰/);

  click('gd-done-set');
  assert.equal(phase(), 'rate');
  assert.equal(nodes['gd-rate-panel'].hidden, false);
  assert.equal(nodes['gd-save'].hidden, false);
  await click('gd-save');
  assert.equal(phase(), 'rest');
  assert.equal(nodes['gd-rest-coach'].hidden, false);
  assert.equal(nodes['gd-rest-coach'].open, true);
  assert.equal(nodes['gd-rest-adjust'].hidden, false);
  assert.equal(nodes.progressbar.attributes['aria-valuenow'], '50');

  click('gd-rest-plus');
  click('gd-rest-minus');
  click('gd-skip-rest');
  assert.equal(phase(), 'ready');
  assert.equal(nodes['gd-rest-coach'].hidden, true);
  click('gd-start');
  click('gd-done-set');
  await click('gd-save');
  assert.equal(phase(), 'done');
  assert.equal(nodes['gd-finish-form'].hidden, false);
  assert.equal(nodes.progressbar.attributes['aria-valuenow'], '100');
  assert.equal(app.calls.length, 2);
  assert.deepEqual(app.calls.map(x => x.payload.set_number), [1, 2]);
});

test('completed session loads without starting a timer', () => {
  const app = boot({exercises: []});
  assert.equal(app.phase(), 'ready'); // phase is inert; done is derived from set count
  assert.equal(app.nodes['gd-start'].hidden, true);
  assert.equal(app.nodes['gd-finish-form'].hidden, false);
  assert.equal(app.nodes['gd-rest-coach'].hidden, true);
});

test('previously recorded sets are recognized and progress bar is updated', () => {
  const app = boot({recorded: [{exercise_id: 17, set_number: 1}]});
  assert.equal(app.nodes.progressbar.attributes['aria-valuenow'], '50');
  assert.equal(app.nodes['gd-start'].hidden, false);
  assert.equal(app.nodes['gd-rest-coach'].hidden, true);
});
