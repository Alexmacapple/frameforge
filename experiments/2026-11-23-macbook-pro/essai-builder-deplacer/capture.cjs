// Capture de l'atelier portable de courriels : déplacer un bloc de plusieurs rangs, à la souris par
// la poignée, puis sans souris par « Déplacer à la position » ; annuler un déplacement.
// Navigateur, pointeur, horloge, journal et conversion viennent de film-chain/capture_lib.cjs ;
// défilements, visées et clics de essai-builder-commun/gestes.cjs.
//
// Un préparatif est fait par le script avant la première phrase : l'import de lettre-preparee.json.
// Le glisser-déposer est un vrai geste de souris : bouton enfoncé sur la poignée, déplacement, relâché.
// Un geste n'est pas celui d'un utilisateur : le choix dans « Déplacer à la position », liste
// déroulante native que le navigateur de capture n'affiche pas ; le script y pose la valeur.
// Agrandissement 1,5 : zone montrée x 320 à 1600, y 0 à 720, sous-titres au-delà de y 570 environ.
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
    const { page, at, glide, mark, appear } = tools;
    const { bring, hover, click, parkNow } = gestes(tools, { park: { x: 1530, y: 60 } });
    const observed = {};
    const start = (i) => FICHE.scenes[i].narration.start_s;
    if (FICHE.scenes.length !== 4) throw new Error('quatre scènes attendues dans la fiche');
    await page.waitForFunction(() => window.MailBuilder?.ready);
    await page.locator('#project-input').setInputFiles(path.join(__dirname, 'lettre-preparee.json'));
    await appear('#editor-page');
    mark('prepared_letter_open');

    const items = page.locator('#block-list > li');
    const entry = (i) => items.nth(i).locator('button, a, [role=button]').last();
    const name = async (i) => (await entry(i).innerText()).split('\n')[0];
    const noticed = (text) => page.waitForFunction((t) => document.querySelector('#notice').textContent.includes(t), text);
    const centre = async (locator) => { const b = await locator.boundingBox(); return { x: b.x + b.width / 2, y: b.y + b.height / 2 }; };
    observed.sixth_at_start = await name(5);

    // 1. La poignée du sixième bloc, glissée jusqu'au troisième rang.
    await at(start(0) + 0.3);
    await bring(items.nth(2), 180, 1300);
    const handle = items.nth(5).locator('.block-handle');
    await at(start(0) + 2.4);
    await glide(await centre(handle), 700);
    await at(start(0) + 3.4);
    await page.mouse.down();
    mark('drag_started');
    const from = await centre(handle);
    const target = await items.nth(2).boundingBox();
    await glide({ x: from.x + 30, y: from.y - 12 }, 200);
    await glide({ x: from.x + 30, y: target.y + 8 }, 1500);
    observed.drop_marker = await page.evaluate(() => [...document.querySelectorAll('#block-list > li')].map((li, i) => [i + 1, [...li.classList].filter((c) => c.startsWith('drop'))]).filter((x) => x[1].length));
    mark('drop_marker_seen');
    await page.waitForTimeout(600);
    await page.mouse.up();
    await noticed('déplacé en position 3');
    mark('dropped');
    observed.drag_notice = (await page.locator('#notice').innerText()).trim();
    observed.third_after_drag = await name(2);
    await parkNow();

    // 2. « Annuler le déplacement du bloc », au-dessus de la liste.
    const undo = page.getByRole('button', { name: 'Annuler le déplacement du bloc' });
    await at(start(1) + 0.4);
    await bring(undo, 200, 700);
    await click(undo, start(1) + 3.4, 'undo_clicked');
    await noticed('Déplacement annulé');
    mark('move_undone');
    observed.sixth_after_undo = await name(5);
    await parkNow();

    // 3. Sans souris : les actions du bloc, « Déplacer à la position ».
    const positions = page.locator('#move-position');
    await at(start(2) + 0.2);
    await bring(entry(5), 330, 700);
    await click(entry(5), start(2) + 1.8, 'block_clicked');
    await appear('#block-editor [data-show-in-preview]');
    await page.waitForTimeout(400);
    await bring(positions, 300, 900);
    await hover(positions, start(2) + 5.4);
    mark('positions_shown');
    observed.positions_offered = await positions.locator('option').count();
    observed.positions = await positions.locator('option').allInnerTexts();

    // 4. La troisième place, puis « Déplacer à cette position ».
    await at(start(3) + 0.9);
    await positions.selectOption({ index: 2 });
    mark('position_chosen');
    observed.position_chosen = await positions.evaluate((e) => e.options[e.selectedIndex].text);
    await click(page.locator('#block-editor').getByRole('button', { name: 'Déplacer à cette position' }), start(3) + 2.6, 'move_clicked');
    await noticed('déplacé en position 3');
    await parkNow();
    await page.waitForTimeout(300);
    await bring(items.nth(2), 330, 900);
    mark('moved_shown');
    observed.third_after_move = await name(2);

    await at(FICHE.film.duration_s - 0.4);
    return { observed };
  },
});
