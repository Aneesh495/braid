const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const test = require('node:test');
const vm = require('node:vm');

const source = fs.readFileSync(path.join(__dirname, '../web/app.js'), 'utf8');

test('the canvas click listener maps visible content pixels to the drawn qubit', () => {
  let click;
  let zoom = { width: 280, height: 200 };
  const canvas = {
    width: 600, height: 420, clientLeft: 1, clientTop: 1,
    get clientWidth() { return zoom.width; },
    get clientHeight() { return zoom.height; },
    getBoundingClientRect: () => ({left: 17, top: 29}),
    addEventListener: (event, handler) => { assert.equal(event, 'click'); click = handler; }
  };
  const context = vm.createContext({
    document: {addEventListener() {}},
    canvas
  });
  vm.runInContext(source + `
    const viewer = Object.create(SurfaceLatticeViewer.prototype);
    Object.assign(viewer, {canvas, width: 600, height: 420, distance: 3, qubitErrors: {}, render() {}});
    viewer.setupEvents();
    globalThis.viewer = viewer;
  `, context);

  for (zoom of [{width:280,height:200}, {width:760,height:510}, {width:600,height:420}]) {
    const clickAt = (x, y) => click({
      clientX: 18 + x * zoom.width / 600,
      clientY: 30 + y * zoom.height / 420
    });
    clickAt(160, 120);
    assert.deepEqual(Object.keys(context.viewer.qubitErrors), []);
    clickAt(540, 360);
    assert.equal(context.viewer.qubitErrors[9], 'X', `wrong hit at width ${zoom.width}`);
    assert.deepEqual(Object.keys(context.viewer.qubitErrors), ['9']);
    context.viewer.qubitErrors = {};
  }

  zoom = {width:0,height:0};
  click({clientX:78, clientY:90});
  assert.deepEqual(Object.keys(context.viewer.qubitErrors), []);
});

test('the local circuit inspector reads edited gates rather than choosing a preset by size', () => {
  let ready;
  const elements = new Map();
  const ctx = new Proxy({}, {
    get: (obj, key) => key in obj ? obj[key] : () => {},
    set: (obj, key, value) => (obj[key] = value, true)
  });
  function element(id) {
    if (!elements.has(id)) {
      elements.set(id, {
        width: 600, height: 420, value: '', textContent: '', innerHTML: '',
        getContext: () => ctx, appendChild() {},
        addEventListener(event, handler) { this[event] = handler; }
      });
    }
    return elements.get(id);
  }
  const document = {
    getElementById: element,
    createElement: () => ({appendChild() {}}),
    addEventListener: (_event, handler) => { ready = handler; }
  };
  vm.runInNewContext(source, {document});
  ready();
  const run = body => {
    element('qasm-editor').value = 'OPENQASM 2.0; include "qelib1.inc"; qreg q[2]; ' + body;
    element('btn-run-qasm').click();
    return element('qasm-output').textContent;
  };
  for (const [body, expected] of [
    ['', ['+ZI', '+IZ']],
    ['h q[0];', ['+XI', '+IZ']],
    ['h q[0]; cx q[0], q[1];', ['+XX', '+ZZ']],
    ['h q[0]; s q[0];', ['+YI', '+IZ']],
    ['h q[0]; s q[0]; s q[0];', ['-XI', '+IZ']],
    ['x q[0];', ['-ZI', '+IZ']],
    ['creg c[2]; h q[0]; measure q[0] -> c[0];', ['+XI', 'not sampled']]
  ]) {
    const actual = run(body);
    for (const item of expected) assert(actual.includes(item), body + ': ' + actual);
  }
  for (const body of [
    't q[0];', 'cx q[0], q[2];', 'cx q[0], q[0];',
    'creg c[2]; measure q[0] -> c[0]; x q[1];',
    'h q[0]', 'qreg q[2];', 'measure q[0] -> c[0];'
  ]) assert.match(run(body), /^Unsupported or invalid:/, body);
});
