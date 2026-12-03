// Capture de l'atelier portable de courriels : les blocs riches (bannière de campagne, chiffres clés,
// deux cartes d'information, contact de service) et les deux couleurs de fond d'une mise en avant.
// Navigateur, pointeur, horloge, journal et conversion viennent de film-chain/capture_lib.cjs ;
// défilements, visées et clics de essai-builder-commun/gestes.cjs.
//
// Préparatifs faits par le script avant la première phrase, sans geste du pointeur : import de
// lettre-preparee.json, retrait de quatre blocs, ajout de six composants du catalogue, saisie de
// leurs textes (sauf les deux saisies filmées). Les images restent les illustrations d'exemple.
// Chaque bloc est sélectionné dans la liste entre deux phrases.
// Agrandissement 1,5 : zone montrée x 320 à 1600, y 0 à 720, sous-titres au-delà de y 570 environ.
const fs = require('fs');
const path = require('path');
const { record } = require('../film-chain/capture_lib.cjs');
const gestes = require('../essai-builder-commun/gestes.cjs');

const FICHE = JSON.parse(fs.readFileSync(path.join(__dirname, 'provenance-manifest.json'), 'utf8'));
const BANNER = 'Rejoignez le réseau des partenaires';
const FIGURE = '1 200 partenaires accompagnés';
const COORDS = 'partenariats@service.example';
const KEEP = 'À retenir';
const COMPOSITION = [
  ['Bannière de campagne', { 'Message de la campagne': BANNER }],
  ['Chiffres clés et liste', {
    'Deuxième chiffre clé': '48 ateliers organisés',
    'Texte du premier sous-titre': 'Simplifier les démarches des associations.',
    'Texte du deuxième sous-titre': 'Un interlocuteur unique par dossier.',
    'Texte du troisième sous-titre': 'Répondre sous dix jours.',
    'Texte du quatrième sous-titre': 'Une équipe de six agents.',
  }],
  ['Deux cartes d’information', {
    'Titre de la section': 'Deux dispositifs',
    'Titre de la première carte': 'Aide au démarrage',
    'Description de la première carte': 'Pour les projets de moins d’un an.',
    'Chiffre clé de la première carte': 'Jusqu’à 5 000 €',
    'Titre de la deuxième carte': 'Aide au développement',
    'Description de la deuxième carte': 'Pour les projets déjà lancés.',
    'Chiffre clé de la deuxième carte': 'Jusqu’à 20 000 €',
  }],
  ['Contact de service', { 'Nom du service': 'Direction des partenariats' }],
  ['Mise en avant · lavande', { 'Titre de la mise en avant': KEEP, 'Texte de la mise en avant': 'Les dossiers sont à déposer avant le 31 janvier.' }],
  ['Mise en avant · gris', { 'Titre de la mise en avant': KEEP, 'Texte de la mise en avant': 'Les dossiers sont à déposer avant le 31 janvier.' }],
];

