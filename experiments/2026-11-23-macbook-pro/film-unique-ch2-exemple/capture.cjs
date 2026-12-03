// Capture du chapitre 2 du film unique : partir d'un exemple (scènes 4 à 8 du storyboard).
// Navigateur, pointeur, horloge, journal et conversion viennent de film-chain/capture_lib.cjs.
// L'atelier filmé est la copie de la version web (atelier/), servie en local : FF_WEB_URL.
// Agrandissement 1,5 depuis le haut : seule la zone x 320 à 1600, y 0 à 720 de la fenêtre est
// montrée, et le cartouche des sous-titres en couvre le bas (au-delà de y 570 environ). Chaque
// défilement amène donc la cible dans le haut de la fenêtre. Les défilements sont de vrais
// événements de molette.
const fs = require('fs');
const path = require('path');
const { record } = require('../film-chain/capture_lib.cjs');

const FICHE = JSON.parse(fs.readFileSync(path.join(__dirname, 'provenance-manifest.json'), 'utf8'));
const URL = process.env.FF_WEB_URL;
if (!URL) throw new Error('FF_WEB_URL attendue : adresse locale de atelier/index.html');
const GLIDE = 0.7;
const PARK = { x: 1560, y: 60 };

record({
  filmDir: __dirname,
  url: URL,
  durationS: FICHE.film.duration_s,
  mediaRef: FICHE.capture.media_ref,
  eventsRef: FICHE.capture.events_ref,
  play: async ({ page, at, glide, clickHere, mark, appear }) => {
    const observed = {};
    const start = (i) => FICHE.scenes[i].narration.start_s;
    if (FICHE.scenes.length !== 5) throw new Error('cinq scènes attendues dans la fiche');
    await page.waitForFunction(() => window.MailBuilder?.ready);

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
    const corner = async (locator) => {
      const box = await locator.boundingBox();
      return { x: box.x + box.width - 18, y: box.y + box.height - 10 };
    };
    const point = async (locator, atS, name) => {
      await at(atS - GLIDE - 0.1);
      await glide(await corner(locator), GLIDE * 1000);
      await at(atS);
      if (name) mark(name);
    };
    const click = async (locator, atS, name) => {
      await point(locator, atS);
      await clickHere(110);
      if (name) mark(name);
    };
    const park = () => glide(PARK, 500);
    const v = (loc) => loc.filter({ visible: true }).first();

    const examples = v(page.getByText('Exemples', { exact: true }));
    const starter = v(page.getByText('Point de départ', { exact: true }));
    const cards = page.locator('[data-example]');
    const preview = page.getByRole('button', { name: 'Prévisualiser l’exemple « Information de service »' });
    const create = page.getByRole('button', { name: 'Créer à partir de cet exemple « Information de service »' });

    // 4. « Exemples », puis la caméra descend jusqu'à « Point de départ ».
    await at(start(0) + 0.2);
    await bring(examples, 110, 900);
    await point(examples, start(0) + 2.0, 'examples_pointed');
    const yExamples = (await examples.boundingBox()).y + await page.evaluate(() => window.scrollY);
    await at(start(0) + 3.6);
    await bring(starter, 200, 1400);
    mark('starter_shown');
    const yStarter = (await starter.boundingBox()).y + await page.evaluate(() => window.scrollY);
    observed.examples_above_starter = yExamples < yStarter;
    await park();

    // 5. Retour aux quatre cartes de « Exemples ».
    await at(start(1) + 0.3);
    await bring(v(cards), 110, 1300);
    mark('cards_shown');
    observed.visible_example_cards = await cards.filter({ visible: true }).count();

    // 6. « Prévisualiser » sur « Information de service », puis « Fermer ».
    await click(preview, start(2) + 0.6, 'preview_opened');
    await appear('#example-dialog[open]');
    observed.preview_dialog_title = (await page.locator('#example-dialog').innerText()).split('\n')[0].trim();
    const close = v(page.locator('#example-dialog').getByRole('button', { name: 'Fermer' }));
    await click(close, start(2) + 3.6);
    await page.waitForFunction(() => !document.querySelector('#example-dialog').open);
    mark('preview_closed');
    await park();

    // 7. « Créer à partir de cet exemple » : l'éditeur s'ouvre avec 7 blocs.
    await click(create, start(3) + 1.0, 'create_clicked');
    await appear('#editor-page');
    mark('editor_visible');
    observed.block_count = await page.locator('[data-select]').count();
    await park();

    // 8. Le pointeur désigne « Composants du courriel », puis l'aperçu.
    const listTitle = v(page.getByText('Composants du courriel'));
    await at(start(4) - 1.6);
    await bring(listTitle, 110, 1200);
    await point(listTitle, start(4) + 0.8, 'list_pointed');
    const list = await page.locator('#block-list').boundingBox();
    const frame = await page.locator('#preview').boundingBox();
    await at(start(4) + 4.2 - GLIDE - 0.1);
    await glide({ x: Math.round(Math.min(frame.x + 260, 1540)), y: Math.round(Math.min(Math.max(frame.y + 200, 140), 520)) }, GLIDE * 1000);
    await at(start(4) + 4.2);
    mark('preview_pointed');
    observed.preview_right_of_list = frame.x >= list.x + list.width;

    await at(FICHE.film.duration_s - 0.4);
    return { observed };
  },
});
