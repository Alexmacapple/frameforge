// Film unique, partie 2 : chapitre 5 (scènes 24 à 33 du storyboard), Outlook classique et nouvel Outlook.
// Outlook n'est pas filmé : le navigateur montre outlook.html, page locale qui présente les captures
// d'écran faites dans la VM le 30 novembre 2026, sous un bandeau qui les présente comme telles. Le
// pointeur y désigne, il ne clique pas. Agrandissement 1,2 (essai-builder-commun/film-unique-gestes.cjs).
const fs = require('fs');
const path = require('path');
const { record } = require('../film-chain/capture_lib.cjs');
const { gestes } = require('../essai-builder-commun/film-unique-gestes.cjs');

const FICHE = JSON.parse(fs.readFileSync(path.join(__dirname, 'provenance-manifest.json'), 'utf8'));
const VIEWER = 'file://' + path.join(__dirname, FICHE.source.ref);

record({
  filmDir: __dirname,
  url: VIEWER + '#s24',
  durationS: FICHE.film.duration_s,
  mediaRef: FICHE.capture.media_ref,
  eventsRef: FICHE.capture.events_ref,
  play: async ({ page, at, glide, clickHere, mark, appear }) => {
    const observed = {};
    const frame = {};
    const S = (n) => FICHE.scenes[n - 24].narration.start_s;
    if (FICHE.scenes.length !== 10) throw new Error('dix scènes attendues dans la fiche');
    const { point, park, inFrame } = gestes({ page, at, glide, clickHere, mark, zoom: FICHE.film.capture_zoom });
    const loaded = (id) => page.locator(`#${id} img`).evaluateAll((imgs) => imgs.every((i) => i.complete && i.naturalWidth > 0));
    for (let n = 24; n <= 33; n++) {
      const id = `s${n}`;
      await at(S(n) + 0.05);
      await page.evaluate((h) => { location.hash = h; }, '#' + id);
      await appear(`#${id}.active`);
      await page.waitForFunction((sel) => [...document.querySelectorAll(sel)].every((i) => i.complete && i.naturalWidth > 0), `#${id} img`);
      mark(`${id}_shown`);
      observed[`${id}_images_loaded`] = await loaded(id);
      observed[`${id}_bandeau`] = (await page.locator(`#${id} .bandeau`).innerText()).split('\n')[0].trim();
      frame[id] = await inFrame(page.locator(`#${id} .cadre, #${id} .etapes`).first());
      await point(page.locator(`#spot-${id}`), S(n) + 1.6, `${id}_pointed`);
      await park();
    }
    observed.in_frame = frame;
    await at(FICHE.film.duration_s - 0.4);
    return { observed };
  },
});
