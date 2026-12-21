// Takes full-page screenshots of each page, desktop and phone, for the PR build ("after")
// and the live site ("before"), and writes shots/manifest.json describing them.
// Usage: node shots.mjs <after-base-url> <before-base-url> <out-dir> <page.html> [page.html ...]
import { chromium } from 'playwright';
import fs from 'node:fs';

const [after, before, out, ...pages] = process.argv.slice(2);
const views = [
  { name: 'desktop', viewport: { width: 1280, height: 900 }, scale: 1, mobile: false },
  { name: 'phone', viewport: { width: 390, height: 844 }, scale: 2, mobile: true },
];

fs.mkdirSync(out, { recursive: true });
const browser = await chromium.launch();
const manifest = [];
for (const page of pages) {
  for (const v of views) {
    const ctx = await browser.newContext({
      viewport: v.viewport, deviceScaleFactor: v.scale, isMobile: v.mobile, hasTouch: v.mobile,
    });
    const tab = await ctx.newPage();
    const base = page.replace(/\.html$/, '').replace(/[^A-Za-z0-9-]/g, '_');
    const entry = { page, view: v.name, after: null, before: null };
    for (const [kind, root] of [['after', after], ['before', before]]) {
      if (!root) continue;
      const file = `${base}-${v.name}-${kind}.png`;
      try {
        const resp = await tab.goto(`${root}/${page}`, { waitUntil: 'networkidle', timeout: 30000 });
        if (!resp || !resp.ok()) throw new Error(`HTTP ${resp ? resp.status() : 'no response'}`);
        await tab.waitForTimeout(500);
        await tab.screenshot({ path: `${out}/${file}`, fullPage: true });
        entry[kind] = file;
      } catch (e) {
        console.error(`${kind} ${page} (${v.name}): ${e.message}`);
      }
    }
    manifest.push(entry);
    await ctx.close();
  }
}
await browser.close();
fs.writeFileSync(`${out}/manifest.json`, JSON.stringify(manifest, null, 2));
console.log(`captured ${manifest.length} page/view combinations`);
