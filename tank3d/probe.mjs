import puppeteer from 'puppeteer-core';
const [url, out, tStr] = process.argv.slice(2);
const browser = await puppeteer.launch({ executablePath: '/usr/sbin/chromium', headless: 'shell',
  args: ['--no-sandbox','--use-gl=angle','--use-angle=gl-egl','--enable-unsafe-swiftshader','--hide-scrollbars','--font-render-hinting=none'] });
const page = await browser.newPage();
await page.setViewport({ width: 1080, height: 1920, deviceScaleFactor: 1 });
page.on('pageerror', e => console.log('pageerror: ' + e.message));
page.on('console', m => { if (m.type() === 'error') console.log('console: ' + m.text()); });
await page.goto(url, { waitUntil: 'load' });
await page.waitForFunction('window.__ready !== undefined', { timeout: 120000 });
await page.evaluate(t => window.__shoot(t), Number(tStr || 0));
await page.screenshot({ path: out, type: 'jpeg', quality: 92 });
console.log('ok ' + out);
await browser.close();
