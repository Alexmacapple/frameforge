// Capture de l'atelier portable de courriels : retrouver ses newsletters depuis un fichier.
// Ajouter depuis un fichier, restaurer une sauvegarde (avec confirmation), revenir à l'état précédent.
// Navigateur, pointeur, horloge, journal et conversion viennent de film-chain/capture_lib.cjs ;
// défilements, visées et clics de essai-builder-commun/gestes.cjs.
//
// Un préparatif est fait par le script avant la première phrase : une newsletter est créée depuis
// l'exemple « Invitation », pour que l'atelier ait déjà un contenu à compléter puis à remplacer.
// Deux gestes ne sont pas ceux d'un utilisateur : le choix des fichiers. Le sélecteur de fichier du
// système ne se filme pas ; le pointeur va sur « Choisir un fichier » et le script remet le fichier
// au champ. La confirmation est cliquée entre deux phrases, quand aucun sous-titre ne la couvre.
// Aucun agrandissement : la fenêtre de confirmation de la restauration fait 1 882 px de large dans
// l'atelier (les autres en font 560) et serait coupée. Toute la fenêtre de 1920 × 1080 est montrée ;
// sous-titres au-delà de y 890 environ.
const fs = require('fs');
const path = require('path');
const { record } = require('../film-chain/capture_lib.cjs');
const gestes = require('../essai-builder-commun/gestes.cjs');

const FICHE = JSON.parse(fs.readFileSync(path.join(__dirname, 'provenance-manifest.json'), 'utf8'));
const BACKUP = path.join(__dirname, 'sauvegarde-preparee.json');

record({
  filmDir: __dirname,
  url: 'file://' + path.join(__dirname, FICHE.source.ref),
  durationS: FICHE.film.duration_s,
  mediaRef: FICHE.capture.media_ref,
  eventsRef: FICHE.capture.events_ref,
  play: async (tools) => {
    const { page, at, mark, appear } = tools;
    const { bring, hover, click, parkNow } = gestes(tools, { park: { x: 1820, y: 80 } });
    const observed = {};
    const start = (i) => FICHE.scenes[i].narration.start_s;
    if (FICHE.scenes.length !== 5) throw new Error('cinq scènes attendues dans la fiche');
    const count = () => page.evaluate(() => Number((document.querySelector('#library-count').textContent.match(/^(\d+) newsletter/) || [0, -1])[1]));
    const counted = (n) => page.waitForFunction((k) => new RegExp(`^${k} newsletter`).test(document.querySelector('#library-count').textContent), n);
    const summary = page.locator('#files-summary');
    const exportAll = page.locator('[data-action="export-library"]');
    const addInput = page.locator('#project-input');
    const restoreInput = page.locator('#restore-input');
    const banner = page.locator('#library-count');
    // La section ouverte allonge la page : on va jusqu'à sa fin, d'où tous ses boutons se voient.
    const toSection = async (ms) => {
      await bring(summary, 300, ms);
      if (!(await exportAll.isVisible())) await summary.click();
      await bring(exportAll, 700, 500);
    };

    await page.waitForFunction(() => window.MailBuilder?.ready);
    await page.getByRole('button', { name: 'Créer à partir de cet exemple « Invitation »' }).click();
    await appear('#editor-page');
    await counted(1);
    mark('starting_letter_open');
    observed.newsletters_at_start = await count();

    // 1. Tout en bas : « Sauvegarde et import ».
    await at(start(0) + 0.3);
    await bring(summary, 300, 1700);
    mark('bottom_reached');
    await click(summary, start(0) + 3.9, 'section_opened');
    await appear('[data-action="export-library"]');
    observed.section_open = await exportAll.isVisible();
    await bring(exportAll, 700, 500);
    await parkNow();

    // 2. « Ajouter … depuis un fichier » : le contenu du fichier s'ajoute.
    await hover(addInput, start(1) + 1.8);
    mark('add_field_shown');
    await at(start(1) + 3.2);
    await addInput.setInputFiles(BACKUP);
    await counted(2);
    mark('file_added');
    observed.newsletters_after_add = await count();
    observed.add_notice = (await page.locator('#notice').innerText()).trim();
    observed.scroll_after_add = await page.evaluate(() => Math.round(scrollY));
    await parkNow();

    // 3. « Restaurer une sauvegarde » : l'atelier demande confirmation.
    await at(start(2) - 2.1);
    await toSection(1500);
    await hover(restoreInput, start(2) + 1.6);
    mark('restore_field_shown');
    await at(start(2) + 3.2);
    await restoreInput.setInputFiles(BACKUP);
    await appear('dialog[open]');
    mark('confirmation_shown');
    observed.restore_dialog_open = (await page.locator('dialog[open]').count()) === 1;
    observed.restore_dialog = (await page.locator('dialog[open]').innerText()).replace(/\s+/g, ' ').trim();
    observed.restore_buttons = await page.locator('dialog[open] button').allInnerTexts();
    await parkNow();

    // 4. Confirmation, entre deux phrases ; le bandeau du haut donne le nouveau compte.
    await click(page.locator('dialog[open] button').last(), start(3) - 1.2, 'confirm_clicked');
    await counted(1);
    mark('restored');
    observed.newsletters_after_restore = await count();
    observed.restore_notice = (await page.locator('#notice').innerText()).trim();
    await page.waitForTimeout(300);
    await bring(banner, 300, 1300);
    await hover(banner, start(3) + 2.8);
    mark('list_shown');

    // 5. « Restaurer l'état précédent ».
    await at(start(4) - 2.3);
    await toSection(1500);
    await click(page.locator('[data-action="recover"]'), start(4) + 1.5, 'recover_clicked');
    await Promise.race([counted(2), appear('dialog[open]')]);
    if (await page.locator('dialog[open]').count()) {
      observed.recover_dialog = (await page.locator('dialog[open]').innerText()).replace(/\s+/g, ' ').trim();
      await page.locator('dialog[open] button').last().click();
      await counted(2);
    }
    mark('recovered');
    observed.newsletters_after_recover = await count();
    observed.recover_notice = (await page.locator('#notice').innerText()).trim();
    await parkNow();
    await page.waitForTimeout(300);
    await bring(banner, 300, 1200);

    await at(FICHE.film.duration_s - 0.4);
    return { observed };
  },
});
