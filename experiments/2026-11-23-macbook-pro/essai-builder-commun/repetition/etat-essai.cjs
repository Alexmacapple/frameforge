// Essai : un état de navigateur sauvegardé (IndexedDB compris) rouvre-t-il l'atelier sur la
// newsletter créée, et sur quel écran ?
const { chromium } = require(process.env.FF_PLAYWRIGHT);
const URL = process.env.WEB_URL;
const OUT = process.env.STATE_OUT;
(async () => {
  const b = await chromium.launch();
  let ctx = await b.newContext({ locale: 'fr-FR', viewport: { width: 1920, height: 1080 } });
  let page = await ctx.newPage();
  await page.goto(URL); await page.waitForFunction(() => window.MailBuilder?.ready);
  await page.getByRole('button', { name: 'Créer à partir de cet exemple « Information de service »' }).click();
  await page.locator('#editor-page').waitFor();
  await page.waitForTimeout(1500);
  await ctx.storageState({ path: OUT, indexedDB: true });
  await ctx.close();
  ctx = await b.newContext({ locale: 'fr-FR', viewport: { width: 1920, height: 1080 }, storageState: OUT });
  page = await ctx.newPage();
  await page.goto(URL); await page.waitForFunction(() => window.MailBuilder?.ready);
  await page.waitForTimeout(1000);
  const r = await page.evaluate(() => ({
    editeur: !!document.querySelector('#editor-page')?.offsetParent,
    accueil_guide: !!document.querySelector('#welcome') && !document.querySelector('#welcome').hidden,
    cartes: [...document.querySelectorAll('#newsletter-list > li')].filter((e) => e.offsetParent).map((e) => e.innerText.split('\n')[0]),
    reprendre: [...document.querySelectorAll('button')].filter((e) => e.offsetParent && /^Reprendre/.test(e.textContent)).map((e) => e.textContent.trim()),
  }));
  console.log(JSON.stringify(r));
  await b.close();
})();
