// Prépare sauvegarde-preparee.json : une sauvegarde complète (« Exporter Mes newsletters ») qui
// contient la seule newsletter de lettre-preparee.json. Produite par l'interface de l'atelier.
// À lancer une fois ; le fichier est une entrée du film.
const path = require('path');
const { chromium } = require(process.env.FF_PLAYWRIGHT);
(async () => {
  const browser = await chromium.launch({ headless: true });
  const page = await (await browser.newContext({ acceptDownloads: true })).newPage();
  await page.goto('file://' + path.join(__dirname, 'portable.html'));
  await page.waitForFunction(() => window.MailBuilder?.ready);
  await page.locator('#project-input').setInputFiles(path.join(__dirname, 'lettre-preparee.json'));
  await page.locator('#editor-page').waitFor({ state: 'visible' });
  await page.waitForFunction(() => /enregistrées dans ce navigateur/.test(document.querySelector('#save-state').textContent));
  await page.locator('#files-summary').click();
  const [download] = await Promise.all([page.waitForEvent('download'), page.locator('[data-action="export-library"]').click()]);
  await download.saveAs(path.join(__dirname, 'sauvegarde-preparee.json'));
  console.log('écrit sauvegarde-preparee.json');
  await browser.close();
})().catch((e) => { console.error(e); process.exit(1); });
