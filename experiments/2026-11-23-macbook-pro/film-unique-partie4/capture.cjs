// Film unique, partie 4 : chapitres 7 à 9 (scènes 48 à 83 du storyboard), d'un seul tenant.
// État de départ : FF_CAPTURE_STATE (newsletter de la partie 1), préparé hors film.
// L'atelier filmé est la copie atelier/ servie en local : FF_WEB_URL.
const fs = require('fs');
const path = require('path');
const { record } = require('../film-chain/capture_lib.cjs');
const { gestes } = require('../essai-builder-commun/film-unique-gestes.cjs');

const FICHE = JSON.parse(fs.readFileSync(path.join(__dirname, 'provenance-manifest.json'), 'utf8'));
const URL = process.env.FF_WEB_URL;
if (!URL || !process.env.FF_CAPTURE_STATE) throw new Error('FF_WEB_URL et FF_CAPTURE_STATE attendues');
const SP = 'https://www.service-public.gouv.fr/';
const ABO = SP + 'actualites/lettresp/abonnement';
const ACTU = SP + 'particuliers/actualites';
const P = 'Service des partenariats (fictif)';
const LP = 'Lettre aux partenaires';
const NOM = 'Fermeture de l’accueil';

record({
  filmDir: __dirname,
  url: URL,
  durationS: FICHE.film.duration_s,
  mediaRef: FICHE.capture.media_ref,
  eventsRef: FICHE.capture.events_ref,
  play: async ({ page, at, glide, clickHere, mark, appear }) => {
    const observed = {};
    const frame = {};
    const S = (n) => FICHE.scenes[n - 48].narration.start_s;
    if (FICHE.scenes.length !== 36) throw new Error('36 scènes attendues dans la fiche');
    await page.context().grantPermissions(['clipboard-read', 'clipboard-write'], { origin: new globalThis.URL(URL).origin });
    const g = gestes({ page, at, glide, clickHere, mark, zoom: FICHE.film.capture_zoom });
    const { v, field, btn, block, bring, point, click, typeInto, park, inFrame, carton, apercu, href } = g;
    const labels = async () => (await page.locator('[data-select]').allInnerTexts()).map((t) => t.split('\n')[0].trim());
    const nth = (i) => page.locator('[data-select]').nth(i);
    const idx = async (name, k = 0) => (await labels()).map((l, i) => [l, i]).filter(([l]) => l.includes(name))[k][1];
    const hrefs = (text) => page.frameLocator('#preview').locator('a').filter({ hasText: text }).evaluateAll((l) => l.map((a) => a.getAttribute('href')));
    const notice = page.locator('#notice');
    const clearNotice = () => page.evaluate(() => { document.querySelector('#notice').textContent = ''; });
    const showNotice = async (startsWith) => {
      await page.waitForFunction((t) => document.querySelector('#notice').textContent.trim().startsWith(t), startsWith);
      await bring(notice, 120, 700);
      return { text: (await notice.innerText()).trim(), inFrame: await inFrame(notice) };
    };
    const sum = async (txt, atS) => { const s = v(page.locator('summary', { hasText: txt })); if (!(await s.evaluate((e) => e.parentElement.open))) await click(s, atS); };
    const selectNative = async (locator, option, atS, name) => { await point(locator, atS); await locator.selectOption(option); if (name) mark(name); };
    const dlg = page.locator('#check-dialog');
    const copy = btn('Copier le courriel');
    await page.waitForFunction(() => window.MailBuilder?.ready);

    // Chapitre 7. 48 : « Point de départ » sur « Lettre d'information », « Créer une newsletter ».
    const starter = v(page.locator('#starter'));
    await at(S(48) - 0.4);
    await bring(starter, 250, 900);
    await selectNative(starter, { label: 'Lettre d’information' }, S(48) + 1.2, 'starter_set');
    observed.plans = (await page.locator('#starter option').allInnerTexts()).join(' | ');
    await click(btn('Créer une newsletter'), S(48) + 3.0);
    await appear('#editor-page');
    mark('plan_created');
    observed.block_count = (await labels()).length;
    await park();

    // 49 : « Copier le courriel » signale les valeurs de démonstration ; « Annuler ».
    await at(S(49) - 1.0);
    await bring(copy, 200, 700);
    await click(copy, S(49) + 0.3, 'copy_clicked');
    await page.waitForFunction(() => document.querySelector('#check-dialog').open);
    mark('check_shown');
    const items = (await dlg.locator('#check-list li').allInnerTexts()).map((t) => t.replace(/\s+/g, ' ').replace(/ Aller au bloc \d+$/, '').trim());
    observed.check_count = items.length;
    observed.check_all_demo = items.every((t) => /démonstration|exemple|catalogue|inchangé/i.test(t));
    await click(v(dlg.getByRole('button', { name: 'Annuler', exact: true })), S(49) + 4.0, 'check_cancelled');
    await park();

    // 50 et 51 : retirer « 3. Section et accroche · lavande », puis annuler le retrait.
    await at(S(50) - 2.2);
    await bring(nth(2), 230, 700);
    await click(nth(2), S(50) - 1.2, 'section_clicked');
    if (!(await inFrame(btn('Retirer le bloc')))) await bring(btn('Retirer le bloc'), 420, 400);
    await click(btn('Retirer le bloc'), S(50) + 0.6, 'block_removed');
    observed.block_count_after_remove = (await labels()).length;
    const undoRemove = btn('Annuler le retrait du bloc « Section et accroche · lavande »', true);
    await click(undoRemove, S(51) + 0.6, 'undo_remove_clicked');
    observed.third_block = (await labels())[2];
    frame.undo_remove = true;
    await park();

    // 52 : « 4. Article sans image », puis « Ajouter un composant ».
    await at(S(52) - 1.0);
    await bring(nth(3), 230, 700);
    await click(nth(3), S(52) + 0.4, 'article_clicked');
    await sum('Ajouter un composant', S(52) + 3.0);
    const search = field('Rechercher dans le catalogue');
    await search.waitFor();
    mark('catalogue_opened');
    observed.search_visible = await search.isVisible();
    if (!(await inFrame(search))) await bring(search, 200, 600);
    frame.search = await inFrame(search);

    // 53 : « bouton » ; « Bouton primaire » posé dans « Composant et variante » ; son aperçu.
    await click(search, S(53) + 0.4);
    await typeInto(search, 'bouton', 90);
    mark('search_typed');
    observed.catalogue_count = (await page.locator('#catalogue-count').innerText()).trim();
    await selectNative(page.locator('#catalogue'), { label: 'Bouton primaire' }, S(53) + 2.6, 'component_set');
    await page.waitForTimeout(800);
    observed.catalogue_preview = (await page.frameLocator('#catalogue-preview').locator('body').innerText()).trim().slice(0, 40);

    // 54 : « Ajouter après le bloc sélectionné ».
    await click(btn('Ajouter après le bloc sélectionné'), S(54) + 0.6, 'add_clicked');
    observed.fifth_block = (await labels())[4];
    await park();

    // 55 : « Monter », puis « Descendre ».
    await click(btn('Monter', true), S(55) + 0.4, 'up_clicked');
    observed.fourth_after_up = (await labels())[3];
    await click(btn('Descendre', true), S(55) + 2.0, 'down_clicked');
    observed.fifth_after_moves = (await labels())[4];

    // 56 : « Déplacer à la position » sur « 2 - … », puis « Déplacer à cette position ».
    await selectNative(field('Déplacer à la position'), { index: 1 }, S(56) + 1.0, 'position_set');
    await click(btn('Déplacer à cette position'), S(56) + 3.4, 'move_clicked');
    observed.second_block = (await labels())[1];

    // 57 : « Annuler le déplacement du bloc « Bouton primaire » ».
    await click(btn('Annuler le déplacement du bloc « Bouton primaire »', true), S(57) + 0.5, 'undo_move_clicked');
    observed.fifth_after_undo = (await labels())[4];
    const ordre = await labels();
    await park();

    // 58 : glisser l'article du rang 6 jusqu'au rang 2 par sa poignée.
    const handle = page.locator('[data-drag-handle]').nth(5);
    await at(S(58) - 1.0);
    await bring(nth(1), 200, 700);
    await point(handle, S(58) + 0.4);
    await handle.dragTo(page.locator('#block-list > li').nth(1));
    await page.waitForTimeout(400);
    mark('dragged');
    observed.second_after_drag = (await labels())[1];

    // 59 : « Annuler le déplacement du bloc « Article sans image » ».
    await click(btn('Annuler le déplacement du bloc « Article sans image »', true), S(59) + 0.5, 'undo_drag_clicked');
    await page.waitForTimeout(300);
    observed.order_restored = JSON.stringify(await labels()) === JSON.stringify(ordre);
    await park();

    // 60 : la caméra descend ; « Revenir au bloc sélectionné ».
    await at(S(60) + 0.2);
    for (let i = 0; i < 30; i++) { await page.mouse.wheel(0, 50); await page.waitForTimeout(20); }
    mark('page_scrolled');
    const backTo = btn('Revenir au bloc sélectionné');
    await click(backTo, S(60) + 3.0, 'back_to_block_clicked');
    await page.waitForTimeout(500);
    const sel = page.locator('#block-list [aria-current="true"], #block-list .selected, #block-list [aria-pressed="true"]').first();
    observed.selected_in_frame = await inFrame(sel);
    await park();

    // 61 : « Dupliquer le bloc » sur « 4. Article sans image ».
    await at(S(61) - 1.0);
    await bring(nth(3), 230, 600);
    await click(nth(3), S(61) - 0.2);
    await click(btn('Dupliquer le bloc'), S(61) + 1.6, 'duplicate_block_clicked');
    observed.article_count = (await labels()).filter((l) => l.includes('Article')).length;

    // 62 : clic sur « 4. Article sans image » ; « Depuis mon ordinateur » ; le fichier.
    await click(nth(3), S(62) + 0.4, 'article_reselected');
    const imgBefore = await page.frameLocator('#preview').locator('img').count();
    const source = field('Source - Vignette de l’article');
    await bring(source, 220, 600);
    await selectNative(source, { label: 'Depuis mon ordinateur' }, S(62) + 2.4, 'source_set');
    await page.locator('input[type=file][data-image-field="f0"]').setInputFiles(path.join(__dirname, 'vignette.png'));
    await page.waitForTimeout(1500);
    mark('image_set');
    observed.block_with_image = (await labels())[3];
    observed.images_before_after = [imgBefore, await page.frameLocator('#preview').locator('img').count()];

    // 63 : l'alternative textuelle.
    const alt = field('Alternative textuelle de la vignette');
    await click(alt, S(63) + 0.4);
    await typeInto(alt, 'Les partenaires réunis en salle de réunion', 30);
    await page.waitForTimeout(1200);
    mark('alt_typed');
    observed.alt_in_preview = (await page.frameLocator('#preview').locator('img[alt="Les partenaires réunis en salle de réunion"]').count()) === 1;

    // 64 : montré : « Retirer l'image », puis la liste des sources.
    await point(btn('Retirer l’image'), S(64) + 0.6, 'remove_image_pointed');
    await point(source, S(64) + 3.4, 'source_list_pointed');
    const opts = await source.locator('option').allInnerTexts();
    observed.image_options_listed = opts.includes('Depuis mon ordinateur') && opts.includes('Depuis une adresse en ligne');
    await park();

    // 65 : lien source facultatif et son intitulé.
    const srcLink = field('Lien source facultatif du bloc');
    await click(srcLink, S(65) + 0.4);
    await typeInto(srcLink, ACTU, 18);
    const srcLabel = field('Intitulé du lien source');
    await click(srcLabel);
    await typeInto(srcLabel, 'Lire l’actualité de vos droits et démarches', 20);
    await page.waitForTimeout(1200);
    mark('source_link_typed');
    observed.source_href = await href('Lire l’actualité de vos droits et démarches');

    // 66 : « www.exemple » ; le message ; « Annuler les champs invalides ».
    await clearNotice();
    await click(srcLink, S(66) + 0.4);
    await typeInto(srcLink, 'www.exemple', 60);
    mark('invalid_typed');
    const m66 = await showNotice('Lien en cours de saisie');
    mark('invalid_notice_shown');
    observed.invalid_notice = m66.text.slice(0, 90);
    frame.invalid_notice = m66.inFrame;
    const undoInvalid = btn('Annuler les champs invalides');
    await click(undoInvalid, S(66) + 5.4, 'invalid_undone');
    await page.waitForTimeout(400);
    observed.field_after_undo = await srcLink.inputValue();
    await park();

    // 67 : le dernier bloc, « abonnements », « Gestion des abonnements », puis son lien.
    const count = (await labels()).length;
    await at(S(67) - 3.8);
    await bring(nth(count - 1), 230, 600);
    await click(nth(count - 1), S(67) - 3.0, 'last_block_clicked');
    await sum('Ajouter un composant');
    await click(search);
    await typeInto(search, 'abonnements', 50);
    observed.gestion_search_count = (await page.locator('#catalogue-count').innerText()).trim();
    await selectNative(page.locator('#catalogue'), { label: 'Gestion des abonnements' });
    await click(btn('Ajouter après le bloc sélectionné'));
    mark('gestion_added');
    const quick = async (loc, text) => { if (!(await inFrame(loc))) await bring(loc, 300, 300); await glide(await (async () => { const b = await loc.boundingBox(); return { x: Math.round(b.x + Math.min(b.width - 18, 260)), y: Math.round(b.y + b.height - 10) }; })(), 300); await clickHere(80); await typeInto(loc, text, 8); };
    await quick(field('Phrase précédant le lien de gestion des abonnements'), 'Pour choisir les lettres que vous recevez,');
    await quick(field('Adresse HTTPS ou mailto de gestion des abonnements (obligatoire)'), ABO);
    await quick(field('Texte du lien de gestion des abonnements - Intitulé du lien (obligatoire)'), 'gérez votre abonnement.');
    mark('gestion_typed');
    await page.waitForTimeout(1000);
    observed.gestion_href = await href('gérez votre abonnement.');
    await park();

    // 68 : retirer « Lien de désabonnement ».
    const unsubIndex = await idx('Lien de désabonnement');
    await at(S(68) - 1.0);
    await bring(nth(unsubIndex), 230, 600);
    await click(nth(unsubIndex), S(68) + 0.4, 'unsub_block_clicked');
    await click(btn('Retirer le bloc'), S(68) + 4.6, 'unsub_removed');
    const after68 = await labels();
    observed.last_block = after68[after68.length - 1];

    // 69 : « Ajouter un lien » ; « Lien supplémentaire 1 » ; « Retirer le lien 1 » désigné.
    await at(S(69) - 1.2);
    await bring(nth(after68.length - 1), 230, 600);
    await click(nth(after68.length - 1), S(69) - 0.4);
    await click(btn('Ajouter un lien'), S(69) + 0.8, 'add_link_clicked');
    await quick(field('Lien HTTPS ou mailto (obligatoire)'), ACTU);
    await quick(field('Intitulé du lien (obligatoire)'), 'Lire l’actualité de vos droits et démarches');
    await page.waitForTimeout(900);
    mark('extra_link_typed');
    observed.extra_link_count = (await hrefs('Lire l’actualité de vos droits et démarches')).filter((h) => h === ACTU).length;
    await point(btn('Retirer le lien 1'), S(69) + 6.6, 'remove_link_pointed');
    await park();

    // 70 : accéléré, les autres textes et liens de la lettre.
    await at(S(70) + 0.2);
    const fillAt = async (i, pairs) => { await nth(i).click(); for (const [l, val] of pairs) await field(l).fill(val); };
    await field('Nom de la newsletter (obligatoire)').fill(LP);
    await field('Objet du courriel').fill(LP + ', décembre');
    await fillAt(0, [['Nom du service', P]]);
    await fillAt(await idx('Titre principal'), [['Titre principal', LP + ', décembre']]);
    await fillAt(await idx('Section et accroche'), [['Titre de la section', 'Les nouvelles du mois'], ['Accroche de la section', 'Trois liens utiles pour vos publics avant la fin de l’année.']]);
    await fillAt(await idx('Article', 0), [['Surtitre de l’article', 'Actualité'], ['Adresse HTTPS de l’article (obligatoire)', ACTU], ['Titre cliquable de l’article - Intitulé du lien (obligatoire)', 'L’actualité de vos droits et démarches'], ['Auteur de l’article', P], ['Date et durée de lecture', '. Décembre . 2 min']]);
    await fillAt(await idx('Article', 1), [['Surtitre de l’article', 'Abonnement'], ['Adresse HTTPS de l’article (obligatoire)', ABO], ['Titre cliquable de l’article - Intitulé du lien (obligatoire)', 'S’abonner à la lettre d’information'], ['Auteur de l’article', P], ['Date et durée de lecture', '. Décembre . 1 min']]);
    await fillAt(await idx('Bouton primaire'), [['Adresse HTTPS du bouton (obligatoire)', SP], ['Texte du bouton - Intitulé du lien (obligatoire)', 'Faire vos démarches en ligne']]);
    await fillAt(await idx('Article', 2), [['Surtitre de l’article', 'Données personnelles'], ['Adresse HTTPS de l’article (obligatoire)', SP + 'P10001'], ['Titre cliquable de l’article - Intitulé du lien (obligatoire)', 'Données personnelles et sécurité'], ['Auteur de l’article', P], ['Date et durée de lecture', '. Décembre . 3 min']]);
    await fillAt(await idx('Mise en avant'), [['Titre de la mise en avant', 'À noter'], ['Texte de la mise en avant', 'Prochaine rencontre des partenaires le jeudi 14 janvier (date fictive).']]);
    await fillAt(await idx('Pied de page Marianne'), [['Mention d’abonnement', 'Vous recevez ce message car vous êtes inscrit à la liste des partenaires du ' + P + '.'], ['Adresse HTTPS ou mailto de la politique de données personnelles (obligatoire)', SP + 'P10001'], ['Texte du lien vers la politique de données personnelles - Intitulé du lien (obligatoire)', 'Lire notre politique de données personnelles'], ['Nom du service', P]]);
    await page.waitForTimeout(1500);
    mark('letter_filled');
    const a70 = await apercu();
    const links = { actu: await href('L’actualité de vos droits et démarches'), abo: await href('S’abonner à la lettre d’information'), donnees: await href('Données personnelles et sécurité'), bouton: await href('Faire vos démarches en ligne'), politique: await href('Lire notre politique de données personnelles'), gestion: await href('gérez votre abonnement.') };
    observed.letter_links = links;
    observed.letter_links_ok = a70.includes(P) && !a70.includes('Titre cliquable') && links.actu === ACTU && links.abo === ABO && links.donnees === SP + 'P10001' && links.bouton === SP && links.politique === SP + 'P10001' && links.gestion === ABO;
    await bring(page.locator('#preview'), 60, 900);
    for (let i = 0; i < 25; i++) { await page.mouse.wheel(0, 60); await page.waitForTimeout(30); }

    // 71 : « Copier le courriel » : l'alerte de poids ; « Annuler » ; l'aide du poids désignée.
    observed.bytes_before = Number(await page.evaluate(() => document.getElementById('mail-weight-summary').dataset.bytes));
    await at(S(71) - 1.0);
    await bring(copy, 200, 700);
    await click(copy, S(71) + 0.3, 'copy_heavy_clicked');
    await page.waitForFunction(() => document.querySelector('#check-dialog').open);
    mark('weight_alert_shown');
    const heavy = (await dlg.locator('#check-list li').allInnerTexts()).map((t) => t.replace(/\s+/g, ' ').replace(/ Aller au bloc \d+$/, '').trim());
    observed.weight_items = heavy;
    observed.weight_alert = heavy.length === 1 && heavy[0].startsWith('Courriel lourd : Gmail risque de n’en afficher qu’une partie.');
    frame.weight_item = await inFrame(v(dlg.locator('#check-list li')));
    await click(v(dlg.getByRole('button', { name: 'Annuler', exact: true })), S(71) + 5.0);
    await point(v(page.getByText('Comprendre le poids du courriel et les repères')), S(71) + 7.4, 'weight_help_pointed');
    await park();

    // 72 : retirer « 6. Bouton primaire ».
    const bi = await idx('Bouton primaire');
    await at(S(72) - 1.0);
    await bring(nth(bi), 230, 700);
    await click(nth(bi), S(72) + 0.3, 'button_block_clicked');
    await click(btn('Retirer le bloc'), S(72) + 2.4, 'button_removed');
    await page.waitForTimeout(1500);
    observed.bytes_after = Number(await page.evaluate(() => document.getElementById('mail-weight-summary').dataset.bytes));
    observed.weight_under_threshold = observed.bytes_after < 92160 && await page.evaluate(() => document.getElementById('mail-weight-summary').hidden);
    await park();

    // 73 : relire la lettre allégée ; copier ; le message.
    await at(S(73) + 0.1);
    await bring(page.locator('#preview'), 60, 800);
    for (let i = 0; i < 25; i++) { await page.mouse.wheel(0, 60); await page.waitForTimeout(30); }
    mark('letter_reviewed');
    await clearNotice();
    await bring(copy, 200, 700);
    await click(copy, S(73) + 3.8);
    await page.waitForFunction(() => document.querySelector('#notice').textContent.includes('Courriel copié') || document.querySelector('#check-dialog').open);
    if (await page.evaluate(() => document.querySelector('#check-dialog').open)) throw new Error('scène 73 : la vérification signale encore un point');
    const m73 = await showNotice('Courriel copié');
    mark('letter_copied');
    observed.copy_notice_start = m73.text.slice(0, 'Courriel copié en HTML et texte.'.length);
    frame.copy_notice = m73.inFrame;

    // Chapitre 8. 74 : « Mes modèles » ; « Lettre mensuelle » ; enregistrer.
    frame.carton_ch8 = await carton('Modèles et identité de service', S(73) + 7.4, S(74) - 0.3);
    await sum('Mes modèles', S(74) + 0.5);
    mark('templates_opened');
    const tplName = field('Nom du modèle à enregistrer');
    await click(tplName);
    await typeInto(tplName, 'Lettre mensuelle', 40);
    await click(btn('Enregistrer cette newsletter comme modèle'), S(74) + 3.2, 'template_saved');
    await page.waitForTimeout(300);
    observed.template_listed = (await page.locator('#saved-templates option').allInnerTexts()).includes('Lettre mensuelle');

    // 75 : « Modèles enregistrés » ; « Créer depuis ce modèle ».
    await selectNative(field('Modèles enregistrés'), { label: 'Lettre mensuelle' }, S(75) + 0.8, 'template_set');
    await click(btn('Créer depuis ce modèle'), S(75) + 2.8, 'from_template_created');
    await page.waitForTimeout(600);
    observed.new_name = await page.locator('#document-name').inputValue();
    observed.new_has_letter = (await apercu()).includes('Prochaine rencontre');

    // 76 : montré : « Retirer le modèle ».
    await point(btn('Retirer le modèle'), S(76) + 0.8, 'remove_template_pointed');
    observed.remove_template_visible = await btn('Retirer le modèle').isVisible();
    await park();

    // 77 : « Identités de service » ; « Partenariats » ; enregistrer.
    await sum('Identités de service', S(77) + 0.4);
    mark('identities_opened');
    const idName = field('Nom de l’identité à enregistrer');
    await click(idName);
    await typeInto(idName, 'Partenariats', 50);
    await click(btn('Enregistrer l’identité'), S(77) + 4.0, 'identity_saved');
    await page.waitForTimeout(300);
    observed.identity_listed = (await page.locator('#identities option').allInnerTexts()).includes('Partenariats');
    await park();

    // 78 : « Retour à Mes newsletters » ; « Invitation » ; « Créer une newsletter ».
    await at(S(78) - 1.4);
    await bring(btn('Retour à Mes newsletters'), 200, 600);
    await click(btn('Retour à Mes newsletters'), S(78) - 0.4, 'back_home_clicked');
    await page.waitForTimeout(500);
    const starter2 = v(page.locator('#starter'));
    await bring(starter2, 250, 900);
    await selectNative(starter2, { label: 'Invitation' }, S(78) + 1.2, 'invitation_set');
    await click(btn('Créer une newsletter'), S(78) + 2.2);
    await appear('#editor-page');
    mark('invitation_created');
    observed.invitation_blocks = (await labels()).length;
    await park();

    // 79 : « Identités enregistrées » sur « Partenariats » ; « Appliquer » ; le message.
    await sum('Identités de service', S(79) - 0.6);
    await selectNative(field('Identités enregistrées'), { label: 'Partenariats' }, S(79) + 1.0, 'identity_set');
    await clearNotice();
    await click(btn('Appliquer', true), S(79) + 2.8);
    await page.waitForTimeout(600);
    observed.identity_dialog_open = await page.evaluate(() => [...document.querySelectorAll('dialog')].some((d) => d.open));
    const m79 = await showNotice('Identité « Partenariats » appliquée');
    mark('identity_applied');
    observed.identity_notice_start = m79.text.slice(0, 'Identité « Partenariats » appliquée'.length);
    frame.identity_notice = m79.inFrame;
    const l79 = await labels();
    observed.invitation_last_block = l79[l79.length - 1];
    observed.invitation_has_service = (await apercu()).includes(P);

    // 80 : montré : « Retirer l'identité ».
    await sum('Identités de service');
    await point(btn('Retirer l’identité'), S(80) + 0.8, 'remove_identity_pointed');
    observed.remove_identity_visible = await btn('Retirer l’identité').isVisible();
    await park();

    // 81 : « Newsletter ouverte » sur « Lettre mensuelle · newsletter » ; « Ouvrir cette newsletter ».
    const opened = field('Newsletter ouverte');
    await selectNative(opened, { label: 'Lettre mensuelle · newsletter' }, S(81) + 1.2, 'open_set');
    await click(btn('Ouvrir cette newsletter'), S(81) + 3.6, 'open_clicked');
    await page.waitForTimeout(600);
    observed.open_name = await page.locator('#document-name').inputValue();
    await park();

    // Chapitre 9. 82 : le carton du guide d'utilisation.
    frame.carton_ch9 = await carton('Le guide d’utilisation couvre le reste', S(81) + 7.4, S(82) - 0.3);
    const guide = 'Pour aller plus loin, le guide d’utilisation\nImporter du JSON : « Importer du JSON générique »\nPlusieurs fenêtres, Reprendre la main : « Plusieurs fenêtres »\nRestaurer l’état précédent, Enregistrer maintenant : « Erreurs et récupération »\nTout effacer, sous Repartir de zéro : « Gérer Mes newsletters »\nMises à jour : « Variante web et mises à jour »';
    const shown82 = await carton(guide, S(82) + 0.1, S(83) - 0.4, 'guide_carton_shown');
    observed.guide_carton_title = shown82.split('\n')[0].trim();

    // 83 : l'accueil, avec les quatre newsletters du film.
    await click(btn('Retour à Mes newsletters'), S(83) - 0.2);
    await page.waitForTimeout(500);
    mark('home_reopened');
    observed.final_card_count = await page.locator('#newsletter-list > li').filter({ visible: true }).count();
    observed.final_cards = await page.locator('#newsletter-list > li').filter({ visible: true }).evaluateAll((l) => l.map((e) => e.innerText.split('\n')[0].trim()));
    observed.in_frame = frame;
    await at(FICHE.film.duration_s - 0.5);
    return { observed };
  },
});
