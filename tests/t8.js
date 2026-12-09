// Book 2: words page, story, quiz and every path node of every unit.
const { chromium } = require('/opt/node-tools/node_modules/playwright');
const BOOK = process.argv[2] || '2';
(async () => {
  const browser = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox'] });
  const page = await browser.newPage({ viewport: { width: 393, height: 852 } });
  const errs = [];
  page.on('pageerror', e => errs.push('PAGEERR ' + e.message));
  await page.goto('http://localhost:8765/index.html');
  await page.waitForSelector('#units .unit');
  await page.selectOption('#sHearts', 'off');
  console.log('book headers:', (await page.locator('.bookhd').allInnerTexts()).map(t => t.replace(/\n+/g, ' | ')).join(' || '));
  let buildSeen = 0, smeanSeen = 0;
  async function playSession(tag) {
    let steps = 0; const c = { opts: 0, pairs: 0, news: 0, build: 0 };
    for (;;) {
      if (++steps > 220) throw new Error('too many steps ' + tag);
      const go = page.locator('#go');
      if (await page.locator('#stage .res').count()) { const t = (await page.locator('#stage .res').innerText()).replace(/\n+/g, ' '); await go.click(); c.end = t.slice(-60); break; }
      if (await page.locator('#stage [data-pl]').count()) {
        c.pairs++;
        const n = await page.locator('#stage [data-pl]').count();
        const lt = await page.locator('#stage [data-pl]').allTextContents();
        if (new Set(lt).size !== lt.length) console.log('  DUP PAIRS', tag, lt.join(' | '));
        for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) {
          const r = page.locator(`#stage [data-pr="${j}"]`);
          if (await r.isDisabled()) continue;
          await page.locator(`#stage [data-pl="${i}"]`).click(); await r.click();
          if (await page.locator(`#stage [data-pl="${i}"]`).isDisabled()) break;
          await page.waitForTimeout(510);
        }
        await go.click(); continue;
      }
      if (await page.locator('#stage .tiles').count()) {
        c.build++; buildSeen++;
        const n = await page.locator('.tiles .tile').count();
        if (n < 2) throw new Error('build with <2 tiles ' + tag);
        for (let i = 0; i < n; i++) await page.locator(`.tiles [data-t="${i}"]`).click();
        await go.click();
        if (!/ok|no/.test(await page.locator('#foot').getAttribute('class'))) throw new Error('no feedback after build ' + tag);
        await go.click(); continue;
      }
      if (await page.locator('#stage [data-o]').count()) {
        c.opts++;
        const q = await page.locator('#stage .qt').first().innerText();
        if (/sentence mean/.test(q)) smeanSeen++;
        const texts = await page.locator('#stage [data-o]').allTextContents();
        if (texts.length < 3) console.log('  FEW OPTIONS', tag, q, texts.join(' | '));
        if (new Set(texts.map(t => t.replace(/^\d/, '').trim())).size !== texts.length) console.log('  DUP OPTIONS', tag, q, texts.join(' | '));
        await page.locator('#stage [data-o="0"]').click(); await go.click();
        if (await page.locator('#stage .opt.good').count() !== 1) throw new Error('good count ' + tag);
        await go.click(); continue;
      }
      if (await page.locator('#stage .wl').count()) { c.news++; await go.click(); continue; }
      await go.click();
    }
    return c;
  }
  const units = page.locator(`#units .unit:has([data-u^="${BOOK}-"])`);
  const nUnits = await units.count();
  for (let u = 0; u < nUnits; u++) {
    const unit = units.nth(u);
    // words + story
    await unit.locator('[data-a="words"]').click();
    await page.waitForSelector('#wpage.on');
    const rows = await page.locator('#wBody .wr').count(), names = await page.locator('#wBody .names span').count();
    if ([0, 2, 3].includes(u)) await page.screenshot({ path: `/home/user/test/k${BOOK}_words${u + 1}.png` });
    const det = page.locator('#wBody details.vr');
    const nd = await det.count();
    if (nd && u < 2) { await det.first().locator('summary').click(); await det.first().scrollIntoViewIfNeeded(); await page.screenshot({ path: `/home/user/test/k${BOOK}_verb${u + 1}.png` }); }
    await page.locator('#wGo').click();
    const tks = await page.locator('#sLines .tk').count(), newTk = await page.locator('#sLines .tk.new').count();
    let empty = 0;
    for (let i = 0; i < tks; i += 4) { await page.locator('#sLines .tk').nth(i).click(); if (!(await page.locator('#wGloss').innerText()).trim()) empty++; }
    if (u === 0) { await page.locator('#sLines .tk').nth(1).click(); await page.screenshot({ path: `/home/user/test/k${BOOK}_story1.png` }); }
    const nq = await page.locator('#wBody .sq').count();
    for (let i = 0; i < nq; i++) await page.locator('#wBody .sq').nth(i).locator('[data-qo="0"]').click();
    await page.locator('#wClose').click();
    const nodes = await unit.locator('.node:not(.opt)').count();
    const out = [];
    for (let k = 0; k < nodes; k++) {
      await unit.locator(`.node[data-a="${k}"]`).click();
      if (await page.locator('#modal.on').count()) await page.locator('[data-m="lgo"]').click();
      await page.waitForSelector('#lesson.on');
      const r = await playSession(`B${BOOK} L${u + 1}.${k}`);
      out.push(`o${r.opts}p${r.pairs}n${r.news}b${r.build}`);
    }
    console.log(`L${u + 1} rows ${rows} names ${names} verbcards ${nd} tokens ${tks} new ${newTk} emptyGloss ${empty} quiz ${nq} | nodes ${nodes}: ${out.join(' ')} | ${await unit.locator('.band').getAttribute('class')}`);
  }
  console.log('build', buildSeen, 'smean', smeanSeen, '|', (await page.locator('.bookhd p').allInnerTexts()).join(' || '));
  await page.evaluate(() => document.querySelectorAll('.bookhd')[1] && document.querySelectorAll('.bookhd')[1].scrollIntoView());
  await page.screenshot({ path: `/home/user/test/k${BOOK}_home.png` });
  console.log(errs.length ? errs.join('\n') : 'no page errors');
  await browser.close();
})().catch(e => { console.error('FAIL', e.message); process.exit(1); });
