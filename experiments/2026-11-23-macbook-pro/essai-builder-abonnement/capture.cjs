// Capture de l'atelier portable de courriels : le lien de désabonnement (adresse https ou mailto),
// puis le composant « Gestion des abonnements », ses liens supplémentaires ajoutés et retirés.
// Navigateur, pointeur, horloge, journal et conversion viennent de film-chain/capture_lib.cjs ;
// défilements, visées et clics de essai-builder-commun/gestes.cjs.
//
// Un préparatif est fait par le script avant la première phrase : l'import de lettre-preparee.json.
// « Ajouter un composant » est ouvert entre deux phrases. Le catalogue reste ouvert ensuite : les
// champs du bloc ajouté sont sous lui.
// Agrandissement 1,5 : zone montrée x 320 à 1600, y 0 à 720, sous-titres au-delà de y 570 environ.
const fs = require('fs');
const path = require('path');
const { record } = require('../film-chain/capture_lib.cjs');
const gestes = require('../essai-builder-commun/gestes.cjs');

const FICHE = JSON.parse(fs.readFileSync(path.join(__dirname, 'provenance-manifest.json'), 'utf8'));
const MAILTO = 'mailto:desabonnement@service.example';
const COMPONENT = 'Gestion des abonnements';

record({
  filmDir: __dirname,
  url: 'file://' + path.join(__dirname, FICHE.source.ref),
  durationS: FICHE.film.duration_s,
  mediaRef: FICHE.capture.media_ref,
  eventsRef: FICHE.capture.events_ref,
  play: async (tools) => {
    const { page, at, mark, appear } = tools;
    const { bring, hover, click, retype, parkNow } = gestes(tools, { park: { x: 1530, y: 60 } });
    const observed = {};
    const start = (i) => FICHE.scenes[i].narration.start_s;
    if (FICHE.scenes.length !== 5) throw new Error('cinq scènes attendues dans la fiche');
    const items = page.locator('#block-list > li');
    const entry = (i) => items.nth(i).locator('button, a, [role=button]').last();
    const name = async (i) => (await entry(i).innerText()).split('\n')[0];
    const editor = page.locator('#block-editor');
    const saved = () => page.waitForFunction(() => /enregistrées dans ce navigateur/.test(document.querySelector('#save-state').textContent));
    const noticed = (text) => page.waitForFunction((t) => document.querySelector('#notice').textContent.includes(t), text);
    const notice = async () => (await page.locator('#notice').innerText()).trim();
    const fieldError = () => page.evaluate(() => [...document.querySelectorAll('#block-editor [id^="error-field-"]')].filter((e) => e.getClientRects().length).map((e) => e.innerText.trim()).join(' | '));
    const lastHref = () => page.frameLocator('#preview').locator('a').last().getAttribute('href');

    await page.waitForFunction(() => window.MailBuilder?.ready);
    await page.locator('#project-input').setInputFiles(path.join(__dirname, 'lettre-preparee.json'));
    await appear('#editor-page');
    mark('prepared_letter_open');

    // 1. Le bloc « Lien de désabonnement » et ses trois champs.
    const phrase = editor.getByLabel('Phrase précédant le lien de désabonnement');
    const address = editor.getByLabel('Adresse HTTPS ou mailto de désabonnement (obligatoire)');
    const text = editor.getByLabel('Texte du lien de désabonnement - Intitulé du lien (obligatoire)');
    await at(0.3);
    await bring(entry(7), 330, 800);
    await click(entry(7), start(0) + 2.4, 'unsubscribe_clicked');
    await appear('#block-editor [data-show-in-preview]');
    await page.waitForTimeout(350);
    await bring(phrase, 150, 800);
    await hover(phrase, start(0) + 5.2);
    await hover(address, start(0) + 6.3);
    await hover(text, start(0) + 7.4);
    mark('fields_shown');
    observed.selected_block = await name(7);
    observed.address_at_start = await address.inputValue();

    // 2. Une adresse de messagerie précédée de mailto : acceptée.
    await click(address, start(1) + 0.7);
    await retype(MAILTO, 45);
    mark('address_typed');
    await page.keyboard.press('Tab');
    await saved();
    for (let i = 0; i < 50 && (await lastHref()) !== MAILTO; i++) await page.waitForTimeout(100);
    mark('address_accepted');
    observed.unsubscribe_href = await lastHref();
    observed.address_error = await fieldError();
    await parkNow();

    // 3. « Ajouter un composant » : recherche, choix, ajout.
    const summary = page.locator('summary', { hasText: 'Ajouter un composant' });
    const search = page.locator('#catalogue-search');
    const add = page.locator('#catalogue-add');
    const option = page.locator('#catalogue option').filter({ hasText: new RegExp(`^${COMPONENT}$`) });
    await at(start(2) - 3.6);
    await bring(summary, 300, 700);
    await click(summary, start(2) - 2.2, 'catalogue_opened');
    await appear('#catalogue-search');
    await bring(search, 60, 500);
    await click(search, start(2) + 0.4);
    await retype('abonnements', 60);
    mark('search_typed');
    await page.waitForTimeout(250);
    await click(option, start(2) + 2.5, 'component_chosen');
    await page.waitForFunction((n) => document.querySelector('#catalogue-add-help').textContent.replace(/ /g, ' ').includes(`Composant choisi : « ${n} »`), COMPONENT);
    if ((await add.boundingBox()).y > 500) await bring(add, 420, 400);
    await click(add, start(2) + 4.3, 'add_clicked');
    await noticed('ajouté en position 9');
    mark('block_added');
    observed.add_notice = await notice();
    observed.added_block = await name(8);
    await parkNow();

    // 4. « Ajouter un lien », deux fois : le bouton n'en accepte pas un troisième.
    const addLink = editor.getByRole('button', { name: 'Ajouter un lien' });
    await appear('#block-editor [data-show-in-preview]');
    await at(start(3) - 1.8);
    await bring(addLink, 300, 900);
    await click(addLink, start(3) + 2.6);
    await noticed('Lien supplémentaire 1 ajouté');
    mark('first_link_added');
    await page.waitForTimeout(200);
    await bring(addLink, 480, 600);
    await click(addLink, start(3) + 5.4);
    await noticed('Lien supplémentaire 2 ajouté');
    mark('second_link_added');
    observed.second_link_notice = await notice();
    observed.extra_link_fields = await editor.getByLabel('Lien HTTPS ou mailto (obligatoire)').count();
    observed.two_links_then_no_more = observed.extra_link_fields === 2 && (await addLink.isDisabled());
    await parkNow();

    // 5. « Retirer le lien 2 ».
    const remove = editor.getByRole('button', { name: 'Retirer le lien 2' });
    await at(start(4) - 1.7);
    await bring(remove, 330, 800);
    await click(remove, start(4) + 1.7, 'remove_clicked');
    await noticed('Lien supplémentaire 2 retiré');
    // Après le retrait, l'atelier ramène la vue en haut du bloc : on revient aux liens restants.
    await page.waitForTimeout(200);
    await bring(addLink, 430, 500);
    mark('link_removed');
    observed.remove_notice = await notice();
    observed.extra_link_fields_after = await editor.getByLabel('Lien HTTPS ou mailto (obligatoire)').count();
    await parkNow();

    await at(FICHE.film.duration_s - 0.4);
    return { observed };
  },
});
