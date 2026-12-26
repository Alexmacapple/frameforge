"""Dépôt d'une capture : rien n'est écrasé, rien n'est écrit hors du dossier visé.

Le navigateur est remplacé par un faux module Playwright (FF_PLAYWRIGHT) qui dépose une courte
vidéo ; ffmpeg et capture_lib.cjs sont les vrais. Né du soupçon de l'issue 15 : un lien
symbolique cassé au nom de la capture passait le contrôle d'existence.
"""

import hashlib
import json
import os
import shutil
import subprocess
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

CHAIN = Path(__file__).resolve().parent

FAKE_PLAYWRIGHT = """
const fs = require('fs');
const path = require('path');
// FF_TEST_SEEN : fichier où le faux navigateur note les options qu'il a reçues.
const seen = {};
const note = (key, value) => {
  seen[key] = value;
  if (process.env.FF_TEST_SEEN) fs.writeFileSync(process.env.FF_TEST_SEEN, JSON.stringify(seen));
};
const chromium = {
  launch: async (options) => (note('launch', options), {
    close: async () => {},
    newContext: async ({ recordVideo, ...context }) => (note('context', context), {
      addInitScript: async () => {},
      close: async () => {},
      newPage: async () => ({
        goto: async () => {},
        waitForTimeout: async () => {},
        mouse: { move: async () => {}, click: async () => {} },
        video: () => ({
          path: async () => {
            const taken = path.join(recordVideo.dir, 'prise.webm');
            fs.copyFileSync(process.env.FF_TEST_CLIP, taken);
            return taken;
          },
        }),
      }),
    }),
  }),
};
module.exports = { chromium };
"""

DRIVER = """
const { record } = require(process.argv[2]);
record({
  filmDir: process.argv[3],
  url: 'about:blank',
  durationS: 1,
  mediaRef: process.argv[4] || 'capture.mp4',
  eventsRef: process.argv[5] || 'capture-events.json',
  play: async () => {
    const intruder = process.env.FF_TEST_INTRUDER;
    if (intruder) require('fs').writeFileSync(intruder, 'autre');
    return process.env.FF_TEST_BLIND ? {} : { observed: { done: true } };
  },
});
"""


