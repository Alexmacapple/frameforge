// Capture de l'atelier portable de courriels : la structure d'un courriel. Les niveaux de titre
// (titre principal, section, partie, article) viennent de l'ordre des blocs ; l'alternative
// textuelle d'une image, vide si elle est décorative, remplie si elle porte une information.
// Navigateur, pointeur, horloge, journal et conversion viennent de film-chain/capture_lib.cjs ;
// défilements, visées et clics de essai-builder-commun/gestes.cjs.
//
// Préparatifs faits par le script avant la première phrase, sans geste du pointeur : import de
// lettre-preparee.json, ajout d'un bloc « Image 16:9 et source · blanc », chargement de son
// illustration, saisie de sa légende.
// Les niveaux de titre ne s'affichent pas dans l'atelier : le script les lit dans le code de
// l'aperçu et les consigne au journal. Aucun lecteur d'écran n'est filmé.
// Agrandissement 1,5 : zone montrée x 320 à 1600, y 0 à 720, sous-titres au-delà de y 570 environ.
const fs = require('fs');
const path = require('path');
const { record } = require('../film-chain/capture_lib.cjs');
const gestes = require('../essai-builder-commun/gestes.cjs');

const FICHE = JSON.parse(fs.readFileSync(path.join(__dirname, 'provenance-manifest.json'), 'utf8'));
const PART = 'Partie · blanc';
const PART_TITLE = 'Les rendez-vous';
const ALT = 'Calendrier des permanences de janvier';

