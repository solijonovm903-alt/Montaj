const { chromium } = require('playwright');
(async () => {
  const [m, out] = process.argv.slice(2);
  const b = await chromium.launch({ args: ['--use-angle=swiftshader','--enable-unsafe-swiftshader'] });
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  p.on('pageerror', e => console.log('PAGEERR', e.message));
  await p.goto('http://localhost:8765/index.html?m=' + m);
  await p.waitForFunction('window.ready===true', null, { timeout: 60000 });
  await p.evaluate(() => window.renderCover());
  await p.screenshot({ path: out, type: 'jpeg', quality: 94 });
  await b.close();
})();
