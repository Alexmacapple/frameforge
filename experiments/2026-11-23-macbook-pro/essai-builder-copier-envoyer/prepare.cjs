// Prépare lettre-preparee.json : l'exemple « Lettre d'information », contenus fictifs remplacés par
// l'interface de l'atelier, sauf le nom du service de l'en-tête, que le film corrige. Puis export
// par « Exporter la newsletter ouverte ». À lancer une fois ; le fichier est une entrée du film.
const path = require('path');
const { chromium } = require(process.env.FF_PLAYWRIGHT);
const OUT = path.join(__dirname, 'lettre-preparee.json');
const SITE = 'https://www.service-public.fr/';
const FILL = {
  2: { 'Titre principal': 'La lettre du service · décembre 2026' },
  3: { 'Titre de la section': 'Ce mois-ci', 'Accroche de la section': 'Les actualités de décembre pour nos partenaires.' },
  4: { 'Surtitre de l’article': 'Accompagnement', 'Adresse HTTPS de l’article (obligatoire)': SITE,
    'Titre cliquable de l’article - Intitulé du lien (obligatoire)': 'Nos permanences d’accompagnement reprennent en janvier',
    'Auteur de l’article': 'Équipe d’accueil', 'Date et durée de lecture': '1er décembre 2026 · 2 min de lecture' },
  5: { 'Surtitre de l’article': 'Agenda', 'Adresse HTTPS de l’article (obligatoire)': SITE,
    'Titre cliquable de l’article - Intitulé du lien (obligatoire)': 'Les dates à retenir pour le premier trimestre',
    'Auteur de l’article': 'Secrétariat général', 'Date et durée de lecture': '28 novembre 2026 · 1 min de lecture' },
  6: { 'Titre de la mise en avant': 'À retenir', 'Texte de la mise en avant': 'Les dossiers de subvention sont à déposer avant le 31 janvier.' },
  7: { 'Mention d’abonnement': 'Vous recevez ce message car vous êtes inscrit à la lettre de la Direction des partenariats.',
    'Adresse HTTPS ou mailto de la politique de données personnelles (obligatoire)': SITE,
    'Texte du lien vers la politique de données personnelles - Intitulé du lien (obligatoire)': 'Lire notre politique de données personnelles',
    'Nom du service': 'Direction des partenariats' },
  8: { 'Phrase précédant le lien de désabonnement': 'Pour ne plus recevoir cette lettre,',
    'Adresse HTTPS ou mailto de désabonnement (obligatoire)': SITE,
    'Texte du lien de désabonnement - Intitulé du lien (obligatoire)': 'retirez-vous de la liste.' },
};
(async () => {
  const browser = await chromium.launch({ headless: true });
  const page = await (await browser.newContext({ viewport: { width: 1920, height: 1080 }, acceptDownloads: true })).newPage();
  await page.goto('file://' + path.join(__dirname, 'portable.html'));
  await page.waitForFunction(() => window.MailBuilder?.ready);
  const saved = () => page.waitForFunction(() => /enregistrées dans ce navigateur/.test(document.querySelector('#save-state')?.textContent || ''));
  await page.getByRole('button', { name: 'Créer à partir de cet exemple « Lettre d’information »' }).click();
  await page.locator('#editor-page').waitFor({ state: 'visible' });
  await page.locator('#document-name').fill('Lettre du service · décembre');
  await page.locator('#subject').fill('La lettre du service · décembre 2026');
  for (const [index, fields] of Object.entries(FILL)) {
    await page.locator('#block-list > li').nth(index - 1).locator('button, a, [role=button]').last().click();
    for (const [label, value] of Object.entries(fields)) await page.locator('#block-editor').getByLabel(label, { exact: true }).fill(value);
    await page.waitForTimeout(200);
  }
  await saved();
  await page.getByRole('button', { name: 'Copier le courriel' }).click();
  await page.locator('#check-dialog').waitFor({ state: 'visible' });
  const points = (await page.locator('#check-dialog').innerText()).split('\n').filter((l) => /^(Bloc|Objet)/.test(l));
  console.log(JSON.stringify(points, null, 1));
  await page.locator('#check-cancel').click();
  if (points.length !== 1 || !/^Bloc 1 /.test(points[0])) throw new Error('un seul point attendu, sur le bloc 1');
  await page.locator('#files-summary').click();
  const [download] = await Promise.all([page.waitForEvent('download'), page.locator('[data-action="export-document"]').click()]);
  await download.saveAs(OUT);
  console.log('écrit', OUT);
  await browser.close();
})().catch((e) => { console.error(e); process.exit(1); });
