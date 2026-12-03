// Exporte seule la newsletter « Fermeture de l'accueil » depuis l'état préparé (préparer-etat.cjs),
// par « Exporter » sur sa carte, pour l'importer dans le portable de la VM (chapitre 5).
// Usage : FF_PLAYWRIGHT=… WEB_URL=… node exporter-newsletter-film.cjs ETAT.json SORTIE.courriel.json
const { chromium } = require(process.env.FF_PLAYWRIGHT);
const fs = require('fs');
const [etat, sortie] = process.argv.slice(2);
(async () => {
  const b = await chromium.launch();
  const ctx = await b.newContext({ locale: 'fr-FR', viewport: { width: 1920, height: 1080 }, storageState: etat, acceptDownloads: true });
  const page = await ctx.newPage();
  await page.goto(process.env.WEB_URL); await page.waitForFunction(() => window.MailBuilder?.ready);
  const card = page.locator('#library-home li, #library-home article').filter({ hasText: 'Fermeture de l’accueil' }).filter({ visible: true }).first();
  const [d] = await Promise.all([page.waitForEvent('download'), card.getByRole('button', { name: 'Exporter' }).click()]);
  await d.saveAs(sortie);
  const t = fs.readFileSync(sortie, 'utf8');
  if (!t.includes('gérez votre abonnement.') || !t.includes('liste d’information des usagers')) throw new Error('newsletter exportée incomplète');
  console.log(JSON.stringify({ status: 'PASS', fichier: d.suggestedFilename() }));
  await b.close();
})().catch((e) => { console.error(e.message); process.exit(1); });
