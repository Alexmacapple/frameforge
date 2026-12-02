// Capture de l'atelier portable de courriels, film d'introduction : l'accueil, la prévisualisation
// d'un exemple, le rappel sur la copie de sauvegarde. Rien n'est créé pendant ce film.
// Navigateur, pointeur, horloge, journal et conversion viennent de film-chain/capture_lib.cjs.
//
// Le film agrandit la capture 1,25 fois depuis le haut : seule la zone x 192 à 1728, y 0 à 864
// de la fenêtre est montrée, et le cartouche des sous-titres en couvre le bas (au-delà de
// y 700 environ). Les défilements sont de vrais événements de molette ; la fenêtre de
// prévisualisation se ferme avec la touche Échap.
const fs = require('fs');
const path = require('path');
const { record } = require('../film-chain/capture_lib.cjs');

const FICHE = JSON.parse(fs.readFileSync(path.join(__dirname, 'provenance-manifest.json'), 'utf8'));
const GLIDE = 0.7;
const PARK = { x: 1650, y: 90 }; // bord droit de la zone montrée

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

    // Défilement à la molette, progressif, d'une distance donnée.
    const wheel = async (total, ms) => {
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
    const bring = async (locator, y, ms) => wheel((await locator.boundingBox()).y - y, ms);
    const corner = async (locator) => {
      const box = await locator.boundingBox();
      return { x: box.x + box.width - 18, y: box.y + box.height - 10 };
    };

    const examples = page.locator('#welcome h3', { hasText: 'Exemples' });
    const preview = page.getByRole('button', { name: 'Prévisualiser l’exemple « Lettre d’information »' });
    const dialog = page.locator('#example-dialog');
    const keep = page.locator('#welcome h3', { hasText: 'Garder une copie de vos newsletters' });

    // 1. L'accueil : « Mes newsletters », puis les exemples.
    await at(start(0) + 3.4);
    await bring(examples, 150, 1500);
    mark('home_shown');
    observed.welcome_visible = await page.locator('#welcome').isVisible();

    // 2. « Prévisualiser » montre un exemple sans rien créer.
    await at(start(1) + 3.4 - GLIDE - 0.1);
    await glide(await corner(preview), GLIDE * 1000);
    await at(start(1) + 3.4);
    await clickHere(110);
    mark('preview_clicked');
    await appear('#example-dialog[open]');
    await page.frameLocator('#example-preview').locator('body').waitFor();
    mark('preview_opened');
    observed.preview_title = (await dialog.locator('h2').innerText()).trim();

    // 3. Le courriel d'exemple défile dans la fenêtre : ses blocs, de l'en-tête au pied de page.
    const frameBox = await page.locator('#example-preview').boundingBox();
    await at(start(2) + 0.2);
    await glide({ x: frameBox.x + frameBox.width - 60, y: frameBox.y + 220 }, 600);
    await wheel(380, 2400);
    mark('preview_scrolled');
    const inner = await (await page.locator('#example-preview').elementHandle()).contentFrame();
    observed.preview_scroll_y = await inner.evaluate(() => Math.round(scrollY));
    observed.preview_was_scrolled = observed.preview_scroll_y > 0;

    // 4. Échap ferme la prévisualisation : rien n'a été créé.
    await at(start(3) + 1.0);
    await page.keyboard.press('Escape');
    await page.waitForFunction(() => !document.querySelector('#example-dialog').open);
    mark('preview_closed');
    observed.nothing_created = (await page.locator('#welcome').isVisible()) && !(await page.locator('#editor-page').isVisible());
    await glide(PARK, 500);

    // 5. Le rappel de l'accueil sur la copie de sauvegarde.
    await at(start(4) + 0.4);
    await bring(keep, 250, 1300);
    mark('copy_section_shown');
    observed.copy_heading = (await keep.innerText()).trim();
    observed.save_state = (await page.locator('#save-state').innerText()).trim();

    await at(FICHE.film.duration_s - 0.4);
    return { observed };
  },
});
