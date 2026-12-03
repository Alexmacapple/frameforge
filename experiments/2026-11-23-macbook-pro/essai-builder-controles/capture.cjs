// Capture de l'atelier portable de courriels : la vérification avant copie. Un intitulé trompeur
// signalé, un intitulé vide qui bloque, et une limite : l'image d'exemple qui passe sans avertissement.
// Navigateur, pointeur, horloge, journal et conversion viennent de film-chain/capture_lib.cjs ;
// défilements, visées et clics de essai-builder-commun/gestes.cjs.
//
// Préparatifs faits par le script avant la première phrase, sans geste du pointeur : autorisation du
// presse-papiers ; import de lettre-preparee.json ; nom du service ; retrait de deux blocs, pour que
// le courriel reste sous le repère de poids (sinon la fenêtre s'ouvrirait pour le poids et masquerait
// la limite montrée) ; ajout d'un bloc « Image 16:9 et source · blanc » laissé à son illustration
// d'exemple, légende seule saisie.
// « Aller au bloc » est cliqué entre deux phrases. La limite de la dernière scène est celle du ticket
// 260 du builder : si elle est corrigée, ce film ne décrit plus l'atelier.
// Agrandissement 1,25 : zone montrée x 192 à 1728, y 0 à 864, sous-titres au-delà de y 700 environ.
const fs = require('fs');
const path = require('path');
const { record } = require('../film-chain/capture_lib.cjs');
const gestes = require('../essai-builder-commun/gestes.cjs');

const FICHE = JSON.parse(fs.readFileSync(path.join(__dirname, 'provenance-manifest.json'), 'utf8'));
const MISLEADING = 'Déclarer sur impots.gouv.fr';
const HONEST = 'Nos permanences d’accompagnement reprennent en janvier';

