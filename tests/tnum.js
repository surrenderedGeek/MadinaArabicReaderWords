// Number builder: generator sanity, unlock, a full session, wrong and right answers.
const { chromium } = require('/opt/node-tools/node_modules/playwright');
(async () => {
  const browser = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox'] });
  const page = await browser.newPage({ viewport: { width: 393, height: 852 } });
  const errs = [];
  page.on('pageerror', e => errs.push('PAGEERR ' + e.message));
  await page.goto('http://localhost:8765/index.html');
  await page.waitForSelector('#units .unit');
  console.log('locked card:', (await page.locator('#numCard').innerText()).replace(/\n+/g, ' | ').slice(0, 160));
  console.log('btn disabled when nothing opened:', await page.locator('#numBtn').isDisabled());
  const res = await page.evaluate(() => {
    const {NRULES,nGen}=window.__t;const out = { bad: [], samples: {}, rules: NRULES.map(r => r.id) };
    NRULES.forEach(r => {
      const seen = new Set();
      for (let i = 0; i < 400; i++) {
        const q = nGen(r.id);
        const ok = q.opts.filter(o => o.ok).length, texts = q.opts.map(o => o.h);
        if (q.opts.length !== 4 || ok !== 1 || new Set(texts).size !== 4) out.bad.push(r.id + ' ' + q.opts.length + ' ok' + ok);
        seen.add(q.opts.find(o => o.ok).h.replace(/<[^>]+>/g, ''));
      }
      out.samples[r.id] = [...seen].slice(0, 6);
    });
    return out;
  });
  console.log('bad questions:', res.bad.length, res.bad.slice(0, 5));
  for (const k of res.rules) console.log(k, '=>', res.samples[k].join(' ؛ '));
  // unlock all and play
  await page.evaluate(() => {
    const {LS,S,save,renderHome,today}=window.__t;
    ['2-9', '2-10', '3-1', '3-3', '3-6', '3-10', '5-3', '5-4'].forEach(id => { const L = LS.find(x => x.id === id); L.items.slice(0, 1).forEach(w => { S.items[w.id + ':m'] = { box: 1, due: today(), seen: 1, miss: 0 }; }); });
    save(); renderHome();
  });
  console.log('unlocked card:', (await page.locator('#numCard').innerText()).replace(/\n+/g, ' | ').slice(0, 120));
  await page.click('#numBtn');
  await page.waitForSelector('#stage .opt');
  let n = 0, rights = 0, wrongs = 0;
  for (;;) {
    if (await page.locator('#stage .res').count()) break;
    if (++n > 40) throw new Error('too many');
    const idx = await page.evaluate(() => window.__t.cur.opts.findIndex(o => o.ok));
    const wrong = n % 4 === 0;
    const pick = wrong ? (idx + 1) % 4 : idx;
    await page.locator(`#stage [data-o="${pick}"]`).click();
    await page.click('#go');
    const cls = await page.locator('#foot').getAttribute('class');
    if (wrong ? !/no/.test(cls) : !/ok/.test(cls)) throw new Error('feedback mismatch ' + cls);
    wrong ? wrongs++ : rights++;
    await page.click('#go');
  }
  console.log('questions answered:', n, 'right', rights, 'wrong', wrongs);
  console.log('result:', (await page.locator('#stage .res').innerText()).replace(/\n+/g, ' ').slice(0, 120));
  await page.click('#go');
  console.log('stats saved:', JSON.stringify(await page.evaluate(() => window.__t.S.num)).slice(0, 200));
  console.log('hearts untouched:', await page.evaluate(() => window.__t.S.hearts));
  await page.screenshot({ path: '/tmp/num_home.png', fullPage: false });
  // my words
  console.log('home card:', (await page.locator('#myTxt').innerText()));
  await page.click('#myBtn');
  await page.waitForSelector('#myList .mr');
  console.log('rows all:', await page.locator('#myList .mr').count(), '|', await page.locator('#myCount').innerText());
  await page.click('[data-mb="5"]');
  console.log('book 5 count:', await page.locator('#myCount').innerText());
  await page.click('[data-mb="all"]');
  await page.fill('#myQ', 'كتاب');
  console.log('search كتاب:', await page.locator('#myCount').innerText(), '|', (await page.locator('#myList .mr').first().innerText()).replace(/\n+/g,' '));
  await page.fill('#myQ', 'door');
  console.log('search door:', await page.locator('#myCount').innerText());
  await page.fill('#myQ', '');
  await page.click('[data-mb="all"]'); await page.selectOption('#myS', 'new');
  console.log('not started:', await page.locator('#myCount').innerText());
  await page.selectOption('#myS', 'all');
  if (await page.locator('#myMore').count()) { await page.click('#myMore'); console.log('after more rows:', await page.locator('#myList .mr').count()); }
  await page.screenshot({ path: '/tmp/my_words.png' });
  await page.click('#myClose');
  console.log('closed, home visible:', await page.locator('#myBtn').isVisible());
  console.log(errs.length ? errs.join('\n') : 'no page errors');
  await browser.close();
})();
