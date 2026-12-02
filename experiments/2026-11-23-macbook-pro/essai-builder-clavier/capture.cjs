// Capture de l'atelier portable de courriels : l'utiliser au clavier.
// Navigateur, pointeur, horloge, journal et conversion viennent de film-chain/capture_lib.cjs ;
// le défilement de essai-builder-commun/gestes.cjs.
//
// Un préparatif est fait par le script avant la première phrase : l'import de lettre-preparee.json.
// Toutes les actions du film sont de vraies frappes clavier (Tab, Maj+Tab, Entrée). Le navigateur
// garde lui-même l'élément actif à l'écran, mais souvent en bas de la fenêtre, hors de la zone
// montrée : après chaque déplacement, un défilement à la molette le ramène en haut de l'image.
// C'est un geste de cadrage, pas un geste de l'utilisateur au clavier. Le pointeur reste rangé.
// Aucun lecteur d'écran n'est en jeu : le film montre le focus, pas une restitution vocale.
// Agrandissement 1,25 : zone montrée x 192 à 1728, y 0 à 864, sous-titres au-delà de y 700 environ.
// Les actions du bloc sont en fin de page : elles ne montent pas plus haut que y 610 environ.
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
    const { bring, parkNow } = gestes(tools, { park: { x: 1690, y: 40 } });
    const observed = {};
    const start = (i) => FICHE.scenes[i].narration.start_s;
    if (FICHE.scenes.length !== 4) throw new Error('quatre scènes attendues dans la fiche');
    const focused = page.locator(':focus');
    // Ce que l'élément actif s'appelle : son libellé de champ, sinon son propre texte.
    const where = () => page.evaluate(() => {
      const e = document.activeElement;
      const label = e.id && document.querySelector(`label[for="${e.id}"]`);
      return (label ? label.innerText : e.innerText || '').trim().split('\n')[0];
    });
    const frame = (y, ms) => bring(focused, y, ms);
    const press = async (key, atS) => { await at(atS); await page.keyboard.press(key); };

    await page.waitForFunction(() => window.MailBuilder?.ready);
    await page.locator('#project-input').setInputFiles(path.join(__dirname, 'lettre-preparee.json'));
    await appear('#editor-page');
    await page.waitForFunction(() => document.activeElement.id === 'composition-title');
    await parkNow();
    await frame(180, 300);
    mark('prepared_letter_open');
    observed.focus_at_start = await where();

    // 1. Tab, trois fois : nom, objet, liste des composants.
    await press('Tab', start(0) + 3.4);
    mark('first_tab');
    observed.focus_after_one_tab = await where();
    await press('Tab', start(0) + 4.6);
    await press('Tab', start(0) + 5.8);
    mark('third_tab');
    observed.focus_after_three_tabs = await where();
    observed.focus_outline = await page.evaluate(() => getComputedStyle(document.activeElement).outlineStyle);

    // 2. Jusqu'au sixième bloc de la liste, puis Entrée : le curseur passe dans son premier champ.
    for (let i = 0; i < 12; i++) await press('Tab', start(1) + 0.4 + i * 0.22);
    mark('block_reached');
    observed.block_reached = await where();
    await frame(330, 500);
    await press('Enter', start(1) + 4.6);
    await page.waitForFunction(() => /^field-/.test(document.activeElement.id));
    mark('block_opened');
    observed.focus_after_enter = await where();
    await page.waitForTimeout(300);
    await frame(300, 600);

    // 3. Sept Tab jusqu'à « Monter », puis Entrée.
    for (let i = 0; i < 7; i++) await press('Tab', start(2) + 0.6 + i * 0.4);
    mark('action_reached');
    observed.action_reached = await where();
    await frame(300, 500);
    await press('Enter', start(2) + 5.0);
    await page.waitForFunction(() => document.querySelector('#notice').textContent.includes('déplacé en position 5'));
    mark('block_moved');
    observed.move_notice = (await page.locator('#notice').innerText()).trim();
    observed.fifth_block = (await page.locator('#block-list > li').nth(4).locator('button, a, [role=button]').last().innerText()).split('\n')[0];
    observed.focus_after_move = await where();
    await page.waitForTimeout(300);
    await frame(300, 500);

    // 4. Maj+Tab, deux fois, jusqu'à « Revenir au bloc sélectionné », puis Entrée.
    await press('Shift+Tab', start(3) + 0.5);
    await press('Shift+Tab', start(3) + 1.1);
    mark('return_reached');
    observed.return_reached = await where();
    await press('Enter', start(3) + 2.6);
    await page.waitForFunction(() => !!document.activeElement.closest('#block-list'));
    await page.waitForTimeout(300);
    await frame(330, 600);
    mark('back_on_list');
    observed.focus_back_on = await where();

    await at(FICHE.film.duration_s - 0.4);
    return { observed };
  },
});