record({
  filmDir: __dirname,
  url: 'file://' + path.join(__dirname, FICHE.source.ref),
  durationS: FICHE.film.duration_s,
  mediaRef: FICHE.capture.media_ref,
  eventsRef: FICHE.capture.events_ref,
  play: async (tools) => {
    const { page, at, mark, appear } = tools;
    const { bring, click, retype, parkNow } = gestes(tools, { park: { x: 1650, y: 90 } });
    const observed = {};
    const start = (i) => FICHE.scenes[i].narration.start_s;
    if (FICHE.scenes.length !== 5) throw new Error('cinq scènes attendues dans la fiche');
    const items = page.locator('#block-list > li');
    const entry = (i) => items.nth(i).locator('button, a, [role=button]').last();
    const editor = page.locator('#block-editor');
    const saved = () => page.waitForFunction(() => /enregistrées dans ce navigateur/.test(document.querySelector('#save-state').textContent));
    const noticed = (text) => page.waitForFunction((t) => document.querySelector('#notice').textContent.includes(t), text);
    const copy = page.getByRole('button', { name: 'Copier le courriel' });
    const dialog = page.locator('#check-dialog');
    const title = editor.getByLabel('Titre cliquable de l’article - Intitulé du lien (obligatoire)');
    const fieldError = () => page.evaluate(() => [...document.querySelectorAll('#block-editor [id^="error-field-"]')].filter((e) => e.getClientRects().length).map((e) => e.innerText.trim()).join(' | '));

    await page.context().grantPermissions(['clipboard-read', 'clipboard-write']);
    await page.waitForFunction(() => window.MailBuilder?.ready);
    await page.locator('#project-input').setInputFiles(path.join(__dirname, 'lettre-preparee.json'));
    await appear('#editor-page');
    await entry(0).click();
    await editor.getByLabel('Nom du service', { exact: true }).fill('Direction des partenariats');
    for (const n of [5, 4]) {
      await entry(n).click();
      await editor.getByRole('button', { name: 'Retirer le bloc', exact: true }).click();
      await noticed('retiré');
    }
    await entry(2).click();
    const catalogue = page.locator('summary', { hasText: 'Ajouter un composant' });
    await catalogue.click();
    await page.locator('#catalogue').selectOption({ label: 'Image 16:9 et source · blanc' });
    await page.locator('#catalogue-add').click();
    await noticed('ajouté en position');
    await editor.getByLabel('Légende ou source de l’image').fill('Atelier des partenaires, décembre 2026');
    await catalogue.click();
    await saved();
    await bring(items.first(), 200, 300);
    mark('letter_prepared');
    observed.blocks = (await items.locator('button, a, [role=button]').allInnerTexts()).map((t) => t.split('\n')[0]).filter((t) => /^\d/.test(t));

    // 1. Un titre d'article qui annonce un autre site que son lien.
    await at(start(0) + 0.3);
    await bring(entry(4), 330, 900);
    await click(entry(4), start(0) + 3.0, 'article_clicked');
    await appear('#block-editor [data-show-in-preview]');
    await page.waitForTimeout(400);
    await bring(title, 300, 800);
    await click(title, start(0) + 5.8);
    await retype(MISLEADING, 40);
    mark('misleading_title_typed');
    observed.typed_title = await title.inputValue();
    observed.link_of_article = await editor.getByLabel('Adresse HTTPS de l’article (obligatoire)').inputValue();
    await parkNow();
    await saved();

    // 2. « Copier le courriel » : la vérification le signale.
    await at(start(1) - 1.6);
    await bring(copy, 330, 900);
    await click(copy, start(1) + 1.2, 'copy_clicked');
    await appear('#check-dialog[open]');
    mark('mismatch_shown');
    observed.check_text = (await dialog.innerText()).replace(/\s+/g, ' ').trim();
    observed.check_points = await dialog.getByRole('button', { name: /Aller au bloc/ }).count();
    observed.mismatch_flagged = observed.check_text.includes('l’intitulé annonce impots.gouv.fr, mais le lien mène à www.service-public.fr');
    await parkNow();

    // 3. « Aller au bloc », entre deux phrases ; puis un intitulé vide, qui bloque la copie.
    await click(dialog.getByRole('button', { name: /Aller au bloc/ }).first(), start(2) - 1.2, 'goto_clicked');
    await page.waitForFunction(() => !document.querySelector('#check-dialog').open);
    await page.waitForTimeout(300);
    await bring(title, 300, 500);
    await at(start(2) + 1.0);
    await title.focus();
    await page.keyboard.press('ControlOrMeta+A');
    await page.keyboard.press('Backspace');
    await at(start(2) + 1.9);
    await page.keyboard.press('Tab');
    await appear('#block-editor [id^="error-field-"]');
    mark('title_emptied');
    observed.empty_title_error = await fieldError();
    await at(start(2) + 3.6);
    await bring(copy, 330, 800);
    await click(copy, start(2) + 5.9);
    await page.waitForFunction(() => document.querySelector('#error').textContent.trim().length > 0);
    mark('empty_refused');
    observed.copy_error = (await page.locator('#error').innerText()).trim();
    observed.empty_title_blocks_copy = observed.empty_title_error.includes('Renseignez l’intitulé du lien')
      && !(await dialog.isVisible()) && observed.copy_error.length > 0;
    await parkNow();

    // 4. Un titre fidèle à son lien.
    await at(start(3) - 1.5);
    await bring(title, 300, 600);
    await click(title, start(3) - 0.5);
    await page.keyboard.press('ControlOrMeta+A');
    await at(start(3) + 0.05);
    await page.keyboard.type(HONEST, { delay: 20 });
    mark('title_fixed');
    observed.fixed_title = await title.inputValue();
    await page.keyboard.press('Tab');
    await parkNow();
    await saved();

    // 5. La limite : le bloc image porte encore l'illustration d'exemple, et la copie passe.
    const show = editor.locator('[data-show-in-preview]');
    await at(start(4) - 1.5);
    await bring(entry(3), 330, 900);
    await click(entry(3), start(4) + 1.0, 'image_block_clicked');
    await appear('#block-editor [data-show-in-preview]');
    await page.waitForTimeout(350);
    await bring(show, 420, 500);
    await click(show, start(4) + 3.4);
    await appear('#preview-highlight');
    await page.waitForTimeout(1300);
    await bring(copy, 330, 800);
    await click(copy, start(4) + 7.4, 'copy_clicked_again');
    await noticed('Courriel copié');
    await page.waitForTimeout(250);
    await bring(page.locator('#notice'), 300, 800);
    mark('copied_without_warning');
    observed.copy_notice = (await page.locator('#notice').innerText()).trim();
    observed.example_image = await page.frameLocator('#preview').locator('img').evaluateAll((imgs) => imgs.filter((i) => i.naturalWidth > 1000).map((i) => [i.alt, i.naturalWidth]));
    observed.copied_with_example_image = observed.copy_notice.startsWith('Courriel copié') && !(await dialog.isVisible()) && observed.example_image.length === 1;
    await parkNow();

    await at(FICHE.film.duration_s - 0.4);
    return { observed };
  },
});
