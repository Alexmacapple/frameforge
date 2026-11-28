// Capture de l'atelier portable de courriels : l'accueil « Mes newsletters », dupliquer, renommer,
// ouvrir, revenir à la liste.
// Navigateur, pointeur, horloge, journal et conversion viennent de film-chain/capture_lib.cjs ;
// défilements, visées et clics de essai-builder-commun/gestes.cjs.
//
// Deux préparatifs sont faits par le script avant la première phrase, sans geste du pointeur :
// l'import de lettre-preparee.json, puis « Retour à Mes newsletters », pour partir de l'accueil
// d'un utilisateur qui a déjà une newsletter. « Supprimer » est montré au pointeur, pas exécuté.
// Agrandissement 1,25 : zone montrée x 192 à 1728, y 0 à 864, sous-titres au-delà de y 700 environ.
const fs = require('fs');
const path = require('path');
const { record } = require('../film-chain/capture_lib.cjs');
const gestes = require('../essai-builder-commun/gestes.cjs');

const FICHE = JSON.parse(fs.readFileSync(path.join(__dirname, 'provenance-manifest.json'), 'utf8'));
const ORIGINAL = 'Lettre du service · décembre';
const RENAMED = 'Lettre du service · janvier';

record({
  filmDir: __dirname,
  url: 'file://' + path.join(__dirname, FICHE.source.ref),
  durationS: FICHE.film.duration_s,
  mediaRef: FICHE.capture.media_ref,
  eventsRef: FICHE.capture.events_ref,
  play: async (tools) => {
    const { page, at, mark, appear } = tools;
    const { bring, hover, click, retype, parkNow } = gestes(tools, { park: { x: 1650, y: 90 } });
    const observed = {};
    const start = (i) => FICHE.scenes[i].narration.start_s;
    if (FICHE.scenes.length !== 5) throw new Error('cinq scènes attendues dans la fiche');
    await page.waitForFunction(() => window.MailBuilder?.ready);
    await page.locator('#project-input').setInputFiles(path.join(__dirname, 'lettre-preparee.json'));
    await appear('#editor-page');
    await page.getByRole('button', { name: 'Retour à Mes newsletters' }).click();
    await appear('#home-title');
    mark('home_prepared');

    const button = (label) => page.getByRole('button', { name: label, exact: true });
    const names = async () => (await page.getByRole('button', { name: /^Ouvrir / }).evaluateAll((els) => els.map((e) => e.getAttribute('aria-label').replace(/^Ouvrir /, ''))));

    // 1. L'accueil : la liste des newsletters enregistrées.
    await at(start(0) + 1.2);
    await bring(button(`Ouvrir ${ORIGINAL}`), 330, 1100);
    await hover(button(`Ouvrir ${ORIGINAL}`), start(0) + 4.2);
    mark('list_shown');
    observed.entries_at_start = (await names()).length;

    // 2. « Dupliquer » : une copie indépendante apparaît dans la liste.
    await click(button(`Dupliquer la newsletter ${ORIGINAL}`), start(1) + 3.6, 'duplicate_clicked');
    await page.waitForFunction(() => document.querySelectorAll('button[aria-label^="Ouvrir "]').length === 2);
    mark('duplicated');
    observed.entries_after_duplicate = (await names()).length;
    observed.names_after_duplicate = await names();
    observed.duplicate_notice = (await page.locator('#notice').innerText()).trim();
    const copy = (await names()).find((n) => n !== ORIGINAL);
    await parkNow();
    await page.waitForTimeout(400);
    await bring(button(`Ouvrir ${copy}`), 300, 900);

    // 3. « Renommer » la copie : saisie du nom, puis « Enregistrer le nom ».
    await click(button(`Renommer la newsletter ${copy}`), start(2) + 0.7, 'rename_clicked');
    await appear('#library-dialog[open]');
    observed.rename_dialog = (await page.locator('#library-dialog h2').innerText()).trim();
    await click(page.locator('#library-name'), start(2) + 2.3);
    await retype(RENAMED, 38);
    mark('name_typed');
    await click(page.locator('#library-confirm'), start(2) + 4.7);
    await page.waitForFunction((n) => !!document.querySelector(`button[aria-label="Ouvrir ${n}"]`), RENAMED);
    mark('renamed');
    observed.renamed_entry_exists = (await names()).includes(RENAMED);
    observed.names_after_rename = await names();
    await parkNow();

    // 4. Un clic sur le titre ouvre la newsletter.
    await page.waitForTimeout(300);
    await bring(button(`Ouvrir ${RENAMED}`), 300, 600);
    await click(button(`Ouvrir ${RENAMED}`), start(3) + 1.6, 'title_clicked');
    await appear('#editor-page');
    mark('editor_open');
    observed.open_name = await page.locator('#document-name').inputValue();
    await parkNow();

    // 5. « Retour à Mes newsletters », puis « Supprimer » montré au pointeur.
    const back = page.getByRole('button', { name: 'Retour à Mes newsletters' });
    await at(start(4) - 1.3);
    await bring(back, 300, 800);
    await click(back, start(4) + 1.0, 'back_clicked');
    await appear('#home-title');
    await page.waitForTimeout(400);
    await bring(button(`Ouvrir ${RENAMED}`), 300, 800);
    await hover(button(`Supprimer la newsletter ${RENAMED}`), start(4) + 4.4);
    mark('delete_shown');
    observed.home_visible = (await page.locator('#home-title').isVisible()) && !(await page.locator('#editor-page').isVisible());
    observed.entries_at_end = (await names()).length;

    await at(FICHE.film.duration_s - 0.4);
    return { observed };
  },
});
