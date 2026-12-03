// Capture de l'atelier portable de courriels : écrire dans un bloc. Retours à la ligne, pas de mise
// en forme libre, et le composant prévu pour les liens dans le texte.
// Navigateur, pointeur, horloge, journal et conversion viennent de film-chain/capture_lib.cjs ;
// défilements, visées et clics de essai-builder-commun/gestes.cjs.
//
// Un préparatif est fait par le script avant la première phrase : l'import de lettre-preparee.json.
// Les deux retours au champ après « Voir ce bloc dans l'aperçu » se font par la touche Échap, entre
// deux phrases. Le film montre l'aperçu de l'atelier, pas le rendu dans une messagerie.
// Agrandissement 1,5 : zone montrée x 320 à 1600, y 0 à 720, sous-titres au-delà de y 570 environ.
const fs = require('fs');
const path = require('path');
const { record } = require('../film-chain/capture_lib.cjs');
const gestes = require('../essai-builder-commun/gestes.cjs');

const FICHE = JSON.parse(fs.readFileSync(path.join(__dirname, 'provenance-manifest.json'), 'utf8'));
const FIRST = 'Les dossiers sont à déposer avant le 31 janvier.';
const SECOND = 'Une question ? Notre équipe vous répond.';
const THIRD = 'Accueil du lundi au vendredi.';
const TAG = '<b>À retenir</b>';
const COMPONENT = 'Liens d’action et de texte';

record({
  filmDir: __dirname,
  url: 'file://' + path.join(__dirname, FICHE.source.ref),
  durationS: FICHE.film.duration_s,
  mediaRef: FICHE.capture.media_ref,
  eventsRef: FICHE.capture.events_ref,
  play: async (tools) => {
    const { page, at, mark, appear } = tools;
    const { bring, click, parkNow } = gestes(tools, { park: { x: 1530, y: 60 } });
    const observed = {};
    const start = (i) => FICHE.scenes[i].narration.start_s;
    if (FICHE.scenes.length !== 5) throw new Error('cinq scènes attendues dans la fiche');
    await page.waitForFunction(() => window.MailBuilder?.ready);
    await page.locator('#project-input').setInputFiles(path.join(__dirname, 'lettre-preparee.json'));
    await appear('#editor-page');
    mark('prepared_letter_open');

    const entry = page.locator('#block-list > li').nth(5).locator('button, a, [role=button]').last();
    const editor = page.locator('#block-editor');
    const title = editor.getByLabel('Titre de la mise en avant');
    const text = editor.getByLabel('Texte de la mise en avant');
    const show = editor.locator('[data-show-in-preview]');
    const previewText = () => page.frameLocator('#preview').locator('body').innerText();
    const backToField = async () => {
      await page.keyboard.press('Escape');
      await page.waitForFunction(() => document.querySelector('#preview-return').hidden);
      await page.waitForTimeout(300);
    };

    // 1. La mise en avant : ses deux champs de texte.
    await at(start(0) + 0.3);
    await bring(entry, 330, 1300);
    await click(entry, start(0) + 3.0, 'block_clicked');
    observed.selected_block = (await entry.innerText()).split('\n')[0];
    await appear('#block-editor [data-show-in-preview]');
    await page.waitForTimeout(400);
    await bring(text, 300, 800);
    mark('text_field_shown');
    await parkNow();
    observed.field_height_before = Math.round((await text.boundingBox()).height);

    // 2. Deux paragraphes : Entrée, deux fois.
    await click(text, start(1) + 0.4);
    await page.keyboard.press('ControlOrMeta+A');
    await page.keyboard.type(FIRST, { delay: 28 });
    mark('first_paragraph_typed');
    await at(start(1) + 3.4);
    await page.keyboard.press('Enter');
    await at(start(1) + 3.9);
    await page.keyboard.press('Enter');
    await at(start(1) + 4.6);
    await page.keyboard.type(SECOND, { delay: 28 });
    mark('second_paragraph_typed');
    // Un troisième paragraphe : le champ dépasse alors sa hauteur de départ et s'agrandit.
    await at(start(1) + 6.3);
    await page.keyboard.press('Enter');
    await page.keyboard.press('Enter');
    await page.keyboard.type(THIRD, { delay: 28 });
    observed.text_value = await text.inputValue();
    observed.text_has_blank_line = observed.text_value === `${FIRST}\n\n${SECOND}\n\n${THIRD}`;
    observed.field_height_after = Math.round((await text.boundingBox()).height);
    observed.field_grew = observed.field_height_after > observed.field_height_before;
    await parkNow();
    await at(start(2) - 1.5);
    await bring(show, 420, 800);

    // 3. L'aperçu : les deux paragraphes, séparés.
    await click(show, start(2) + 0.9, 'preview_clicked');
    await appear('#preview-highlight');
    await page.frameLocator('#preview').getByText(THIRD).waitFor();
    mark('preview_shows_both');
    observed.preview_has_both_paragraphs = (await previewText()).includes(`${FIRST}\n\n${SECOND}\n\n${THIRD}`);
    await parkNow();
    await page.waitForTimeout(400);
    const frame = await page.locator('#preview-highlight').boundingBox();
    if (frame.y > 300 || frame.y < 60) await bring(page.locator('#preview-highlight'), 180, 600);

    // 4. Une balise tapée dans le titre reste du texte.
    await at(start(3) - 1.2);
    await backToField();
    await bring(title, 300, 600);
    await click(title, start(3) + 0.9);
    await page.keyboard.press('ControlOrMeta+A');
    await page.keyboard.type(TAG, { delay: 60 });
    mark('tag_typed');
    await click(show, start(3) + 3.8);
    await appear('#preview-highlight');
    await page.frameLocator('#preview').getByText(TAG).waitFor();
    mark('tag_shown_as_text');
    observed.tag_stays_text = (await previewText()).includes(TAG) && (await page.frameLocator('#preview').locator('b', { hasText: 'À retenir' }).count()) === 0;
    await parkNow();

    // 5. Le composant « Liens d'action et de texte », dans le catalogue.
    const summary = page.locator('summary', { hasText: 'Ajouter un composant' });
    const search = page.locator('#catalogue-search');
    const option = page.locator('#catalogue option').filter({ hasText: new RegExp(`^${COMPONENT}$`) });
    await at(start(4) - 1.4);
    await backToField();
    await bring(summary, 150, 700);
    await click(summary, start(4) + 1.2, 'catalogue_opened');
    await appear('#catalogue-search');
    await bring(search, 110, 400);
    await click(search, start(4) + 2.5);
    await page.keyboard.type('liens', { delay: 80 });
    mark('links_searched');
    await page.waitForTimeout(250);
    observed.search_results = await page.evaluate(() => [...document.querySelectorAll('#catalogue option')].filter((o) => !o.hidden && !o.disabled).map((o) => o.text));
    await click(option, start(4) + 4.8, 'links_component_chosen');
    await page.waitForFunction(() => document.querySelector('#catalogue-add-help').textContent.includes('Composant choisi'));
    observed.links_choice = await page.locator('#catalogue').evaluate((e) => e.options[e.selectedIndex].text);
    await parkNow();

    await at(FICHE.film.duration_s - 0.4);
    return { observed };
  },
});
