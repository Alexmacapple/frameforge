// Les champs et l’aperçu restent ceux de l’atelier. Le cadrage masque les commandes hors sujet.
// La boîte de réception du pré-en-tête est une illustration, alimentée par la valeur observée.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const { pathToFileURL } = require('node:url');
const { record } = require('../film-chain/capture_lib.cjs');
const gestes = require('../essai-builder-commun/gestes.cjs');

const filmDir = path.resolve(__dirname, process.argv[2] || '');
const fiche = JSON.parse(fs.readFileSync(path.join(filmDir, 'provenance-manifest.json')));
const draft = JSON.parse(fs.readFileSync(path.join(filmDir, 'lettre.courriel.json')));
const button = fiche.film.id === 'bouton-primaire';
const image = fiche.film.id === 'image-16-9';
const preheader = fiche.film.id === 'pre-en-tete';
const file = path.join(__dirname, 'local/calendrier-permanences.png');
const appointment = 'Prendre rendez-vous';
const appointmentUrl = 'https://exemple.invalid/rendez-vous';
const alternative = 'Calendrier des permanences de janvier';
const legend = 'Illustration du service';
const dates = 'Consulter les dates';
const datesUrl = 'https://exemple.invalid/permanences';
const excerpt = 'De nouveaux créneaux sont ouverts.';

const style = `
  body[data-capsule] { overflow:hidden }
  #capsule-stage {
    position:fixed; z-index:10000; inset:0; pointer-events:none; background:#edf0f7;
    color:#161635; font:26px/1.35 Arial,sans-serif;
  }
  #capsule-title {position:absolute; top:48px; left:115px; right:115px; font-size:42px; margin:0;}
  #capsule-left, #capsule-right {
    position:absolute; top:126px; width:755px; height:670px; padding:24px 30px;
    background:#fff; border:1px solid #d2d6e5; border-radius:14px; box-sizing:border-box;
  }
  #capsule-left {left:115px}
  #capsule-right {right:115px}
  #capsule-left[hidden] {display:none}
  body[data-capsule="front"] #capsule-right {width:1050px; right:435px;}
  #capsule-simulation {
    margin-top:90px; padding:24px; background:#f4f4fa; border-left:5px solid #000091;
    font-size:25px; line-height:1.55; overflow-wrap:anywhere; min-height:175px;
  }
  #capsule-simulation[hidden] {display:none}
  #capsule-simulation strong, #capsule-simulation span {display:block}
  #capsule-simulation span {color:#45455a; min-height:1.55em}
  body[data-capsule] #block-editor {
    position:fixed; z-index:10001; top:185px; left:147px; width:690px; height:590px;
    overflow:auto; background:#fff; border:0; margin:0; padding:8px;
  }
  body:not([data-capsule="editor"]) #block-editor {visibility:hidden}
  body[data-capsule] #block-editor > :is(h3,.muted,.actions,.fr-select-group),
  body[data-capsule] #block-editor :is(.image-field img,[id^="image-help-"],details,#source-label-help),
  body[data-capsule]:not(.capsule-image) #block-editor :is(
    .fr-input-group:has(#article-source),.fr-input-group:has(#article-source-label)
  ) {display:none}
  body[data-capsule] #block-editor .fr-label {font-size:21px}
  body[data-capsule] #block-editor :is(input,textarea,select) {font-size:21px}
  body[data-capsule] #block-editor textarea {min-height:44px !important; height:44px !important}
  body.capsule-image[data-capsule] #block-editor :is(.fr-input-group,.fr-upload-group,.fr-select-group) {
    margin:0 0 9px;
  }
  body[data-capsule] #preview {
    position:fixed; z-index:10001; top:190px; right:147px; width:690px;
    height:560px !important; margin:0; border:0; background:#fff;
  }
  body[data-capsule="front"] #preview {
    right:570px; width:780px; height:530px !important; top:237px; transform:scale(1.2);
  }
  body.capsule-preheader:not([data-capsule="proof"]) #preview {opacity:0; pointer-events:none}
  body[data-capsule="proof"] #preview {left:147px; right:auto}
`;

