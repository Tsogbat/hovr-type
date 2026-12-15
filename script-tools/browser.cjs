// Optional second pass through Chromium's browser font sanitizer, entirely offline.
const fs = require('node:fs');
const path = require('node:path');
const puppeteer = require(process.env.HOVR_PUPPETEER || 'puppeteer-core');
(async () => {
  const browser = await puppeteer.launch({
    headless: true,
    executablePath: process.env.HOVR_CHROME || '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
    args: ['--disable-background-networking', '--no-first-run']
  });
  try {
    const page = await browser.newPage();
    page.on('console', m => console.log(m.text()));
    for (const name of ['rekha', 'ritsa', 'kitblock']) {
      const dir = path.join(__dirname, '..', name, 'fonts');
      let n = 0;
      for (const file of fs.readdirSync(dir).filter(s => /\.(ttf|woff2)$/.test(s))) {
        const data = fs.readFileSync(path.join(dir,file)).toString('base64');
        const ok = await page.evaluate(async (encoded, i) => {
          const buf = Uint8Array.from(atob(encoded), c => c.charCodeAt(0));
          const font = new FontFace('Proof'+i, buf);
          await font.load();
          document.fonts.add(font);
          const ctx = document.createElement('canvas').getContext('2d');
          ctx.font = '64px Proof'+i;
          return font.status === 'loaded' && ctx.measureText('Өө Үү fi 012 ₮').width>0;
        }, data, file.replace(/[^a-z]/gi, ''));
        if (!ok) throw new Error(file);
        n++;
      }
      if (n!==18) throw new Error(name + ' style count');
      console.log(name, n, 'fonts accepted by Chromium');
    }
  } finally {await browser.close();}
})().catch(e => { console.error(e); process.exitCode=1; });
