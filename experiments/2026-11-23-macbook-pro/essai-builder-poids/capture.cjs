// Capture de l'atelier portable de courriels : repérer et alléger un courriel trop lourd.
// Navigateur, pointeur, horloge, journal et conversion viennent de film-chain/capture_lib.cjs ;
// défilements, visées et clics de essai-builder-commun/gestes.cjs.
//
// Quatre préparatifs sont faits par le script avant la première phrase, sans geste du pointeur :
// l'import de lettre-preparee.json, le nom du service dans l'en-tête (pour que la vérification ne
// signale que le poids), l'ajout d'un bloc « Image 16:9 et source · blanc » et sa légende.
// Un geste n'est pas celui d'un utilisateur : le choix du fichier image, remis au champ par le
// script. « Aller au bloc » est cliqué entre deux phrases, quand aucun sous-titre ne le couvre.
// Le film montre l'avertissement de l'atelier ; il ne montre pas un courriel tronqué par Gmail.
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
    const saved = () => page.waitForFunction(() => /enregistrées dans ce navigateur/.test(document.querySelector('#save-state').textContent));
    const editor = page.locator('#block-editor');
    const file = editor.locator('input[type=file]').first();
    const warning = page.locator('#mail-weight-summary');
    const details = page.locator('#mail-weight-details');
    const copy = page.getByRole('button', { name: 'Copier le courriel' });
    const dialog = page.locator('#check-dialog');
    const warned = () => warning.evaluate((e) => e.getClientRects().length > 0 && e.textContent.trim().startsWith('Courriel lourd'));
    const imageNotice = () => page.waitForFunction(() => document.querySelector('#notice').textContent.startsWith('Image locale incorporée'));

    await page.waitForFunction(() => window.MailBuilder?.ready);
    await page.locator('#project-input').setInputFiles(path.join(__dirname, 'lettre-preparee.json'));
    await appear('#editor-page');
    const items = page.locator('#block-list > li');
    await items.first().locator('button, a, [role=button]').last().click();
    await editor.getByLabel('Nom du service', { exact: true }).fill('Direction des partenariats');
    await items.nth(2).locator('button, a, [role=button]').last().click();
    const catalogue = page.locator('summary', { hasText: 'Ajouter un composant' });
    await catalogue.click();
    await page.locator('#catalogue').selectOption({ label: 'Image 16:9 et source · blanc' });
    await page.locator('#catalogue-add').click();
    await page.waitForFunction(() => document.querySelector('#notice').textContent.includes('ajouté en position'));
    await editor.getByLabel('Légende ou source de l’image').fill('Atelier des partenaires, décembre 2026');
    await editor.getByLabel('Alternative textuelle de l’image d’illustration').fill('Participants réunis autour d’une table de travail');
    await catalogue.click();
    await saved();
    await bring(file, 300, 300);
    mark('image_block_prepared');
    observed.warning_before_image = await warned();

    // 1. Une grande photo : l'atelier la réduit, elle reste lourde.
    await hover(file, start(0) + 4.2);
    mark('file_field_shown');
    await at(start(0) + 5.4);
    await file.setInputFiles(path.join(__dirname, 'photo-atelier.png'));
    await imageNotice();
    mark('heavy_image_loaded');
    observed.heavy_image_notice = (await page.locator('#notice').innerText()).trim();
    observed.heavy_image_kio = Number((observed.heavy_image_notice.match(/(\d+)\s*Kio/) || [0, 0])[1]);
    observed.heavy_image_kept_heavy = observed.heavy_image_kio >= 90;
    await parkNow();

    // 2. L'avertissement, sous « Copier le courriel ».
    await page.waitForFunction(() => document.querySelector('#mail-weight-summary').textContent.trim().startsWith('Courriel lourd'));
    await at(start(1) - 1.7);
    await bring(warning, 350, 1200);
    await hover(warning, start(1) + 3.6);
    mark('warning_shown');
    observed.weight_warning = await warned();
    observed.warning_text = (await warning.innerText()).trim();

    // 3. L'aide « Comprendre le poids du courriel et les repères ».
    const help = details.locator('summary');
    const box = await help.boundingBox();
    await at(start(2) + 3.0 - 0.8);
    await tools.glide({ x: box.x + 330, y: box.y + box.height - 4 }, 700);
    await at(start(2) + 3.0);
    await tools.clickHere(110);
    mark('details_opened');
    observed.details_open = await details.evaluate((e) => e.open);
    observed.details_text = (await page.locator('#mail-weight').innerText()).replace(/\s+/g, ' ').trim().slice(0, 500);
    await parkNow();

    // 4. La vérification avant copie désigne l'image la plus lourde.
    await at(start(3) - 1.6);
    await bring(copy, 330, 800);
    await click(copy, start(3) + 1.4, 'copy_clicked');
    await appear('#check-dialog[open]');
    mark('check_shown');
    observed.check_text = (await dialog.innerText()).replace(/\s+/g, ' ').trim();
    observed.check_points = await dialog.getByRole('button', { name: /Aller au bloc/ }).count();
    observed.check_names_image = observed.check_text.includes('Image incorporée la plus lourde');
    await parkNow();

    // 5. « Aller au bloc », puis « Retirer le bloc » : l'avertissement disparaît. Une image plus légère
    // n'y suffisait pas dans cet essai : la lettre pèse déjà près de 80 Ko sans elle.
    await click(dialog.getByRole('button', { name: /Aller au bloc/ }).last(), start(4) - 1.1, 'goto_clicked');
    await page.waitForFunction(() => !document.querySelector('#check-dialog').open);
    await page.waitForTimeout(400);
    const remove = editor.getByRole('button', { name: 'Retirer le bloc', exact: true });
    await bring(remove, 330, 900);
    await click(remove, start(4) + 3.7, 'block_removed');
    await page.waitForFunction(() => { const e = document.querySelector('#mail-weight-summary'); return e.getClientRects().length === 0 || !e.textContent.trim().startsWith('Courriel lourd'); });
    await page.waitForTimeout(300);
    await bring(copy, 330, 800);
    mark('warning_gone');
    observed.blocks_after_removal = await items.count();
    observed.warning_cleared = !(await warned());
    await parkNow();

    await at(FICHE.film.duration_s - 0.4);
    return { observed };
  },
});
