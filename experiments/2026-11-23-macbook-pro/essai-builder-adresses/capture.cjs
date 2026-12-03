// Capture de l'atelier portable de courriels : la règle des adresses de lien, l'erreur affichée,
// la copie bloquée, « Annuler les champs invalides », et l'exception mailto des pieds de page.
// Navigateur, pointeur, horloge, journal et conversion viennent de film-chain/capture_lib.cjs ;
// défilements, visées et clics de essai-builder-commun/gestes.cjs.
//
// Un préparatif est fait par le script avant la première phrase : l'import de lettre-preparee.json.
// Le champ est quitté par la touche Tab, vraie frappe clavier. Une seule cause de refus est montrée :
// une adresse en http au lieu de https.
// Agrandissement 1,5 : zone montrée x 320 à 1600, y 0 à 720, sous-titres au-delà de y 570 environ.
const fs = require('fs');
const path = require('path');
const { record } = require('../film-chain/capture_lib.cjs');
const gestes = require('../essai-builder-commun/gestes.cjs');

const FICHE = JSON.parse(fs.readFileSync(path.join(__dirname, 'provenance-manifest.json'), 'utf8'));
const BAD = 'http://www.service-public.fr/';
const MAILTO = 'mailto:lettre@service.exemple.invalid?subject=Désabonnement';

record({
  filmDir: __dirname,
  url: 'file://' + path.join(__dirname, FICHE.source.ref),
  durationS: FICHE.film.duration_s,
  mediaRef: FICHE.capture.media_ref,
  eventsRef: FICHE.capture.events_ref,
  play: async (tools) => {
    const { page, at, mark, appear } = tools;
    const { bring, click, retype, parkNow } = gestes(tools, { park: { x: 1530, y: 60 } });
    const observed = {};
    const start = (i) => FICHE.scenes[i].narration.start_s;
    if (FICHE.scenes.length !== 5) throw new Error('cinq scènes attendues dans la fiche');
    await page.waitForFunction(() => window.MailBuilder?.ready);
    await page.locator('#project-input').setInputFiles(path.join(__dirname, 'lettre-preparee.json'));
    await appear('#editor-page');
    mark('prepared_letter_open');

    const items = page.locator('#block-list > li');
    const entry = (i) => items.nth(i).locator('button, a, [role=button]').last();
    const editor = page.locator('#block-editor');
    const address = editor.getByLabel('Adresse HTTPS de l’article (obligatoire)');
    const fieldError = () => page.evaluate(() => [...document.querySelectorAll('#block-editor [id^="error-field-"]')].filter((e) => e.getClientRects().length).map((e) => e.innerText.trim()).join(' | '));
    const copy = page.getByRole('button', { name: 'Copier le courriel' });
    const previewLinks = () => page.frameLocator('#preview').locator('a').evaluateAll((links) => links.map((a) => a.getAttribute('href')));
    observed.address_before = '';

    // 1. L'adresse d'un article, saisie en http.
    await at(start(0) + 0.3);
    await bring(entry(3), 330, 1300);
    await click(entry(3), start(0) + 2.4, 'block_clicked');
    await appear('#block-editor [data-show-in-preview]');
    await page.waitForTimeout(400);
    await bring(address, 250, 800);
    observed.address_before = await address.inputValue();
    await click(address, start(0) + 5.8);
    await retype(BAD, 35);
    mark('bad_address_typed');
    observed.typed_address = await address.inputValue();
    await parkNow();

    // 2. En quittant le champ : l'erreur ; l'aperçu garde l'adresse valide.
    await at(start(1) + 1.0);
    await page.keyboard.press('Tab');
    mark('field_left');
    await appear('#block-editor [id^="error-field-"]');
    mark('error_shown');
    observed.field_error = await fieldError();
    observed.error_names_https = observed.field_error.includes('seul HTTPS est accepté');
    observed.preview_keeps_valid_address = (await previewLinks()).includes(observed.address_before) && !(await previewLinks()).includes(BAD);

    // 3. « Copier le courriel » : refusé, l'atelier ramène au champ.
    await at(start(2) - 1.6);
    await bring(copy, 330, 900);
    await click(copy, start(2) + 1.0, 'copy_clicked');
    await page.waitForFunction(() => document.querySelector('#error').textContent.trim().length > 0);
    mark('copy_refused');
    observed.copy_error = (await page.locator('#error').innerText()).trim();
    observed.focus_after_refusal = await page.evaluate(() => (document.querySelector(`label[for="${document.activeElement.id}"]`)?.innerText || '').trim());
    observed.copy_blocked = !(await page.locator('#check-dialog').isVisible())
      && observed.focus_after_refusal === 'Adresse HTTPS de l’article (obligatoire)'
      && !(await page.locator('#notice').innerText()).startsWith('Courriel copié');
    await parkNow();
    await page.waitForTimeout(300);
    await bring(address, 250, 700);

    // 4. « Annuler les champs invalides » : la dernière valeur valide revient.
    const cancel = editor.getByRole('button', { name: 'Annuler les champs invalides' });
    await at(start(3) + 0.8);
    await bring(cancel, 400, 900);
    await click(cancel, start(3) + 3.6, 'cancel_clicked');
    await page.waitForFunction(() => document.querySelector('#notice').textContent.includes('Champs invalides annulés'));
    await page.waitForTimeout(250);
    await bring(address, 250, 700);
    mark('address_restored');
    observed.restored_address = await address.inputValue();
    observed.error_after_cancel = await fieldError();
    await parkNow();

    // 5. Dans un pied de page, mailto est accepté.
    const unsubscribe = editor.getByLabel('Adresse HTTPS ou mailto de désabonnement (obligatoire)');
    await at(start(4) - 1.7);
    await bring(entry(7), 330, 1000);
    await click(entry(7), start(4) + 0.8, 'footer_clicked');
    await appear('#block-editor [data-show-in-preview]');
    await page.waitForTimeout(350);
    await bring(unsubscribe, 250, 600);
    await click(unsubscribe, start(4) + 2.8);
    await retype(MAILTO, 22);
    mark('mailto_typed');
    await at(start(4) + 4.9);
    await page.keyboard.press('Tab');
    await page.waitForTimeout(450);
    mark('mailto_accepted');
    observed.mailto_value = await unsubscribe.inputValue();
    observed.mailto_error = await fieldError();
    observed.mailto_kept_without_error = observed.mailto_value === MAILTO && observed.mailto_error === '';
    await parkNow();

    await at(FICHE.film.duration_s - 0.4);
    return { observed };
  },
});
