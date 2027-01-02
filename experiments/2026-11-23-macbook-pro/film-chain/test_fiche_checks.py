"""Chaque motif de refus du contrôle de fiche, exercé sur les deux films.

Né de la contre-revue du 23 novembre 2026 (issue 15, constat 7). Un test qui vérifie seulement
qu'un contrôle est en échec ne voit pas la disparition d'un motif quand un autre motif du même
contrôle échoue aussi : chaque test vérifie donc le motif précis, par son texte.
"""

import copy
import importlib
import json
import re
import sys
import unittest
from pathlib import Path
from unittest import mock

CHAIN = Path(__file__).resolve().parent
sys.path.insert(0, str(CHAIN))
m = importlib.import_module("check_manifest")
FILMS = {
    "formulaire": CHAIN.parent / "ff10-second-web-demo-transfer/form-pilot-kokoro",
    "reservation": CHAIN.parent / "ff04-room-booking-film",
}


def details(root, change=None, events=None):
    """Rend {contrôle: (statut, détail)} pour la fiche du film, éventuellement modifiée en mémoire."""
    data = json.loads((root / "provenance-manifest.json").read_text())
    if change:
        change(data)
    return {
        r["check"]: (r["status"], r["detail"])
        for r in m.check_data(data, root, events=events)
        if r["check"] != "open_check"
    }


