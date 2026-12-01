import puppeteer from 'puppeteer-core';
import fs from 'node:fs';

const url = process.argv[2];
const out = process.argv[3];
const frames = Number(process.argv[4] || 10);
const fps = Number(process.argv[5] || 30);
const from = Number(process.argv[6] || 0);
const width = Number(process.argv[7] || 720);
const height = Number(process.argv[8] || 1280);
fs.mkdirSync(out, { recursive: true });

let browser;
try {
  browser = await puppeteer.launch({
    executablePath: '/usr/sbin/chromium',
    headless: 'shell',
    args: ['--no-sandbox', '--use-gl=angle', '--use-angle=gl-egl', '--enable-unsafe-swiftshader', '--hide-scrollbars'],
  });
  const page = await browser.newPage();
  await page.setViewport({ width, height });
  page.on('pageerror', (e) => { console.log('pageerror: ' + e.message); process.exitCode = 1; });
  await page.goto(url, { waitUntil: 'load' });
  const info = await page.evaluate(() => window.__ready);
  console.log('ready', JSON.stringify(info));
  const t0 = Date.now();
  for (let i = 0; i < frames; i++) {
    await page.evaluate((t) => window.__shoot(t), (from + i) / fps);
    await page.screenshot({ path: out + '/f_' + String(from + i).padStart(5, '0') + '.png' });
  }
  console.log('frames=' + frames + ' ms_per_frame=' + Math.round((Date.now() - t0) / frames));
} catch (e) {
  console.log('Error: ' + (e && e.message ? e.message : e));
  process.exitCode = 1;
} finally {
  if (browser) await browser.close();
}