@unittest.skipUnless(
    shutil.which("node") and shutil.which("ffmpeg"), "node et ffmpeg requis"
)
class CaptureDepositTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.shared = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.shared.cleanup)
        shared = Path(cls.shared.name)
        cls.clip = shared / "clip.webm"
        subprocess.run(
            ["ffmpeg", "-v", "error", "-f", "lavfi", "-i"]
            + ["color=c=gray:s=320x180:r=30:d=1", str(cls.clip)],
            check=True,
        )
        (shared / "playwright").mkdir()
        (shared / "playwright" / "index.js").write_text(FAKE_PLAYWRIGHT)
        cls.driver = shared / "drive.cjs"
        cls.driver.write_text(DRIVER)

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.film = Path(tmp.name) / "film"
        self.film.mkdir()
        self.outside = Path(tmp.name) / "ailleurs"
        self.outside.mkdir()

    def capture(self, *refs, **extra_env):
        shared = Path(self.shared.name)
        return subprocess.run(
            ["node", self.driver, CHAIN / "capture_lib.cjs", self.film, *refs],
            env={
                "PATH": os.environ["PATH"],
                "FF_PLAYWRIGHT": str(shared / "playwright"),
                "FF_TEST_CLIP": str(self.clip),
                **extra_env,
            },
            check=False,
            capture_output=True,
            text=True,
            timeout=120,
        )

    def left_in_film(self):
        return sorted(
            str(p.relative_to(self.film)) for p in self.film.rglob("*") if p.is_file()
        )

    def test_capture_is_deposited_with_its_journal_and_raw_take(self):
        done = self.capture()
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(
            self.left_in_film(),
            ["capture-events.json", "capture.mp4", "media/capture-pointer.webm"],
        )
        journal = json.loads((self.film / "capture-events.json").read_text())
        self.assertEqual(journal["observed"], {"done": True})

    def test_browser_language_is_asked_only_when_requested(self):
        """FF_CAPTURE_LANG demande le Chromium complet dans cette langue et le note au journal ;
        sans elle, le navigateur est lancé comme avant et le journal n'en dit rien."""
        seen = self.outside / "options.json"
        done = self.capture(FF_TEST_SEEN=str(seen))
        self.assertEqual(done.returncode, 0, done.stderr)
        plain = json.loads(seen.read_text())
        self.assertEqual(plain["launch"], {"headless": True})
        self.assertNotIn("locale", plain["context"])
        self.assertNotIn(
            "browser_lang", json.loads((self.film / "capture-events.json").read_text())
        )

        shutil.rmtree(self.film)
        self.film.mkdir()
        done = self.capture(FF_TEST_SEEN=str(seen), FF_CAPTURE_LANG="fr-FR")
        self.assertEqual(done.returncode, 0, done.stderr)
        french = json.loads(seen.read_text())
        self.assertEqual(
            french["launch"],
            {"headless": True, "channel": "chromium", "args": ["--lang=fr-FR"]},
        )
        self.assertEqual(french["context"]["locale"], "fr-FR")
        self.assertEqual(french["context"]["viewport"], {"width": 1920, "height": 1080})
        self.assertEqual(
            json.loads((self.film / "capture-events.json").read_text())["browser_lang"],
            "fr-FR",
        )

    def test_prepared_state_is_loaded_only_when_requested_and_noted(self):
        """FF_CAPTURE_STATE ouvre la page sur un état de navigateur préparé (newsletters d'un
        chapitre précédent) et note au journal le nom et l'empreinte du fichier ; sans elle, le
        contexte part vide et le journal n'en dit rien. Un état illisible est refusé."""
        seen = self.outside / "options.json"
        done = self.capture(FF_TEST_SEEN=str(seen))
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertNotIn("storageState", json.loads(seen.read_text())["context"])
        self.assertNotIn(
            "prepared_state",
            json.loads((self.film / "capture-events.json").read_text()),
        )

        state = self.outside / "etat.json"
        state.write_text('{"cookies": [], "origins": []}')
        shutil.rmtree(self.film)
        self.film.mkdir()
        done = self.capture(FF_TEST_SEEN=str(seen), FF_CAPTURE_STATE=str(state))
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(
            json.loads(seen.read_text())["context"]["storageState"], str(state)
        )
        noted = json.loads((self.film / "capture-events.json").read_text())[
            "prepared_state"
        ]
        self.assertEqual(noted["file"], "etat.json")
        self.assertEqual(
            noted["sha256"], hashlib.sha256(state.read_bytes()).hexdigest()
        )

        state.write_text("pas du JSON")
        shutil.rmtree(self.film)
        self.film.mkdir()
        done = self.capture(FF_CAPTURE_STATE=str(state))
        self.assertNotEqual(done.returncode, 0)
        self.assertEqual(self.left_in_film(), [])

    def test_capture_without_observed_result_is_refused(self):
        blind = self.capture(FF_TEST_BLIND="1")
        self.assertEqual(blind.returncode, 1)
        self.assertIn("champ observed", blind.stderr)
        self.assertEqual(self.left_in_film(), [])

    def test_capture_is_removed_when_its_journal_cannot_be_deposited(self):
        # Le nom du journal est pris pendant la prise, après le contrôle du début.
        journal = self.film / "capture-events.json"
        done = self.capture(FF_TEST_INTRUDER=str(journal))
        self.assertEqual(done.returncode, 1)
        self.assertIn("EEXIST", done.stderr)
        self.assertEqual(self.left_in_film(), ["capture-events.json"])
        self.assertEqual(journal.read_text(), "autre")

    def test_second_capture_is_refused_and_the_first_is_kept(self):
        self.assertEqual(self.capture().returncode, 0)
        first = (self.film / "capture.mp4").read_bytes()
        again = self.capture()
        self.assertEqual(again.returncode, 1)
        self.assertIn("capture existante, non écrasée", again.stderr)
        self.assertEqual((self.film / "capture.mp4").read_bytes(), first)

    def test_dangling_link_at_a_deposit_name_is_refused_before_anything_is_written(
        self,
    ):
        for name in ("capture.mp4", "capture-events.json"):
            with self.subTest(name=name):
                link = self.film / name
                link.symlink_to(self.outside / name)
                refused = self.capture()
                self.assertEqual(refused.returncode, 1)
                self.assertIn("capture existante, non écrasée", refused.stderr)
                self.assertEqual(list(self.outside.iterdir()), [])
                self.assertEqual(self.left_in_film(), [])
                link.unlink()

    def test_raw_take_never_goes_through_a_link(self):
        (self.film / "media").mkdir()
        (self.film / "media" / "capture-pointer.webm").symlink_to(
            self.outside / "prise.webm"
        )
        done = self.capture()
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(list(self.outside.iterdir()), [])
        self.assertTrue((self.film / "media" / "capture-pointer-2.webm").is_file())

    def test_media_folder_that_is_a_link_is_refused(self):
        (self.film / "media").symlink_to(self.outside, target_is_directory=True)
        refused = self.capture()
        self.assertEqual(refused.returncode, 1)
        self.assertIn("media est un lien", refused.stderr)
        self.assertEqual(list(self.outside.iterdir()), [])
        self.assertEqual(self.left_in_film(), [])

    def test_reference_that_leaves_the_film_is_refused(self):
        # Revue Codex du 24 novembre 2026, constat 2 : le nom de la capture ou du journal
        # pouvait désigner un fichier hors du dossier du film.
        outside = str(self.outside / "capture.mp4")
        for refs in (
            ("../ailleurs/capture.mp4",),
            ("capture.mp4", "../ailleurs/journal.json"),
            (outside,),
            ("sous/../../ailleurs/capture.mp4",),
        ):
            with self.subTest(refs=refs):
                refused = self.capture(*refs)
                self.assertEqual(refused.returncode, 1)
                self.assertIn("hors du dossier de la capture", refused.stderr)
                self.assertEqual(list(self.outside.iterdir()), [])
                self.assertEqual(self.left_in_film(), [])

    def test_reference_through_a_linked_folder_is_refused(self):
        (self.film / "exports").symlink_to(self.outside, target_is_directory=True)
        for refs in (
            ("exports/capture.mp4",),
            ("capture.mp4", "exports/journal.json"),
        ):
            with self.subTest(refs=refs):
                refused = self.capture(*refs)
                self.assertEqual(refused.returncode, 1)
                self.assertIn("hors du dossier de la capture", refused.stderr)
                self.assertEqual(list(self.outside.iterdir()), [])
                self.assertEqual(self.left_in_film(), [])

    def test_backslash_is_an_ordinary_character_in_a_name(self):
        # Seconde revue de Codex, constat 12 : sur macOS et Linux, « \\ » n'est pas un séparateur.
        done = self.capture("prise\\..\\capture.mp4")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIn("prise\\..\\capture.mp4", self.left_in_film())

    def test_reference_in_a_real_subfolder_is_deposited(self):
        (self.film / "prises").mkdir()
        done = self.capture("prises/capture.mp4", "prises/journal.json")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(
            self.left_in_film(),
            ["media/capture-pointer.webm", "prises/capture.mp4", "prises/journal.json"],
        )


