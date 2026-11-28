// Capture de l'atelier de courriels, version web : les deux façons de l'ouvrir.
// Navigateur, pointeur, horloge, journal et conversion viennent de film-chain/capture_lib.cjs ;
// défilements, visées et clics de essai-builder-commun/gestes.cjs.
//
// La version web a besoin d'une origine sûre pour son service hors connexion : ce script sert le
// dossier web/ du film sur 127.0.0.1, le temps de la capture, et rien d'autre.
// Deux choses ne sont pas celles d'un utilisateur : le bouton d'installation, que le navigateur de
// capture ne propose pas (le film montre le texte de repli de l'atelier), et l'ouverture du fichier
// téléchargé, faite par le script à la place du double-clic dans le Finder.
// Agrandissement 1,5 : zone montrée x 320 à 1600, y 0 à 720, sous-titres au-delà de y 570 environ.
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
  const work = fs.mkdtempSync(path.join(os.tmpdir(), 'atelier-portable-'));
  record({
    filmDir: __dirname,
    url: `http://127.0.0.1:${server.address().port}/`,
    durationS: FICHE.film.duration_s,
    mediaRef: FICHE.capture.media_ref,
    eventsRef: FICHE.capture.events_ref,
    play: async (tools) => {
      const { page, at, mark } = tools;
      const { bring, hover, click, parkNow } = gestes(tools, { park: { x: 1530, y: 300 } });
      const observed = {};
      const start = (i) => FICHE.scenes[i].narration.start_s;
      if (FICHE.scenes.length !== 5) throw new Error('cinq scènes attendues dans la fiche');
      await page.waitForFunction(() => window.MailBuilder?.ready);
      const status = page.locator('#environment');
      const section = page.locator('#welcome h3', { hasText: 'Installer l’atelier' });
      const explain = page.locator('#install-explain');
      const help = page.locator('#welcome summary', { hasText: 'Comprendre' });
      const link = page.locator('#portable-download');

      // 1. En ligne : l'état affiché en haut à droite.
      await page.waitForFunction(() => /disponible hors connexion/.test(document.querySelector('#environment').textContent));
      await hover(status, start(0) + 5.2);
      mark('status_shown');
      observed.web_status = (await status.innerText()).trim();
      observed.service_worker = await page.evaluate(async () => Boolean(await navigator.serviceWorker.getRegistration()));

      // 2. « Installer l'atelier (facultatif) ». La section est en fin de page : elle ne monte pas plus
      // haut tant que son aide est repliée, et son bas reste sous les sous-titres.
      await at(start(1) + 0.3);
      await bring(section, 110, 1500);
      await hover(section, start(1) + 5.6);
      mark('install_section_shown');
      observed.install_text = (await explain.innerText()).trim();
      observed.install_explained = observed.install_text.startsWith('Pas de bouton d’installation proposé');

      // 3. L'aide « Comprendre : … », dépliée entre deux phrases, quand aucun sous-titre ne la couvre.
      // Dépliée, elle allonge la page : la section peut alors monter en haut de l'image.
      const box = await help.boundingBox();
      await at(start(2) - 1.3 - 0.8);
      await tools.glide({ x: box.x + 300, y: box.y + box.height - 4 }, 700);
      await at(start(2) - 1.3);
      await tools.clickHere(110);
      mark('help_opened');
      await bring(section, 110, 700);
      await hover(help, start(2) + 3.2);
      mark('help_shown');
      observed.help_open = await help.evaluate((e) => e.parentElement.open);
      observed.help_text = (await help.evaluate((e) => e.parentElement.innerText)).replace(/\s+/g, ' ').trim().slice(0, 400);
      await parkNow();

      // 4. « Télécharger l'atelier portable ».
      await at(start(3) - 1.4);
      await bring(link, 250, 800);
      const waiting = page.waitForEvent('download');
      await click(link, start(3) + 3.4, 'download_clicked');
      const download = await waiting;
      const file = path.join(work, download.suggestedFilename());
      await download.saveAs(file);
      mark('downloaded');
      observed.portable_file = download.suggestedFilename();
      observed.portable_same_as_served = fs.readFileSync(file).equals(fs.readFileSync(path.join(WEB, 'atelier-portable.html')));
      await parkNow();

      // 5. Le fichier téléchargé, ouvert dans le navigateur.
      await at(start(4) + 1.0);
      await page.goto('file://' + file);
      await page.waitForFunction(() => window.MailBuilder?.ready);
      mark('portable_opened');
      await hover(page.locator('#environment'), start(4) + 3.4);
      mark('portable_status_shown');
      observed.portable_status = (await page.locator('#environment').innerText()).trim();
      observed.portable_url_is_file = page.url().startsWith('file://');

      await at(FICHE.film.duration_s - 0.4);
      return { observed };
    },
  }).finally(() => {
    server.close();
    fs.rmSync(work, { recursive: true, force: true });
  });
});