record({
  filmDir: __dirname,
  url: 'file://' + path.join(__dirname, FICHE.source.ref),
  durationS: FICHE.film.duration_s,
  mediaRef: FICHE.capture.media_ref,
  eventsRef: FICHE.capture.events_ref,
  play: async (tools) => {
    const { page, at, glide, mark, appear } = tools;
    const { bring, hover, click, retype, parkNow } = gestes(tools, { park: { x: 1530, y: 60 } });
    const observed = {};
    const start = (i) => FICHE.scenes[i].narration.start_s;
    if (FICHE.scenes.length !== 5) throw new Error('cinq scènes attendues dans la fiche');
    const items = page.locator('#block-list > li');
    const entry = (i) => items.nth(i).locator('button, a, [role=button]').last();
    const editor = page.locator('#block-editor');
    const mail = page.frameLocator('#preview');
    const saved = () => page.waitForFunction(() => /enregistrées dans ce navigateur/.test(document.querySelector('#save-state').textContent));
    const noticed = (text) => page.waitForFunction((t) => document.querySelector('#notice').textContent.includes(t), text);
    // Les titres du courriel, tels que l'aperçu les porte : niveau et début du texte.
    // L'atelier recharge le cadre de l'aperçu à chaque modification : une lecture qui tombe pendant
    // ce rechargement échoue, on la refait.
    const reread = async (read) => {
      for (let i = 0; ; i++) {
        try { return await read(); } catch (e) { if (i === 20) throw e; await page.waitForTimeout(100); }
      }
    };
    const headings = () => reread(() => mail.locator('h1, h2, h3, h4, h5, h6').evaluateAll((hs) => hs.map((h) => [h.tagName, h.innerText.trim()])));
    const picture = () => reread(() => mail.locator('img').evaluateAll((imgs) => imgs.filter((i) => i.naturalWidth > 300).map((i) => i.getAttribute('alt'))));
    // Le pointeur désigne un élément de l'aperçu depuis sa marge gauche, sans le recouvrir.
    const beside = async (locator) => {
      const b = await locator.boundingBox();
      return { x: (await page.locator('#preview').boundingBox()).x - 14, y: b.y + b.height / 2 };
    };

    await page.waitForFunction(() => window.MailBuilder?.ready);
    await page.locator('#project-input').setInputFiles(path.join(__dirname, 'lettre-preparee.json'));
    await appear('#editor-page');
    await entry(4).click();
    const summary = page.locator('summary', { hasText: 'Ajouter un composant' });
    await summary.click();
    await page.locator('#catalogue').selectOption({ label: 'Image 16:9 et source · blanc' });
    await page.locator('#catalogue-add').click();
    await noticed('ajouté en position 6 ');
    await editor.locator('input[type=file]').first().setInputFiles(path.join(__dirname, 'illustration-permanence.png'));
    await noticed('Image locale incorporée');
    await editor.getByLabel('Légende ou source de l’image').fill('Permanences de janvier');
    await summary.click();
    await saved();
    await bring(page.locator('#preview-title'), 400, 300);
    mark('letter_prepared');
    observed.blocks = (await items.locator('button, a, [role=button]').allInnerTexts()).map((t) => t.split('\n')[0]).filter((t) => /^\d/.test(t));
    const atStart = await headings();
    observed.headings_at_start = atStart;
    observed.levels_at_start = atStart.map((h) => h[0]).join(' ');

    // 1. Titre principal, section, article : désignés dans l'aperçu.
    await at(start(0) + 0.3);
    await bring(page.locator('#preview'), 40, 1100);
    await at(start(0) + 3.4);
    await glide(await beside(mail.locator('h1').first()), 600);
    mark('title_shown');
    await at(start(0) + 5.0);
    await glide(await beside(mail.locator('h2').first()), 500);
    mark('section_shown');
    await at(start(0) + 6.4);
    await glide(await beside(mail.locator('h3').first()), 500);
    mark('article_shown');

    // 2. L'ordre des blocs dans la liste : la section, puis ses articles.
    await at(start(1) - 1.9);
    await bring(items.first(), 150, 800);
    await hover(entry(2), start(1) + 2.3);
    await hover(entry(3), start(1) + 3.5);
    await hover(entry(4), start(1) + 4.5);
    mark('order_shown');
    observed.articles_follow_section = atStart[1][0] === 'H2' && atStart[2][0] === 'H3' && atStart[3][0] === 'H3'
      && observed.blocks[2].startsWith('3. Section') && observed.blocks[3].startsWith('4. Article') && observed.blocks[4].startsWith('5. Article');

    // 3. Une partie, ajoutée après la section : la section est sélectionnée et le catalogue ouvert
    //    entre deux phrases.
    const search = page.locator('#catalogue-search');
    const add = page.locator('#catalogue-add');
    const option = page.locator('#catalogue option').filter({ hasText: new RegExp(`^${PART}$`) });
    await click(entry(2), start(2) - 3.0);
    await appear('#block-editor [data-show-in-preview]');
    await bring(summary, 300, 400);
    await click(summary, start(2) - 1.5);
    await appear('#catalogue-search');
    await bring(search, 60, 400);
    await click(search, start(2) + 0.3);
    await retype('partie', 60);
    mark('search_typed');
    await page.waitForTimeout(250);
    await click(option, start(2) + 2.0, 'component_chosen');
    await page.waitForFunction((n) => document.querySelector('#catalogue-add-help').textContent.replace(/ /g, ' ').includes(`Composant choisi : « ${n} »`), PART);
    if ((await add.boundingBox()).y > 500) await bring(add, 420, 300);
    await click(add, start(2) + 3.7, 'add_clicked');
    await noticed('ajouté en position 4 ');
    mark('part_added');
    const withPart = await headings();
    observed.headings_with_part = withPart;
    observed.part_one_level_below_section = withPart[1][0] === 'H2' && withPart[2][0] === 'H3' && withPart[2][1] === 'Titre de la partie';
    // Le titre de la partie, saisi sans commentaire.
    const partTitle = editor.getByLabel('Titre de la partie', { exact: true });
    await bring(partTitle, 300, 400);
    await click(partTitle, start(2) + 6.0);
    await retype(PART_TITLE, 40);
    mark('part_title_typed');
    await parkNow();
    await saved();
    observed.headings_at_end = await headings();

    // 4. Le bloc image : son alternative est vide.
    const alt = editor.getByLabel('Alternative textuelle de l’image d’illustration');
    await at(start(3) + 0.2);
    await bring(entry(6), 330, 700);
    await click(entry(6), start(3) + 1.8, 'image_clicked');
    await appear('#block-editor [data-show-in-preview]');
    await page.waitForTimeout(350);
    observed.selected_block = (await entry(6).innerText()).split('\n')[0];
    await bring(alt, 300, 700);
    await hover(alt, start(3) + 5.4);
    mark('empty_alternative_shown');
    const before = await picture();
    observed.decorative_alt_empty = (await alt.inputValue()) === '' && before.length === 1 && before[0] === '';

    // 5. L'alternative, saisie : l'aperçu la porte.
    await click(alt, start(4) + 0.8);
    await retype(ALT, 40);
    mark('alternative_typed');
    await page.keyboard.press('Tab');
    await saved();
    for (let i = 0; i < 50 && (await picture())[0] !== ALT; i++) await page.waitForTimeout(100);
    mark('alternative_in_preview');
    observed.alt_in_preview = (await picture())[0];
    await parkNow();

    await at(FICHE.film.duration_s - 0.4);
    return { observed };
  },
});
