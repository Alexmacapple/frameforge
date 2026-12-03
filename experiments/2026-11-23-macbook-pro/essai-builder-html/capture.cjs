// Capture de l'atelier portable de courriels : « Télécharger le HTML ». Sa fenêtre de vérification,
// le fichier annoncé, ce qu'il garde de plus que la copie, et le refus de l'atelier de le rouvrir.
// Navigateur, pointeur, horloge, journal et conversion viennent de film-chain/capture_lib.cjs ;
// défilements, visées et clics de essai-builder-commun/gestes.cjs.
//
// Préparatifs faits par le script avant la première phrase, sans geste du pointeur : autorisation du
// presse-papiers, import de lettre-preparee.json, puis une copie du courriel (confirmée par le
// script) dont le contenu, relu dans le presse-papiers, sert de point de comparaison.
// Le fichier téléchargé n'apparaît pas à l'image : son nom et ses mesures sont consignés au journal.
// Il est ensuite remis au champ d'import par le script, le sélecteur de fichier n'étant pas filmable.
// « Télécharger quand même », au bas de la fenêtre, est cliqué entre deux phrases.
// Agrandissement 1,25 : zone montrée x 192 à 1728, y 0 à 864, sous-titres au-delà de y 700 environ.
const fs = require('fs');
const os = require('os');
const path = require('path');
const { record } = require('../film-chain/capture_lib.cjs');
const gestes = require('../essai-builder-commun/gestes.cjs');

const FICHE = JSON.parse(fs.readFileSync(path.join(__dirname, 'provenance-manifest.json'), 'utf8'));
// Ce qu'un HTML de courriel porte : poids, feuille de styles, règles du thème sombre, images.
const measure = (html) => ({
  bytes: Buffer.byteLength(html),
  style_blocks: (html.match(/<style/g) || []).length,
  dark_theme_rules: (html.match(/prefers-color-scheme/g) || []).length,
  images: (html.match(/<img/g) || []).length,
  full_document: /^<!doctype/i.test(html.trim()),
});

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
    const copy = page.getByRole('button', { name: 'Copier le courriel' });
    const download = page.getByRole('button', { name: 'Télécharger le HTML' });
    const dialog = page.locator('#check-dialog');
    const notice = page.locator('#notice');
    const error = page.locator('#error');
    const noticed = (text) => page.waitForFunction((t) => document.querySelector('#notice').textContent.includes(t), text);
    const downloads = [];
    page.on('download', (d) => downloads.push(d));
    const work = fs.mkdtempSync(path.join(os.tmpdir(), 'builder-html-'));

    try {
      await page.context().grantPermissions(['clipboard-read', 'clipboard-write']);
      await page.waitForFunction(() => window.MailBuilder?.ready);
      await page.locator('#project-input').setInputFiles(path.join(__dirname, 'lettre-preparee.json'));
      await appear('#editor-page');
      await page.waitForFunction(() => /enregistrées dans ce navigateur/.test(document.querySelector('#save-state').textContent));
      await copy.click();
      await appear('#check-dialog[open]');
      await dialog.getByRole('button', { name: 'Copier quand même' }).click();
      await noticed('Courriel copié');
      const copied = await page.evaluate(async () => {
        for (const item of await navigator.clipboard.read()) {
          if (item.types.includes('text/html')) return (await item.getType('text/html')).text();
        }
        return '';
      });
      observed.copy = measure(copied);
      await bring(copy, 500, 300);
      mark('letter_prepared');

      // 1. Les deux boutons, côte à côte.
      await at(start(0) + 0.3);
      await bring(copy, 300, 900);
      await hover(copy, start(0) + 2.4);
      mark('copy_shown');
      await hover(download, start(0) + 5.4);
      mark('download_shown');
      observed.download_button_visible = await download.isVisible();

      // 2. « Télécharger le HTML » : la fenêtre de vérification.
      await click(download, start(1) + 1.4, 'download_clicked');
      await appear('#check-dialog[open]');
      mark('check_shown');
      observed.check_title = (await dialog.locator('h2').innerText()).trim();
      observed.check_text = (await dialog.innerText()).replace(/\s+/g, ' ').trim();
      observed.files_before_confirmation = downloads.length;
      await hover(dialog.getByRole('button', { name: /Aller au bloc/ }).first(), start(1) + 5.2);

      // « Télécharger quand même », cliqué entre deux phrases.
      await click(dialog.getByRole('button', { name: 'Télécharger quand même' }), start(2) - 1.4, 'anyway_clicked');
      await noticed('proposé au téléchargement');

      // 3. En haut de la page : l'atelier annonce le fichier.
      await at(start(2) + 0.4);
      await bring(notice, 300, 1000);
      await hover(notice, start(2) + 3.8);
      mark('download_announced');
      observed.download_notice = (await notice.innerText()).trim();
      observed.download_file = downloads[0] ? downloads[0].suggestedFilename() : null;
      observed.html_file_downloaded = downloads.length === 1 && /\.html$/.test(observed.download_file)
        && observed.download_notice === 'Courriel proposé au téléchargement.';
      const file = path.join(work, 'courriel.html');
      await downloads[0].saveAs(file);
      observed.file = measure(fs.readFileSync(file, 'utf8'));
      await parkNow();

      // 4. Le fichier comparé à la copie : mesures faites par le script, l'aperçu reste à l'image.
      await at(start(3) + 0.3);
      await bring(page.locator('#preview'), 60, 1000);
      await at(start(3) + 3.0);
      mark('file_measured');
      observed.file_keeps_more_than_copy = observed.file.full_document && observed.file.style_blocks > 0
        && observed.file.dark_theme_rules > 0 && observed.copy.dark_theme_rules === 0
        && observed.file.images > observed.copy.images;

      // 5. Le fichier remis au champ d'import par le script : l'atelier le refuse.
      await at(start(4) + 0.8);
      await page.locator('#project-input').setInputFiles(file);
      mark('html_given');
      await page.waitForFunction(() => document.querySelector('#error').textContent.trim().length > 0);
      await page.waitForTimeout(200);
      await bring(error, 300, 900);
      await hover(error, start(4) + 3.6);
      mark('import_refused');
      observed.import_error = (await error.innerText()).trim();
      observed.library_after_refusal = (await page.locator('#library-count').innerText()).trim();
      observed.import_refused = observed.import_error.length > 0 && observed.library_after_refusal.startsWith('1 newsletter');
      await parkNow();

      await at(FICHE.film.duration_s - 0.4);
      return { observed };
    } finally {
      fs.rmSync(work, { recursive: true, force: true });
    }
  },
});
