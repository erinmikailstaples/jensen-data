// Post-deploy smoke check: node verify-live.mjs [https://jensen-data.fly.dev]
import { chromium } from "playwright";
import AxeBuilder from "@axe-core/playwright";
import assert from "node:assert/strict";
import { mkdir } from "node:fs/promises";
const base = process.argv[2] || "https://jensen-data.fly.dev";
const shots = new URL("./screenshots/", import.meta.url).pathname;
await mkdir(shots, { recursive: true });
const b = await chromium.launch();
try {
  for (const [w, h, tag] of [[1440, 900, "desktop"], [390, 844, "mobile"]]) {
    const ctx = await b.newContext({ viewport: { width: w, height: h } });
    const p = await ctx.newPage();
    const errors = [];
    p.on("pageerror", e => errors.push(e.message));
    p.on("console", m => { if (m.type() === "error") errors.push(m.text()); });
    for (const path of ["/", "/methods.html"]) {
      const r = await p.goto(base + path, { waitUntil: "networkidle" });
      assert.equal(r.status(), 200, path);
      const broken = await p.$$eval("img", imgs => imgs.filter(i => !i.complete || i.naturalWidth === 0).map(i => i.src));
      assert.deepEqual(broken, [], "broken images " + path);
      const axe = await new AxeBuilder({ page: p }).withTags(["wcag2a", "wcag2aa", "wcag21a", "wcag21aa"]).analyze();
      assert.equal(axe.violations.length, 0, JSON.stringify(axe.violations.map(v => v.id)));
    }
    assert.deepEqual(errors, [], "console/CSP errors");
    await p.goto(base + "/", { waitUntil: "networkidle" });
    await p.screenshot({ path: `${shots}live-${tag}-hero.png` });
    if (tag === "desktop") {
      assert.equal(await p.getAttribute('meta[property="og:image"]', "content"), base + "/assets/og.png");
      assert.equal(await p.getAttribute('link[rel="canonical"]', "href"), base + "/");
      await p.goto(base + "/does-not-exist", { waitUntil: "networkidle" });
      await p.screenshot({ path: `${shots}live-404.png` });
    }
    await ctx.close();
  }
  console.log(`Live OK: ${base} — home + methods 200, no console/CSP errors, no broken images, 0 axe WCAG A/AA violations (desktop + 390px), og/canonical correct, 404 page renders.`);
} finally { await b.close(); }