WAITING_PAGE = """<!doctype html><html lang="fr"><meta charset="utf-8"><title>attente</title>
<button id="go">Envoyer</button><p id="result"></p>
<script>
window.stamps = {};
document.getElementById('go').addEventListener('click', () => {
  setTimeout(() => {
    document.getElementById('result').textContent = 'fait';
    document.getElementById('result').classList.add('confirmed');
    window.stamps.done = Date.now();
  }, 1000);
});
</script></html>
"""

WAITING_DRIVER = """
const { record } = require(process.argv[2]);
record({
  filmDir: process.argv[3],
  url: 'file://' + process.argv[4],
  durationS: 2,
  mediaRef: 'capture.mp4',
  eventsRef: 'capture-events.json',
  play: async ({ page, appear }) => {
    await page.click('#go');
    await appear('#result.confirmed');
    const seen = Date.now();
    const done = await page.evaluate(() => window.stamps.done);
    return { observed: { result: await page.locator('#result').innerText() }, late_ms: seen - done };
  },
});
"""

REAL_PLAYWRIGHT = Path(
    os.environ.get("FF_PLAYWRIGHT")
    or Path.home() / ".local/share/shipguard-runtime/node_modules/playwright"
)


@unittest.skipUnless(
    shutil.which("node") and shutil.which("ffmpeg") and REAL_PLAYWRIGHT.is_dir(),
    "node, ffmpeg et Playwright requis",
)
class AwaitedResultTests(unittest.TestCase):
    """Vrai navigateur : la date d'un résultat attendu est celle de son apparition."""

    def test_awaited_result_is_dated_within_a_few_frames_of_the_page(self):
        # locator.waitFor espace ses essais jusqu'à une demi-seconde : mesuré de 290 à 490 ms de
        # retard sur cette même page. appear vérifie à chaque image.
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        (root / "page.html").write_text(WAITING_PAGE)
        (root / "drive.cjs").write_text(WAITING_DRIVER)
        (root / "film").mkdir()
        done = subprocess.run(
            ["node", root / "drive.cjs", CHAIN / "capture_lib.cjs"]
            + [root / "film", root / "page.html"],
            env={"PATH": os.environ["PATH"], "FF_PLAYWRIGHT": str(REAL_PLAYWRIGHT)},
            check=False,
            capture_output=True,
            text=True,
            timeout=120,
        )
        self.assertEqual(done.returncode, 0, done.stderr)
        journal = json.loads((root / "film" / "capture-events.json").read_text())
        self.assertEqual(journal["observed"], {"result": "fait"})
        self.assertGreaterEqual(journal["late_ms"], 0)
        self.assertLess(journal["late_ms"], 100)


