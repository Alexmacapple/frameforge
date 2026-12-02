// Capture de l'atelier portable de courriels, seconde moitié : vérifier, corriger, copier.
// Navigateur, pointeur, horloge, journal et conversion viennent de film-chain/capture_lib.cjs.
//
// Deux préparatifs sont faits par le script avant la première phrase, sans geste du pointeur :
// - l'autorisation du presse-papiers, que le navigateur de capture refuse sinon (la copie échoue) ;
// - l'import de lettre-preparee.json par le champ de fichier de l'atelier, qui ouvre la newsletter
//   presque finie : l'atelier l'annonce en haut de page (« Import ajouté à Mes newsletters »).
//
// Le film agrandit la capture 1,25 fois depuis le haut : seule la zone x 192 à 1728, y 0 à 864
// de la fenêtre est montrée, et le cartouche des sous-titres en couvre le bas (au-delà de
// y 700 environ). Les défilements sont de vrais événements de molette, la saisie de vraies frappes.
const fs = require('fs');
const path = require('path');
const { record } = require('../film-chain/capture_lib.cjs');

const FICHE = JSON.parse(fs.readFileSync(path.join(__dirname, 'provenance-manifest.json'), 'utf8'));
const SERVICE = 'Direction des partenariats';
const GLIDE = 0.7;
const PARK = { x: 1650, y: 90 }; // bord droit de la zone montrée, hors des champs et de la fenêtre

record({
  filmDir: __dirname,
  url: 'file://' + path.join(__dirname, FICHE.source.ref),
  durationS: FICHE.film.duration_s,
  mediaRef: FICHE.capture.media_ref,
  eventsRef: FICHE.capture.events_ref,
  play: async ({ page, at, glide, clickHere, mark, appear }) => {
    const observed = {};
    const start = (i) => FICHE.scenes[i].narration.start_s;
    const end = (i) => start(i) + FICHE.scenes[i].narration.duration_s;
    if (FICHE.scenes.length !== 5) throw new Error('cinq scènes attendues dans la fiche');
    await page.context().grantPermissions(['clipboard-read', 'clipboard-write']);
    await page.waitForFunction(() => window.MailBuilder?.ready);
    await page.locator('#project-input').setInputFiles(path.join(__dirname, 'lettre-preparee.json'));
    await appear('#editor-page');
    mark('prepared_letter_open');
    observed.import_notice = (await page.locator('#notice').innerText()).trim();

    // Défilement à la molette, progressif, jusqu'à ce que la cible soit à la hauteur voulue.
    const bring = async (locator, y, ms) => {
      const box = await locator.boundingBox();
      const total = box.y - y;
      const steps = Math.max(1, Math.round(ms / 20));
      let done = 0;
      for (let i = 1; i <= steps; i++) {
        const k = i / steps;
        const target = Math.round(total * k * k * (3 - 2 * k));
        await page.mouse.wheel(0, target - done);
        done = target;
        await page.waitForTimeout(20);
      }
      await page.waitForTimeout(120);
    };
    // Le pointeur vise le bas droit de la cible pour ne pas masquer son libellé ni sa saisie.
    const corner = async (locator) => {
      const box = await locator.boundingBox();
      return { x: box.x + box.width - 18, y: box.y + box.height - 10 };
    };
    const click = async (locator, atS, name) => {
      await at(atS - GLIDE - 0.1);
      await glide(await corner(locator), GLIDE * 1000);
      await at(atS);
      await clickHere(110);
      if (name) mark(name);
    };
    const park = () => glide(PARK, 500);

    const copy = page.getByRole('button', { name: 'Copier le courriel' });
    const dialog = page.locator('#check-dialog');
    const goto = dialog.getByRole('button', { name: /Aller au bloc/ });
    const notice = page.locator('#notice');
    const subject = page.locator('#subject');

    // 1. « Copier le courriel » : la fenêtre « Vérifier avant de copier » s'ouvre.
    await at(start(0) + 0.4);
    await bring(copy, 330, 1300);
    await click(copy, end(0) - 1.3, 'copy_clicked');
    await appear('#check-dialog[open]');
    mark('dialog_visible');
    observed.dialog_title = (await dialog.locator('h2').innerText()).trim();
    observed.check_points = await goto.count();
    await park();

    // 2. Un seul point : le nom du service. « Aller au bloc » amène au champ.
    await click(goto, end(1) - 0.9, 'goto_clicked');
    await page.waitForFunction(() => /^field-/.test(document.activeElement.id));
    mark('field_focused');
    const field = page.locator('#' + (await page.evaluate(() => document.activeElement.id)));
    observed.focused_label = await page.evaluate(() => document.querySelector(`label[for="${document.activeElement.id}"]`).innerText.trim());
    observed.value_before = await field.inputValue();
    // Les champs d'image de l'en-tête sont juste au-dessus, avec leur bouton de fichier que le
    // navigateur de capture affiche en anglais : le champ monte assez haut pour les sortir du cadre.
    await bring(field, 200, 700);
    await park();

    // 3. Saisie du nom du service.
    await click(field, start(2) + 1.5);
    await page.keyboard.press('ControlOrMeta+A');
    await page.keyboard.type(SERVICE, { delay: 45 });
    mark('service_typed');
    observed.service_name = await field.inputValue();
    await park();
    await page.waitForFunction(() => /enregistrées dans ce navigateur/.test(document.querySelector('#save-state').textContent));

    // 4. Nouvelle copie : plus rien à signaler, l'atelier annonce la copie en haut de page.
    await at(start(3) - 1.7);
    await bring(copy, 330, 1400);
    await click(copy, start(3) + 1.0, 'copy_clicked_again');
    await page.waitForFunction(() => document.querySelector('#notice').textContent.startsWith('Courriel copié'));
    mark('copied');
    observed.copied_notice = (await notice.innerText()).trim();
    observed.dialog_open_after_copy = await dialog.isVisible();
    observed.copy_error = (await page.locator('#error').innerText()).trim();
    observed.clipboard_types = await page.evaluate(async () => (await navigator.clipboard.read())[0].types);
    await bring(notice, 300, 900);
    await park();

    // 5. Dans la messagerie (dit, non filmé) : l'objet à recopier est montré dans l'atelier.
    await at(start(4) + 3.2);
    await bring(subject, 330, 1200);
    await at(start(4) + 5.0 - GLIDE);
    await glide(await corner(subject), GLIDE * 1000);
    mark('subject_shown');
    observed.subject_value = await subject.inputValue();

    await at(FICHE.film.duration_s - 0.4);
    return { observed };
  },
});
