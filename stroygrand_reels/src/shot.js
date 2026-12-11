const { chromium } = require('playwright');
(async () => {
  const [v, ...ts] = process.argv.slice(2);
  const b = await chromium.launch({ args: ['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'] });
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  p.on('console', m => { if (m.type()==='error') console.log('ERR', m.text()); });
  p.on('pageerror', e => console.log('PAGEERR', e.message));
  await p.goto(`http://localhost:8765/index.html?v=${v}`);
  await p.waitForFunction('window.ready===true', null, { timeout: 60000 });
  for (const t of ts) { const s=Date.now(); await p.evaluate(t => window.renderFrame(t), +t); await p.screenshot({ path: `test_${v}_${t}.jpg`, type: 'jpeg', quality: 95 }); console.log(t, Date.now()-s,'ms'); }
  await b.close();
})();
