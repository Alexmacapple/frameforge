// Cadrage des champs et de l’aperçu natifs, avec vérification du document actif à chaque saisie.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const { pathToFileURL } = require('node:url');
const { record } = require('../../film-chain/capture_lib.cjs');

const filmDir = path.resolve(__dirname, process.argv[2]);
const read = (file) => JSON.parse(fs.readFileSync(path.join(filmDir, file)));
const fiche = read('provenance-manifest.json');
const { component, steps } = read('gestes.json');
const actions = steps.flatMap((step) => step.actions);
const images = actions.filter((action) => action.type === 'image');
const imagePath = (action) => path.join(__dirname, 'local', action.value.slice(1) + '.png');
const imageData = (action) => 'data:image/png;base64,' + fs.readFileSync(imagePath(action)).toString('base64');

const css = `
  body[data-capsule] {overflow:hidden}
  #capsule {
    position:fixed; z-index:10000; inset:0; pointer-events:none; background:#edf0f7;
    color:#161635; font:27px/1.35 Arial,sans-serif;
  }
  #capsule h1 {position:absolute; top:48px; left:110px; margin:0; font-size:42px}
  #capsule aside {
    box-sizing:border-box; position:absolute; top:125px; width:760px; height:704px;
    padding:22px 30px; background:#fff; border:1px solid #d2d6e5; border-radius:14px;
  }
  #capsule #frame-fields {left:110px}
  #capsule #frame-result {right:110px}
  body[data-capsule="front"] #capsule #frame-result {width:1060px; right:430px}
  body[data-capsule="front"] #frame-fields {display:none}
  body[data-capsule] #block-editor {
    position:fixed; z-index:10001; top:190px; left:140px; width:705px; height:609px;
    box-sizing:border-box; overflow:auto; background:#fff; border:0; margin:0; padding:8px;
  }
  body[data-capsule="front"] #block-editor {visibility:hidden}
  body[data-capsule] #block-editor > :is(h3,.muted,.fr-select-group),
  body[data-capsule] #block-editor > .actions:not(:has([data-block-action="add-footer-link"])),
  body[data-capsule] #block-editor .image-field :is(img,[id^="image-help-"],details),
  body[data-capsule] #block-editor :is(.fr-input-group:has(#article-source),.fr-input-group:has(#article-source-label)) {
    display:none
  }
  body[data-capsule] #block-editor .fr-label {font-size:21px}
  body[data-capsule] #block-editor :is(input,textarea,select,button) {font-size:21px}
  body[data-capsule] #block-editor :is(textarea,input:not([type=file])) {min-height:44px !important; height:44px !important}
  body[data-capsule] #block-editor :is(.fr-input-group,.fr-upload-group,.fr-select-group) {margin:0 0 11px}
  body[data-capsule] #block-editor fieldset {margin-bottom:12px}
  body[data-capsule] #preview {
    position:fixed; z-index:10001; top:190px; right:140px; width:700px;
    height:608px !important; margin:0; border:0; background:#fff;
  }
  body[data-capsule="front"] #preview {
    right:571px; width:778px; height:565px !important; top:190px;
    transform:scale(1.13); transform-origin:50% 0;
  }
  #demo-logos {position:absolute; right:113px; top:61px; font-size:22px}
  #file-used {position:absolute; left:140px; top:838px; font-size:21px; z-index:10100;
    color:#161635; background:#fff; padding:6px 12px; border:1px solid #d2d6e5; border-radius:8px}
  body[data-capsule="front"] #file-used, #file-used:empty {display:none}
`;

