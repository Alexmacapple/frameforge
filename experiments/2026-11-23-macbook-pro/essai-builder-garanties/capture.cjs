// Capture de l'atelier portable de courriels : ce que l'atelier ne garantit pas avant l'envoi.
// L'aperçu n'est pas le message reçu, ses liens sont inactifs, le nom n'est pas l'objet, et l'envoi de
// test est la seule preuve.
// Navigateur, pointeur, horloge, journal et conversion viennent de film-chain/capture_lib.cjs ;
// défilements, visées et clics de essai-builder-commun/gestes.cjs.
//
// Préparatifs faits par le script avant la première phrase : autorisation du presse-papiers, import
// de lettre-preparee.json, nom du service dans l'en-tête (pour que la copie finale soit directe).
// Le clic dans l'aperçu est un vrai clic sur un lien du courriel. Aucune messagerie n'est filmée.
// Agrandissement 1,5 : zone montrée x 320 à 1600, y 0 à 720, sous-titres au-delà de y 570 environ.
const fs = require('fs');
const path = require('path');
const { record } = require('../film-chain/capture_lib.cjs');
const gestes = require('../essai-builder-commun/gestes.cjs');

const FICHE = JSON.parse(fs.readFileSync(path.join(__dirname, 'provenance-manifest.json'), 'utf8'));
const ARTICLE = 'Nos permanences d’accompagnement reprennent en janvier';

record({
  filmDir: __dirname,
  url: 'file://' + path.join(__dirname, FICHE.source.ref),
  durationS: FICHE.film.duration_s,
  mediaRef: FICHE.capture.media_ref,
  eventsRef: FICHE.capture.events_ref,
  play: async (tools) => {
    const { page, at, glide, clickHere, mark, appear } = tools;
    const { bring, hover, click, parkNow } = gestes(tools, { park: { x: 1530, y: 60 } });
    const observed = {};
    const start = (i) => FICHE.scenes[i].narration.start_s;
    if (FICHE.scenes.length !== 5) throw new Error('cinq scènes attendues dans la fiche');
    const items = page.locator('#block-list > li');
    const entry = (i) => items.nth(i).locator('button, a, [role=button]').last();
    const editor = page.locator('#block-editor');
    const preview = page.locator('#preview');

    await page.context().grantPermissions(['clipboard-read', 'clipboard-write']);
    await page.waitForFunction(() => window.MailBuilder?.ready);
    await page.locator('#project-input').setInputFiles(path.join(__dirname, 'lettre-preparee.json'));
    await appear('#editor-page');
    await entry(0).click();
    await editor.getByLabel('Nom du service', { exact: true }).fill('Direction des partenariats');
    await page.waitForFunction(() => /enregistrées dans ce navigateur/.test(document.querySelector('#save-state').textContent));
    await bring(page.locator('#preview-title'), 400, 300);
    mark('letter_prepared');

    // 1. L'aperçu du courriel.
    await at(start(0) + 0.4);
    await bring(page.locator('#preview-title'), 40, 1200);
    const frameBox = await preview.boundingBox();
    await at(start(0) + 3.6);
    await glide({ x: frameBox.x + frameBox.width + 14, y: frameBox.y + 60 }, 700);
    mark('preview_shown');
    observed.preview_is_visible = await preview.isVisible();
    observed.preview_help = (await page.locator('#preview-links-help').innerText()).trim();

    // 2. Un clic sur un lien de l'aperçu : rien ne s'ouvre.
    const link = page.frameLocator('#preview').getByRole('link', { name: ARTICLE });
    const pagesBefore = page.context().pages().length;
    const urlBefore = page.url();
    await at(start(1) + 0.3);
    await bring(link, 300, 800);
    const box = await link.boundingBox();
    await at(start(1) + 2.0);
    await glide({ x: box.x + box.width / 2, y: box.y + box.height / 2 }, 700);
    await at(start(1) + 3.0);
    await clickHere(110);
    mark('preview_link_clicked');
    observed.clicked_link_href = await link.getAttribute('href');
    await page.waitForTimeout(900);
    mark('nothing_opened');
    observed.preview_links_inactive = page.context().pages().length === pagesBefore && page.url() === urlBefore;
    await parkNow();

    // 3. L'adresse se retrouve dans les champs du bloc.
    const address = editor.getByLabel('Adresse HTTPS de l’article (obligatoire)');
    await at(start(2) - 1.7);
    await bring(entry(3), 330, 900);
    await click(entry(3), start(2) + 0.6, 'article_clicked');
    await appear('#block-editor [data-show-in-preview]');
    await page.waitForTimeout(350);
    await bring(address, 300, 600);
    mark('address_shown');
    observed.article_address = await address.inputValue();
    await parkNow();

    // 4. Le nom, puis l'objet.
    const name = page.locator('#document-name');
    const subject = page.locator('#subject');
    await at(start(3) - 1.6);
    await bring(name, 250, 1000);
    await hover(name, start(3) + 1.8);
    mark('name_shown');
    await hover(subject, start(3) + 5.4);
    mark('subject_shown');
    observed.name_value = await name.inputValue();
    observed.subject_value = await subject.inputValue();

    // 5. « Copier le courriel » : l'atelier rappelle l'envoi de test.
    const copy = page.getByRole('button', { name: 'Copier le courriel' });
    await click(copy, start(4) + 3.2, 'copy_clicked');
    await page.waitForFunction(() => document.querySelector('#notice').textContent.startsWith('Courriel copié'));
    await page.waitForTimeout(250);
    await bring(page.locator('#notice'), 300, 800);
    mark('test_advised');
    observed.copy_notice = (await page.locator('#notice').innerText()).trim();
    observed.notice_advises_test = observed.copy_notice.includes('envoi de test');
    await parkNow();

    await at(FICHE.film.duration_s - 0.4);
    return { observed };
  },
});