record({
  filmDir,
  url: pathToFileURL(path.join(filmDir, fiche.source.ref)).href,
  durationS: fiche.film.duration_s,
  mediaRef: fiche.capture.media_ref,
  eventsRef: fiche.capture.events_ref,
  play: async (tools) => {
    const { page, at, mark, appear } = tools;
    const { click, hover, retype, parkNow } = gestes(tools, { park: { x: 915, y: 145 } });
    const observed = {};
    const start = (id) => fiche.scenes.find((s) => s.scene_id === id).narration.start_s;
    const note = (id, value) => {
      assert.deepEqual(value, fiche.scenes.find((s) => s.scene_id === id).result.expected, id);
      observed[id] = value;
      mark(id);
    };
    const mail = page.frameLocator('#preview');
    const field = (id) => page.locator('#block-editor #' + id);
    const selected = () => page.evaluate(() => {
      const app = window.MailBuilder;
      return app.doc().blocks.find((block) => block.id === app.selected);
    });
    const importLetter = async (letter) => {
      await page.locator('#project-input').setInputFiles({
        name: 'lettre.courriel.json', mimeType: 'application/json',
        buffer: Buffer.from(JSON.stringify(letter)),
      });
      await appear('#editor-page');
      await page.waitForFunction((name) => window.MailBuilder.doc()?.name === name,
        letter.name, { timeout: 3500 });
      const index = preheader ? 0 : 2;
      await page.locator('#block-list > li').nth(index).locator('button').last().evaluate((el) => el.click());
      await field('field-f0').waitFor({ state: 'attached' });
      const active = await selected();
      assert.equal(active.component, letter.blocks[index].component);
      assert.deepEqual(active.values, letter.blocks[index].values);
      assert.equal(active.source, letter.blocks[index].source);
      await mail.locator(`[data-preview-block="${active.id}"]`).waitFor({ state: 'attached', timeout: 3500 });
    };
    const stage = async (mode, snippet = '') => page.evaluate(({ mode, snippet, preheader }) => {
      document.body.dataset.capsule = mode;
      const left = document.querySelector('#capsule-left');
      left.hidden = mode === 'front';
      left.textContent = mode === 'proof' ? 'Corps du courriel dans l’atelier' : 'Champs dans l’atelier';
      document.querySelector('#capsule-right-label').textContent = preheader
        ? 'Simulation de boîte de réception'
        : 'Aperçu du courriel';
      document.querySelector('#capsule-snippet').textContent = snippet;
    }, { mode, snippet, preheader });
    const enter = async (id, text, time, speed = 26) => {
      await click(field(id), time);
      await retype(text, speed);
      await page.keyboard.press('Tab');
      assert.equal(await field(id).inputValue(), text);
    };
    const previewButton = async () => {
      const link = mail.locator('a').filter({ hasText: appointment });
      await link.waitFor({ timeout: 3500 });
      return (await link.innerText()).trim();
    };
    const hiddenPreheader = async (value) => {
      const hidden = mail.locator('div[style*="mso-hide:all"]').filter({ hasText: value }).first();
      await hidden.waitFor({ state: 'attached', timeout: 3500 });
      assert.equal(await hidden.isVisible(), false);
      return (await hidden.textContent()).trim();
    };

    await page.context().route(/^https?:/, (route) => route.abort());
    await page.waitForFunction(() => window.MailBuilder?.ready);
    await page.addStyleTag({ content: style });
    await page.evaluate(({ image, preheader, title }) => {
      if (preheader) document.body.classList.add('capsule-preheader');
      if (image) document.body.classList.add('capsule-image');
      const backdrop = document.createElement('section');
      backdrop.id = 'capsule-stage';
      backdrop.innerHTML = `
        <h1 id="capsule-title"></h1>
        <div id="capsule-left">Champs dans l’atelier</div>
        <div id="capsule-right"><div id="capsule-right-label"></div>
          <div id="capsule-simulation"><strong>Permanences de janvier</strong><span id="capsule-snippet"></span></div>
        </div>`;
      backdrop.querySelector('h1').textContent = title;
      backdrop.querySelector('#capsule-simulation').hidden = !preheader;
      document.body.append(backdrop);
    }, { image, preheader, title: fiche.film.title });

    if (image) {
      // Ce bloc exige un visuel dès sa création. Partir de l’illustration d’exemple du catalogue.
      draft.blocks.find((block) => block.id === 'composant').values.f0 = await page.evaluate(
        () => window.MailBuilder.Model.createBlock('mail-27').values.f0,
      );
    }
    const finished = structuredClone(draft);
    finished.name = 'Lettre des permanences — exemple rempli';
    const component = finished.blocks.find((block) => block.id === 'composant');
    if (button) component.values = { f0: appointmentUrl, f1: appointment };
    if (image) {
      component.values = {
        f0: 'data:image/png;base64,' + fs.readFileSync(file).toString('base64'),
        f1: alternative,
        f2: legend,
      };
      component.source = datesUrl;
      component.sourceLabel = dates;
    }
    if (preheader) component.values.f0 = excerpt;
    await stage('front');
    await importLetter(finished);
    const before = button ? await previewButton() : image
      ? await mail.getByRole('img', { name: alternative }).getAttribute('alt')
      : await hiddenPreheader(excerpt);
    if (preheader) await stage('front', before);
    await at(start('ouverture') + 0.3);
    note('ouverture', before);

    const edit = start(fiche.scenes[1].scene_id);
    await at(edit - 0.8);
    await importLetter(draft);
    await stage('editor');
    if (button) {
      await enter('field-f1', appointment, start('texte') + 0.8);
      note('texte', await previewButton());
      await enter('field-f0', appointmentUrl, start('adresse') + 0.8);
      note('adresse', (await selected()).values.f0);
    }
    if (image) {
      await hover(field('field-f0'), start('fichier') + 1.2);
      await field('field-f0').setInputFiles(file);
      const initialImage = draft.blocks.find((block) => block.id === 'composant').values.f0;
      await page.waitForFunction((initial) => {
        const app = window.MailBuilder;
        const src = app.doc().blocks.find((block) => block.id === app.selected).values.f0;
        return src.startsWith('data:image/') && src !== initial;
      }, initialImage, { timeout: 3500 });
      const src = (await selected()).values.f0;
      const loaded = mail.locator(`img[src="${src}"]`).first();
      await loaded.waitFor({ timeout: 3500 });
      note('fichier', await loaded.isVisible());
      await enter('field-f1', alternative, start('alternative') + 1.0);
      note('alternative', await mail.getByRole('img', { name: alternative }).getAttribute('alt'));
      await enter('field-f2', legend, start('legende') + 1.0);
      note('legende', await mail.getByText(legend, { exact: true }).innerText());
      await enter('article-source', datesUrl, start('lien') + 0.8, 24);
      await enter('article-source-label', dates, start('lien') + 4.0, 29);
      await mail.getByText(dates, { exact: true }).waitFor({ timeout: 3500 });
      const block = await selected();
      note('lien', block.source === datesUrl && block.sourceLabel === dates);
    }
    if (preheader) {
      await enter('field-f0', excerpt, start('saisie') + 1.2);
      const value = await hiddenPreheader(excerpt);
      await stage('editor', value);
      note('saisie', value);
    }
    await parkNow();
    await at(start('resultat') - 0.3);
    await stage(preheader ? 'proof' : 'front', preheader ? await hiddenPreheader(excerpt) : '');
    await at(start('resultat') + 0.3);
    if (button) note('resultat', await previewButton());
    if (image) note('resultat',
      await mail.getByRole('img', { name: alternative }).isVisible()
      && await mail.getByText(legend, { exact: true }).isVisible()
      && await mail.getByText(dates, { exact: true }).isVisible());
    if (preheader) note('resultat', await hiddenPreheader(excerpt) === excerpt);
    await at(fiche.film.duration_s - 0.15);
    return { observed, framing: 'Champs et aperçu natifs recadrés. Boîte de réception simulée pour le pré-en-tête.' };
  },
});
