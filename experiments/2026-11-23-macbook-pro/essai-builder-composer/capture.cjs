// Capture de l'atelier portable de courriels : partir d'un plan, ajouter un composant du catalogue.
// Navigateur, pointeur, horloge, journal et conversion viennent de film-chain/capture_lib.cjs.
//
// Le film agrandit la capture 1,5 fois depuis le haut : seule la zone x 320 à 1600, y 0 à 720
// de la fenêtre est montrée, et le cartouche des sous-titres en couvre le bas (au-delà de
// y 570 environ). Les défilements sont de vrais événements de molette, la saisie de vraies frappes.
//
// Un geste n'est pas celui d'un utilisateur : le choix dans « Point de départ ». C'est une liste
// déroulante native, que le navigateur de capture n'affiche pas ; le pointeur va sur la liste et le
// script y pose la valeur. Le composant du catalogue, lui, est choisi d'un vrai clic dans sa liste.
const fs = require('fs');
const path = require('path');
const { record } = require('../film-chain/capture_lib.cjs');

const FICHE = JSON.parse(fs.readFileSync(path.join(__dirname, 'provenance-manifest.json'), 'utf8'));
const STARTER = 'Lettre d’information';
const WORD = 'bouton';
const COMPONENT = 'Bouton primaire';
const GLIDE = 0.7;
const PARK = { x: 1530, y: 60 }; // bord droit de la zone montrée, hors des champs

record({
  filmDir: __dirname,
  url: 'file://' + path.join(__dirname, FICHE.source.ref),
  durationS: FICHE.film.duration_s,
  mediaRef: FICHE.capture.media_ref,
  eventsRef: FICHE.capture.events_ref,
  play: async ({ page, at, glide, clickHere, mark, appear }) => {
    const observed = {};
    const start = (i) => FICHE.scenes[i].narration.start_s;
    const end = (i) => start(i) + FICHE.scenes[i].narration.duration_s;
    if (FICHE.scenes.length !== 5) throw new Error('cinq scènes attendues dans la fiche');
    await page.waitForFunction(() => window.MailBuilder?.ready);

    // Défilement à la molette, progressif, jusqu'à ce que la cible soit à la hauteur voulue.
    const bring = async (locator, y, ms) => {
      const box = await locator.boundingBox();
      const total = box.y - y;
      const steps = Math.max(1, Math.round(ms / 20));
      let done = 0;
      for (let i = 1; i <= steps; i++) {
        const k = i / steps;
        const target = Math.round(total * k * k * (3 - 2 * k));
        await page.mouse.wheel(0, target - done);
        done = target;
        await page.waitForTimeout(20);
      }
      await page.waitForTimeout(120);
    };
    // Le pointeur vise le bas droit de la cible pour ne pas masquer son libellé ni sa saisie.
    const corner = async (locator) => {
      const box = await locator.boundingBox();
      return { x: box.x + box.width - 18, y: box.y + box.height - 10 };
    };
    const click = async (locator, atS, name) => {
      await at(atS - GLIDE - 0.1);
      await glide(await corner(locator), GLIDE * 1000);
      await at(atS);
      await clickHere(110);
      if (name) mark(name);
    };
    const park = () => glide(PARK, 500);

    const starter = page.locator('#starter');
    const create = page.locator('[data-action="new-document"]');
    const items = page.locator('#block-list > li');
    const summary = page.locator('summary', { hasText: 'Ajouter un composant' });
    const search = page.locator('#catalogue-search');
    const option = page.locator('#catalogue option').filter({ hasText: new RegExp(`^${COMPONENT}$`) });
    const add = page.locator('#catalogue-add');
    const notice = page.locator('#notice');

    // 1. Accueil : « Point de départ », puis « Créer une newsletter ».
    await at(start(0) + 2.6);
    await bring(starter, 350, 1300);
    await at(start(0) + 5.6 - GLIDE);
    await glide(await corner(starter), GLIDE * 1000);
    await at(start(0) + 6.6);
    await starter.selectOption({ label: STARTER });
    mark('starter_chosen');
    observed.starter_choice = await starter.evaluate((e) => e.options[e.selectedIndex].text);
    await click(create, end(0) - 1.2, 'create_clicked');
    await appear('#editor-page');
    mark('editor_visible');
    observed.creation_notice = (await notice.innerText()).trim();
    await park();

    // 2. Les blocs posés par le plan.
    await at(start(1) + 0.2);
    await bring(items.first(), 60, 1500);
    mark('blocks_shown');
    observed.starter_blocks = await items.count();
    observed.starter_block_names = (await items.locator('button, a, [role=button]').allInnerTexts()).map((t) => t.split('\n')[0]).filter((t) => /^\d+\./.test(t));

    // 3. Clic sur le bloc qui précédera le nouveau, puis « Ajouter un composant ».
    const sixth = items.nth(5).locator('button, a, [role=button]').last();
    await click(sixth, start(2) + 2.4, 'block_selected');
    observed.selected_block = (await sixth.innerText()).split('\n')[0];
    await page.waitForTimeout(500);
    await bring(summary, 150, 800);
    await click(summary, end(2) - 1.2, 'catalogue_opened');
    await appear('#catalogue-search');
    observed.catalogue_open = await search.isVisible();
    await park();
    await bring(search, 110, 700);

    // 4. Recherche, puis choix du composant dans la liste : son aperçu s'affiche.
    await click(search, start(3) + 0.8);
    await page.keyboard.type(WORD, { delay: 90 });
    mark('search_typed');
    await page.waitForTimeout(300);
    observed.search_results = await page.evaluate(() => [...document.querySelectorAll('#catalogue option')].filter((o) => !o.hidden && !o.disabled).map((o) => o.text));
    await click(option, start(3) + 4.6, 'component_chosen');
    await page.frameLocator('#catalogue-preview').locator('a').first().waitFor();
    observed.chosen_help = (await page.locator('#catalogue-add-help').innerText()).trim();
    await park();
    await at(end(3) - 2.2);
    // Le bouton d'ajout monte au-dessus du cartouche des sous-titres ; l'aperçu reste visible au-dessus.
    await bring(add, 420, 900);

    // 5. « Ajouter après le bloc sélectionné » : le bloc entre dans la liste et dans l'aperçu.
    await click(add, start(4) + 1.6, 'add_clicked');
    await page.waitForFunction(() => document.querySelector('#notice').textContent.includes('ajouté en position'));
    mark('block_added');
    observed.added_notice = (await notice.innerText()).trim();
    observed.block_count_after = await items.count();
    observed.seventh_block = (await items.nth(6).locator('button, a, [role=button]').last().innerText()).split('\n')[0];
    await page.waitForTimeout(500);
    await bring(items.nth(6), 330, 1100);
    await park();

    await at(FICHE.film.duration_s - 0.4);
    return { observed };
  },
});
