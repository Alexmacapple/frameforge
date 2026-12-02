// Gestes communs aux captures de l'atelier de courriels (films essai-builder-*).
// Chaque film garde ses propres gestes dans son capture.cjs ; ce module ne fournit que la façon
// de défiler, de viser et de cliquer, pour que tous les films se comportent de la même manière.
//
// Les défilements sont de vrais événements de molette et les saisies de vraies frappes clavier.
// Le film agrandit la capture depuis le haut (film.capture_zoom dans la fiche) : seule une partie
// de la fenêtre est montrée, et le cartouche des sous-titres en couvre le bas. Chaque film amène
// donc la cible de son geste dans le haut de la fenêtre avec bring().
//
// gestes({ page, at, glide, clickHere, mark }, { park }) rend :
//   wheel(distance, ms)        défile de la distance donnée, progressivement ;
//   bring(locator, y, ms)      défile jusqu'à ce que la cible soit à la hauteur y de la fenêtre ;
//   corner(locator)            bas droit de la cible, pour ne masquer ni libellé ni saisie ;
//   click(locator, s, nom)     amène le pointeur, clique à l'instant s du film, horodate si nom ;
//   hover(locator, s)          amène le pointeur à l'instant s, sans cliquer ;
//   retype(texte, délai)       remplace le contenu du champ actif, frappe par frappe ;
//   parkNow()                  range le pointeur au bord de la zone montrée.
const GLIDE_S = 0.7;

module.exports = function gestes({ page, at, glide, clickHere, mark }, { park }) {
  const wheel = async (total, ms) => {
    const steps = Math.max(1, Math.round(ms / 20));
    let done = 0;
    for (let i = 1; i <= steps; i++) {
      const k = i / steps;
      const target = Math.round(total * k * k * (3 - 2 * k));
      await page.mouse.wheel(0, target - done);
      done = target;
      await page.waitForTimeout(20);
    }
    await page.waitForTimeout(120);
  };
  const bring = async (locator, y, ms) => wheel((await locator.boundingBox()).y - y, ms);
  const corner = async (locator) => {
    const box = await locator.boundingBox();
    return { x: box.x + box.width - 18, y: box.y + box.height - 10 };
  };
  const hover = async (locator, atS) => {
    await at(atS - GLIDE_S);
    await glide(await corner(locator), GLIDE_S * 1000);
  };
  const click = async (locator, atS, name) => {
    await hover(locator, atS - 0.1);
    await at(atS);
    await clickHere(110);
    if (name) mark(name);
  };
  const retype = async (text, delay) => {
    await page.keyboard.press('ControlOrMeta+A');
    await page.keyboard.type(text, { delay });
  };
  const parkNow = () => glide(park, 500);
  return { wheel, bring, corner, hover, click, retype, parkNow };
};