FRAMED_PAGE = """<!doctype html><html lang="fr"><meta charset="utf-8"><title>cadre</title>
<body style="margin:0"><p>page</p>
<iframe id="inner" sandbox="allow-scripts" srcdoc="<p>cadre isolé</p>"
  style="position:absolute;left:400px;top:300px;width:600px;height:400px;border:0"></iframe>
</body></html>
"""

FRAMED_DRIVER = """
const { record } = require(process.argv[2]);
record({
  filmDir: process.argv[3],
  url: 'file://' + process.argv[4],
  durationS: 2,
  mediaRef: 'capture.mp4',
  eventsRef: 'capture-events.json',
  play: async ({ page, glide }) => {
    const where = () => page.evaluate(() => document.getElementById('ff-pointer').style.transform);
    const inner = page.frames().find((f) => f !== page.mainFrame());
    await glide({ x: 200, y: 100 }, 60);
    const outside = await where();
    await glide({ x: 700, y: 500 }, 200);
    await page.waitForTimeout(100);
    const inside = await where();
    const dots_in_frame = await inner.evaluate(() => document.querySelectorAll('#ff-pointer').length);
    await glide({ x: 1200, y: 900 }, 200);
    return { observed: { outside, inside, dots_in_frame, back_outside: await where() } };
  },
});
"""


