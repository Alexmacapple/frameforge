// Capture de l'atelier portable de courriels : depuis l'éditeur, changer de newsletter par la liste
// « Newsletter ouverte », exporter celle qui est ouverte, puis la retrouver depuis l'accueil par
// « Reprendre ».
// Navigateur, pointeur, horloge, journal et conversion viennent de film-chain/capture_lib.cjs ;
// défilements, visées et clics de essai-builder-commun/gestes.cjs.
//
// Préparatifs faits par le script avant la première phrase, sans geste du pointeur : import de
// lettre-preparee.json, retour à l'accueil, création d'une seconde newsletter depuis l'exemple
// « Lettre d'information ».
// Un geste n'est pas celui d'un utilisateur : le choix dans « Newsletter ouverte », liste déroulante
// native que le navigateur de capture n'affiche pas ; le script y pose la valeur. Le fichier exporté
// n'apparaît pas à l'image : son nom est consigné au journal.
// « Exporter la newsletter ouverte », en fin de page, et « Retour à Mes newsletters » sont cliqués
// entre deux phrases.
// Agrandissement 1,25 : zone montrée x 192 à 1728, y 0 à 864, sous-titres au-delà de y 700 environ.
const fs = require('fs');
const path = require('path');
const { record } = require('../film-chain/capture_lib.cjs');
const gestes = require('../essai-builder-commun/gestes.cjs');

const FICHE = JSON.parse(fs.readFileSync(path.join(__dirname, 'provenance-manifest.json'), 'utf8'));
const OTHER = 'Lettre du service · décembre';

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
    const saved = () => page.waitForFunction(() => /enregistrées dans ce navigateur/.test(document.querySelector('#save-state').textContent));
    const docs = page.locator('#documents');
    const open = page.locator('#open-document');
    const name = page.locator('#document-name');
    const summary = page.locator('#files-summary');
    const exportOne = page.locator('[data-action="export-document"]');
    const notice = page.locator('#notice');
    const back = page.locator('#library-back');
    const resume = page.locator('#resume-document');
    const downloads = [];
    page.on('download', (d) => downloads.push(d.suggestedFilename()));

    await page.waitForFunction(() => window.MailBuilder?.ready);
    await page.locator('#project-input').setInputFiles(path.join(__dirname, 'lettre-preparee.json'));
    await appear('#editor-page');
    await saved();
    await back.click();
    await appear('#library-home');
    await page.getByRole('button', { name: 'Créer à partir de cet exemple « Lettre d’information »' }).click();
    await appear('#editor-page');
    await saved();
    await page.waitForTimeout(800);
    mark('two_newsletters_ready');
    observed.name_at_start = await name.inputValue();

    // 1. La liste « Newsletter ouverte ».
    await at(start(0) + 0.3);
    await bring(docs, 260, 800);
    await hover(docs, start(0) + 3.0);
    mark('list_shown');
    observed.newsletters = await docs.evaluate((e) => [...e.options].map((o) => o.text));
    observed.newsletters_listed = observed.newsletters.length;

    // 2. Une autre newsletter, posée dans la liste par le script, puis « Ouvrir cette newsletter ».
    await at(start(1) + 1.0);
    await docs.selectOption({ label: OTHER });
    mark('other_chosen');
    await open.waitFor({ state: 'visible' });
    await click(open, start(1) + 3.6, 'open_clicked');
    await page.waitForFunction((n) => document.querySelector('#document-name').value === n, OTHER);
    mark('other_opened');
    observed.opened_name = await name.inputValue();
    await parkNow();
    await page.waitForTimeout(800); // l'aperçu de la newsletter ouverte se charge et allonge la page

    // 3. Tout en bas de la page : « Sauvegarde et import ».
    await at(start(2) - 0.4);
    await bring(summary, 300, 2400);
    mark('bottom_reached');
    await click(summary, start(2) + 4.0, 'section_opened');
    await exportOne.waitFor({ state: 'visible' });
    observed.export_button_visible = await exportOne.isVisible();

    // « Exporter la newsletter ouverte », cliqué entre deux phrases.
    await bring(exportOne, 640, 500);
    await click(exportOne, start(3) - 1.3, 'export_clicked');
    await page.waitForFunction(() => document.querySelector('#notice').textContent.includes('proposée au téléchargement'));

    // 4. Retour en haut de la page : l'atelier annonce l'export.
    await at(start(3) + 0.3);
    await bring(notice, 300, 2000);
    await hover(notice, start(3) + 3.6);
    mark('export_announced');
    observed.export_notice = (await notice.innerText()).trim();
    observed.export_files = downloads.slice();
    observed.storage_help = (await page.locator('#storage-help').innerText()).trim();
    observed.one_newsletter_exported = observed.export_notice.startsWith('Newsletter proposée au téléchargement avec ses images')
      && downloads.length === 1 && /\.courriel\.json$/.test(downloads[0]);

    // 5. « Retour à Mes newsletters », entre deux phrases ; puis « Reprendre ».
    await click(back, start(4) - 1.5, 'home_clicked');
    await appear('#library-home');
    await page.waitForTimeout(300);
    observed.resume_label = (await resume.innerText()).trim();
    await click(resume, start(4) + 3.4, 'resume_clicked');
    await appear('#editor-page');
    mark('resumed');
    observed.resumed_name = await name.inputValue();
    await parkNow();

    await at(FICHE.film.duration_s - 0.4);
    return { observed };
  },
});
