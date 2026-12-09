// Export every product in brand/label-maker.html to brand/mockup-labels/:
//   <id>.html  print file at exact size with 2 mm bleed (opens the print dialog)
//   <id>.pdf   the same, as a PDF
//   <id>.png   the trimmed label at 300 dpi, for mock-ups and presentations
// Needs Node with Playwright and an internet connection for the Google fonts.
//   node brand/tools/export_mockup_labels.js
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');

const ROOT = path.resolve(__dirname, '..', '..');
const MAKER = 'file://' + path.join(ROOT, 'brand', 'label-maker.html');
const OUT = path.join(ROOT, 'brand', 'mockup-labels');
const BLEED = 2, PX = 96 / 25.4, DPI = 300;

(async () => {
  fs.mkdirSync(OUT, { recursive: true });
  const browser = await chromium.launch();
  const ctx = await browser.newContext({ acceptDownloads: true, viewport: { width: 1440, height: 1000 } });
  const page = await ctx.newPage();
  await page.goto(MAKER);
  await page.evaluate(() => localStorage.clear());
  await page.reload();
  await page.waitForTimeout(1000);
  const keys = await page.$$eval('#prod option', o => o.map(x => x.value));
  const made = [];
  for (const key of keys) {
    await page.selectOption('#prod', key);
    await page.waitForTimeout(300);
    const failed = await page.$$eval('#checks li.bad', l => l.map(x => x.innerText));
    if (failed.length) console.warn(`${key}: ${failed.join(' | ')}`);
    const title = await page.$eval('#f-title', e => e.value);
    const dims = await page.$eval('#f-layout-w', e => +e.value).then(async w => [w, await page.$eval('#f-layout-h', e => +e.value)]);
    const [dl] = await Promise.all([page.waitForEvent('download'), page.click('#printfile')]);
    const html = path.join(OUT, key + '.html');
    await dl.saveAs(html);

    const p = await ctx.newPage();
    await p.goto('file://' + html);
    await p.evaluate(() => document.fonts.ready);
    await p.waitForTimeout(400);
    await p.pdf({ path: path.join(OUT, key + '.pdf'), preferCSSPageSize: true, printBackground: true });
    await p.close();

    const shot = await browser.newPage({ deviceScaleFactor: DPI / 96, viewport: { width: 1200, height: 900 } });
    await shot.goto('file://' + html);
    await shot.evaluate(() => document.fonts.ready);
    await shot.waitForTimeout(400);
    await shot.screenshot({ path: path.join(OUT, key + '.png'),
      clip: { x: BLEED * PX, y: BLEED * PX, width: dims[0] * PX, height: dims[1] * PX } });
    await shot.close();
    made.push({ key, title, w: dims[0], h: dims[1], failed });
    console.log(`${key}: ${dims[0]} x ${dims[1]} mm${failed.length ? ', CHECKS FAILED' : ''}`);
  }
  fs.writeFileSync(path.join(OUT, 'labels.json'), JSON.stringify(made, null, 1) + '\n');
  await browser.close();
})();
