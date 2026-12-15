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
