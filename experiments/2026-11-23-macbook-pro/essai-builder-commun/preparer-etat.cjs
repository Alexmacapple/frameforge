// Prépare l'état de navigateur au début d'une partie du film unique, en rejouant hors film les
// gestes des scènes précédentes avec les valeurs du storyboard, puis l'enregistre (IndexedDB
// compris) pour FF_CAPTURE_STATE.
// Usage : FF_PLAYWRIGHT=… WEB_URL=… node preparer-etat.cjs apres-partie1|apres-partie3 SORTIE.json
const { chromium } = require(process.env.FF_PLAYWRIGHT);
const WEB = process.env.WEB_URL;
const [quand, sortie] = process.argv.slice(2);
const SP = 'https://www.service-public.gouv.fr/';
const D = 'Service de démonstration (fictif)';
const NOM = 'Fermeture de l’accueil';
const T = 'Fermeture exceptionnelle de l’accueil le vendredi 11 décembre';

(async () => {
  const b = await chromium.launch();
  const ctx = await b.newContext({ locale: 'fr-FR', viewport: { width: 1920, height: 1080 } });
  const page = await ctx.newPage();
  const v = (loc) => loc.filter({ visible: true }).first();
  const field = (l) => v(page.getByLabel(l, { exact: true }));
  const fillAt = async (prefix, pairs) => { await v(page.locator('[data-select]').filter({ hasText: prefix })).click(); for (const [l, val] of pairs) await field(l).fill(val); };
  await page.goto(WEB); await page.waitForFunction(() => window.MailBuilder?.ready);
  // Partie 1, scènes 7 à 20 : la newsletter du film, entièrement remplie.
  await page.getByRole('button', { name: 'Créer à partir de cet exemple « Information de service »' }).click();
  await page.locator('#editor-page').waitFor();
  await field('Nom de la newsletter (obligatoire)').fill(NOM);
  await field('Objet du courriel').fill(T);
  await fillAt('1. En-tête Marianne', [['Nom du service', D]]);
  await fillAt('2. Titre principal', [['Titre principal', T]]);
  await fillAt('3. Chapô signé', [['Chapô', 'En raison de travaux, l’accueil du public sera fermé toute la journée du vendredi 11 décembre. Vos démarches en ligne restent disponibles.'], ['Prénom et nom du signataire', 'Camille Martin (personne fictive)'], ['Fonction du signataire', 'Responsable de l’accueil, ' + D]]);
  await fillAt('4. Paragraphe', [['Texte du paragraphe', 'Pendant cette fermeture, vous pouvez faire vos démarches en ligne.\n\nL’accueil rouvrira le lundi 14 décembre aux horaires habituels.']]);
  await fillAt('5. Bouton primaire', [['Adresse HTTPS du bouton (obligatoire)', SP], ['Texte du bouton - Intitulé du lien (obligatoire)', 'Faire vos démarches en ligne']]);
  await fillAt('6. Pied de page Marianne', [['Mention d’abonnement', 'Vous recevez ce message car vous êtes abonné à la liste d’information des usagers du ' + D + '.'], ['Adresse HTTPS ou mailto de la politique de données personnelles (obligatoire)', SP + 'P10001'], ['Texte du lien vers la politique de données personnelles - Intitulé du lien (obligatoire)', 'Lire notre politique de données personnelles'], ['Nom du service', D]]);
  await fillAt('7. Lien de désabonnement', [['Adresse HTTPS ou mailto de désabonnement (obligatoire)', SP + 'actualites/lettresp/abonnement'], ['Texte du lien de désabonnement - Intitulé du lien (obligatoire)', 'gérez votre abonnement.']]);
  await page.waitForTimeout(2000);
  // Contrôle : la copie passe sans fenêtre, comme à la scène 21.
  await ctx.grantPermissions(['clipboard-read', 'clipboard-write'], { origin: new URL(WEB).origin });
  await v(page.getByRole('button', { name: 'Copier le courriel' })).click();
  await page.waitForFunction(() => document.querySelector('#notice').textContent.includes('Courriel copié') || document.querySelector('#check-dialog').open);
  if (await page.evaluate(() => document.querySelector('#check-dialog').open)) throw new Error('la newsletter préparée signale encore un point');
  if (quand !== 'apres-partie1') throw new Error('état inconnu : ' + quand);
  await page.waitForTimeout(1000);
  await ctx.storageState({ path: sortie, indexedDB: true });
  console.log(JSON.stringify({ status: 'PASS', etat: quand, sortie }));
  await b.close();
})().catch((e) => { console.error(e.message); process.exit(1); });
