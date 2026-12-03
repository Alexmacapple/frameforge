// Capture de l'atelier portable de courriels : les filets de sécurité et leurs limites. « Annuler le
// retrait du bloc » ne retient que le dernier retrait et s'oublie à la fermeture ; « Restaurer l'état
// précédent » ne revient que d'un enregistrement ; « Tout effacer » prévient que rien ne sera
// récupérable.
// Navigateur, pointeur, horloge, journal et conversion viennent de film-chain/capture_lib.cjs ;
// défilements, visées et clics de essai-builder-commun/gestes.cjs.
//
// Un préparatif est fait par le script avant la première phrase : l'import de lettre-preparee.json.
// La fermeture et la réouverture de l'atelier sont jouées par un rechargement de la page, demandé
// par le script. « Restaurer l'état précédent », en fin de page, est cliqué entre deux phrases.
// « Tout effacer » n'est pas confirmé : la fenêtre est annulée après la dernière phrase.
// Agrandissement 1,25 : zone montrée x 192 à 1728, y 0 à 864, sous-titres au-delà de y 700 environ.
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
    const { bring, hover, click, parkNow } = gestes(tools, { park: { x: 1650, y: 90 } });
    const observed = {};
    const start = (i) => FICHE.scenes[i].narration.start_s;
    if (FICHE.scenes.length !== 5) throw new Error('cinq scènes attendues dans la fiche');
    const items = page.locator('#block-list > li');
    const entry = (i) => items.nth(i).locator('button, a, [role=button]').last();
    const names = async () => (await items.locator('button, a, [role=button]').allInnerTexts()).map((t) => t.split('\n')[0]).filter((t) => /^\d/.test(t));
    const editor = page.locator('#block-editor');
    const remove = editor.getByRole('button', { name: 'Retirer le bloc', exact: true });
    const undo = page.locator('#undo-remove');
    const count = page.locator('#composition-summary');
    const saved = () => page.waitForFunction(() => /enregistrées dans ce navigateur/.test(document.querySelector('#save-state').textContent));
    const noticed = (text) => page.waitForFunction((t) => document.querySelector('#notice').textContent.includes(t), text);
    const label = async () => (await undo.innerText()).replace(/ /g, ' ').trim();

    await page.waitForFunction(() => window.MailBuilder?.ready);
    await page.locator('#project-input').setInputFiles(path.join(__dirname, 'lettre-preparee.json'));
    await appear('#editor-page');
    await saved();
    mark('prepared_letter_open');
    observed.blocks_at_start = await names();

    // 1. Un bloc retiré : le bouton d'annulation apparaît au-dessus de la liste.
    await at(0.3);
    await bring(entry(5), 330, 800);
    await click(entry(5), start(0) + 0.5, 'first_block_clicked');
    await appear('#block-editor [data-show-in-preview]');
    await page.waitForTimeout(300);
    await bring(remove, 420, 700);
    await click(remove, start(0) + 3.0, 'remove_clicked');
    await noticed('retiré');
    await page.waitForTimeout(200);
    await bring(undo, 200, 700);
    await hover(undo, start(0) + 5.6);
    mark('undo_offered');
    observed.undo_after_first = await label();
    observed.undo_names_first = observed.undo_after_first === 'Annuler le retrait du bloc « Mise en avant · lavande »';

    // 2. Un second retrait : le bouton ne parle plus que de celui-ci.
    await at(start(1) - 1.4);
    await bring(entry(3), 330, 600);
    await click(entry(3), start(1) + 0.5, 'second_block_clicked');
    await appear('#block-editor [data-show-in-preview]');
    await page.waitForTimeout(300);
    await bring(remove, 420, 600);
    await click(remove, start(1) + 2.7, 'second_removed');
    await page.waitForFunction(() => document.querySelector('#undo-remove').textContent.includes('Article sans image'));
    await page.waitForTimeout(200);
    await bring(undo, 200, 600);
    await hover(undo, start(1) + 5.2);
    mark('undo_renamed');
    observed.undo_after_second = await label();
    observed.undo_names_only_second = observed.undo_after_second === 'Annuler le retrait du bloc « Article sans image »';
    observed.blocks_after_two_removals = await names();
    await parkNow();
    await saved();

    // 3. Atelier rechargé puis newsletter reprise : le bouton n'est plus là.
    const resume = page.locator('#resume-document');
    await at(start(2) + 0.8);
    await page.reload();
    await page.waitForFunction(() => window.MailBuilder?.ready);
    await appear('#library-home');
    mark('reloaded');
    await click(resume, start(2) + 3.0, 'resume_clicked');
    await appear('#editor-page');
    await page.waitForTimeout(300);
    await bring(count, 200, 300);
    mark('undo_gone');
    observed.blocks_after_reload = await names();
    observed.undo_gone_after_reload = !(await undo.isVisible()) && observed.blocks_after_reload.length === 6;

    // « Restaurer l'état précédent », tout en bas de la page, cliqué entre deux phrases.
    const summary = page.locator('#files-summary');
    const recover = page.locator('[data-action="recover"]');
    await bring(summary, 300, 2000);
    await click(summary, start(3) - 2.1);
    await recover.waitFor({ state: 'visible' });
    await bring(recover, 640, 400);
    await click(recover, start(3) - 0.6, 'recover_clicked');
    await noticed('État précédent relu');
    observed.recover_notice = (await page.locator('#notice').innerText()).trim();

    // 4. Retour à la liste : l'article retiré en dernier est revenu, pas la mise en avant.
    await at(start(3) + 0.4);
    await bring(count, 150, 2200);
    await hover(entry(3), start(3) + 7.4);
    mark('one_step_back_shown');
    observed.blocks_after_recover_list = await names();
    observed.blocks_after_recover = observed.blocks_after_recover_list.length;
    observed.first_removed_still_gone = !observed.blocks_after_recover_list.some((n) => n.includes('Mise en avant'));
    await parkNow();

    // 5. « Retour à Mes newsletters », entre deux phrases ; puis « Tout effacer » et son avertissement.
    const back = page.locator('#library-back');
    const reset = page.locator('[data-action="reset-library"]');
    const dialog = page.locator('#reset-dialog');
    await at(start(4) - 3.2);
    await bring(back, 200, 500);
    await click(back, start(4) - 1.8, 'home_clicked');
    await appear('#library-home');
    await page.waitForTimeout(300);
    await bring(reset, 420, 900);
    await click(reset, start(4) + 1.6, 'reset_clicked');
    await appear('#reset-dialog[open]');
    await hover(dialog.getByRole('button', { name: 'Exporter d’abord vos newsletters' }), start(4) + 6.4);
    mark('warning_shown');
    observed.reset_warning = (await dialog.innerText()).replace(/\s+/g, ' ').trim();
    observed.reset_warns = observed.reset_warning.includes('Il ne pourra pas être récupéré dans l’atelier')
      && observed.reset_warning.includes('Exporter d’abord vos newsletters');

    // La fenêtre est annulée après la dernière phrase : rien n'est effacé.
    await click(dialog.getByRole('button', { name: 'Annuler' }), FICHE.scenes[4].caption.end_s + 0.9, 'cancelled');
    await page.waitForFunction(() => !document.querySelector('#reset-dialog').open);
    observed.library_after_cancel = (await page.locator('#library-count').innerText()).trim();
    await parkNow();

    await at(FICHE.film.duration_s - 0.4);
    return { observed };
  },
});
