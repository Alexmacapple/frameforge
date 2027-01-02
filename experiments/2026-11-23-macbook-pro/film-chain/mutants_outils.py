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
    "narration_paths.py": (
        *VOICES,
        "test_synthesize_libra",
        "test_reglages_voix",
        "test_recette",
    ),
    "prises.py": ("test_prises",),
    "synthesize_kokoro.py": (*VOICES, "test_prises"),
    "synthesize_libra.py": (
        "test_corriger_narration",
        "test_synthesize_libra",
        "test_prises",
    ),
    "synthesize_qwen.py": (
        "test_corriger_narration",
        "test_synthesize_qwen",
        "test_prises",
    ),
    "controler_narration.py": ("test_controler_narration", "test_recette"),
    "capture_lib.cjs": ("test_capture_lib",),
    "copier_approuves.py": ("test_copier_approuves",),
    "recette.py": ("test_reglages_voix", "test_recette"),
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
        r"\b(?:problemes|problems|alertes|missing|manques|ecarts|reasons)\.append\(",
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
    ("comparer_rendus.py", "verdict", '"FAIL" if ecarts', '"PASS" if ecarts'),
    ("composition_check.py", "règle du contrôle", 'out = [f"lint_error:{code}" for code in lint_errors]', "out = []"),
    ("retouche_locale.py", "sortie retirée sans reçu", "            output.unlink()\n", "            pass\n"),
    ("atomic_text.py", "reste partiel retiré", "Path(partial).unlink(missing_ok=True)", "pass"),
    ("capture_lib.cjs", "capture retirée sans journal", "fs.unlinkSync(path.join(outDir, mediaRef));", ""),
    ("capture_lib.cjs", "prise brute jamais écrasée", "for (let n = 2; taken(raw); n++)", "for (let n = 2; false; n++)"),
    ("capture_lib.cjs", "dossier de travail retiré", "fs.rmSync(work, { recursive: true, force: true });", ""),
    ("capture_lib.cjs", "page qui couvre le cadre", "if (!await underPointer(await frame.frameElement())) return false;", ""),
    ("capture_lib.cjs", "élément sous le pointeur", "if (!await underPointer(handle)) return false;", ""),
    ("narration_paths.py", "réglages : clip décrit deux fois", "if len(clips) != 1:", "if not clips:"),
    ("narration_paths.py", "réglages : clip prioritaire sur le film", "{**common, **own}", "{**own, **common}"),
    ("narration_paths.py", "réglages : validé, non annoncé", '(wanted.keys() - read.keys(), "validés', '(set(), "validés'),
    ("narration_paths.py", "réglages : annoncé, non validé", '(read.keys() - wanted.keys(), "du', '(set(), "du'),
    ("narration_paths.py", "réglages : tu des deux côtés", '(unsaid, "ni validés', '(set(), "ni validés'),
    ("narration_paths.py", "réglages : débit dû par un moteur inconnu", 'if known and "speed" not in known |', 'if "speed" not in known |'),
    ("narration_paths.py", "réglages : débit sans objet pour tout le film", 'no_speed == len(fiche["scenes"])', "no_speed > 0"),
    ("narration_paths.py", "réglages : vrai n'est pas 1", "if type(value) in (int, float):", "if isinstance(value, (int, float)):"),
    ("narration_paths.py", "réglages : mot écrit autrement", "return same_word(wanted).strip() != same_word(read).strip()", "return True"),
    ("narration_paths.py", "réglages : valeur d'une autre nature", "return {type(wanted), type(read)} <= {int, float}", "return True"),
    ("narration_paths.py", "réglages : réglage inconnu de la synthèse", '(both - known, "inconnus', '(set(), "inconnus'),
    ("narration_paths.py", "réglages : même son, autres réglages", "if same != read:", "if False:"),
    ("narration_paths.py", "réglages : clip que le disque refuse de lire", "    except OSError:\n        return", "    except ZeroDivisionError:\n        return"),
    ("narration_paths.py", "réglages : liste des clips illisible", 'if not isinstance(report["clips"], list):', "if False:"),
    ("narration_paths.py", "réglages : entrée mal formée nommée", "[told] if lost else []", "[]"),
    ("narration_paths.py", "réglages : entrée que la fiche ne cite pas", "[spare] if extra else []", "[]"),
    ("narration_paths.py", "narration : texte absent de l'entrée", 'clip.get("text", text) != text', 'clip.get("text") != text'),
    ("narration_paths.py", "narration : empreinte absente ou illisible", "elif digest and given and", "elif digest and"),
    ("narration_paths.py", "empreinte du rapport en majuscules", "return said.lower() if whole", "return said if whole"),
    ("narration_paths.py", "empreinte du rapport qui n'en est pas une", 're.fullmatch("[0-9a-fA-F]{64}", said)', "said"),
    ("narration_paths.py", "nom de clip terminé par une barre", 'if ref.endswith(("/", "/.")):', "if False:"),
    ("narration_paths.py", "réglages : scènes au même identifiant", "if names.count(name) > 1:", "if False:"),
    ("narration_paths.py", "narration : ni texte ni prononciation", '{"text", "spoken"} & clip.keys() and ', ""),
    ("narration_paths.py", "narration : empreinte d'un clip illisible", "elif digest and given", "elif given"),
    ("narration_paths.py", "narration : clip absent, rien à comparer", "if gap == ABSENT:", "if False:"),
    ("narration_paths.py", "réglages : nombre infini", ' and abs(value) < float("inf")', ""),
    ("narration_paths.py", "réglages : nombre à la place d'un mot", "return key not in WORDS and ", "return "),
    ("narration_paths.py", "réglages : mot à la place d'un nombre", "return key not in NUMBERS and ", "return "),
    ("narration_paths.py", "réglages : caractère invisible ou invalide", "word.isprintable() and ", ""),
    ("narration_paths.py", "réglages : mot vide", " and any(map(str.isalnum, word))", ""),
    ("narration_paths.py", "réglages : valeur longue non recopiée", "        and len(str(value)) <= 64\n", ""),
    ("narration_paths.py", "réglages : valeur privée non recopiée", "(key in WORDS and re.fullmatch(form, value))", "key in WORDS"),
    ("narration_paths.py", "réglages : valeur d'un réglage inconnu non recopiée", "(key in WORDS and re.fullmatch(form, value))", "re.fullmatch(form, value)"),
    ("narration_paths.py", "réglages : nom privé non recopié", 'key if usual.fullmatch(key) else "un nom non recopié"', "key"),
    ("narration_paths.py", "réglages : prise humaine", 'if key == "voice" and "humain" in same_word(read[key]):', "if False:"),
    ("recette.py", "débit sans objet", "if sans_debit:", "if True:"),
    ("recette.py", "texte illisible dans un détail", 'detail = detail.encode("utf-8", "backslashreplace").decode("utf-8")', "pass"),
    ("recette.py", "nom de film illisible", 'fiche["film"]["id"].encode("utf-8", "backslashreplace").decode("utf-8")', 'fiche["film"]["id"]'),
    ("check_manifest.py", "voix validée hors de la phrase", 'given = part == "narration" and ', "given = "),
    ("check_manifest.py", "voix validée vide", "        and value != {}\n", ""),
    ("synthesize_kokoro.py", "graine de la prise", "torch.manual_seed(seed)", "torch.manual_seed(SEED)"),
    ("synthesize_libra.py", "graine de la prise", "lang=LANG, seed=seed)", "lang=LANG, seed=SEED)"),
    ("synthesize_qwen.py", "graine de la prise", "mx.random.seed(seed)", "mx.random.seed(SEED)"),
    ("prises.py", "nombre sans cible", 'parser.error("--nombre demande --prises")', "pass"),
    ("prises.py", "corriger ou reprendre", "group = parser.add_mutually_exclusive_group()", "group = parser"),
    ("prises.py", "terminal sans accents", '"backslashreplace"', '"strict"'),
    ("prises.py", "rapport avec une entrée abîmée", "if lost or len(made[ref]) != 1:", "if len(made[ref]) != 1:"),
    ("prises.py", "voix validée par la fiche", "if gaps:", "if False:"),
    ("prises.py", "essai : clé inconnue", 'trial.keys() != {"settings", "sounds"}', "False"),
    ("prises.py", "essai : réglages sans forme", 'or not isinstance(trial["settings"], dict)', "or False"),
    ("prises.py", "essai : nombre de sons", "or not 2 <= len(sounds) <= 1 + MAX_TAKES", "or False"),
    ("prises.py", "essai : même clip, même phrase", "or {(ref, *said[0][1:])} != set(said)", "or False"),
    ("prises.py", "essai : réglage propre à un son", 's.keys() - MEASURES - {"seed"} or not reported(s)', "not reported(s)"),
    ("prises.py", "essai : empreinte illisible", 's.keys() - MEASURES - {"seed"} or not reported(s)', 's.keys() - MEASURES - {"seed"}'),
    ("prises.py", "essai : graine qui n'est pas un entier", 'type(s["seed"]) is not int', 's["seed"] is None'),
    ("prises.py", "essai : durée qui n'est pas un nombre", 'or not all(is_length(s["duration_s"]) for s in sounds[1:])', ""),
    ("prises.py", "clip mis de côté à la main", "if present(film / ref) and digest not in known:", "if digest not in known:"),
    ("prises.py", "choix inachevé", "return rank if known[rank] == digest else None", "return rank"),
    ("prises.py", "original lisible avant de dire", "        seconds(staged / sound(0))\n", ""),
    ("prises.py", "prise lisible avant le dépôt", "            seconds(target)\n", ""),
    ("prises.py", "durée démesurée", "return is_number(value) and 0 < value < 86_400", "return is_number(value)"),
    ("prises.py", "son en place mal nommé", "    if intact(folder, sounds, rank):\n        return label(rank)", "    if True:\n        return label(rank)"),
    ("prises.py", "déjà en place sans contrôle", "        if there == rank:\n", "        if False:\n"),
    ("prises.py", "essai jamais écrasé", "        os.rename(staged, folder)\n", "        shutil.copytree(staged, folder, dirs_exist_ok=True)\n"),
    ("prises.py", "graines d'un nouvel essai", "SystemRandom()", '__import__("random").Random(0)'),
    ("prises.py", "prises identiques", 'line if twin == rank else f"', 'line if True else f"'),
    ("prises.py", "moteur qui ne varie pas", "if first.keys() == {reported(sounds[0])}:", "if False:"),
    ("prises.py", "identité d'un fichier abîmé", "            first[None] = rank\n", ""),
    ("prises.py", "dossier des sons remplacés", "    inside(film, REPLACED)\n", ""),
    ("prises.py", "graine à faire valider", 'for gap in compare_settings(film, {"scenes": [scene]})[0]:', "for gap in ():"),
    ("prises.py", "écart avec le créneau", "if is_length(slot) and (shift := round(length - slot, 3)):", "if False:"),
    ("prises.py", "essai illisible", "            code = 1\n", "            code = 0\n"),
    ("prises.py", "interruption", 'code, lines = 1, ["Interrompu', 'code, lines = 0, ["Interrompu'),
    ("prises.py", "fichier inaccessible", 'code, lines = 1, [f"Refus : {name}', 'code, lines = 0, [f"Refus : {name}'),
    ("prises.py", "refus", 'code, lines = 1, [f"Refus : {refusal}', 'code, lines = 0, [f"Refus : {refusal}'),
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
