// Gestes communs aux parties du film unique. À l'agrandissement z, le film montre la zone de
// 1920/z × 1080/z pixels centrée en largeur, depuis le haut de la fenêtre ; le cartouche des
// sous-titres en couvre le bas, à partir de 86 % de sa hauteur (mesuré sur les planches du
// 30 novembre 2026, marge comprise). Une cible est « dans le cadre » si elle tient au-dessus.
// Défilements par la molette, saisies par de vraies frappes.
const frameFor = (zoom) => { const w = 1920 / zoom, h = 1080 / zoom; return { left: Math.round((1920 - w) / 2), right: Math.round((1920 + w) / 2), top: 0, bottom: Math.round(h * 0.86), height: Math.round(h) }; };

function gestes({ page, at, glide, clickHere, mark, zoom }) {
  if (!zoom) throw new Error('agrandissement attendu');
  const FRAME = frameFor(zoom);
  const GLIDE = 0.6;
  const PARK = { x: FRAME.right - 40, y: 60 };
  const v = (loc) => loc.filter({ visible: true }).first();
  const field = (label) => v(page.getByLabel(label, { exact: true }));
  const btn = (name, exact = false) => v(page.getByRole('button', { name, exact }));
  const block = (prefix) => v(page.locator('[data-select]').filter({ hasText: prefix }));

  // Défilement progressif jusqu'à ce que le haut de la cible soit à la hauteur y.
  const bring = async (locator, y, ms = 900) => {
    const box = await locator.boundingBox();
    const total = box.y - y;
    const steps = Math.max(1, Math.round(ms / 20));
    let done = 0;
    for (let i = 1; i <= steps; i++) {
      const k = i / steps;
      const target = Math.round(total * k * k * (3 - 2 * k));
      await page.mouse.wheel(0, target - done);
      done = target;
      await page.waitForTimeout(20);
    }
    await page.waitForTimeout(150);
  };
  const corner = async (locator) => {
    const box = await locator.boundingBox();
    return { x: Math.round(box.x + Math.min(box.width - 18, 260)), y: Math.round(box.y + box.height - 10) };
  };
  const point = async (locator, atS, name) => {
    // Une cible hors du cadre y est d'abord amenée : sinon le pointeur et le clic tomberaient à côté.
    if (!(await inFrame(locator))) await bring(locator, 250, 600);
    if (atS !== undefined) await at(atS - GLIDE - 0.1);
    await glide(await corner(locator), GLIDE * 1000);
    if (atS !== undefined) await at(atS);
    if (name) mark(name);
  };
  const click = async (locator, atS, name) => {
    await point(locator, atS);
    await clickHere(110);
    if (name) mark(name);
  };
  const typeInto = async (locator, text, delay = 30) => {
    await page.keyboard.press('ControlOrMeta+A');
    await page.keyboard.type(text, { delay });
  };
  const park = () => glide(PARK, 400);
  // Entièrement visible à l'image : dans la zone montrée et au-dessus du cartouche.
  const inFrame = async (locator) => {
    const b = await locator.boundingBox();
    return !!b && b.x >= FRAME.left && b.x + b.width <= FRAME.right && b.y >= FRAME.top && b.y + b.height <= FRAME.bottom;
  };
  // Carton de chapitre, posé par le script au-dessus de la page, dans la zone montrée, puis retiré.
  const carton = async (text, fromS, toS, name) => {
    await at(fromS);
    await page.evaluate(([t, f]) => {
      const d = document.createElement('div');
      d.id = 'ff-carton';
      d.style.cssText = `position:fixed;left:${f.left}px;top:0;width:${f.right - f.left}px;height:${f.height}px;z-index:2147483646;` +
        'background:#f6f6f6;display:flex;align-items:center;justify-content:center;pointer-events:none;' +
        `font-family:Marianne,Arial,sans-serif;padding-bottom:${f.height - f.bottom}px;box-sizing:border-box;`;
      const lines = t.split('\n');
      const p = document.createElement('div');
      lines.forEach((line, i) => { const e = document.createElement(i ? 'p' : 'div'); e.textContent = line; if (i) e.style.cssText = 'margin:14px 0 0;font-size:28px;font-weight:400;color:#161616;'; p.appendChild(e); });
      p.style.cssText = 'margin:0;max-width:1000px;font-size:44px;line-height:1.3;' +
        'font-weight:700;color:#000091;border-left:8px solid #000091;padding:12px 32px;';
      d.appendChild(p);
      document.documentElement.appendChild(d);
    }, [text, FRAME]);
    if (name) mark(name);
    const shown = await page.evaluate(() => document.getElementById('ff-carton')?.innerText.trim());
    await at(toS);
    await page.evaluate(() => document.getElementById('ff-carton')?.remove());
    return shown;
  };
  const apercu = () => page.frameLocator('#preview').locator('body').innerText().then((t) => t.replace(/\s+/g, ' '));
  const href = (text) => page.frameLocator('#preview').locator('a').filter({ hasText: text }).first().getAttribute('href');
  return { FRAME, v, field, btn, block, bring, point, click, typeInto, park, inFrame, carton, apercu, href, GLIDE };
}

module.exports = { gestes, frameFor };