record({
  filmDir,
  url: pathToFileURL(path.join(filmDir, fiche.source.ref)).href,
  durationS: fiche.film.duration_s,
  mediaRef: fiche.capture.media_ref,
  eventsRef: fiche.capture.events_ref,
  play: async ({ page, at, mark, glide }) => {
    const seen = {};
    const details = {};
    const mail = page.frameLocator('#preview');
    const editor = page.locator('#block-editor');
    let activeId;
    const markAs = (scene, detail) => {
      seen[scene.scene_id] = true;
      details[scene.scene_id] = detail;
      mark(scene.scene_id);
    };
    const field = (key) => editor.locator('#field-' + key);
    const current = () => page.evaluate(() => {
      const app = window.MailBuilder;
      return app.doc().blocks.find((block) => block.id === app.selected);
    });
    const targetMarker = () => mail.locator(`[data-preview-block="${activeId}"]`);
    const focusFragment = async (position = 'top') => {
      for (let attempt = 0; attempt < 8; attempt += 1) {
        try {
          await targetMarker().evaluate((marker, position) => {
            if (position === 'end') {
              const next = [...marker.parentElement.children].findLast(
                (node) => node.tagName !== 'SCRIPT' && node.getClientRects().length,
              );
              next?.scrollIntoView({ block: 'end', behavior: 'instant' });
            } else {
              window.scrollBy({top: Math.max(0, marker.getBoundingClientRect().top - 130), behavior: 'instant'});
            }
          }, position);
          return;
        } catch (error) {
          if (!error.message.includes('Execution context was destroyed') || attempt === 7) throw error;
          await page.waitForTimeout(85);
        }
      }
    };
    const summary = async () => targetMarker().evaluate((marker) => {
      const nodes = [];
      for (let node = marker.nextElementSibling; node && !node.hasAttribute('data-preview-block') && node.tagName !== 'SCRIPT'; node = node.nextElementSibling) {
        nodes.push(node);
      }
      return {
        text: nodes.map((node) => node.innerText).join(' ').replace(/\s+/gu, ' ').trim(),
        alt: nodes.flatMap((node) => [...node.querySelectorAll('img')].map((img) => img.alt)),
        height: nodes.reduce((sum, node) => sum + node.getBoundingClientRect().height, 0),
      };
    });
    const renderedFields = actions.filter((action) => !['url', 'image'].includes(action.type));
    const verifyPreview = async () => {
      let rendered;
      let missing;
      for (let attempt = 0; attempt < 22; attempt += 1) {
        try {
          rendered = await summary();
          missing = renderedFields.find((action) => {
            const observed = action.type === 'alt' ? rendered.alt : rendered.text;
            return !observed.includes(action.value);
          });
          if (!missing) return rendered;
        } catch (error) {
          if (!error.message.includes('Execution context was destroyed')) throw error;
        }
        await page.waitForTimeout(85);
      }
      throw new Error(`Champ absent de l’aperçu : ${missing?.key}, ${missing?.value} ; ${JSON.stringify(rendered)}`);
    };
    const importDoc = async (doc, target) => {
      await page.locator('#project-input').setInputFiles({
        name: 'lettre.courriel.json', mimeType: 'application/json',
        buffer: Buffer.from(JSON.stringify(doc)),
      });
      await page.waitForFunction((name) =>
        window.MailBuilder.doc()?.name === name
        && document.querySelector('#notice').textContent.includes('Import ajouté'),
      doc.name, { timeout: 5500 });
      const id = await page.evaluate((rank) => window.MailBuilder.doc().blocks[rank].id, target);
      await page.locator(`#block-list [data-select="${id}"]`).evaluate((button) => button.click());
      await page.waitForFunction((id) => window.MailBuilder.selected === id, id, {timeout: 3000});
      const actual = await current();
      assert.equal(actual.component, doc.blocks[target].component);
      assert.deepEqual(actual.values, doc.blocks[target].values);
      activeId = actual.id;
      await targetMarker().waitFor({ state: 'attached', timeout: 5000 });
    };
    const move = async (loc) => {
      await loc.scrollIntoViewIfNeeded();
      const bounds = await loc.boundingBox();
      assert(bounds, 'Champ hors cadre');
      const position = {
        x: (await loc.getAttribute('type')) === 'file' ? 78 : bounds.width - 16,
        y: bounds.height - 11,
      };
      await glide({ x: bounds.x + position.x, y: bounds.y + position.y }, 150);
      return position;
    };
    const write = async (loc, text) => {
      await loc.click({ position: await move(loc) });
      await loc.fill(text);
      assert.equal(await loc.inputValue(), text);
    };
    const mode = (value) => page.evaluate((value) => {document.body.dataset.capsule = value}, value);

    await page.context().route(/^https?:/, (route) => route.abort());
    await page.waitForFunction(() => window.MailBuilder?.ready);
    await page.addStyleTag({ content: css });
    await page.evaluate(({title, logos}) => {
      const shell = document.createElement('section');
      shell.id = 'capsule';
      shell.innerHTML = '<h1></h1><aside id="frame-fields">Champs dans l’atelier</aside><aside id="frame-result">Aperçu du courriel</aside><span id="demo-logos"></span>';
      shell.querySelector('h1').textContent = title;
      if (logos) shell.querySelector('#demo-logos').textContent = 'Logos d’exercice';
      document.body.append(shell);
      const note = document.createElement('div');
      note.id = 'file-used';
      document.body.append(note);
    }, {title: fiche.film.title, logos: images.some((a) => a.value.startsWith('@logo'))});

    const rank = Number(component.id.slice(-2));
    const { doc, target } = await page.evaluate(({id, rank}) => {
      const M = window.MailBuilder.Model;
      const title = M.createBlock(5);
      title.values.f0 = 'Permanences de janvier';
      const intro = M.createBlock(19);
      intro.values.f0 = 'Le service ouvre de nouveaux créneaux d’accueil en janvier.';
      const section = M.createBlock(13);
      section.values.f0 = 'Les permanences';
      const target = M.createBlock(id);
      // L’image initiale du catalogue rend possible un remplacement observable.
      for (const f of M.component(id).fields) {
        if (f.type !== 'image' && f.type !== 'url') target.values[f.key] = '';
      }
      let blocks = [title, intro, target];
      if (rank <= 7) blocks = rank === 5 || rank === 6 ? [target, intro] : [target, title, intro];
      if (rank >= 14 && rank <= 17) blocks = [title, section, target];
      return {doc: {...M.create('Lettre des permanences', []), blocks}, target: blocks.indexOf(target)};
    }, {id: component.id, rank});
    const filled = structuredClone(doc);
    filled.name = 'Lettre des permanences — exemple rempli';
    for (const action of actions) {
      if (action.type === 'additional') filled.blocks[target].additionalLinks = [{url: action.url, label: action.value}];
      else filled.blocks[target].values[action.key] = action.type === 'image' ? imageData(action) : action.value;
    }

    await mode('front');
    await glide({x:1883,y:111}, 140);
    await importDoc(filled, target);
    await focusFragment();
    const before = await verifyPreview();
    await at(fiche.scenes[0].narration.start_s + 0.35);
    markAs(fiche.scenes[0], before);

    await at(fiche.scenes[1].narration.start_s - 0.65);
    await importDoc(doc, target);
    await mode('editor');
    for (const [index, step] of steps.entries()) {
      const cue = fiche.scenes[index + 1];
      const start = cue.narration.start_s;
      const span = Math.min(1.05, (cue.narration.duration_s - 1.15) / step.actions.length);
      const stepDetails = [];
      for (const [slot, action] of step.actions.entries()) {
        await at(start + 0.22 + slot * span);
        if (action.type === 'additional') {
          const add = editor.getByRole('button', {name:'Ajouter un lien', exact:true});
          await move(add);
          await add.click();
          await write(field('footer-url-0'), action.url);
          await write(field('footer-label-0'), action.value);
          assert.deepEqual((await current()).additionalLinks, [{url: action.url, label: action.value}]);
          stepDetails.push({field:'lien supplémentaire', url:action.url, value:action.value});
        } else if (action.type === 'image') {
          const original = (await current()).values[action.key];
          const input = field(action.key);
          await move(input);
          await input.setInputFiles(imagePath(action));
          await page.waitForFunction(({key, original}) => {
            const app = window.MailBuilder;
            return app.doc().blocks.find((block) => block.id === app.selected).values[key] !== original;
          }, {key: action.key, original}, {timeout: 2600});
          await page.evaluate((name) => {
            document.querySelector('#file-used').textContent = 'Fichier intégré · ' + name;
          }, path.basename(imagePath(action)));
          stepDetails.push({field:action.key, asset:path.basename(imagePath(action))});
        } else {
          await write(field(action.key), action.value);
          assert.equal((await current()).values[action.key], action.value);
          stepDetails.push({field:action.key, value:action.value});
        }
      }
      await at(start + 0.45);
      markAs(cue, stepDetails);
    }
    await glide({x:1883,y:111}, 180);
    const last = fiche.scenes.at(-1);
    await at(last.narration.start_s - 0.3);
    await mode('front');
    const after = await verifyPreview();
    await focusFragment();
    await at(last.narration.start_s + 0.3);
    markAs(last, after);
    if (after.height > 415) {
      await at(last.narration.start_s + 1.65);
      await focusFragment('end');
    }
    await at(fiche.film.duration_s - 0.2);
    return {observed:seen, details, layoutRevision:2, fileNoteBelow:true, sourceVersions: {builder:'e41c3bf', playwright: require(process.env.FF_PLAYWRIGHT + '/package.json').version}};
  },
});
