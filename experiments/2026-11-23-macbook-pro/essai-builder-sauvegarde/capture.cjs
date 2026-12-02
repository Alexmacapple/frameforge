// Capture de l'atelier portable de courriels : garder une copie de ses newsletters.
// Navigateur, pointeur, horloge, journal et conversion viennent de film-chain/capture_lib.cjs ;
// défilements, visées et clics de essai-builder-commun/gestes.cjs.
//
// Un préparatif est fait par le script avant la première phrase, sans geste du pointeur : l'import
// de lettre-preparee.json par le champ de fichier de l'atelier, qui ouvre une newsletter finie.
//
// Deux choses ne se filment pas : la fenêtre d'enregistrement du système (le navigateur de capture
// reçoit le fichier directement) et le sélecteur de fichier. « Ajouter depuis un fichier » et
// « Restaurer une sauvegarde » sont donc montrés au pointeur, sans être exécutés.
// Agrandissement 1,1 seulement : « Sauvegarde et import » est en fin de page, la page ne défile pas
// plus loin, et ses boutons d'export restent vers y 760 de la fenêtre. Zone montrée x 87 à 1832,
// y 0 à 981 ; sous-titres au-delà de y 810 environ.
const fs = require('fs');
const path = require('path');
const { record } = require('../film-chain/capture_lib.cjs');
const gestes = require('../essai-builder-commun/gestes.cjs');

const FICHE = JSON.parse(fs.readFileSync(path.join(__dirname, 'provenance-manifest.json'), 'utf8'));

record({
  filmDir: __dirname,
  url: 'file://' + path.join(__dirname, FICHE.source.ref),
  durationS: FICHE.film.duration_s,
  mediaRef: FICHE.capture.media_ref,
  eventsRef: FICHE.capture.events_ref,
  play: async (tools) => {
    const { page, at, mark, appear } = tools;
    const { bring, hover, click, parkNow } = gestes(tools, { park: { x: 1700, y: 80 } });
    const observed = {};
    const start = (i) => FICHE.scenes[i].narration.start_s;
    if (FICHE.scenes.length !== 5) throw new Error('cinq scènes attendues dans la fiche');
    const downloads = [];
    page.on('download', (d) => downloads.push(d.suggestedFilename()));
    await page.waitForFunction(() => window.MailBuilder?.ready);
    await page.locator('#project-input').setInputFiles(path.join(__dirname, 'lettre-preparee.json'));
    await appear('#editor-page');
    mark('prepared_letter_open');

    const state = page.locator('#save-state');
    const help = page.locator('#storage-help');
    const summary = page.locator('#files-summary');
    const exportAll = page.locator('[data-action="export-library"]');
    const addLabel = page.locator('label', { hasText: 'Ajouter une newsletter ou une sauvegarde depuis un fichier' });
    const restoreLabel = page.locator('#restore-input-label');

    // 1. Le bandeau du haut : où sont enregistrées les newsletters.
    await hover(help, start(0) + 2.6);
    mark('banner_shown');
    observed.save_state = (await state.innerText()).trim();
    observed.help_before = (await help.innerText()).trim();

    // 2. Tout en bas de la page : « Sauvegarde et import ».
    await at(start(1) + 0.6);
    await bring(summary, 300, 2200);
    mark('bottom_reached');
    await click(summary, start(1) + 4.0, 'section_opened');
    await appear('[data-action="export-library"]');
    observed.export_visible = await exportAll.isVisible();
    await bring(exportAll, 700, 700); // la section ouverte allonge la page : on va jusqu'à sa fin

    // 3. « Exporter Mes newsletters ».
    await click(exportAll, start(2) + 1.1, 'export_clicked');
    await page.waitForFunction(() => document.querySelector('#notice').textContent.includes('proposées au téléchargement'));
    mark('exported');
    observed.export_notice = (await page.locator('#notice').innerText()).trim();
    observed.export_file = downloads[0] || null;
    observed.export_file_is_json = /^bibliotheque-courriels-.*\.json$/.test(downloads[0] || '');
    await parkNow();

    // 4. Les deux façons de retrouver ses newsletters, montrées au pointeur.
    await hover(addLabel, start(3) + 3.0);
    mark('add_shown');
    await hover(restoreLabel, start(3) + 6.0);
    mark('restore_shown');
    observed.add_label = (await addLabel.innerText()).trim();
    observed.restore_label = (await restoreLabel.innerText()).trim();

    // 5. Retour en haut : le bandeau donne la date du dernier export.
    await at(start(4) - 1.2);
    await bring(help, 330, 1800);
    await hover(help, start(4) + 2.6);
    mark('date_shown');
    observed.help_after = (await help.innerText()).trim();
    observed.last_export_dated = /Dernier export proposé le \d/.test(observed.help_after);

    await at(FICHE.film.duration_s - 0.4);
    return { observed };
  },
});
