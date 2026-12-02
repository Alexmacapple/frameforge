// Capture de l'atelier portable de courriels : le lien source d'un bloc, puis le pré-en-tête masqué.
// Navigateur, pointeur, horloge, journal et conversion viennent de film-chain/capture_lib.cjs ;
// défilements, visées et clics de essai-builder-commun/gestes.cjs.
//
// Un préparatif est fait par le script avant la première phrase : l'import de lettre-preparee.json.
// Le film montre la saisie du pré-en-tête, pas son effet : il n'apparaît que dans la boîte de
// réception du destinataire, selon sa messagerie.
// Agrandissement 1,5 : zone montrée x 320 à 1600, y 0 à 720, sous-titres au-delà de y 570 environ.
const fs = require('fs');
const path = require('path');
const { record } = require('../film-chain/capture_lib.cjs');
const gestes = require('../essai-builder-commun/gestes.cjs');

const FICHE = JSON.parse(fs.readFileSync(path.join(__dirname, 'provenance-manifest.json'), 'utf8'));
const URL = 'https://www.service-public.fr/';
const LABEL = 'Lire le dossier complet';
const PREHEADER = 'Permanences de janvier, agenda du trimestre et dépôt des dossiers.';

record({
  filmDir: __dirname,
  url: 'file://' + path.join(__dirname, FICHE.source.ref),
  durationS: FICHE.film.duration_s,
  mediaRef: FICHE.capture.media_ref,
  eventsRef: FICHE.capture.events_ref,
  play: async (tools) => {
    const { page, at, mark, appear } = tools;
    const { bring, click, retype, parkNow } = gestes(tools, { park: { x: 1530, y: 60 } });
    const observed = {};
    const start = (i) => FICHE.scenes[i].narration.start_s;
    if (FICHE.scenes.length !== 5) throw new Error('cinq scènes attendues dans la fiche');
    await page.waitForFunction(() => window.MailBuilder?.ready);
    await page.locator('#project-input').setInputFiles(path.join(__dirname, 'lettre-preparee.json'));
    await appear('#editor-page');
    mark('prepared_letter_open');

    const items = page.locator('#block-list > li');
    const entry = items.nth(5).locator('button, a, [role=button]').last();
    const editor = page.locator('#block-editor');
    const sourceUrl = editor.getByLabel('Lien source facultatif du bloc');
    const sourceLabel = editor.getByLabel('Intitulé du lien source');
    const show = editor.locator('[data-show-in-preview]');
    const summary = page.locator('summary', { hasText: 'Ajouter un composant' });
    const search = page.locator('#catalogue-search');
    const option = page.locator('#catalogue option').filter({ hasText: /^Pré-en-tête masqué$/ });
    const add = page.locator('#catalogue-add');

    // 1. Sélection de la mise en avant ; ses champs de lien source sont en bas de ses champs.
    await at(start(0) + 0.3);
    await bring(entry, 330, 1300);
    await click(entry, start(0) + 3.6, 'block_clicked');
    observed.selected_block = (await entry.innerText()).split('\n')[0];
    await appear('#block-editor [data-show-in-preview]');
    await page.waitForTimeout(400);
    await bring(sourceUrl, 250, 900);
    mark('source_fields_shown');
    await parkNow();

    // 2. Adresse du lien source, puis son intitulé.
    await click(sourceUrl, start(1) + 0.5);
    await retype(URL, 30);
    mark('source_url_typed');
    await click(sourceLabel, start(1) + 2.8);
    await retype(LABEL, 42);
    mark('source_label_typed');
    observed.source_url = await sourceUrl.inputValue();
    observed.source_label = await sourceLabel.inputValue();
    await parkNow();
    await at(start(2) - 1.5);
    await bring(show, 420, 900);

    // 3. « Voir ce bloc dans l'aperçu » : le lien est sous le bloc.
    await click(show, start(2) + 1.0, 'preview_clicked');
    await appear('#preview-highlight');
    await page.frameLocator('#preview').getByText(LABEL).waitFor();
    mark('preview_shows_source');
    observed.preview_has_source = (await page.frameLocator('#preview').getByText(LABEL).count()) === 1;
    await parkNow();
    await page.waitForTimeout(400);
    const frame = await page.locator('#preview-highlight').boundingBox();
    if (frame.y > 300 || frame.y < 60) await bring(page.locator('#preview-highlight'), 180, 700);

    // 4. Le pré-en-tête masqué, ajouté depuis le catalogue.
    await at(start(3) + 0.2);
    await page.keyboard.press('Escape');
    await page.waitForFunction(() => document.querySelector('#preview-return').hidden);
    observed.focus_after_escape = await page.evaluate(() => document.activeElement.id);
    await page.waitForTimeout(300);
    await bring(summary, 150, 800);
    await click(summary, start(3) + 2.7, 'catalogue_opened');
    await appear('#catalogue-search');
    await bring(search, 110, 500);
    await click(search, start(3) + 4.0);
    await page.keyboard.type('pré-en', { delay: 80 });
    mark('preheader_searched');
    await page.waitForTimeout(250);
    observed.search_results = await page.evaluate(() => [...document.querySelectorAll('#catalogue option')].filter((o) => !o.hidden && !o.disabled).map((o) => o.text));
    await click(option, start(3) + 5.8, 'preheader_chosen');
    observed.chosen_help = (await page.locator('#catalogue-add-help').innerText()).trim();
    await bring(add, 420, 500);
    await click(add, start(3) + 7.7);
    await page.waitForFunction(() => document.querySelector('#notice').textContent.includes('ajouté en position'));
    mark('preheader_added');
    observed.added_notice = (await page.locator('#notice').innerText()).trim();
    observed.blocks_after_add = await items.count();
    await parkNow();

    // 5. Le texte du pré-en-tête.
    await page.waitForFunction(() => /^field-/.test(document.activeElement.id));
    const field = page.locator('#' + (await page.evaluate(() => document.activeElement.id)));
    observed.preheader_field = await page.evaluate(() => document.querySelector(`label[for="${document.activeElement.id}"]`).innerText.trim());
    await page.waitForTimeout(300);
    await bring(field, 250, 800);
    await click(field, start(4) + 0.8);
    await retype(PREHEADER, 34);
    mark('preheader_typed');
    observed.preheader_text = await field.inputValue();
    await parkNow();

    await at(FICHE.film.duration_s - 0.4);
    return { observed };
  },
});
