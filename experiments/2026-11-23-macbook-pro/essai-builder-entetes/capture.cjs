// Capture de l'atelier portable de courriels : les deux logos d'un en-tête et d'un pied de page,
// l'un pour le thème clair, l'autre pour le thème sombre, à remplacer tous les deux.
// Navigateur, pointeur, horloge, journal et conversion viennent de film-chain/capture_lib.cjs ;
// défilements, visées et clics de essai-builder-commun/gestes.cjs.
//
// Un préparatif est fait par le script avant la première phrase : l'import de lettre-preparee.json.
// Deux choses ne sont pas des gestes d'utilisateur : le choix des fichiers de logo (le navigateur de
// capture n'affiche pas le sélecteur de fichier, le script remet chaque fichier au champ) et le thème
// sombre, demandé au navigateur par le script puis retiré. Le second logo est chargé pendant que
// l'aperçu est à l'image : son champ, montré dans la première scène, n'est pas visible à cet instant.
// Agrandissement 1,25 : zone montrée x 192 à 1728, y 0 à 864, sous-titres au-delà de y 700 environ.
const fs = require('fs');
const path = require('path');
const { record } = require('../film-chain/capture_lib.cjs');
const gestes = require('../essai-builder-commun/gestes.cjs');

const FICHE = JSON.parse(fs.readFileSync(path.join(__dirname, 'provenance-manifest.json'), 'utf8'));
const LIGHT = 'Source - Logo Marianne pour le thème clair';
const DARK = 'Source - Logo Marianne pour le thème sombre';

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
    const editor = page.locator('#block-editor');
    const files = editor.locator('input[type=file]');
    const show = editor.locator('[data-show-in-preview]');
    const loaded = () => page.waitForFunction(() => document.querySelector('#notice').textContent.startsWith('Image locale incorporée'));
    // Les deux logos de l'en-tête dans l'aperçu : le premier est montré en thème clair, le second en thème sombre.
    // L'atelier recharge le cadre de l'aperçu à chaque modification : une lecture qui tombe pendant
    // ce rechargement échoue ou revient incomplète, on la refait.
    const logos = async () => {
      for (let i = 0; ; i++) {
        try {
          const found = await page.frameLocator('#preview').locator('img').evaluateAll((imgs) => imgs.slice(0, 2).map((img) => ({ shown: img.getClientRects().length > 0, src: img.src })));
          if (found.length === 2) return found;
        } catch (e) { if (i >= 20) throw e; }
        if (i >= 20) throw new Error('aperçu illisible : deux logos attendus');
        await page.waitForTimeout(100);
      }
    };

    await page.waitForFunction(() => window.MailBuilder?.ready);
    await page.locator('#project-input').setInputFiles(path.join(__dirname, 'lettre-preparee.json'));
    await appear('#editor-page');
    mark('prepared_letter_open');
    const before = await logos();

    // 1. L'en-tête : ses deux champs de logo.
    await at(0.3);
    await bring(entry(0), 330, 800);
    await click(entry(0), start(0) + 1.0, 'header_clicked');
    await appear('#block-editor [data-show-in-preview]');
    await page.waitForTimeout(350);
    await bring(editor.getByLabel(LIGHT), 110, 800);
    await hover(files.nth(0), start(0) + 3.3);
    await at(start(0) + 3.7);
    await bring(editor.getByLabel(DARK), 150, 900);
    await hover(files.nth(1), start(0) + 5.7);
    mark('second_logo_shown');
    observed.header_logo_fields = await files.count();

    // 2. Le premier logo, remis au champ par le script.
    await at(start(1) - 1.7);
    await bring(editor.getByLabel(LIGHT), 110, 900);
    await hover(files.nth(0), start(1) + 0.9);
    await at(start(1) + 1.6);
    await files.nth(0).setInputFiles(path.join(__dirname, 'logo-clair.png'));
    await loaded();
    mark('light_logo_loaded');
    const afterLight = await logos();
    observed.light_logo_replaced = afterLight[0].shown && afterLight[0].src !== before[0].src && afterLight[1].src === before[1].src;
    await parkNow();

    // 3. « Voir ce bloc dans l'aperçu », puis le thème sombre : l'ancien logo revient.
    await at(start(2) - 1.6);
    await bring(show, 300, 700);
    await click(show, start(2) + 0.7, 'preview_clicked');
    await appear('#preview-highlight');
    await parkNow();
    await page.waitForTimeout(300);
    const frame = await page.locator('#preview-highlight').boundingBox();
    if (frame.y > 330 || frame.y < 60) await bring(page.locator('#preview-highlight'), 200, 600);
    await at(start(2) + 3.9);
    await page.emulateMedia({ colorScheme: 'dark' });
    mark('dark_theme_asked');
    await page.waitForTimeout(500);
    const inDark = await logos();
    mark('old_logo_seen');
    observed.dark_theme_shows_old_logo = !inDark[0].shown && inDark[1].shown && inDark[1].src === before[1].src;

    // 4. Le second logo, chargé pendant que l'aperçu sombre est à l'image.
    await at(start(3) + 1.3);
    await files.nth(1).setInputFiles(path.join(__dirname, 'logo-sombre.png'));
    // L'aperçu est un cadre isolé de la page : on le relit jusqu'à y trouver le nouveau logo.
    for (let i = 0; i < 60 && (await logos())[1].src === before[1].src; i++) await page.waitForTimeout(100);
    mark('dark_logo_loaded');
    const afterDark = await logos();
    observed.dark_theme_shows_new_logo = afterDark[1].shown && afterDark[1].src !== before[1].src && !afterDark[0].shown;
    observed.dark_logo_notice = (await page.locator('#notice').innerText()).trim();

    // Retour au thème clair et aux champs, entre deux phrases.
    await at(start(4) - 1.9);
    await page.emulateMedia({ colorScheme: 'light' });
    mark('light_theme_back');
    await page.keyboard.press('Escape');
    await page.waitForFunction(() => document.querySelector('#preview-return').hidden);

    // 5. Le pied de page : mention, lien vers la politique de données, et ses deux logos.
    await bring(entry(6), 330, 700);
    await click(entry(6), start(4) + 0.9, 'footer_clicked');
    await appear('#block-editor [data-show-in-preview]');
    await page.waitForTimeout(350);
    await bring(editor.getByLabel('Mention d’abonnement'), 110, 800);
    await hover(files.nth(0), start(4) + 3.4);
    await hover(editor.getByLabel('Mention d’abonnement'), start(4) + 5.6);
    await hover(editor.getByLabel('Adresse HTTPS ou mailto de la politique de données personnelles (obligatoire)'), start(4) + 7.6);
    mark('footer_logos_shown');
    observed.footer_logo_fields = await files.count();
    observed.footer_block = (await entry(6).innerText()).split('\n')[0];
    await parkNow();

    await at(FICHE.film.duration_s - 0.4);
    return { observed };
  },
});