@unittest.skipUnless(
    shutil.which("node") and shutil.which("ffmpeg") and REAL_PLAYWRIGHT.is_dir(),
    "node, ffmpeg et Playwright requis",
)
class FramedPointerTests(unittest.TestCase):
    """Vrai navigateur : un seul pointeur, même au-dessus d'un cadre isolé de la page."""

    def test_pointer_over_a_sandboxed_frame_is_drawn_once_by_the_page(self):
        # Avant correction, le cadre dessinait son propre pointeur et le gardait après le départ de
        # la souris, pendant que celui de la page restait au bord du cadre : deux pastilles à l'image.
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        (root / "page.html").write_text(FRAMED_PAGE)
        (root / "drive.cjs").write_text(FRAMED_DRIVER)
        (root / "film").mkdir()
        done = subprocess.run(
            ["node", root / "drive.cjs", CHAIN / "capture_lib.cjs"]
            + [root / "film", root / "page.html"],
            env={"PATH": os.environ["PATH"], "FF_PLAYWRIGHT": str(REAL_PLAYWRIGHT)},
            check=False,
            capture_output=True,
            text=True,
            timeout=120,
        )
        self.assertEqual(done.returncode, 0, done.stderr)
        observed = json.loads((root / "film" / "capture-events.json").read_text())[
            "observed"
        ]
        self.assertEqual(observed["outside"], "translate(200px, 100px)")
        self.assertEqual(observed["inside"], "translate(700px, 500px)")
        self.assertEqual(observed["dots_in_frame"], 0)
        self.assertEqual(observed["back_outside"], "translate(1200px, 900px)")


TARGET_PAGE = """<!doctype html><html lang="fr"><meta charset="utf-8"><title>cible</title>
<style>button{display:block;margin:20px;padding:12px}</style>%s
<script>
document.addEventListener('click', (e) => {
  const kind = e.target.closest('[data-kind]')?.dataset.kind;
  if (kind) fetch('/' + kind, { method: 'POST' }).then(() => { document.body.dataset.sent = kind; });
});
</script></html>
"""
COPY = '<button data-kind="copie">Envoyer une copie</button>'
SEND = '<button data-kind="envoi"><span>Envoyer</span></button>'

TARGET_DRIVER = """
const { record } = require(process.argv[2]);
record({
  filmDir: process.argv[3],
  url: process.argv[4],
  durationS: 1,
  mediaRef: 'capture.mp4',
  eventsRef: 'capture-events.json',
  play: async ({ page, aim, glide, clickHere }) => {
    const target = await aim(process.argv[5], process.argv[6],
      ...(process.argv[8] ? [page.frameLocator(process.argv[8])] : []));
    const box = await target.boundingBox();
    await glide({ x: box.x + box.width / 2, y: box.y + box.height / 2 }, 60);
    // Ce qui arrive à la page entre la visée et le clic.
    await page.evaluate(process.argv[7]);
    await clickHere(20, target);
    await page.waitForSelector('body[data-sent]', { timeout: 3000 });
    return { observed: { sent: await page.evaluate(() => document.body.dataset.sent) } };
  },
});
"""


