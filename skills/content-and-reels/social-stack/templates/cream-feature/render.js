// Headless PNG exporter for cream-feature template.
// Renders every card in the page to a 2160x2700 PNG (scale 2). Reliable on file://.
// Usage:  node render.js            -> renders all cards to ./out/<slug>.png
//         node render.js mydir      -> output to ./mydir/
const puppeteer = require('puppeteer-core');
const path = require('path');
const fs = require('fs');

const CHROME = process.env.CHROME_PATH || 'C:/Program Files/Google/Chrome/Application/chrome.exe';
const OUT = path.resolve(process.argv[2] || 'out');

(async () => {
  if (!fs.existsSync(OUT)) fs.mkdirSync(OUT, { recursive: true });
  const file = 'file:///' + path.resolve('index.html').replace(/\\/g, '/');
  const browser = await puppeteer.launch({
    executablePath: CHROME,
    headless: 'new',
    args: ['--no-sandbox', '--force-device-scale-factor=2', '--high-dpi-support=1']
  });
  const page = await browser.newPage();
  await page.setViewport({ width: 1200, height: 1500, deviceScaleFactor: 2 });
  await page.goto(file, { waitUntil: 'networkidle0' });
  await new Promise(r => setTimeout(r, 1300)); // fonts + images settle
  const cards = await page.$$('.card');
  for (const card of cards) {
    const id = await card.evaluate(el => el.id);
    await card.screenshot({ path: path.join(OUT, id + '.png') });
    console.log('rendered', id + '.png');
  }
  await browser.close();
  console.log('done ->', OUT);
})();
