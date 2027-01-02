"""Protections des outils que les suites du garde et de la fiche ne lancent pas, pour mutation_check.py.

Chaque outil est essayé avec ses propres tests seulement : rejouer toute la chaîne n'apprendrait rien
de plus. Les pilotes guarded_hyperframes.py et guarded_hyperframes_v3.py, archivés, n'y sont pas.
"""

import re
from pathlib import Path

CHAIN = Path(__file__).resolve().parent
RENDER = "../ff10-hyperframes-guarded-integration/guarded_hyperframes_v2.py"
VOICES = ("test_corriger_narration", "test_synthesize_kokoro")
# Outil : ses suites de tests, de la plus courte à la plus longue.
TOOLS = {
    "narration_paths.py": (*VOICES, "test_synthesize_libra", "test_recette"),
    "synthesize_kokoro.py": VOICES,
    "synthesize_libra.py": ("test_corriger_narration", "test_synthesize_libra"),
    "synthesize_qwen.py": ("test_corriger_narration", "test_synthesize_qwen"),
    "controler_narration.py": ("test_controler_narration", "test_recette"),
    "capture_lib.cjs": ("test_capture_lib",),
    "copier_approuves.py": ("test_copier_approuves",),
    "recette.py": ("test_recette",),
    "comparer_rendus.py": ("test_comparer_rendus",),
    "content_check.py": ("test_content_check", "test_recette"),
    "composition_check.py": ("test_composition_check",),
    "contact_sheet.py": ("test_soustitres_v3",),
    "measure_audio.py": ("test_measure_audio",),
    "retouche_locale.py": ("test_retouche_locale",),
    "atomic_text.py": (
        "test_repin",
        "test_guard_main",
        "test_review_findings",
        "test_codex_findings",
        "test_outils_fiche",
    ),
    RENDER: ("test_rendu_garde", "test_rendu_hors_ligne", "test_interruption"),
}
# Outils du garde et de la fiche : mutation_check.py retire leurs refus, seul leur code de sortie est ici.
COMMANDS = (
    "film_guard.py",
    "check_manifest.py",
    "build_from_fiche.py",
    "repin.py",
    "place_cues.py",
    "witness_reference.py",
)
NOTHING = "(lambda *_: None)("
# Écritures d'un refus : (motif, remplacement). Le motif est retrouvé tel quel dans le fichier.
PYTHON = (
    (r"raise (?:\w+Error|KeyboardInterrupt)\(", lambda old: old.removeprefix("raise ")),
    (
        r"\b(?:problemes|problems|alertes|missing|manques|ecarts|reasons|reserves|inconnues)\.append\(",
        lambda old: NOTHING,
    ),
    (r'\bout\.append\((?=f?"(?:lint|runtime|layout|contrast)_)', lambda old: NOTHING),
    (r'report\["problems"\]\.append\(', lambda old: NOTHING),
    (r"\becarts \+= \[", lambda old: "ecarts += [] and ["),
    (
        r'\n +(?:conclure|mesurer|noter)\(\s*"',
        lambda old: re.sub(r"\w+\(", NOTHING, old),
    ),
    # Verdict de la commande : un refus qui rendrait 0 passerait pour un succès.
    (r"\n        return [12]\n", lambda old: "\n        return 0\n"),
    (r"\n    return [12] if ", lambda old: "\n    return 0 if "),
    (r"\n    return 0 if [^\n]* else 1\n", lambda old: "\n    return 0\n"),
)
SCRIPT = (
    (r"throw new Error\(", lambda old: "void new Error("),
    (r"\brefuse\(target, ", lambda old: "void (target, "),
)
# Protections qui ne s'écrivent pas comme un refus : (outil, nom, ancien texte, nouveau texte).
OTHERS = (
    ("check_manifest.py", "code d'échec", 'return 1 if "FAIL" in states', 'return 0 if "FAIL" in states'),
    ("check_manifest.py", "code non vérifié", 'else 2 if "UNVERIFIED" in states', 'else 0 if "UNVERIFIED" in states'),
    ("narration_paths.py", "retrait après panne", "                target.unlink()\n", "                pass\n"),
    ("narration_paths.py", "ancien son mis de côté", "os.link(film / name, aside / name)", "pass"),
    ("narration_paths.py", "ancien son remis", "os.replace(aside / name, film / name)", "pass"),
    ("narration_paths.py", "nouveau son retiré", "(film / name).unlink(missing_ok=True)", "pass"),
    ("narration_paths.py", "jamais écraser", "os.link(staged / name, film / name)", "os.replace(staged / name, film / name)"),
    ("synthesize_qwen.py", "silence final", "np.concatenate([*parts, silence])", "np.concatenate(parts)"),
    ("synthesize_libra.py", "son partiel retiré", "        partial.unlink(missing_ok=True)", "        pass"),
    ("controler_narration.py", "sans proxy", "urllib.request.ProxyHandler({})", "urllib.request.ProxyHandler()"),
    ("copier_approuves.py", "copie différente", '"copie_existante_differente"', "None"),
    ("copier_approuves.py", "copie absente", 'return "copie_absente", False', "return None, False"),
    ("copier_approuves.py", "source absente", 'return "source_absente", False', "return None, False"),
    ("copier_approuves.py", "source différente", 'return "source_differente_de_la_fiche", False', "pass"),
    ("copier_approuves.py", "copie altérée", 'return "copie_alteree", False', "pass"),
    ("copier_approuves.py", "échec de la fiche", 'if r["status"] == "FAIL"', "if False"),
    ("recette.py", "fichier absent ou vide", "if not (film / nom).is_file() or not (film / nom).stat().st_size", "if False"),
    ("recette.py", "donnée privée", "if re.search(motif, contenu)", "if False"),
    ("recette.py", "adresse électronique", "if COURRIEL.search(contenu)", "if False"),
    ("recette.py", "résultat masqué", 'return "résultat masqué"', 'return ""'),
    ("recette.py", "résultat non montré", 'return "" if apres > avant else NON_MONTRE', 'return ""'),
    ("recette.py", "résultat trop tôt", 'verdict = "résultat montré trop tôt"', "pass"),
    ("recette.py", "résultat effacé", 'verdict = "résultat effacé ou masqué avant la fin du sous-titre"', "pass"),
    ("recette.py", "film non décodé", '["le MP4 ne se décode pas en entier"]', "[]"),
    ("recette.py", "approbation liée au film", "if relu and liee else", "if relu else"),
    ("film_guard.py", "une vidéo et un son", '== ["audio", "video"]', "!= []"),
    ("comparer_rendus.py", "verdict", '"FAIL" if ecarts', '"PASS" if ecarts'),
    ("comparer_rendus.py", "verdict sans preuve", '"UNVERIFIED" if reserves', '"PASS" if reserves'),
    ("comparer_rendus.py", "code d'échec", '"FAIL": 1', '"FAIL": 0'),
    ("comparer_rendus.py", "code sans preuve", '"UNVERIFIED": 2', '"UNVERIFIED": 0'),
    ("comparer_rendus.py", "outil absent", '"UNVERIFIED" if sans_outil', '"FAIL" if sans_outil'),
    ("comparer_rendus.py", "pistes en plus ou en moins", 'return [f"pistes : ', 'return [] and [f"pistes : '),
    ("comparer_rendus.py", "son remis à ses instants", '"aresample=async=1:first_pts=0:min_hard_comp=0.01"', '"anull"'),
    ("comparer_rendus.py", "trou de moins de 0,1 s", ":min_hard_comp=0.01", ""),
    ("comparer_rendus.py", "lecture en échec", "not lu.returncode and not lu.stderr", "not lu.stderr"),
    ("comparer_rendus.py", "lecture avec une faute signalée", "not lu.returncode and not lu.stderr", "not lu.returncode"),
    ("comparer_rendus.py", "lecture d'une seule piste", '"-nofind_stream_info", ', ""),
    ("comparer_rendus.py", "lecture du film d'avant", '("avant", avant, a), ("après", apres, b)', '(("après", apres, b),)'),
    ("comparer_rendus.py", "lecture du film d'après", '("avant", avant, a), ("après", apres, b)', '(("avant", avant, a),)'),
    ("comparer_rendus.py", "différence des canaux", '"0.5*c0+0.5*c1", "0.5*c0-0.5*c1"', '"0.5*c0+0.5*c1"'),
    ("comparer_rendus.py", "nombre de canaux changé", 'if canaux != b["canaux"]', "if False"),
    ("comparer_rendus.py", "plus de deux canaux", 'return [], f"{canaux} canaux, mesure prévue pour 1 ou 2"', 'return [], ""'),
    ("comparer_rendus.py", "son trop faible", "if force <= SON_JUGEABLE_DBFS", "if False"),
    ("comparer_rendus.py", "marge du son trop faible", "ECART_SON_DBFS + 6.1", "ECART_SON_DBFS + 6"),
    ("comparer_rendus.py", "paquets comparés", "if not raison or not memes_paquets(avant, apres, a, b)", "if not raison"),
    ("comparer_rendus.py", "début au plus juste", "round(abs(a - b) * 1e6) > round(ECART_DUREE * 1e6)", "abs(a - b) > ECART_DUREE"),
    ("comparer_rendus.py", "retard du son unique", 'retard = 0 if "son 2" in pistes_a else', "retard = 0 if True else"),
    ("comparer_rendus.py", "retard malgré les sous-titres", 'retard = 0 if "son 2" in pistes_a else', "retard = 0 if not seules else"),
    ("comparer_rendus.py", "retard des sons à plusieurs", 'retard = 0 if "son 2" in pistes_a else', "retard ="),
    ("comparer_rendus.py", "origine commune des pistes", 'float(piste["start_time"]) - origine', 'float(piste["start_time"])'),
    ("comparer_rendus.py", "silence, son calé sur le film d'avant", "for recul in (0, retard)", "for recul in (0,)"),
    ("comparer_rendus.py", "silence, son à sa place", "for recul in (0, retard)", "for recul in (retard,)"),
    ("comparer_rendus.py", "silence, début du seul film d'après", "for recul in (0, retard)", 'for recul in (0, son_b["debut"])'),
    ("comparer_rendus.py", "titres après le premier", 'in lu["chapters"]]', 'in lu["chapters"][:1]]'),
    ("comparer_rendus.py", "titres des chapitres", '["faits"]["chapitres"] = titres', '["faits"]["chapitres"] = []'),
    ("comparer_rendus.py", "cadence lue", '{faits["r_frame_rate"], faits["avg_frame_rate"]}', '{faits["avg_frame_rate"]}'),
    ("comparer_rendus.py", "cadence moyenne", '{faits["r_frame_rate"], faits["avg_frame_rate"]}', '{faits["r_frame_rate"]}'),
    ("comparer_rendus.py", "durée seule", "trop_loin(duree_a, duree_b)", "False"),
    ("comparer_rendus.py", "durée au plus juste", "trop_loin(duree_a, duree_b)", "abs(duree_a - duree_b) > ECART_DUREE"),
    ("comparer_rendus.py", "autres réglages d'une piste", "if faits_a.get(fait) != faits_b.get(fait)", "if False"),
    ("comparer_rendus.py", "plage de couleurs non annoncée", 'piste.setdefault("color_range", "tv")', "pass"),
    ("comparer_rendus.py", "plage de couleurs pleine", 'piste.setdefault("color_range", "tv")', 'piste["color_range"] = "tv"'),
    ("comparer_rendus.py", "codage d'une piste non mesurée", "        hors = HORS_FAITS\n", "        hors = HORS_FAITS | REENCODAGE\n"),
    ("comparer_rendus.py", "paquets introuvables", "bool(attendus) and ", ""),
    ("comparer_rendus.py", "paquets illisibles", "CalledProcessError:\n        return False", "CalledProcessError:\n        return True"),
    ("content_check.py", "refus avant toute mesure", "<= set(kinds) and not single", "<= set(kinds) and False"),
    ("comparer_rendus.py", "son différent", "if sons[s][rang] > ECART_SON_DBFS", "if False"),
    ("composition_check.py", "règle du contrôle", 'out = [f"lint_error:{code}" for code in lint_errors]', "out = []"),
    ("retouche_locale.py", "sortie retirée sans reçu", "            output.unlink()\n", "            pass\n"),
    ("atomic_text.py", "reste partiel retiré", "Path(partial).unlink(missing_ok=True)", "pass"),
    ("capture_lib.cjs", "capture retirée sans journal", "fs.unlinkSync(path.join(outDir, mediaRef));", ""),
    ("capture_lib.cjs", "prise brute jamais écrasée", "for (let n = 2; taken(raw); n++)", "for (let n = 2; false; n++)"),
    ("capture_lib.cjs", "dossier de travail retiré", "fs.rmSync(work, { recursive: true, force: true });", ""),
    ("capture_lib.cjs", "page qui couvre le cadre", "if (!await underPointer(await frame.frameElement())) return false;", ""),
    ("capture_lib.cjs", "élément sous le pointeur", "if (!await underPointer(handle)) return false;", ""),
    (RENDER, "contrôle du film avant dépôt", "            output_validator(rendered)\n", "            pass\n"),
    (RENDER, "contrôle de la copie isolée", '        preflight_fn(baseline_snapshot,snapshot/"index.html")\n', ""),
    (RENDER, "contrôle du projet", "    preflight_fn(baseline,candidate)\n", ""),
    (RENDER, "arrêt des processus restants", "    left = stop_token_holders()", "    left = []"),
    (RENDER, "réseau coupé", "(deny network-outbound)", ""),
)  # fmt: skip


EXITS = (
    (r"\n +return [12]\n", lambda old: old[:-2] + "0\n"),
    (r"\breturn [12] if \w+ else 0", lambda old: "return 0"),
)


def tool_mutants():
    """Rend (identifiant, fichier, ancien texte, nouveau texte, rang), comme mutation_check.mutants."""
    out = []
    for name in (*TOOLS, *COMMANDS):
        patterns = PYTHON
        if name in COMMANDS:
            patterns = EXITS
        elif name.endswith(".cjs"):
            patterns = SCRIPT
        text, short = (CHAIN / name).read_text("utf-8"), Path(name).name
        for pattern, change in patterns:
            for match in re.finditer(pattern, text):
                old = match[0]
                rank = text[: match.start()].count(old)
                at = match.start() + len(old) - len(old.lstrip())
                line = text[:at].count("\n") + 1
                out.append((f"{short}:L{line}", name, old, change(old), rank))
        for tool, label, old, new in OTHERS:
            if tool == name:
                out.append((f"{short}:{label}", name, old, new, 0))
    return out
