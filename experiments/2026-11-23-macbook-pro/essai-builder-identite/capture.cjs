// Capture de l'atelier portable de courriels : enregistrer une identité de service, puis l'appliquer
// à une autre newsletter.
// Navigateur, pointeur, horloge, journal et conversion viennent de film-chain/capture_lib.cjs ;
// défilements, visées et clics de essai-builder-commun/gestes.cjs.
//
// Trois préparatifs sont faits par le script avant la première phrase, sans geste du pointeur :
// la création d'une newsletter depuis l'exemple « Invitation », l'import de lettre-preparee.json,
// et la saisie du nom du service dans l'en-tête de cette lettre (elle porte déjà son pied de page).
// Un geste n'est pas celui d'un utilisateur : le choix dans « Identités enregistrées », liste
// déroulante native que le navigateur de capture n'affiche pas ; le script y pose la valeur.
// La confirmation est cliquée entre deux phrases, quand aucun sous-titre ne couvre son bouton.
// Agrandissement 1,25 : zone montrée x 192 à 1728, y 0 à 864, sous-titres au-delà de y 700 environ.
const fs = require('fs');
const path = require('path');
const { record } = require('../film-chain/capture_lib.cjs');
const gestes = require('../essai-builder-commun/gestes.cjs');

const FICHE = JSON.parse(fs.readFileSync(path.join(__dirname, 'provenance-manifest.json'), 'utf8'));
const SERVICE = 'Direction des partenariats';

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
    const saved = () => page.waitForFunction(() => /enregistrées dans ce navigateur/.test(document.querySelector('#save-state').textContent));
    const noticed = (text) => page.waitForFunction((t) => document.querySelector('#notice').textContent.includes(t), text);
    const firstBlock = page.locator('#block-list > li').first();
    const header = async () => (await firstBlock.innerText()).split('\n').map((t) => t.trim()).filter(Boolean).pop();
    const summary = page.locator('summary', { hasText: 'Identités de service' });
    const name = page.locator('#identity-name');
    const list = page.locator('#identities');

    await page.waitForFunction(() => window.MailBuilder?.ready);
    await page.getByRole('button', { name: 'Créer à partir de cet exemple « Invitation »' }).click();
    await appear('#editor-page');
    await page.locator('#project-input').setInputFiles(path.join(__dirname, 'lettre-preparee.json'));
    await page.waitForFunction(() => document.querySelector('#document-name').value.startsWith('Lettre du service'));
    await firstBlock.locator('button, a, [role=button]').last().click();
    await page.locator('#block-editor').getByLabel('Nom du service', { exact: true }).fill(SERVICE);
    await saved();
    await bring(summary, 320, 300);
    mark('two_letters_prepared');
    observed.header_of_letter = await header();

    // 1. « Identités de service », dans « Modèles et identité ».
    await click(summary, start(0) + 4.4, 'identities_opened');
    await appear('#identity-name');
    observed.identity_field_visible = await name.isVisible();
    await parkNow();

    // 2. Un nom, puis « Enregistrer l'identité ».
    await click(name, start(1) - 0.5);
    await retype(SERVICE, 34);
    mark('identity_named');
    await click(page.locator('[data-action="save-identity"]'), start(1) + 2.7);
    await noticed('enregistrée dans ce navigateur');
    mark('identity_saved');
    observed.identity_notice = (await page.locator('#notice').innerText()).trim();
    observed.identities_saved = (await list.locator('option').count()) - 1;
    await parkNow();

    // 3. Une autre newsletter, ouverte depuis l'accueil : son en-tête dit encore « Votre service ».
    const back = page.getByRole('button', { name: 'Retour à Mes newsletters' });
    await click(back, start(2) + 0.6, 'back_clicked');
    await appear('#home-title');
    await page.waitForTimeout(350);
    const other = page.getByRole('button', { name: 'Ouvrir Invitation', exact: true });
    await bring(other, 330, 500);
    await click(other, start(2) + 2.8, 'other_opened');
    await appear('#editor-page');
    await page.waitForTimeout(350);
    await bring(firstBlock, 420, 700);
    await hover(firstBlock, start(2) + 5.0);
    mark('old_header_shown');
    observed.open_letter = await page.locator('#document-name').inputValue();
    observed.header_before = await header();
    observed.body_before = (await page.locator('#block-list > li').nth(1).innerText()).replace(/\s+/g, ' ').trim();

    // 4. « Identités enregistrées », puis « Appliquer » : l'atelier demande confirmation.
    await at(start(3) - 1.6);
    if (!(await list.isVisible())) await summary.click();
    await bring(list, 380, 900);
    await hover(list, start(3) + 1.7);
    await at(start(3) + 2.3);
    await list.selectOption({ label: SERVICE });
    mark('identity_chosen');
    await click(page.locator('[data-action="use-identity"]'), start(3) + 3.8, 'apply_clicked');
    await appear('#identity-dialog[open]');
    mark('confirmation_shown');
    observed.confirmation_open = await page.locator('#identity-dialog').isVisible();
    observed.confirmation_text = (await page.locator('#identity-dialog').innerText()).replace(/\s+/g, ' ').trim();
    await parkNow();

    // 5. Confirmation, entre deux phrases ; puis l'en-tête remplacé.
    await click(page.locator('#identity-dialog button').last(), start(4) - 0.9, 'confirm_clicked');
    await noticed('appliquée');
    mark('applied');
    observed.applied_notice = (await page.locator('#notice').innerText()).trim();
    await parkNow();
    await bring(firstBlock, 420, 800);
    await hover(firstBlock, start(4) + 3.0);
    mark('new_header_shown');
    observed.header_after = await header();
    observed.body_kept = (await page.locator('#block-list > li').nth(1).innerText()).replace(/\s+/g, ' ').trim() === observed.body_before;

    await at(FICHE.film.duration_s - 0.4);
    return { observed };
  },
});
