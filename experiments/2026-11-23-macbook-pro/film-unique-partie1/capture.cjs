// Film unique, partie 1 : chapitres 1 à 4 (scènes 1 à 23 du storyboard), d'un seul tenant.
// Navigateur, pointeur, horloge, journal et conversion : film-chain/capture_lib.cjs.
// Gestes communs : essai-builder-commun/film-unique-gestes.cjs (agrandissement 1,5).
// L'atelier filmé est la copie de la version web (atelier/), servie en local : FF_WEB_URL.
const fs = require('fs');
const path = require('path');
const { record } = require('../film-chain/capture_lib.cjs');
const { gestes } = require('../essai-builder-commun/film-unique-gestes.cjs');

const FICHE = JSON.parse(fs.readFileSync(path.join(__dirname, 'provenance-manifest.json'), 'utf8'));
const URL = process.env.FF_WEB_URL;
if (!URL) throw new Error('FF_WEB_URL attendue : adresse locale de atelier/index.html');
const SP = 'https://www.service-public.gouv.fr/';
const ABO = SP + 'actualites/lettresp/abonnement';
const D = 'Service de démonstration (fictif)';
const NOM = 'Fermeture de l’accueil';
const T = 'Fermeture exceptionnelle de l’accueil le vendredi 11 décembre';

