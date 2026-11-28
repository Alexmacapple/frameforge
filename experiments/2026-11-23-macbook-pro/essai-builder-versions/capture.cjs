// Capture de l'atelier de courriels : ses deux versions, et le passage d'une newsletter de la version
// en ligne à l'atelier portable.
// Navigateur, pointeur, horloge, journal et conversion viennent de film-chain/capture_lib.cjs ;
// défilements, visées et clics de essai-builder-commun/gestes.cjs.
//
// La version web a besoin d'une origine sûre : ce script sert le dossier web/ du film sur 127.0.0.1,
// le temps de la capture, et rien d'autre. Les raisons de choisir une version sont dites par la voix.
// Deux actions ne sont pas celles d'un utilisateur : l'ouverture du fichier portable téléchargé (à la
// place du double-clic dans le Finder) et le choix du fichier à importer (le sélecteur de fichier du
// système ne se filme pas). « Exporter Mes newsletters » est en fin de page, sous les sous-titres :
// il est cliqué entre deux phrases, quand rien ne le couvre.
// Agrandissement 1,25 : zone montrée x 192 à 1728, y 0 à 864, sous-titres au-delà de y 700 environ.
const fs = require('fs');
const http = require('http');
const os = require('os');
const path = require('path');
const { record } = require('../film-chain/capture_lib.cjs');
const gestes = require('../essai-builder-commun/gestes.cjs');

const FICHE = JSON.parse(fs.readFileSync(path.join(__dirname, 'provenance-manifest.json'), 'utf8'));
const WEB = path.join(__dirname, 'web');
const TYPES = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript', '.webmanifest': 'application/manifest+json', '.svg': 'image/svg+xml', '.png': 'image/png' };

const server = http.createServer((request, response) => {
  const name = path.basename(new URL(request.url, 'http://localhost').pathname) || 'index.html';
  fs.readFile(path.join(WEB, name), (error, body) => {
    if (error) { response.writeHead(404); response.end(); return; }
    response.writeHead(200, { 'Content-Type': TYPES[path.extname(name)] || 'application/octet-stream', 'Cache-Control': 'no-store' });
    response.end(body);
  });
});

server.listen(0, '127.0.0.1', () => {
  const work = fs.mkdtempSync(path.join(os.tmpdir(), 'atelier-versions-'));
  record({
    filmDir: __dirname,
    url: `http://127.0.0.1:${server.address().port}/`,
    durationS: FICHE.film.duration_s,
    mediaRef: FICHE.capture.media_ref,
    eventsRef: FICHE.capture.events_ref,
    play: async (tools) => {
      const { page, at, mark, appear } = tools;
      const { bring, hover, click, parkNow } = gestes(tools, { park: { x: 1650, y: 300 } });
      const observed = {};
      const start = (i) => FICHE.scenes[i].narration.start_s;
      if (FICHE.scenes.length !== 5) throw new Error('cinq scènes attendues dans la fiche');
      const count = () => page.evaluate(() => Number((document.querySelector('#library-count').textContent.match(/^(\d+) newsletter/) || [0, 0])[1]));
      const counted = (n) => page.waitForFunction((k) => new RegExp(`^${k} newsletter`).test(document.querySelector('#library-count').textContent), n);
      const save = async (download) => { const file = path.join(work, download.suggestedFilename()); await download.saveAs(file); return file; };
      await page.waitForFunction(() => window.MailBuilder?.ready);

      // 1. La version en ligne : son état, en haut à droite.
      await page.waitForFunction(() => /disponible hors connexion/.test(document.querySelector('#environment').textContent));
      await hover(page.locator('#environment'), start(0) + 4.2);
      mark('web_status_shown');
      observed.web_status = (await page.locator('#environment').innerText()).trim();
      await parkNow();

      // 2. L'atelier portable : le lien de téléchargement, dans « Installer l'atelier ».
      const link = page.locator('#portable-download');
      await at(start(1) + 0.3);
      await bring(page.locator('#welcome h3', { hasText: 'Installer l’atelier' }), 110, 1500);
      await hover(link, start(1) + 3.2);
      mark('portable_link_shown');
      const portableComing = page.waitForEvent('download');
      await click(link, start(1) + 6.2);
      const portable = await save(await portableComing);
      mark('portable_downloaded');
      observed.portable_file = path.basename(portable);
      await parkNow();

      // 3. Une newsletter créée dans la version en ligne.
      const example = page.getByRole('button', { name: 'Créer à partir de cet exemple « Lettre d’information »' });
      await at(start(2) - 1.9);
      await bring(example, 400, 1200);
      await click(example, start(2) + 3.8, 'example_clicked');
      await appear('#editor-page');
      await counted(1);
      mark('letter_created');
      observed.web_newsletters = await count();
      observed.web_letter_name = await page.locator('#document-name').inputValue();
      await parkNow();

      // 4. « Sauvegarde et import », tout en bas, puis « Exporter Mes newsletters ».
      const summary = page.locator('#files-summary');
      const exportAll = page.locator('[data-action="export-library"]');
      await at(start(3) + 0.3);
      await bring(summary, 300, 1500);
      await click(summary, start(3) + 3.6, 'section_opened');
      await appear('[data-action="export-library"]');
      await bring(exportAll, 700, 500);
      await hover(exportAll, start(3) + 5.8);
      mark('export_shown');
      observed.export_visible = await exportAll.isVisible();

      // 5. Export, entre deux phrases ; puis l'atelier portable, où le fichier est ajouté.
      const backupComing = page.waitForEvent('download');
      await at(start(4) - 1.3);
      await tools.clickHere(110);
      const backup = await save(await backupComing);
      mark('exported');
      observed.backup_file = path.basename(backup);
      await at(start(4) + 0.5);
      await page.goto('file://' + portable);
      await page.waitForFunction(() => window.MailBuilder?.ready);
      mark('portable_opened');
      observed.portable_status = (await page.locator('#environment').innerText()).trim();
      // Le compteur de l'atelier vaut déjà 1 à la première ouverture (newsletter de départ interne,
      // jamais proposée) : la preuve de l'import est l'accueil vide avant, le nom de la newsletter après.
      observed.portable_welcome_before = await page.locator('#welcome').isVisible();
      const portableSummary = page.locator('#files-summary');
      const addInput = page.locator('#project-input');
      await bring(portableSummary, 300, 800);
      await click(portableSummary, start(4) + 2.8);
      await appear('#project-input');
      await hover(addInput, start(4) + 4.0);
      await at(start(4) + 4.6);
      await addInput.setInputFiles(backup);
      await appear('#editor-page');
      await counted(1);
      mark('file_added');
      observed.portable_newsletters = await count();
      observed.portable_letter_name = await page.locator('#document-name').inputValue();
      observed.letter_carried_over = observed.portable_welcome_before && observed.portable_letter_name === observed.web_letter_name;
      observed.import_notice = (await page.locator('#notice').innerText()).trim();
      await parkNow();

      await at(FICHE.film.duration_s - 0.4);
      return { observed };
    },
  }).finally(() => {
    server.close();
    fs.rmSync(work, { recursive: true, force: true });
  });
});
