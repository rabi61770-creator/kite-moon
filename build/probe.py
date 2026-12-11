"""Probe a composition's live element boxes at given times, without eyeballs.

Builds a standalone page from compositions/<scene>.html (styles + root + script),
loads it in headless Chromium with GSAP, seeks the scene timeline, and prints
getBoundingClientRect() for chosen selectors.

usage: python3 probe.py s7 1.5 "s7-moon,s7-vin,s7-moon,s7-kite" [more times]
"""
import json
import os
import re
import shutil
import subprocess
import sys
import time

KITE = "/root/.buddy/work/chats/create-an-animation-on-the-given-d24797/kite"
GSAP = "/usr/local/lib/node_modules/hyperframes/dist/vendor/npm/gsap@3.15.0/dist/gsap.min.js"
CHROME = "/usr/bin/chromium"
NODE = "/root/.buddy/work/projects/lemo-opuscar/node_modules"


def build(scene):
    src = open(os.path.join(KITE, "compositions", scene + ".html")).read()
    body = src.split("<template>", 1)[1].rsplit("</template>", 1)[0]
    style = re.search(r"<style>(.*?)</style>", body, re.S).group(1)
    script = re.search(r"<script>(.*?)</script>\s*$", body, re.S).group(1)
    root = body[body.index('<div id="root"'):]
    root = root[:root.rindex("</div>") + 6]
    page = """<!doctype html><html><head><meta charset="utf-8">
<style>html,body{margin:0;padding:0;width:1920px;height:1080px;overflow:hidden;background:#000}
%s</style>
<script src="gsap.min.js"></script></head><body>%s
<script>%s</script></body></html>""" % (style, root, script)
    out = os.path.join(KITE, "_probe_" + scene + ".html")
    open(out, "w").write(page)
    if not os.path.exists(os.path.join(KITE, "gsap.min.js")):
        shutil.copy(GSAP, os.path.join(KITE, "gsap.min.js"))
    return os.path.basename(out)


def run(scene, times, sels):
    page = build(scene)
    js = """
const { chromium } = require('playwright-core');
(async () => {
  const b = await chromium.launch({ executablePath: %r, args: ['--no-sandbox','--disable-gpu'] });
  const p = await b.newPage({ viewport: { width: 1920, height: 1080 } });
  await p.goto('http://127.0.0.1:8765/%s');
  await p.waitForFunction(() => window.__timelines && window.__timelines[%r]);
  const out = {};
  for (const t of %r) {
    await p.evaluate((t) => { window.__timelines[%r].time(t); }, t);
    out[t] = await p.evaluate((sels) => {
      const r = {};
      for (const s of sels) {
        const e = document.querySelector(s);
        if (!e) { r[s] = null; continue; }
        const b = e.getBoundingClientRect();
        const c = getComputedStyle(e);
        r[s] = [Math.round(b.x), Math.round(b.y), Math.round(b.width), Math.round(b.height),
                c.opacity, c.position, c.display];
      }
      return r;
    }, %r);
  }
  await b.close();
  console.log(JSON.stringify(out, null, 1));
})();
""" % (CHROME, page, scene, times, scene, sels)
    open("/tmp/opencode/probe.js", "w").write(js)
    env = dict(os.environ, NODE_PATH=NODE)
    print(subprocess.run(["node", "/tmp/opencode/probe.js"], capture_output=True, text=True, env=env).stdout)


if __name__ == "__main__":
    scene = sys.argv[1]
    times = [float(x) for x in sys.argv[2].split(",")]
    sels = [s if s.startswith(("#", ".")) else "#" + s for s in sys.argv[3].split(",")]
    run(scene, times, sels)
