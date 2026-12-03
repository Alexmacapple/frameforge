// Film unique, partie 3 : chapitre 6 (scènes 34 à 47 du storyboard), d'un seul tenant.
// État de départ : FF_CAPTURE_STATE, préparé par essai-builder-commun/preparer-etat.cjs.
// L'atelier en ligne est la copie atelier/ servie en local (FF_WEB_URL) ; le portable est
// atelier-portable.html, ouvert par le script dans le même onglet (scènes 43 à 46).
const fs = require('fs');
const os = require('os');
const path = require('path');
const { record } = require('../film-chain/capture_lib.cjs');
const { gestes } = require('../essai-builder-commun/film-unique-gestes.cjs');

const FICHE = JSON.parse(fs.readFileSync(path.join(__dirname, 'provenance-manifest.json'), 'utf8'));
const URL = process.env.FF_WEB_URL;
if (!URL || !process.env.FF_CAPTURE_STATE) throw new Error('FF_WEB_URL et FF_CAPTURE_STATE attendues');
const PORTABLE = 'file://' + path.join(__dirname, 'atelier-portable.html');
const NOM = 'Fermeture de l’accueil';
const COPIE = NOM + ' · copie';
const ED = 'Fermeture de l’accueil, édition suivante';

record({
  filmDir: __dirname,
  url: URL,
  durationS: FICHE.film.duration_s,
  mediaRef: FICHE.capture.media_ref,
  eventsRef: FICHE.capture.events_ref,
  play: async ({ page, at, glide, clickHere, mark, appear }) => {
    const observed = {};
    const frame = {};
    const S = (i) => FICHE.scenes[i - 34].narration.start_s;
    if (FICHE.scenes.length !== 14) throw new Error('14 scènes attendues dans la fiche');
    const g = gestes({ page, at, glide, clickHere, mark, zoom: FICHE.film.capture_zoom });
    const { v, field, btn, bring, point, click, typeInto, park, inFrame } = g;
    const work = fs.mkdtempSync(path.join(os.tmpdir(), 'ff-partie3-'));
    const card = (name) => page.locator('#library-home li, #library-home article').filter({ hasText: name }).filter({ visible: true }).first();
    const notice = page.locator('#notice');
    const clearNotice = () => page.evaluate(() => { document.querySelector('#notice').textContent = ''; });
    const showNotice = async (startsWith) => {
      await page.waitForFunction((t) => document.querySelector('#notice').textContent.trim().startsWith(t), startsWith);
      await bring(notice, 120, 700);
      return { text: (await notice.innerText()).trim(), inFrame: await inFrame(notice) };
    };
    const download = async (clickIt) => {
      const [d] = await Promise.all([page.waitForEvent('download', { timeout: 15000 }), clickIt()]);
      const f = path.join(work, d.suggestedFilename());
      await d.saveAs(f);
      return f;
    };
    await page.waitForFunction(() => window.MailBuilder?.ready);

    // 34 : l'atelier en ligne s'ouvre sur « Mes newsletters » ; le pointeur désigne la carte.
    await point(card(NOM), S(34) + 2.0, 'card_pointed');
    observed.card_visible = await card(NOM).isVisible();
    frame.card = await inFrame(card(NOM));

    // 35 : « Reprendre « Fermeture de l'accueil » ».
    await click(btn('Reprendre « ' + NOM + ' »'), S(35) + 0.6, 'resume_clicked');
    await appear('#editor-page');
    mark('editor_reopened');
    observed.reopened_name = await page.locator('#document-name').inputValue();
    await park();

    // 36 : les boutons jumeaux de l'éditeur.
    await point(btn('Dupliquer la newsletter', true), S(36) + 0.6, 'duplicate_twin_pointed');
    await point(btn('Supprimer la newsletter', true), S(36) + 2.6, 'delete_twin_pointed');
    observed.twins_visible = (await btn('Dupliquer la newsletter', true).isVisible()) && (await btn('Supprimer la newsletter', true).isVisible());
    await park();

    // 37 : « Retour à Mes newsletters », puis « Dupliquer » sur la carte.
    await click(btn('Retour à Mes newsletters'), S(37) - 0.4, 'back_clicked');
    await page.waitForTimeout(500);
    await clearNotice();
    await click(v(card(NOM).getByRole('button', { name: 'Dupliquer' })), S(37) + 1.6, 'duplicate_clicked');
    const m37 = await showNotice('Copie indépendante ajoutée');
    mark('copy_notice_shown');
    observed.copy_notice = m37.text;
    frame.copy_notice = m37.inFrame;
    await page.waitForTimeout(1500);
    await bring(card(COPIE), 300, 800);
    observed.copy_card_visible = await card(COPIE).isVisible();
    await park();

    // 38 : « Renommer » sur la copie.
    await click(v(card(COPIE).getByRole('button', { name: 'Renommer' })), S(38) + 0.3, 'rename_clicked');
    const input = v(page.locator('#library-dialog input'));
    await input.waitFor();
    await typeInto(input, ED, 20);
    await click(btn('Enregistrer le nom'));
    await page.waitForTimeout(500);
    mark('name_saved');
    observed.renamed_card = (await card('édition suivante').isVisible()) ? ED : null;
    await park();

    // 39 : « Exporter » sur la carte « Fermeture de l'accueil ».
    await at(S(39) + 0.2);
    const exportBtn = v(card(NOM).getByRole('button', { name: 'Exporter' }));
    const single = await download(async () => { await click(exportBtn, S(39) + 1.2, 'export_clicked'); });
    mark('single_downloaded');
    const singleJson = JSON.parse(fs.readFileSync(single, 'utf8'));
    const singleText = JSON.stringify(singleJson);
    observed.single_export_names = singleText.includes(NOM) && !singleText.includes('édition suivante') ? NOM : singleText.slice(0, 120);
    observed.single_file = path.basename(single).replace(/\d{4}-\d{2}-\d{2}/, 'AAAA-MM-JJ');
    await park();

    // 40 : « Sauvegarde et import » ; « Exporter la newsletter ouverte » désigné ; « Exporter Mes newsletters ».
    const panel = v(page.locator('summary', { hasText: 'Sauvegarde et import' }));
    await click(panel, S(40) + 0.4, 'backup_panel_opened');
    await page.waitForTimeout(300);
    await point(btn('Exporter la newsletter ouverte', true), S(40) + 2.6, 'export_twin_pointed');
    const lib = await download(async () => { await click(btn('Exporter Mes newsletters'), S(40) + 5.6); });
    mark('backup_downloaded');
    const libJson = JSON.parse(fs.readFileSync(lib, 'utf8'));
    observed.backup_names = (libJson.documents || []).map((d) => d.name).sort().join(' | ');
    observed.backup_file = path.basename(lib).replace(/\d{4}-\d{2}-\d{2}/, 'AAAA-MM-JJ');
    await park();

    // 41 : « Supprimer » sur la carte « Fermeture de l'accueil, édition suivante ».
    await at(S(41) - 1.0);
    await bring(card('édition suivante'), 300, 800);
    await click(v(card('édition suivante').getByRole('button', { name: 'Supprimer' })), S(41) + 0.4, 'delete_clicked');
    await clearNotice();
    await click(btn('Supprimer cette newsletter'), S(41) + 2.6, 'delete_confirmed');
    const m41 = await showNotice('Newsletter supprimée');
    observed.delete_notice = m41.text;
    frame.delete_notice = m41.inFrame;
    await park();

    // 42 : « Télécharger l'atelier portable », montré.
    const portableLink = v(page.getByRole('link', { name: 'Télécharger l’atelier portable' }));
    await at(S(42) - 1.0);
    await bring(portableLink, 250, 900);
    await point(portableLink, S(42) + 1.2, 'portable_link_pointed');
    observed.portable_link_visible = await portableLink.isVisible();
    await park();

    // 43 : l'atelier portable, ouvert par le script dans le même onglet.
    await at(S(43) + 0.1);
    await page.goto(PORTABLE);
    await page.waitForFunction(() => window.MailBuilder?.ready);
    mark('portable_opened');
    observed.portable_welcome = await page.evaluate(() => !!document.querySelector('#welcome') && !document.querySelector('#welcome').hidden);
    observed.portable_title = await page.title();

    // 44 : « Ajouter une newsletter ou une sauvegarde depuis un fichier » : le fichier de la scène 39.
    const panel2 = v(page.locator('summary', { hasText: 'Sauvegarde et import' }));
    await at(S(44) - 1.6);
    await bring(panel2, 250, 1000);
    await click(panel2, S(44) - 0.2);
    const importField = field('Ajouter une newsletter ou une sauvegarde depuis un fichier');
    await point(importField, S(44) + 1.4);
    await clearNotice();
    await importField.setInputFiles(single);
    mark('import_file_set');
    const m44 = await showNotice('Import ajouté à Mes newsletters');
    mark('import_notice_shown');
    observed.import_notice = m44.text;
    frame.import_notice = m44.inFrame;
    observed.imported_name = await page.locator('#document-name').inputValue();
    await park();

    // 45 : « Restaurer une sauvegarde » : la sauvegarde de la scène 40.
    const restore = page.locator('#restore-input');
    await at(S(45) - 1.4);
    const panel3 = v(page.locator('summary', { hasText: 'Sauvegarde et import' }));
    if (!(await panel3.evaluate((e) => e.parentElement.open))) await click(panel3);
    await bring(v(page.getByText('Restaurer une sauvegarde')), 250, 800);
    await point(v(page.getByText('Restaurer une sauvegarde')), S(45) + 0.8);
    await restore.setInputFiles(lib);
    mark('restore_file_set');
    await appear('#restore-dialog[open]');
    mark('restore_dialog_shown');
    observed.restore_title = (await page.locator('#restore-dialog-title').innerText()).trim();
    observed.restore_description = (await page.locator('#restore-dialog-description').innerText()).replace(/\s+/g, ' ').trim().replace(/« [^»]*\.json »/, '« … »');
    frame.restore_buttons = await inFrame(v(page.locator('#restore-dialog').getByRole('button', { name: 'Remplacer mes newsletters', exact: true })));

    // 46 : « Remplacer mes newsletters ».
    await clearNotice();
    await click(v(page.locator('#restore-dialog').getByRole('button', { name: 'Remplacer mes newsletters', exact: true })), S(46) + 0.4, 'replace_clicked');
    const m46 = await showNotice('Sauvegarde « ');
    mark('restored_notice_shown');
    observed.restored_notice = m46.text.replace(/« [^»]*\.json »/, '« … »');
    frame.restored_notice = m46.inFrame;
    observed.cards_after_restore = await page.locator('#newsletter-list > li').filter({ visible: true }).count();
    await page.waitForTimeout(1200);
    await bring(card('édition suivante'), 300, 1000);
    await park();

    // 47 : retour à l'atelier en ligne, ouvert par le script.
    await at(S(47) + 0.1);
    await page.goto(URL);
    await page.waitForFunction(() => window.MailBuilder?.ready);
    mark('web_reopened');
    observed.web_card_visible = await card(NOM).isVisible();
    observed.in_frame = frame;
    fs.rmSync(work, { recursive: true, force: true });
    return { observed };
  },
});