record({
  filmDir: __dirname,
  url: 'file://' + path.join(__dirname, FICHE.source.ref),
  durationS: FICHE.film.duration_s,
  mediaRef: FICHE.capture.media_ref,
  eventsRef: FICHE.capture.events_ref,
  play: async (tools) => {
    const { page, at, glide, mark, appear } = tools;
    const { wheel, bring, click, retype, parkNow } = gestes(tools, { park: { x: 1530, y: 60 } });
    const observed = {};
    const start = (i) => FICHE.scenes[i].narration.start_s;
    if (FICHE.scenes.length !== 5) throw new Error('cinq scènes attendues dans la fiche');
    const items = page.locator('#block-list > li');
    const entry = (i) => items.nth(i).locator('button, a, [role=button]').last();
    const editor = page.locator('#block-editor');
    const field = (label) => editor.getByLabel(label, { exact: true });
    const show = editor.locator('[data-show-in-preview]');
    const mail = page.frameLocator('#preview');
    const saved = () => page.waitForFunction(() => /enregistrées dans ce navigateur/.test(document.querySelector('#save-state').textContent));
    const noticed = (text) => page.waitForFunction((t) => document.querySelector('#notice').textContent.includes(t), text);
    const mailText = async () => (await mail.locator('body').innerText()).replace(/\s+/g, ' ');
    // Le pointeur désigne un élément de l'aperçu depuis sa marge gauche, sans le recouvrir.
    const beside = async (locator) => {
      const b = await locator.boundingBox();
      return { x: (await page.locator('#preview').boundingBox()).x - 14, y: b.y + b.height / 2 };
    };
    // Sélection d'un bloc dans la liste, entre deux phrases.
    const select = async (i, atS, name) => {
      await at(atS - 1.7);
      await bring(entry(i), 330, 700);
      await click(entry(i), atS, name);
      await appear('#block-editor [data-show-in-preview]');
      await page.waitForTimeout(350);
    };
    // « Voir ce bloc dans l'aperçu », puis le bloc encadré amené dans le haut de la fenêtre.
    const preview = async (atS) => {
      await at(atS - 1.4);
      await bring(show, 300, 400);
      await click(show, atS);
      await appear('#preview-highlight');
      await page.waitForTimeout(200);
      const frame = await page.locator('#preview-highlight').boundingBox();
      if (frame.y > 250 || frame.y < 40) await bring(page.locator('#preview-highlight'), 120, 400);
    };

    await page.waitForFunction(() => window.MailBuilder?.ready);
    await page.locator('#project-input').setInputFiles(path.join(__dirname, 'lettre-preparee.json'));
    await appear('#editor-page');
    for (const n of [5, 4, 3, 2]) {
      await entry(n).click();
      await editor.getByRole('button', { name: 'Retirer le bloc', exact: true }).click();
      await noticed('retiré');
    }
    await entry(1).click();
    const catalogue = page.locator('summary', { hasText: 'Ajouter un composant' });
    await catalogue.click();
    for (let i = 0; i < COMPOSITION.length; i++) {
      const [component, texts] = COMPOSITION[i];
      await page.locator('#catalogue').selectOption({ label: component });
      await page.locator('#catalogue-add').click();
      await noticed(`ajouté en position ${i + 3} `);
      for (const [label, value] of Object.entries(texts)) await field(label).fill(value);
    }
    await catalogue.click();
    await saved();
    await bring(page.locator('#preview-title'), 400, 300);
    mark('letter_prepared');
    observed.blocks = (await items.locator('button, a, [role=button]').allInnerTexts()).map((t) => t.split('\n')[0]).filter((t) => /^\d/.test(t));

    // 1. La bannière de campagne, en tête de l'aperçu.
    await at(start(0) + 0.4);
    await bring(page.locator('#preview'), 40, 1200);
    await at(start(0) + 4.2);
    await glide(await beside(mail.getByText(BANNER)), 700);
    mark('banner_shown');
    observed.banner_in_preview = (await mailText()).includes(BANNER);
    await parkNow();

    // 2. Les chiffres clés : un chiffre saisi, puis le bloc dans l'aperçu.
    await select(3, start(1) - 1.6, 'figures_clicked');
    await bring(field('Premier chiffre clé'), 200, 500);
    await click(field('Premier chiffre clé'), start(1) + 0.6);
    await retype(FIGURE, 40);
    mark('figure_typed');
    await saved();
    await preview(start(1) + 3.6);
    mark('figures_previewed');
    await parkNow();
    observed.figure_in_preview = (await mailText()).includes(FIGURE);

    // 3. Les deux cartes : leurs champs parcourus, puis le bloc dans l'aperçu.
    await select(4, start(2) - 1.6, 'cards_clicked');
    await bring(field('Titre de la section'), 150, 500);
    await at(start(2) + 0.4);
    await wheel(520, 2000);
    const labels = await editor.locator('label').allInnerTexts();
    const card = (rank) => labels.filter((l) => l.includes(`${rank} carte`) && !l.startsWith('Source') && !l.startsWith('Traitement')).length;
    observed.first_card_fields = card('première');
    observed.second_card_fields = card('deuxième');
    observed.cards_have_same_fields = observed.first_card_fields === 5 && observed.second_card_fields === 5;
    await preview(start(2) + 4.8);
    mark('cards_previewed');
    await parkNow();

    // 4. Le contact de service : les coordonnées saisies, puis le bloc dans l'aperçu.
    await select(5, start(3) - 1.6, 'contact_clicked');
    await bring(field('Coordonnées du service'), 380, 500);
    await click(field('Coordonnées du service'), start(3) + 0.5);
    await retype(COORDS, 40);
    mark('contact_typed');
    await saved();
    await preview(start(3) + 3.4);
    mark('contact_previewed');
    await parkNow();
    observed.contact_in_preview = (await mailText()).includes(COORDS);

    // 5. La mise en avant, en lavande puis en gris : deux composants.
    await select(6, start(4) - 1.6, 'highlight_clicked');
    await preview(start(4) + 1.2);
    const titles = mail.getByText(KEEP, { exact: true });
    await at(start(4) + 3.4);
    await glide(await beside(titles.nth(0)), 600);
    await at(start(4) + 5.4);
    await glide(await beside(titles.nth(1)), 600);
    mark('two_backgrounds_shown');
    observed.backgrounds = await titles.evaluateAll((els) => els.map((e) => {
      for (let n = e; n; n = n.parentElement) {
        const c = getComputedStyle(n).backgroundColor;
        if (c && c !== 'rgba(0, 0, 0, 0)' && c !== 'transparent') return c;
      }
      return null;
    }));
    observed.two_backgrounds = observed.backgrounds.length === 2 && observed.backgrounds[0] !== observed.backgrounds[1]
      && observed.blocks[6] === '7. Mise en avant · lavande' && observed.blocks[7] === '8. Mise en avant · gris';
    await at(start(4) + 8.6);
    await parkNow();

    await at(FICHE.film.duration_s - 0.4);
    return { observed };
  },
});
