const { chromium } = require('playwright');
const fs = require('fs');
(async () => {
  const [v, from, to, dir] = process.argv.slice(2);
  fs.mkdirSync(dir, { recursive: true });
  const b = await chromium.launch({ args: ['--use-angle=swiftshader','--enable-unsafe-swiftshader'] });
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  p.on('pageerror', e => console.log('PAGEERR', e.message));
  await p.goto(`http://localhost:8765/index.html?v=${v}`);
  await p.waitForFunction('window.ready===true', null, { timeout: 60000 });
  for (let f = +from; f < +to; f++) {
    await p.evaluate(t => window.renderFrame(t), f / 30);
    await p.screenshot({ path: `${dir}/${String(f).padStart(5, '0')}.jpg`, type: 'jpeg', quality: 93 });
  }
  await b.close();
})();
