// Capture de l'atelier portable de courriels : le tour du catalogue de composants.
// Navigateur, pointeur, horloge, journal et conversion viennent de film-chain/capture_lib.cjs ;
// défilements, visées et clics de essai-builder-commun/gestes.cjs.
//
// Deux préparatifs sont faits par le script avant la première phrase, sans geste du pointeur : la
// newsletter est créée depuis l'exemple « Lettre d'information », et son second article est
// sélectionné, pour que le composant ajouté à la fin vienne après lui.
// Agrandissement 1,25 : zone montrée x 192 à 1728, y 0 à 864, sous-titres au-delà de y 700 environ.
// La recherche réduit la liste : le composant choisi et son aperçu tiennent alors ensemble à l'image.
const fs = require('fs');
const path = require('path');
const { record } = require('../film-chain/capture_lib.cjs');
const gestes = require('../essai-builder-commun/gestes.cjs');

const FICHE = JSON.parse(fs.readFileSync(path.join(__dirname, 'provenance-manifest.json'), 'utf8'));
const TOUR = [['chiffre', 'Chiffres clés et liste'], ['contact', 'Contact de service'], ['carte', 'Deux cartes d’information']];

record({
  filmDir: __dirname,
  url: 'file://' + path.join(__dirname, FICHE.source.ref),
  durationS: FICHE.film.duration_s,
  mediaRef: FICHE.capture.media_ref,
  eventsRef: FICHE.capture.events_ref,
  play: async (tools) => {
    const { page, at, mark, appear } = tools;
    const { wheel, bring, click, retype, parkNow } = gestes(tools, { park: { x: 1650, y: 90 } });
    const observed = {};
    const start = (i) => FICHE.scenes[i].narration.start_s;
    if (FICHE.scenes.length !== 5) throw new Error('cinq scènes attendues dans la fiche');
    const items = page.locator('#block-list > li');
    const summary = page.locator('summary', { hasText: 'Ajouter un composant' });
    const search = page.locator('#catalogue-search');
    const list = page.locator('#catalogue');
    const add = page.locator('#catalogue-add');
    const option = (name) => page.locator('#catalogue option').filter({ hasText: new RegExp(`^${name}$`) });
    const shown = () => page.evaluate(() => [...document.querySelectorAll('#catalogue option')].filter((o) => !o.hidden && !o.disabled).map((o) => o.text));

    await page.waitForFunction(() => window.MailBuilder?.ready);
    await page.getByRole('button', { name: 'Créer à partir de cet exemple « Lettre d’information »' }).click();
    await appear('#editor-page');
    await items.nth(4).locator('button, a, [role=button]').last().click();
    await appear('#block-editor [data-show-in-preview]');
    await bring(summary, 400, 300);
    mark('letter_prepared');
    observed.selected_block = (await items.nth(4).innerText()).split('\n').map((t) => t.trim()).filter(Boolean)[1];

    // 1. « Ajouter un composant » : la liste entière, parcourue famille par famille.
    await click(summary, start(0) + 2.2, 'catalogue_opened');
    await appear('#catalogue-search');
    await bring(search, 60, 600);
    await parkNow();
    observed.families = await page.locator('#catalogue optgroup').evaluateAll((groups) => groups.map((g) => g.label));
    observed.component_count = (await shown()).length;
    await at(start(0) + 4.4);
    const travel = (await list.boundingBox()).height - 520;
    await wheel(travel, 4400);
    mark('list_browsed');
    observed.list_travel = Math.round(travel);
    await at(start(1) - 1.4);
    await bring(search, 60, 700);

    // 2 à 4. Trois recherches ; chaque clic dans la liste montre l'aperçu du composant.
    const clicks = [4.8, 2.7, 4.8];
    const names = ['first', 'second', 'third'];
    for (let i = 0; i < TOUR.length; i++) {
      const [word, component] = TOUR[i];
      await click(search, start(i + 1) + 0.5);
      await retype(word, 75);
      mark(`${names[i]}_search_typed`);
      await page.waitForTimeout(250);
      observed[`${names[i]}_results`] = await shown();
      await click(option(component), start(i + 1) + clicks[i], `${names[i]}_component_chosen`);
      // Le cadre d'aperçu du composant est isolé de la page : on attend l'annonce de l'atelier.
      await page.waitForFunction((name) => document.querySelector('#catalogue-add-help').textContent.includes(`Composant choisi : «\u00a0${name}\u00a0»`) || document.querySelector('#catalogue-add-help').textContent.includes(`Composant choisi : « ${name} »`), component);
      observed[`${names[i]}_choice`] = await list.evaluate((e) => e.options[e.selectedIndex].text);
      await parkNow();
    }

    // 5. « Ajouter après le bloc sélectionné ».
    observed.chosen_help = (await page.locator('#catalogue-add-help').innerText()).trim();
    await at(start(4) - 1.3);
    await bring(add, 600, 700);
    await click(add, start(4) + 2.7, 'add_clicked');
    await page.waitForFunction(() => document.querySelector('#notice').textContent.includes('ajouté en position'));
    mark('block_added');
    observed.added_notice = (await page.locator('#notice').innerText()).trim();
    observed.blocks_after_add = await items.count();
    await parkNow();
    await page.waitForTimeout(400);
    await bring(items.nth(5), 330, 900);

    await at(FICHE.film.duration_s - 0.4);
    return { observed };
  },
});