@unittest.skipUnless(
    shutil.which("node") and shutil.which("ffmpeg") and REAL_PLAYWRIGHT.is_dir(),
    "node, ffmpeg et Playwright requis",
)
class AimedTargetTests(unittest.TestCase):
    """Vrai navigateur : la prise s'arrête si la cible du clic est douteuse (issue 105).

    Le serveur note les envois reçus : la preuve ne vient ni de la page ni du journal."""

    def play(self, body, role="button", name="Envoyer", meanwhile="0", frame=""):
        received = []

        class Handler(BaseHTTPRequestHandler):
            def do_GET(self):
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.end_headers()
                self.wfile.write((TARGET_PAGE % body).encode())

            def do_POST(self):
                received.append(self.path[1:])
                self.send_response(204)
                self.end_headers()

            def log_message(self, *args):
                pass

        server = HTTPServer(("127.0.0.1", 0), Handler)
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        (root / "drive.cjs").write_text(TARGET_DRIVER)
        (root / "film").mkdir()
        done = subprocess.run(
            ["node", root / "drive.cjs", CHAIN / "capture_lib.cjs", root / "film"]
            + [f"http://127.0.0.1:{server.server_port}/", role, name, meanwhile, frame],
            env={"PATH": os.environ["PATH"], "FF_PLAYWRIGHT": str(REAL_PLAYWRIGHT)},
            check=False,
            capture_output=True,
            text=True,
            timeout=120,
        )
        files = [f.name for f in (root / "film").rglob("*") if f.is_file()]
        return done, received, files

    def assert_refused(self, reason, *args, **kwargs):
        done, received, files = self.play(*args, **kwargs)
        self.assertEqual(done.returncode, 1, done.stderr)
        self.assertIn(reason, done.stderr)
        self.assertEqual(received, [])
        self.assertEqual(files, [])

    def test_the_exact_name_wins_over_a_neighbour_placed_first(self):
        hidden = f"<div hidden>{SEND}</div>"
        for body in (COPY + SEND, SEND + COPY, hidden + COPY + SEND):
            with self.subTest(body=body):
                done, received, files = self.play(body)
                self.assertEqual(done.returncode, 0, done.stderr)
                self.assertEqual(received, ["envoi"])
                self.assertIn("capture.mp4", files)

    def test_a_checkbox_may_be_clicked_through_its_label(self):
        box = '<label data-kind="option"><input type="checkbox"> Avec copie</label>'
        # La case ne reçoit plus les clics : c'est son libellé qui se trouve sous le pointeur.
        inert = "document.querySelector('input').style.pointerEvents = 'none'"
        done, received, _ = self.play(box, "checkbox", "Avec copie", inert)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(set(received), {"option"})

    def test_a_renamed_target_is_refused(self):
        renamed = SEND.replace("Envoyer", "Transmettre")
        self.assert_refused("cible refusée : button « Envoyer »", COPY + renamed)

    def test_a_target_without_a_name_is_refused(self):
        self.assert_refused("aim attend le nom exact", SEND, name=" ")

    def test_a_target_no_longer_displayed_is_refused(self):
        # « contents » garde l'élément et son nom, mais lui retire sa boîte.
        gone = "document.querySelector('button').style.display = 'contents'"
        self.assert_refused("plus affichée", SEND, meanwhile=gone)

    def test_twin_targets_are_refused(self):
        self.assert_refused("cible refusée : button « Envoyer »", SEND + SEND)

    def test_a_target_covered_before_the_click_is_refused(self):
        cover = (
            "document.body.insertAdjacentHTML('beforeend',"
            '\'<div data-kind="voile" style="position:fixed;inset:0"></div>\')'
        )
        self.assert_refused("autre élément sous le pointeur", SEND, meanwhile=cover)

    def framed(self, depth=1):
        """La cible, dans un cadre de la page, ou dans un cadre de ce cadre."""
        send = "parent" + ".parent" * (depth - 1)
        body = (
            f'<button onclick="{send}.document.body.click();'
            f"{send}.fetch('/envoi',{{method:'POST'}})"
            f".then(()=>{{{send}.document.body.dataset.sent='envoi'}})\">Envoyer</button>"
        )
        for _ in range(depth):
            body = (
                '<iframe style="margin:30px;width:500px;height:300px" srcdoc="'
                + body.replace("&", "&amp;").replace('"', "&quot;")
                + '"></iframe>'
            )
        return body

    def test_a_target_inside_a_frame_is_clicked(self):
        for depth, frame in (
            (1, "iframe"),
            (2, "iframe >> internal:control=enter-frame >> iframe"),
        ):
            with self.subTest(depth=depth):
                done, received, _ = self.play(self.framed(depth), frame=frame)
                self.assertEqual(done.returncode, 0, done.stderr)
                self.assertEqual(received, ["envoi"])

    def test_a_frame_covered_by_the_page_is_refused(self):
        cover = (
            "document.body.insertAdjacentHTML('beforeend',"
            '\'<div data-kind="voile" style="position:fixed;inset:0"></div>\')'
        )
        self.assert_refused(
            "autre élément sous le pointeur",
            self.framed(),
            meanwhile=cover,
            frame="iframe",
        )

    def test_a_target_that_moved_before_the_click_is_refused(self):
        move = "document.querySelector('button').style.marginTop = '400px'"
        self.assert_refused("autre élément sous le pointeur", SEND, meanwhile=move)

    def test_a_target_renamed_before_the_click_is_refused(self):
        rename = "document.querySelector('button').textContent = 'Transmettre'"
        self.assert_refused("Timeout", SEND, meanwhile=rename)


if __name__ == "__main__":
    unittest.main()