record({
  filmDir: __dirname,
  url: URL,
  durationS: FICHE.film.duration_s,
  mediaRef: FICHE.capture.media_ref,
  eventsRef: FICHE.capture.events_ref,
  play: async ({ page, at, glide, clickHere, mark, appear }) => {
    const observed = {};
    const frame = {};
    const S = (i) => FICHE.scenes[i - 1].narration.start_s;
    if (FICHE.scenes.length !== 23) throw new Error('23 scènes attendues dans la fiche');
    await page.context().grantPermissions(['clipboard-read', 'clipboard-write'], { origin: new globalThis.URL(URL).origin });
    const g = gestes({ page, at, glide, clickHere, mark, zoom: FICHE.film.capture_zoom });
    const { v, field, btn, block, bring, point, click, typeInto, park, inFrame, carton, apercu, href } = g;
    await page.waitForFunction(() => window.MailBuilder?.ready);

    // Chapitre 1. 1 : l'accueil. 2 : « Version web · disponible hors connexion ».
    const heading = v(page.getByRole('heading', { name: 'Mes newsletters' }));
    await point(heading, S(1) + 1.2, 'home_ready');
    observed.home_heading = (await heading.innerText()).trim();
    await page.waitForFunction(() => document.body.innerText.includes('Version web · disponible hors connexion'));
    const offline = v(page.getByText('Version web · disponible hors connexion'));
    await point(offline, S(2) + 1.5, 'offline_pointed');
    observed.offline_label_visible = await offline.isVisible();
    frame.offline = await inFrame(offline);
    await park();

    // 3 : la caméra descend jusqu'à l'étape « Installer l'atelier (facultatif) », puis remonte.
    const install = v(page.getByRole('heading', { name: 'Installer l’atelier (facultatif)' }));
    await at(S(3) + 0.3);
    await bring(install, 140, 1500);
    mark('install_shown');
    observed.install_step_visible = await install.isVisible();
    frame.install = await inFrame(install);
    await at(S(3) + 8.2);
    await bring(v(page.getByText('Exemples', { exact: true })), 110, 1200);

    // Chapitre 2.
    frame.carton_ch2 = await carton('Créer sa newsletter à partir d’un exemple', S(3) + 10.1, S(4) - 0.3);
    const examples = v(page.getByText('Exemples', { exact: true }));
    const starter = v(page.getByText('Point de départ', { exact: true }));
    const cards = page.locator('[data-example]');
    await point(examples, S(4) + 1.4, 'examples_pointed');
    const yE = (await examples.boundingBox()).y + await page.evaluate(() => window.scrollY);
    await at(S(4) + 3.0);
    await bring(starter, 200, 1400);
    mark('starter_shown');
    const yS = (await starter.boundingBox()).y + await page.evaluate(() => window.scrollY);
    observed.examples_above_starter = yE < yS;
    await park();
    await at(S(5) + 0.3);
    await bring(v(cards), 110, 1300);
    mark('cards_shown');
    observed.visible_example_cards = await cards.filter({ visible: true }).count();
    await click(btn('Prévisualiser l’exemple « Information de service »'), S(6) + 0.6, 'preview_opened');
    await appear('#example-dialog[open]');
    observed.preview_dialog_title = (await page.locator('#example-dialog').innerText()).split('\n')[0].trim();
    await click(v(page.locator('#example-dialog').getByRole('button', { name: 'Fermer' })), S(6) + 3.6);
    await page.waitForFunction(() => !document.querySelector('#example-dialog').open);
    mark('preview_closed');
    await park();
    await click(btn('Créer à partir de cet exemple « Information de service »'), S(7) + 1.0, 'create_clicked');
    await appear('#editor-page');
    mark('editor_visible');
    observed.block_count = await page.locator('[data-select]').count();
    await park();
    const listTitle = v(page.getByText('Composants du courriel'));
    await at(S(8) - 1.6);
    await bring(listTitle, 110, 1200);
    await point(listTitle, S(8) + 0.8, 'list_pointed');
    const list = await page.locator('#block-list').boundingBox();
    const pv = await page.locator('#preview').boundingBox();
    await at(S(8) + 4.2 - 0.7);
    await glide({ x: Math.round(Math.min(pv.x + 260, 1540)), y: Math.round(Math.min(Math.max(pv.y + 200, 140), 520)) }, 600);
    await at(S(8) + 4.2);
    mark('preview_pointed');
    observed.preview_right_of_list = pv.x >= list.x + list.width;

    // Chapitre 3.
    const name = field('Nom de la newsletter (obligatoire)');
    const subject = field('Objet du courriel');
    frame.carton_ch3 = await carton('Mettre ses propres textes et liens', S(8) + 8.9, S(9) - 0.3);
    await bring(name, 200, 10);
    await click(name, S(9) + 0.6);
    await typeInto(name, NOM, 40);
    mark('name_typed');
    await click(subject, S(9) + 3.2);
    await typeInto(subject, T, 28);
    mark('subject_typed');
    observed.name_and_subject = `${await name.inputValue()} | ${await subject.inputValue()}`;
    await park();

    await at(S(10) - 1.4);
    await bring(block('1. En-tête Marianne'), 230, 1000);
    await click(block('1. En-tête Marianne'), S(10) + 0.6, 'header_clicked');
    const service = field('Nom du service');
    await service.waitFor();
    mark('fields_visible');
    observed.service_field_visible = await service.isVisible();
    await at(S(11) - 1.2);
    await bring(service, 250, 900);
    await click(service, S(11) + 0.6);
    await typeInto(service, D, 35);
    mark('service_typed');
    await page.waitForTimeout(1500);
    observed.preview_has_service = (await apercu()).includes(D);
    mark('preview_updated');
    await park();

    const show = btn('Voir ce bloc dans l’aperçu');
    await at(S(12) - 1.2);
    await bring(show, 300, 800);
    await click(show, S(12) + 0.4, 'show_clicked');
    const back = v(page.getByRole('button', { name: /Revenir au champ/ }));
    await back.waitFor();
    await page.waitForTimeout(400);
    observed.back_label = (await back.innerText()).replace(/\s+/g, ' ').trim();
    await click(back, S(12) + 3.2, 'back_clicked');
    await page.waitForTimeout(300);
    observed.back_focus_label = await page.evaluate(() => document.querySelector(`label[for="${document.activeElement.id}"]`)?.textContent.trim());
    await park();

    await at(S(13) - 1.2);
    await bring(block('2. Titre principal'), 230, 900);
    await click(block('2. Titre principal'), S(13) + 0.3, 'title_block_clicked');
    const title = field('Titre principal');
    await title.waitFor();
    await bring(title, 250, 500);
    await click(title);
    await typeInto(title, T, 22);
    mark('title_typed');
    await page.waitForTimeout(1200);
    observed.preview_has_title = (await apercu()).includes(T);
    await park();

    await at(S(14) - 1.2);
    await bring(block('5. Bouton primaire'), 230, 900);
    await click(block('5. Bouton primaire'), S(14) + 0.3, 'button_block_clicked');
    const url = field('Adresse HTTPS du bouton (obligatoire)');
    await url.waitFor();
    await bring(url, 250, 500);
    await click(url);
    await typeInto(url, SP, 30);
    const label = field('Texte du bouton - Intitulé du lien (obligatoire)');
    await click(label, S(14) + 4.2);
    await typeInto(label, 'Faire vos démarches en ligne', 30);
    mark('button_typed');
    await page.waitForTimeout(1200);
    observed.button_href = await href('Faire vos démarches en ligne');
    await park();

    // 15 : accéléré, les textes du chapô, du signataire et du paragraphe sont posés d'un coup.
    await at(S(15) + 0.2);
    const fillAt = async (prefix, pairs) => { await block(prefix).click(); for (const [l, val] of pairs) await field(l).fill(val); };
    await fillAt('3. Chapô signé', [['Chapô', 'En raison de travaux, l’accueil du public sera fermé toute la journée du vendredi 11 décembre. Vos démarches en ligne restent disponibles.'], ['Prénom et nom du signataire', 'Camille Martin (personne fictive)'], ['Fonction du signataire', 'Responsable de l’accueil, ' + D]]);
    await fillAt('4. Paragraphe', [['Texte du paragraphe', 'Pendant cette fermeture, vous pouvez faire vos démarches en ligne.\n\nL’accueil rouvrira le lundi 14 décembre aux horaires habituels.']]);
    mark('texts_filled');
    await page.waitForTimeout(1200);
    const a15 = await apercu();
    observed.preview_has_texts = a15.includes('lundi 14 décembre') && a15.includes('Camille Martin');
    await bring(page.locator('#preview'), 60, 1200);
    await page.mouse.wheel(0, 500);
    await page.waitForTimeout(600);

    // 16 : le pied de page, à vitesse normale : chaque champ est cliqué, puis saisi au clavier.
    await at(S(16) - 2.2);
    await bring(block('6. Pied de page Marianne'), 230, 700);
    await click(block('6. Pied de page Marianne'), S(16) - 0.9, 'footer_clicked');
    const mention = field('Mention d’abonnement');
    await mention.waitFor();
    await bring(mention, 160, 500);
    const quick = async (loc, text) => { await glide(await (async () => { const b = await loc.boundingBox(); return { x: Math.round(b.x + Math.min(b.width - 18, 260)), y: Math.round(b.y + b.height - 10) }; })(), 300); await clickHere(80); await typeInto(loc, text, 6); };
    await quick(mention, 'Vous recevez ce message car vous êtes abonné à la liste d’information des usagers du ' + D + '.');
    await quick(field('Adresse HTTPS ou mailto de la politique de données personnelles (obligatoire)'), SP + 'P10001');
    await quick(field('Texte du lien vers la politique de données personnelles - Intitulé du lien (obligatoire)'), 'Lire notre politique de données personnelles');
    const name6 = field('Nom du service');
    if (!(await inFrame(name6))) await bring(name6, 420, 400);
    await quick(name6, D);
    mark('footer_typed');
    await page.waitForTimeout(1000);
    observed.policy_href = await href('Lire notre politique de données personnelles');
    const bottom = page.frameLocator('#preview').getByText('Si vous ne souhaitez plus recevoir ces messages', { exact: false }).first();
    await bring(bottom, 330, 900);
    mark('preview_scrolled');
    frame.unsubscribe_line = await inFrame(bottom);

    // Chapitre 4.
    const copy = btn('Copier le courriel');
    frame.carton_ch4 = await carton('Laisser l’atelier relire avec vous', S(17) - 4.2, S(17) - 0.3);
    await bring(copy, 200, 10);
    await click(copy, S(17) + 0.6, 'copy_clicked');
    await page.waitForFunction(() => document.querySelector('#check-dialog').open);
    mark('check_shown');
    const items = (await page.locator('#check-list li').allInnerTexts()).map((t) => t.replace(/\s+/g, ' ').replace(/ Aller au bloc \d+$/, '').trim());
    observed.check_item = items.length === 1 ? items[0] : items.join(' | ');
    frame.check_item = await inFrame(v(page.locator('#check-list li')));
    const dlg = page.locator('#check-dialog');
    await point(v(dlg.getByRole('button', { name: 'Annuler', exact: true })), S(18) + 0.6, 'cancel_pointed');
    const anyway = v(dlg.getByRole('button', { name: 'Copier quand même', exact: true }));
    await point(anyway, S(18) + 3.0, 'anyway_pointed');
    observed.both_buttons_visible = (await v(dlg.getByRole('button', { name: 'Annuler', exact: true })).isVisible()) && (await anyway.isVisible());
    await click(btn('Aller au bloc 7'), S(19) + 0.5);
    await page.waitForTimeout(400);
    mark('goto_clicked');
    observed.focused_label = await page.evaluate(() => document.querySelector(`label[for="${document.activeElement.id}"]`)?.textContent.trim());
    const focused = page.locator(':focus');
    frame.goto_field = await inFrame(focused);
    if (!frame.goto_field) await bring(focused, 250, 600);
    await park();

    await at(S(20) + 0.4);
    await glide(await (async () => { const b = await focused.boundingBox(); return { x: Math.round(b.x + Math.min(b.width - 18, 260)), y: Math.round(b.y + b.height - 10) }; })(), 500);
    await typeInto(focused, ABO, 18);
    const unsubLabel = field('Texte du lien de désabonnement - Intitulé du lien (obligatoire)');
    await click(unsubLabel, S(20) + 3.6);
    await typeInto(unsubLabel, 'gérez votre abonnement.', 30);
    mark('unsub_typed');
    await page.waitForTimeout(1200);
    observed.unsub_href = await href('gérez votre abonnement.');
    await park();

    await page.evaluate(() => { document.querySelector('#notice').textContent = ''; });
    await at(S(21) - 1.2);
    await bring(copy, 200, 900);
    await click(copy, S(21) + 0.4, 'copy_again_clicked');
    await page.waitForFunction(() => document.querySelector('#notice').textContent.includes('Courriel copié') || document.querySelector('#check-dialog').open);
    observed.check_dialog_open = await page.evaluate(() => document.querySelector('#check-dialog').open);
    if (observed.check_dialog_open) throw new Error('scène 21 : la vérification signale encore un point : ' + (await page.locator('#check-list').innerText()).slice(0, 200));
    const notice = page.locator('#notice');
    await bring(notice, 120, 900);
    mark('copied_notice');
    observed.copy_notice_start = (await notice.innerText()).trim().slice(0, 'Courriel copié en HTML et texte.'.length);
    frame.copy_notice = await inFrame(notice);

    const dl = btn('Télécharger le HTML');
    await at(S(22) - 1.0);
    await bring(dl, 200, 900);
    const waiting = page.waitForEvent('download', { timeout: 9000 }).catch(async (e) => {
      const why = { dialogs: await page.evaluate(() => [...document.querySelectorAll('dialog')].filter((d) => d.open).map((d) => d.id + ':' + d.innerText.slice(0, 200))), box: await dl.boundingBox(), notice: (await page.locator('#notice').innerText()).slice(0, 200) };
      if (process.env.FF_DEBUG_SHOT) await page.screenshot({ path: process.env.FF_DEBUG_SHOT });
      throw new Error('téléchargement absent : ' + JSON.stringify(why));
    });
    const [download] = await Promise.all([waiting, click(dl, S(22) + 0.6, 'html_clicked')]);
    mark('html_downloaded');
    observed.html_is_html = download.suggestedFilename().endsWith('.html');
    observed.html_name = download.suggestedFilename().replace(/\d{4}-\d{2}-\d{2}/, 'AAAA-MM-JJ');
    await park();

    observed.carton_text = await carton('Entre la copie et le collage, ne copiez rien d’autre', S(23) + 0.1, FICHE.film.duration_s - 0.5, 'carton_shown');
    observed.in_frame = frame;
    return { observed };
  },
});
