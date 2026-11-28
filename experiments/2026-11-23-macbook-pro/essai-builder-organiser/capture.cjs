// Capture de l'atelier portable de courriels : monter, dupliquer, retirer un bloc, annuler le retrait.
// Navigateur, pointeur, horloge, journal et conversion viennent de film-chain/capture_lib.cjs.
//
// Un préparatif est fait par le script avant la première phrase, sans geste du pointeur : la
// newsletter est créée depuis l'exemple « Lettre d'information » (le geste est montré dans le film
// « créer et remplir »).
//
// Le film agrandit la capture 1,5 fois depuis le haut : seule la zone x 320 à 1600, y 0 à 720
// de la fenêtre est montrée, et le cartouche des sous-titres en couvre le bas (au-delà de
// y 570 environ). Les défilements sont de vrais événements de molette. Les actions d'un bloc sont
// sous ses champs, loin de la liste : après chaque action, la page remonte à la liste pour montrer
// le résultat.
const fs = require('fs');
const path = require('path');
const { record } = require('../film-chain/capture_lib.cjs');

const FICHE = JSON.parse(fs.readFileSync(path.join(__dirname, 'provenance-manifest.json'), 'utf8'));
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
    if (FICHE.scenes.length !== 5) throw new Error('cinq scènes attendues dans la fiche');
    await page.waitForFunction(() => window.MailBuilder?.ready);
    await page.getByRole('button', { name: 'Créer à partir de cet exemple « Lettre d’information »' }).click();
    await appear('#editor-page');
    mark('example_letter_open');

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
    // Le pointeur vise le bas droit de la cible pour ne pas masquer son libellé.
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

    const items = page.locator('#block-list > li');
    const entry = (i) => items.nth(i).locator('button, a, [role=button]').last();
    const title = async (i) => (await entry(i).innerText()).split('\n')[0];
    const action = (label) => page.locator('#block-editor').getByRole('button', { name: label, exact: true });
    const said = (text) => page.waitForFunction((t) => document.querySelector('#notice').textContent.includes(t), text);
    const undo = page.getByRole('button', { name: 'Annuler le retrait du bloc' });
    observed.blocks_at_start = await items.count();

    // 1. Sélection d'un bloc dans la liste ; ses actions sont sous ses champs.
    await at(start(0) + 0.3);
    await bring(items.nth(5), 330, 1300);
    await click(entry(5), start(0) + 2.6, 'block_selected');
    observed.selected_block = await title(5);
    await appear('#block-editor [data-show-in-preview]');
    await page.waitForTimeout(500);
    await bring(action('Monter'), 300, 1000);
    mark('actions_shown');
    observed.actions_visible = (await action('Monter').isVisible()) && (await action('Retirer le bloc').isVisible());

    // 2. « Monter » : le bloc passe avant le précédent.
    await click(action('Monter'), start(1) + 0.9, 'up_clicked');
    await said('déplacé en position 5');
    await park();
    await bring(items.nth(4), 330, 1000);
    mark('moved_shown');
    observed.fifth_block = await title(4);
    await at(start(2) - 1.7);
    await bring(action('Dupliquer le bloc'), 330, 1000);

    // 3. « Dupliquer le bloc » : la copie arrive juste après, sélectionnée.
    await click(action('Dupliquer le bloc'), start(2) + 0.9, 'duplicate_clicked');
    await said('dupliqué');
    await park();
    await page.waitForTimeout(300);
    await bring(items.nth(5), 330, 1000);
    mark('copy_shown');
    observed.blocks_after_duplicate = await items.count();
    observed.sixth_block = await title(5);
    await at(start(3) - 1.7);
    await bring(action('Retirer le bloc'), 330, 1000);

    // 4. « Retirer le bloc » : la copie sort du courriel.
    await click(action('Retirer le bloc'), start(3) + 1.0, 'remove_clicked');
    await said('retiré');
    mark('removed');
    observed.blocks_after_remove = await items.count();
    await park();

    // 5. « Annuler le retrait du bloc », au-dessus de la liste, le rétablit à sa place.
    await at(start(4) + 0.3);
    await bring(undo, 200, 900);
    await click(undo, start(4) + 3.6, 'undo_clicked');
    await said('restauré');
    mark('restored');
    observed.blocks_after_undo = await items.count();
    observed.undo_notice = (await page.locator('#notice').innerText()).trim();
    await park();
    await bring(items.nth(5), 330, 900);

    await at(FICHE.film.duration_s - 0.4);
    return { observed };
  },
});
