// Capture de l'atelier portable de courriels : enregistrer une newsletter comme modèle, puis créer
// une newsletter depuis ce modèle.
// Navigateur, pointeur, horloge, journal et conversion viennent de film-chain/capture_lib.cjs ;
// défilements, visées et clics de essai-builder-commun/gestes.cjs.
//
// Un préparatif est fait par le script avant la première phrase : l'import de lettre-preparee.json.
// Un geste n'est pas celui d'un utilisateur : le choix dans « Modèles enregistrés », liste
// déroulante native que le navigateur de capture n'affiche pas ; le script y pose la valeur.
// Agrandissement 1,5 : zone montrée x 320 à 1600, y 0 à 720, sous-titres au-delà de y 570 environ.
const fs = require('fs');
const path = require('path');
const { record } = require('../film-chain/capture_lib.cjs');
const gestes = require('../essai-builder-commun/gestes.cjs');

const FICHE = JSON.parse(fs.readFileSync(path.join(__dirname, 'provenance-manifest.json'), 'utf8'));
const TEMPLATE = 'Lettre mensuelle';

record({
  filmDir: __dirname,
  url: 'file://' + path.join(__dirname, FICHE.source.ref),
  durationS: FICHE.film.duration_s,
  mediaRef: FICHE.capture.media_ref,
  eventsRef: FICHE.capture.events_ref,
  play: async (tools) => {
    const { page, at, glide, clickHere, mark, appear } = tools;
    const { bring, hover, click, retype, parkNow } = gestes(tools, { park: { x: 1530, y: 60 } });
    const observed = {};
    const start = (i) => FICHE.scenes[i].narration.start_s;
    const end = (i) => start(i) + FICHE.scenes[i].narration.duration_s;
    if (FICHE.scenes.length !== 4) throw new Error('quatre scènes attendues dans la fiche');
    await page.waitForFunction(() => window.MailBuilder?.ready);
    await page.locator('#project-input').setInputFiles(path.join(__dirname, 'lettre-preparee.json'));
    await appear('#editor-page');
    mark('prepared_letter_open');

    const summary = page.locator('summary', { hasText: 'Mes modèles' });
    const name = page.locator('#template-name');
    const list = page.locator('#saved-templates');
    const documents = page.locator('#documents option');
    const items = page.locator('#block-list > li');
    observed.newsletters_before = await documents.count();
    observed.blocks_of_source = await items.count();

    // 1. « Mes modèles », dans « Modèles et identité ».
    await at(start(0) + 0.3);
    await bring(summary, 150, 900);
    // Le titre dépliable occupe toute sa colonne : on vise son libellé, pas son bord droit, qui
    // touche « Identités de service ».
    const label = await summary.boundingBox();
    await at(end(0) - 1.2 - 0.8);
    await glide({ x: label.x + 118, y: label.y + label.height - 4 }, 700);
    await at(end(0) - 1.2);
    await clickHere(110);
    mark('templates_opened');
    await appear('#template-name');
    observed.template_field_visible = await name.isVisible();
    await parkNow();

    // 2. Un nom, puis « Enregistrer cette newsletter comme modèle ».
    await click(name, start(1) + 0.4);
    await retype(TEMPLATE, 55);
    mark('template_named');
    await click(page.locator('[data-action="save-template"]'), start(1) + 3.3);
    await page.waitForFunction(() => document.querySelectorAll('#saved-templates option').length === 2);
    mark('template_saved');
    observed.template_notice = (await page.locator('#notice').innerText()).trim();
    observed.templates_saved = (await list.locator('option').count()) - 1;
    await parkNow();

    // 3. « Modèles enregistrés », puis « Créer depuis ce modèle ».
    await hover(list, start(2) + 2.4);
    await at(start(2) + 3.0);
    await list.selectOption({ label: TEMPLATE });
    mark('template_chosen');
    await click(page.locator('[data-action="use-template"]'), end(2) - 1.1, 'create_clicked');
    await page.waitForFunction((n) => document.querySelectorAll('#documents option').length === n + 1, observed.newsletters_before);
    mark('created');
    observed.newsletters_after = await documents.count();
    observed.creation_notice = (await page.locator('#notice').innerText()).trim();
    await parkNow();

    // 4. La nouvelle newsletter : son nom, ses blocs.
    await page.waitForTimeout(400);
    await bring(page.locator('#document-name'), 150, 1100);
    await hover(page.locator('#document-name'), start(3) + 2.2);
    mark('new_letter_shown');
    observed.new_letter_name = await page.locator('#document-name').inputValue();
    observed.new_letter_blocks = await items.count();
    observed.templates_at_end = (await list.locator('option').count()) - 1;

    await at(FICHE.film.duration_s - 0.4);
    return { observed };
  },
});