class FicheCheckTests(unittest.TestCase):
    def expect(self, check, text, change=None, events_change=None):
        for name, root in FILMS.items():
            with self.subTest(film=name):
                events = None
                if events_change:
                    events = json.loads((root / "capture-events.json").read_text())
                    events_change(events)
                status, detail = details(root, change, events)[check]
                self.assertEqual(status, "FAIL", detail)
                self.assertIn(text, detail)

    def test_real_fiches_have_no_failure(self):
        for name, root in FILMS.items():
            with self.subTest(film=name):
                self.assertEqual(
                    [c for c, (s, _) in details(root).items() if s == "FAIL"], []
                )

    def test_empty_authorization(self):
        self.expect(
            "source",
            "autorisation non renseignée",
            lambda d: d["source"].update(authorization="  "),
        )

    def test_invalid_capture_date(self):
        self.expect(
            "source",
            "date de capture invalide",
            lambda d: d["source"].update(captured_on="hier"),
        )

    def test_changed_source(self):
        self.expect(
            "source",
            "source absente ou modifiée",
            lambda d: d["source"].update(sha256="0" * 64),
        )

    def test_unpinned_media(self):
        self.expect(
            "pinned_media",
            "n'est pas figé",
            lambda d: d["scenes"][0]["narration"].update(audio_ref="autre.wav"),
        )

    def test_narration_differs_from_transcript(self):
        self.expect(
            "texts",
            "la transcription diffère",
            lambda d: d["scenes"][0]["narration"].update(text="Autre phrase."),
        )

    def test_embedded_captions_differ_from_fiche(self):
        def change(d):
            d["scenes"][1]["caption"]["start_s"] -= 0.2

        self.expect("composition", "sous-titres incrustés différents", change)
        self.expect("captions", "repères différents", change)

    def test_narration_track_differs_from_composition(self):
        self.expect(
            "composition",
            "pistes de narration différentes",
            lambda d: d["scenes"][1]["narration"].update(duration_s=1.0),
        )

    def test_overlapping_narrations(self):
        def change(d):
            d["scenes"][1]["narration"]["start_s"] = (
                d["scenes"][0]["narration"]["start_s"] + 0.5
            )

        self.expect("timeline", "chevauche la précédente", change)

    def test_narration_beyond_end_of_film(self):
        self.expect(
            "timeline",
            "narration au-delà de la fin du film",
            lambda d: d["film"].update(duration_s=12),
        )

    def test_caption_still_shown_when_the_next_one_starts(self):
        def change(d):
            d["scenes"][0]["caption"]["end_s"] = (
                d["scenes"][1]["caption"]["start_s"] + 0.2
            )

        self.expect("timeline", "sous-titre affiché en même temps", change)

    def test_caption_beyond_end_of_film(self):
        self.expect(
            "timeline",
            "sous-titre au-delà de la fin du film",
            lambda d: d["scenes"][-1]["caption"].update(end_s=60),
        )

    def test_caption_that_ends_with_its_sentence_is_accepted(self):
        # 1,8 + 2,345 vaut 4,1450000000000005 en machine : ce n'est pas un dépassement.
        def change(d):
            scene = d["scenes"][0]
            scene["narration"].update(start_s=1.8, duration_s=2.345)
            scene["caption"].update(start_s=1.8, end_s=4.145)

        for name, root in FILMS.items():
            with self.subTest(film=name):
                self.assertNotIn("n'encadre pas", details(root, change)["timeline"][1])

    def test_caption_not_framing_its_sentence(self):
        def change(d):
            d["scenes"][0]["caption"]["end_s"] = (
                d["scenes"][0]["narration"]["start_s"] + 1.0
            )

        self.expect("timeline", "n'encadre pas la phrase", change)

    def test_gesture_event_absent_from_capture(self):
        self.expect(
            "gestures",
            "événement absent de la capture",
            lambda d: d["scenes"][0]["gesture_events"].append("jamais_arrivé"),
        )

    def test_gestures_out_of_order(self):
        def swap(events):
            first, second = events["events"][1], events["events"][2]
            first["script_s"], second["script_s"] = (
                second["script_s"],
                first["script_s"],
            )

        self.expect("gestures", "gestes dans le désordre", events_change=swap)

    def test_result_outside_its_caption(self):
        def early(events):
            events["events"][-1]["script_s"] = 0.2
            events["events"][-2]["script_s"] = 0.1

        self.expect("gestures", "hors du sous-titre qui l'annonce", events_change=early)

    def test_observed_result_differs(self):
        self.expect(
            "results",
            "résultat observé différent",
            lambda d: d["scenes"][0]["result"].update(expected="autre chose"),
        )

    def test_unknown_approval_status(self):
        self.expect(
            "statuses",
            "statut d'approbation inconnu",
            lambda d: d["film"]["approval"].update(status="PEUT-ETRE"),
        )

    def test_unknown_scene_status(self):
        self.expect(
            "statuses",
            "statut ou type de plan inconnu",
            lambda d: d["scenes"][0].update(evidence_status="vu"),
        )

    def test_unobserved_scene_in_reviewed_film(self):
        self.expect(
            "statuses",
            "scène non observée",
            lambda d: d["scenes"][0].update(evidence_status="planned"),
        )

    def test_approval_document_does_not_name_the_film(self):
        self.expect(
            "approval",
            "ne nomme pas cette version",
            lambda d: d["film"].update(output_sha256="0" * 64),
        )

    def test_changed_fiche_invalidates_approval(self):
        root = FILMS["reservation"]
        self.assertEqual(details(root)["approval"][0], "PASS")
        for change in (
            lambda d: d["source"].update(authorization="Autorisation modifiée"),
            lambda d: d["scenes"][0]["narration"].update(text="Autre narration"),
        ):
            with self.subTest(change=change):
                status, detail = details(root, change)["approval"]
                self.assertEqual(status, "FAIL", detail)
                self.assertIn("fiche approuvée", detail)

    def test_changed_fiche_without_inputs_fingerprint_still_fails_approval(self):
        # Issue 41 : vider inputs_sha256 ne doit pas ramener une fiche modifiée à UNVERIFIED.
        root = FILMS["reservation"]
        for change in (
            lambda d: d["source"].update(authorization="Autorisation modifiée"),
            lambda d: d["scenes"][0]["narration"].update(text="Autre narration"),
        ):
            with self.subTest(change=change):

                def edit(data, change=change):
                    change(data)
                    data["film"]["inputs_sha256"] = None

                status, detail = details(root, edit)["approval"]
                self.assertEqual(status, "FAIL", detail)
                self.assertIn("fiche approuvée", detail)

    def test_every_reviewed_fiche_is_named_by_its_approval_document(self):
        # Issue 41 : un film approuvé ajouté sans ce rattachement échoue au contrôle d'approbation.
        pattern = r"^Empreinte SHA-256 de la fiche : `([0-9a-f]{64})`$"
        reviewed = []
        for fiche in sorted(CHAIN.parent.glob("**/provenance-manifest.json")):
            data = json.loads(fiche.read_text())
            film = data.get("film")
            if not isinstance(film, dict) or film["approval"]["status"] != "REVIEWED":
                continue
            reviewed.append(fiche)
            with self.subTest(film=str(fiche.parent.relative_to(CHAIN.parent))):
                doc = (fiche.parent / film["approval"]["ref"]).read_text()
                self.assertEqual(
                    re.findall(pattern, doc, re.MULTILINE), [m.fiche_fingerprint(data)]
                )
        self.assertTrue(reviewed, "aucune fiche approuvée trouvée")

    def test_an_edited_fiche_cannot_supply_its_own_approval(self):
        root = FILMS["reservation"]

        def change(data):
            data["source"]["authorization"] = "Autorisation modifiée"
            data["film"]["approval"]["fiche_sha256"] = m.fiche_fingerprint(data)

        status = details(root, change)
        self.assertEqual(status["schema"][0], "FAIL")

    def test_clip_duration_differs_from_its_slot(self):
        def change(d):
            d["scenes"][0]["narration"]["duration_s"] += 0.5

        self.expect("measured_audio", "durée réelle", change)

    def test_local_film_differs_from_fiche(self):
        self.expect(
            "output_film",
            "empreinte du film différente",
            lambda d: d["film"].update(output_sha256="1" * 64),
        )

    def test_observed_scene_whose_key_is_absent_from_the_journal(self):
        # Issue 15, constat 5 : « observé » sans observation ne peut pas répondre PASS.
        def change(d):
            d["scenes"][0]["result"]["observed_key"] = "cle_absente"
            d["scenes"][0]["result"]["expected"] = None

        self.expect("results", "clé observée absente du journal", change)

    def test_observed_scene_without_expected_value(self):
        self.expect(
            "results",
            "résultat attendu non renseigné",
            lambda d: d["scenes"][0]["result"].update(expected=None),
        )

    def test_expected_value_is_compared_strictly(self):
        # True et 1 sont égaux en Python ; ce ne sont pas le même résultat observé.
        root = FILMS["reservation"]
        status, detail = details(
            root, lambda d: d["scenes"][1]["result"].update(expected=1)
        )["results"]
        self.assertEqual(status, "FAIL", detail)
        self.assertIn("résultat observé différent", detail)

    def test_local_source_cannot_be_declared_without_fingerprint(self):
        self.expect(
            "source",
            "source locale sans empreinte",
            lambda d: d["source"].update(sha256=None),
        )

    def test_reviewed_film_without_journal_fails(self):
        # Décision du 24 novembre 2026 (issue 15) : sans journal, rien ne prouve ce qu'un film
        # approuvé dit avoir observé. Ce n'est plus un simple manque.
        for status in ("REVIEWED", "APPROVED_FOR_RELEASE"):

            def change(d, status=status):
                d["capture"].update(events_ref=None)
                d["film"]["approval"]["status"] = status

            self.expect(
                "statuses", f"film {status} sans journal de capture lisible", change
            )

    def test_draft_film_without_journal_stays_unverified(self):
        def change(d):
            d["capture"].update(events_ref=None)
            d["film"]["approval"]["status"] = "DRAFT"

        for name, root in FILMS.items():
            with self.subTest(film=name):
                found = details(root, change)
                self.assertEqual(found["statuses"][0], "UNVERIFIED", found["statuses"])
                self.assertIn("sans journal de capture lisible", found["statuses"][1])

    def test_inputs_changed_since_the_approved_render(self):
        # Constat de l'expérience de révision et reprise : une approbation périmée répondait PASS.
        self.expect(
            "approval",
            "les entrées ont changé depuis le rendu du film approuvé",
            lambda d: d["film"].update(inputs_sha256="0" * 64),
        )

    def test_approved_film_without_inputs_fingerprint_is_not_reported_as_passed(self):
        # Fiche approuvée telle quelle, sans empreinte des entrées : le document d'approbation
        # nomme l'empreinte de cette fiche-là. C'est un manque déclaré, pas une modification.
        def legacy(data):
            data["film"]["inputs_sha256"] = None

        for name, root in FILMS.items():
            with self.subTest(film=name):
                data = json.loads((root / "provenance-manifest.json").read_text())
                legacy(data)
                doc = (root / data["film"]["approval"]["ref"]).resolve()
                read_text = Path.read_text

                def approved_as_is(path, *args, doc=doc, data=data, read_text=read_text, **kwargs):
                    text = read_text(path, *args, **kwargs)
                    if path.resolve() != doc:
                        return text
                    return re.sub(
                        r"^(Empreinte SHA-256 de la fiche : `)[0-9a-f]{64}(`)$",
                        lambda match: match[1] + m.fiche_fingerprint(data) + match[2],
                        text,
                        flags=re.MULTILINE,
                    )

                with mock.patch.object(Path, "read_text", approved_as_is):
                    found = details(root, legacy)
                self.assertEqual(found["approval"][0], "UNVERIFIED", found["approval"])
                self.assertIn("entrées non figées", found["approval"][1])

    def test_inputs_fingerprint_erased_after_approval_fails(self):
        # Issue 41 : effacer ce champ modifie la fiche approuvée.
        self.expect(
            "approval",
            "fiche approuvée",
            lambda d: d["film"].update(inputs_sha256=None),
        )

    def test_real_films_are_fully_verified_when_their_media_is_here(self):
        for name, root in FILMS.items():
            with self.subTest(film=name):
                fiche = json.loads((root / "provenance-manifest.json").read_text())
                needed = [fiche["film"]["output_ref"], fiche["capture"]["media_ref"]]
                missing = [ref for ref in needed if not (root / ref).is_file()]
                if missing:
                    self.skipTest(
                        f"médias non versionnés absents ({missing}) : fiche non vérifiée en entier"
                    )
                got = details(root)
                for check in ("pinned_media", "measured_audio", "output_film"):
                    self.assertEqual(got[check][0], "PASS", (check, got[check]))

    def test_draft_film_is_not_concerned(self):
        for name, root in FILMS.items():
            with self.subTest(film=name):

                def change(d):
                    d["film"].update(inputs_sha256=None, output_sha256=None)
                    d["film"]["approval"] = {"status": "DRAFT", "ref": None}

                self.assertEqual(details(root, change)["approval"][0], "PASS")

    def test_validated_voice_is_optional_and_has_a_known_shape(self):
        # Issue 134 : réglages de voix validés par l'auteur, lus par la recette.
        def schema(part, value):
            data = json.loads(
                (FILMS["reservation"] / "provenance-manifest.json").read_text()
            )
            scene = data["scenes"][1]
            if part == "scene":
                scene["narration"] = value
            else:
                scene[part]["voice_settings"] = value
            try:
                return m.schema_problems(data)
            except Exception as crash:
                self.fail(f"plantage au lieu d'un refus : {crash!r}")

        for value in ({"voice": "nina"}, {"voice": "ff_siwis", "speed": 1.2}):
            with self.subTest(accepted=value):
                self.assertEqual(schema("narration", value), [])
        refused = [None, {}, [], "nina", {"voice": ""}, {"voice": " nina"}]
        refused += [{"voice": None}, {"speed": True}, {"voice": {"name": "nina"}}]
        shape = ["scène 2.narration : réglages de voix de forme inattendue"]
        for value in refused:
            with self.subTest(refused=value):
                self.assertEqual(schema("narration", value), shape)
        # Ailleurs que dans la phrase, ou à la place de la phrase, le champ reste refusé.
        for part in ("caption", "result"):
            with self.subTest(part=part):
                self.assertEqual(
                    schema(part, {"voice": "nina"}),
                    [
                        f"scène 2.{part} : champs inattendus ou manquants ['voice_settings']"
                    ],
                )
        for value in (None, 3, "voice_settings", ["voice_settings"]):
            with self.subTest(narration=value):
                self.assertEqual(
                    schema("scene", value),
                    [
                        "scène 2.narration : champs inattendus ou manquants ['objet attendu']"
                    ],
                )

    def test_voice_validated_after_the_approval_invalidates_it(self):
        # La référence et le rapport changés ensemble : l'approbation, elle, ne suit pas.
        for name, root in FILMS.items():
            with self.subTest(film=name):
                seen = details(
                    root,
                    lambda d: d["scenes"][0]["narration"].update(
                        voice_settings={"voice": "am_adam"}
                    ),
                )
                status, detail = seen.get("approval", ("absent", ""))
                self.assertEqual(status, "FAIL")
                self.assertIn("la fiche approuvée ne correspond plus", detail)

    def test_unknown_field(self):
        for name, root in FILMS.items():
            with self.subTest(film=name):
                data = copy.deepcopy(
                    json.loads((root / "provenance-manifest.json").read_text())
                )
                data["scenes"][0]["humeur"] = "calme"
                results = m.check_data(data, root)
                self.assertEqual(
                    [(r["check"], r["status"]) for r in results], [("schema", "FAIL")]
                )


if __name__ == "__main__":
    unittest.main()
