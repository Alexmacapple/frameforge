// Capture du film « Du builder au nouvel Outlook » : une newsletter créée depuis l'exemple
// « Information de service », copiée par l'atelier, puis le réglage du collage du nouvel Outlook et le
// courriel collé par Ctrl+V.
// Navigateur, pointeur, horloge, journal et conversion viennent de film-chain/capture_lib.cjs ;
// défilements, visées et clics de essai-builder-commun/gestes.cjs.
//
// Outlook n'est pas filmé : après la copie, le navigateur ouvre outlook.html, page locale qui montre des
// captures d'écran fixes du nouvel Outlook (dépôt du builder, 28 novembre 2026), sous un bandeau
// qui les présente comme telles. Le pointeur y désigne, il ne clique pas.
// Préparatif fait par le script avant la première phrase : autorisation du presse-papiers.
// Agrandissement 1,25 : zone montrée x 192 à 1728, y 0 à 864, sous-titres au-delà de y 700 environ.
const fs = require('fs');
const path = require('path');
const { record } = require('../film-chain/capture_lib.cjs');
const gestes = require('../essai-builder-commun/gestes.cjs');

const FICHE = JSON.parse(fs.readFileSync(path.join(__dirname, 'provenance-manifest.json'), 'utf8'));
const VIEWER = 'file://' + path.join(__dirname, 'outlook.html');

record({
  filmDir: __dirname,
  url: 'file://' + path.join(__dirname, FICHE.source.ref),
  durationS: FICHE.film.duration_s,
  mediaRef: FICHE.capture.media_ref,
  eventsRef: FICHE.capture.events_ref,
  play: async (tools) => {
    const { page, at, mark, appear } = tools;
    const { bring, hover, click, parkNow } = gestes(tools, { park: { x: 1650, y: 90 } });
    const observed = {};
    const start = (i) => FICHE.scenes[i].narration.start_s;
    if (FICHE.scenes.length !== 5) throw new Error('cinq scènes attendues dans la fiche');
    const example = page.getByRole('button', { name: 'Créer à partir de cet exemple « Information de service »' });
    const copy = page.getByRole('button', { name: 'Copier le courriel' });
    const dialog = page.locator('#check-dialog');
    // Une image de la page des captures est chargée quand le navigateur en connaît la taille.
    const loaded = (sel) => page.locator(sel).evaluateAll((imgs) => imgs.length > 0 && imgs.every((i) => i.complete && i.naturalWidth > 0));
    const scene = async (id) => {
      await page.evaluate((h) => { location.hash = h; }, '#' + id);
      await appear(`#${id}.active`);
    };

    await page.context().grantPermissions(['clipboard-read', 'clipboard-write']);
    await page.waitForFunction(() => window.MailBuilder?.ready);
    mark('home_ready');

    // 1. Un exemple de l'atelier : « Information de service ».
    await at(0.3);
    await bring(example, 640, 600);
    await click(example, start(0) + 2.6, 'example_clicked');
    await appear('#editor-page');
    await page.waitForTimeout(600);
    await parkNow();
    mark('editor_open');
    observed.newsletter_name = await page.locator('#document-name').inputValue();
    observed.preview_title = (await page.frameLocator('#preview').locator('h1').first().innerText()).trim();
    observed.example_opened = observed.newsletter_name === 'Information de service'
      && observed.preview_title.startsWith('Fermeture exceptionnelle');

    // 2. « Copier le courriel », sa vérification, puis « Copier quand même ».
    await at(start(1) - 1.2);
    await bring(copy, 520, 560);
    await click(copy, start(1) + 1.2, 'copy_clicked');
    await appear('#check-dialog[open]');
    mark('check_shown');
    observed.check_title = (await dialog.locator('h2').innerText()).trim();
    const anyway = dialog.getByRole('button', { name: 'Copier quand même' });
    await anyway.scrollIntoViewIfNeeded();
    await click(anyway, start(1) + 6.2, 'anyway_clicked');
    await page.waitForFunction(() => document.querySelector('#notice').textContent.includes('Courriel copié'));
    mark('copied');
    observed.copy_notice = (await page.locator('#notice').innerText()).trim();
    observed.clipboard_html_bytes = await page.evaluate(async () => {
      for (const item of await navigator.clipboard.read()) {
        if (item.types.includes('text/html')) return (await (await item.getType('text/html')).text()).length;
      }
      return 0;
    });
    observed.copied = observed.copy_notice.startsWith('Courriel copié') && observed.clipboard_html_bytes > 0;
    await parkNow();

    // 3. La capture du réglage : « Coller à partir d'autres applications ».
    await at(start(2) + 0.2);
    await page.goto(VIEWER + '#reglage');
    await appear('#reglage.active');
    mark('setting_shown');
    observed.setting_image_loaded = await loaded('#reglage img');
    await hover(page.locator('#spot-ligne'), start(2) + 6.5);
    mark('setting_line_shown');
    await parkNow();

    // 4. Le courriel collé par Ctrl+V après le réglage.
    await at(start(3) + 0.2);
    await scene('nouvel');
    mark('pasted_shown');
    observed.pasted_image_loaded = await loaded('#nouvel img');
    await hover(page.locator('#spot-nouvel'), start(3) + 3.0);
    await parkNow();

    // 5. Sans le réglage : le recours, écrit à l'écran.
    await at(start(4) + 0.2);
    await scene('sans-reglage');
    mark('fallback_shown');
    observed.fallback_shown = await page.locator('#sans-reglage .etapes').isVisible();
    await hover(page.locator('#spot-etapes'), start(4) + 4.0);
    await parkNow();

    await at(FICHE.film.duration_s - 0.4);
    return { observed };
  },
});
