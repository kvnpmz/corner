import puppeteer from 'puppeteer-core';
import fs from 'node:fs';
const [url, out] = process.argv.slice(2);
const browser = await puppeteer.launch({ executablePath: '/usr/sbin/chromium', headless: 'shell',
  args: ['--no-sandbox','--use-gl=angle','--use-angle=gl-egl','--enable-unsafe-swiftshader','--hide-scrollbars','--font-render-hinting=none'] });
const page = await browser.newPage();
await page.setViewport({ width: 1080, height: 1920, deviceScaleFactor: 1 });
page.on('pageerror', e => console.log('pageerror: ' + e.message));
await page.goto(url, { waitUntil: 'load' });
await page.waitForFunction('window.__ready !== undefined', { timeout: 120000 });
await page.evaluate(() => document.fonts.ready);
const a = await page.evaluate(() => window.__audit());
fs.writeFileSync(out, JSON.stringify(a, null, 1));
console.log('audit ok', a.shots.length, 'shots', a.words, 'words');
await browser.close();
