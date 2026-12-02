// Capture de l'atelier portable de courriels : les gestes de ce film, calés sur la fiche.
// Navigateur, pointeur, horloge, journal et conversion viennent de film-chain/capture_lib.cjs.
//
// Le film agrandit la capture 1,5 fois depuis le haut : seule la zone x 320 à 1600, y 0 à 720
// de la fenêtre est montrée, et le cartouche des sous-titres en couvre le bas (au-delà de
// y 570 environ). Chaque défilement amène donc la cible du geste dans le haut de la fenêtre.
// Les défilements sont de vrais événements de molette, les saisies de vraies frappes clavier.
const fs = require('fs');
const path = require('path');
const { record } = require('../film-chain/capture_lib.cjs');

const FICHE = JSON.parse(fs.readFileSync(path.join(__dirname, 'provenance-manifest.json'), 'utf8'));
const NAME = 'Lettre du service · décembre';
const SUBJECT = 'La lettre du service · décembre 2026';
const TITLE = 'Nos permanences d’accompagnement reprennent en janvier';
const LINK = 'https://www.service-public.fr/';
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
    const retype = async (text, delay) => {
      await page.keyboard.press('ControlOrMeta+A');
      await page.keyboard.type(text, { delay });
    };
    const park = () => glide(PARK, 500);

    const example = page.getByRole('button', { name: 'Créer à partir de cet exemple « Lettre d’information »' });
    const name = page.locator('#document-name');
    const subject = page.locator('#subject');
    const block = page.locator('#block-list').getByText('4. Article sans image');
    const title = page.getByLabel('Titre cliquable de l’article - Intitulé du lien (obligatoire)');
    const link = page.getByLabel('Adresse HTTPS de l’article (obligatoire)');
    const show = page.locator('#block-editor [data-show-in-preview]');

    // 1. Accueil : la carte « Lettre d'information », puis « Créer à partir de cet exemple ».
    await at(start(0) + 1.9);
    await bring(example, 400, 1200);
    await click(example, start(0) + 6.6, 'example_clicked');
    await appear('#editor-page');
    mark('editor_visible');
    observed.editor_visible = await page.locator('#editor-page').isVisible();
    await park();
    await at(start(1) - 1.9);
    await bring(name, 330, 1400);

    // 2. Nom de la newsletter, puis objet du courriel.
    await click(name, start(1) + 3.5);
    await retype(NAME, 45);
    mark('name_typed');
    await click(subject, start(1) + 6.7);
    await retype(SUBJECT, 45);
    mark('subject_typed');
    observed.name_and_subject = `${await name.inputValue()} | ${await subject.inputValue()}`;
    await park();

    // 3. La liste des blocs ; clic sur le premier article, ses champs s'ouvrent en dessous.
    await at(start(2) + 0.1);
    await bring(block, 330, 1400);
    await click(block, start(2) + 3.6, 'block_clicked');
    await appear('#block-editor [data-show-in-preview]');
    mark('fields_visible');
    observed.open_block_heading = (await page.locator('#block-editor').locator('h2, h3').first().innerText()).trim();
    // L'atelier amène de lui-même le haut des champs en vue, bouton de fichier compris ; le
    // navigateur de capture l'affiche en anglais (« Choose File »). On descend aussitôt aux textes.
    await bring(link, 280, 1000);
    await park();

    // 4. Titre de l'article, puis adresse de son lien.
    await click(title, start(3) + 0.6);
    await retype(TITLE, 32);
    mark('title_typed');
    await click(link, start(3) + 3.6);
    await retype(LINK, 38);
    mark('link_typed');
    observed.title_and_link = `${await title.inputValue()} | ${await link.inputValue()}`;
    await park();
    await at(start(4) - 1.7);
    await bring(show, 420, 1200);

    // 5. « Voir ce bloc dans l'aperçu » : la page défile jusqu'au bloc et l'encadre.
    await click(show, start(4) + 1.7, 'preview_clicked');
    await appear('#preview-highlight');
    await page.frameLocator('#preview').getByText(TITLE).waitFor();
    mark('preview_shows_title');
    observed.preview_has_title = (await page.frameLocator('#preview').getByText(TITLE).count()) === 1;
    await park();
    await page.waitForTimeout(700);
    const frame = await page.locator('#preview-highlight').boundingBox();
    observed.highlight_top_after_click = Math.round(frame.y);
    if (frame.y > 330 || frame.y < 60) await bring(page.locator('#preview-highlight'), 200, 900);

    observed.save_state = (await page.locator('#save-state').innerText()).trim();
    await at(FICHE.film.duration_s - 0.4);
    return { observed };
  },
});
