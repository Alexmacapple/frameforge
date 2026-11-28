// Capture de l'atelier portable de courriels : ajouter une image à un article.
// Navigateur, pointeur, horloge, journal et conversion viennent de film-chain/capture_lib.cjs ;
// défilements, visées et clics de essai-builder-commun/gestes.cjs.
//
// Un préparatif est fait par le script avant la première phrase : l'import de lettre-preparee.json.
// Un geste n'est pas celui d'un utilisateur : le choix du fichier image. Le sélecteur de fichier du
// système ne se filme pas ; le pointeur va sur « Choisir un fichier » et le script remet le fichier
// au champ. La source en ligne et « Retirer l'image » sont montrées au pointeur, pas exécutées.
// Agrandissement 1,5 : zone montrée x 320 à 1600, y 0 à 720, sous-titres au-delà de y 570 environ.
const fs = require('fs');
const path = require('path');
const { record } = require('../film-chain/capture_lib.cjs');
const gestes = require('../essai-builder-commun/gestes.cjs');

const FICHE = JSON.parse(fs.readFileSync(path.join(__dirname, 'provenance-manifest.json'), 'utf8'));
const ALT = 'Calendrier des permanences de janvier';

record({
  filmDir: __dirname,
  url: 'file://' + path.join(__dirname, FICHE.source.ref),
  durationS: FICHE.film.duration_s,
  mediaRef: FICHE.capture.media_ref,
  eventsRef: FICHE.capture.events_ref,
  play: async (tools) => {
    const { page, at, mark, appear } = tools;
    const { bring, hover, click, retype, parkNow } = gestes(tools, { park: { x: 1530, y: 60 } });
    const observed = {};
    const start = (i) => FICHE.scenes[i].narration.start_s;
    if (FICHE.scenes.length !== 5) throw new Error('cinq scènes attendues dans la fiche');
    await page.waitForFunction(() => window.MailBuilder?.ready);
    await page.locator('#project-input').setInputFiles(path.join(__dirname, 'lettre-preparee.json'));
    await appear('#editor-page');
    mark('prepared_letter_open');

    const entry = page.locator('#block-list > li').nth(3).locator('button, a, [role=button]').last();
    const blockName = async () => (await entry.innerText()).split('\n')[0];
    const editor = page.locator('#block-editor');
    const source = editor.getByLabel('Source - Vignette de l’article');
    const file = editor.locator('input[type=file]').first();
    const alt = editor.getByLabel('Alternative textuelle de la vignette');
    const show = editor.locator('[data-show-in-preview]');
    const remove = editor.getByRole('button', { name: 'Retirer l’image' });

    // 1. Sélection de l'article ; ses champs d'image sont les premiers.
    await at(start(0) + 0.3);
    await bring(entry, 330, 1300);
    await click(entry, start(0) + 3.4, 'block_clicked');
    observed.selected_block = await blockName();
    await appear('#block-editor [data-show-in-preview]');
    await page.waitForTimeout(400);
    await bring(source, 120, 900);
    mark('image_fields_shown');
    await parkNow();

    // 2. « Image facultative » : le fichier est remis au champ par le script.
    await hover(file, start(1) + 2.2);
    mark('file_field_shown');
    await at(start(1) + 3.6);
    await file.setInputFiles(path.join(__dirname, 'illustration-permanence.png'));
    await page.waitForFunction(() => document.querySelector('#notice').textContent.startsWith('Image locale incorporée'));
    mark('image_loaded');
    observed.image_notice = (await page.locator('#notice').innerText()).trim();
    observed.block_after_image = await blockName();
    await parkNow();
    await at(start(2) - 1.3);
    await bring(alt, 300, 800);

    // 3. L'alternative textuelle.
    await click(alt, start(2) + 2.6);
    await retype(ALT, 42);
    mark('alt_typed');
    observed.alt_text = await alt.inputValue();
    await parkNow();
    await at(start(3) - 1.5);
    await bring(show, 420, 1000);

    // 4. « Voir ce bloc dans l'aperçu ».
    await click(show, start(3) + 1.5, 'preview_clicked');
    await appear('#preview-highlight');
    await page.frameLocator('#preview').locator(`img[alt="${ALT}"]`).waitFor();
    mark('preview_shows_image');
    observed.preview_has_image = (await page.frameLocator('#preview').locator(`img[alt="${ALT}"]`).count()) === 1;
    await parkNow();
    await page.waitForTimeout(500);
    const frame = await page.locator('#preview-highlight').boundingBox();
    if (frame.y > 330 || frame.y < 60) await bring(page.locator('#preview-highlight'), 200, 800);

    // 5. Échap ramène au champ ; la source en ligne et « Retirer l'image », montrées au pointeur.
    await at(start(4) + 0.6);
    await page.keyboard.press('Escape');
    await page.waitForFunction(() => /^field-/.test(document.activeElement.id));
    mark('back_to_field');
    observed.focus_after_escape = await page.evaluate(() => document.querySelector(`label[for="${document.activeElement.id}"]`)?.innerText.trim() || document.activeElement.id);
    await page.waitForTimeout(500);
    await bring(source, 120, 800);
    await hover(source, start(4) + 4.0);
    mark('source_shown');
    observed.source_options = await source.evaluate((e) => [...e.options].map((o) => o.text));
    await hover(remove, start(4) + 6.6);
    mark('remove_shown');
    observed.image_still_there = (await blockName()) === '4. Article avec vignette et lien';

    await at(FICHE.film.duration_s - 0.4);
    return { observed };
  },
});
