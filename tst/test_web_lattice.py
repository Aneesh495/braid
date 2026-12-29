"""Browser replay of pointer coordinates on the scaled lattice."""
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

WEB = Path(__file__).resolve().parents[1] / "web"
CHROME = next((path for path in (
    os.environ.get("CHROME_BIN"),
    shutil.which("chromium"),
    shutil.which("google-chrome"),
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
) if path and Path(path).is_file()), None)

BROWSER_REPLAY = r"""
<script>
document.addEventListener('DOMContentLoaded', () => {
  const outcome = document.getElementById('replay-outcome');
  const canvas = document.getElementById('lattice-canvas');
  const defects = document.getElementById('stat-x-defects');
  const reset = document.getElementById('btn-reset-lattice');
  const clickAt = (x, y) => {
    const rect = canvas.getBoundingClientRect();
    canvas.dispatchEvent(new MouseEvent('click', {
      clientX: Math.round(rect.left + canvas.clientLeft + x * canvas.clientWidth / canvas.width),
      clientY: Math.round(rect.top + canvas.clientTop + y * canvas.clientHeight / canvas.height),
      bubbles: true
    }));
  };
  const canvasData = (x, y) => canvas.getContext('2d').getImageData(x, y, 1, 1).data;
  const isRed = (x, y) => {
    const [r,g,b] = canvasData(x, y);
    return r > 200 && g < 160 && b < 160;
  };
  const require = (condition, error) => {
    if (!condition) throw new Error(error);
  };
  try {
    for (const [width, height] of [[280, 200], [760, 510], [600, 420]]) {
      canvas.style.boxSizing = 'content-box';
      canvas.style.width = width + 'px';
      canvas.style.height = height + 'px';
      clickAt(160, 120);
      require(defects.textContent === '0', 'empty space toggled a node at ' + width);
      clickAt(540, 360);
      require(defects.textContent === '1' && isRed(540, 367), 'wrong node at ' + width);
      require(!isRed(300, 217), 'center node changed at ' + width);
      reset.click();
      require(defects.textContent === '0', 'reset did not clear the node');
    }
    const editor = document.getElementById('qasm-editor');
    const output = document.getElementById('qasm-output');
    const run = document.getElementById('btn-run-qasm');
    const inspect = (body) => {
      editor.value = 'OPENQASM 2.0; include "qelib1.inc"; qreg q[2]; ' + body;
      run.click();
      return output.textContent;
    };
    const zero = inspect('');
    require(zero.includes('+ZI') && zero.includes('+IZ') && !zero.includes('+XX'),
      'empty circuit reported a fabricated Bell state');
    const bell = inspect('h q[0]; cx q[0], q[1];');
    require(bell.includes('+XX') && bell.includes('+ZZ'), 'Bell circuit generators wrong');
    const phase = inspect('h q[0]; s q[0];');
    require(phase.includes('+YI') && phase.includes('+IZ'), 'phase gate ignored');
    require(inspect('t q[0];').startsWith('Unsupported or invalid:'),
      'unsupported gate returned fake stabilizers');
    require(inspect('cx q[0], q[2];').startsWith('Unsupported or invalid:'),
      'out-of-range operand returned fake stabilizers');
    const measured = inspect('creg c[2]; h q[0]; measure q[0] -> c[0];');
    require(measured.includes('not sampled') && measured.includes('+XI'),
      'terminal measurement status was not disclosed');
    outcome.textContent = 'LATTICE_REPLAY_OK';
  } catch (error) {
    outcome.textContent = 'LATTICE_REPLAY_FAILED: ' + error.message;
  }
});
</script>
"""

class WebLatticeTest(unittest.TestCase):
    def test_scaled_canvas_clicks_pick_the_drawn_qubit(self):
        if not CHROME:
            if os.environ.get("GITHUB_ACTIONS") == "true":
                self.fail("The GitHub runner has no Chromium or Google Chrome for the lattice replay")
            self.skipTest("Set CHROME_BIN to run the lattice browser replay")
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            shutil.copytree(WEB, root / "web")
            page = root / "web/index.html"
            source = page.read_text(encoding="utf-8")
            source = source.replace("</body>", '<output id="replay-outcome"></output>' +
                                    BROWSER_REPLAY + "</body>")
            page.write_text(source, encoding="utf-8")
            run = subprocess.run(
                [CHROME, "--headless", "--disable-gpu", "--disable-dev-shm-usage",
                 "--no-sandbox" if hasattr(os, "geteuid") and os.geteuid() == 0 else "--no-first-run",
                 f"--user-data-dir={root / 'chrome'}", "--dump-dom", page.as_uri()],
                capture_output=True, text=True, timeout=30,
            )
            self.assertEqual(run.returncode, 0, run.stderr[-2000:])
            actual = run.stdout.split('<output id="replay-outcome">', 1)[-1].split("</output>", 1)[0]
            self.assertEqual(actual, "LATTICE_REPLAY_OK")


if __name__ == "__main__":
    unittest.main()
