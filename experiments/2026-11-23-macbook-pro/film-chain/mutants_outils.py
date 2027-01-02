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
    (RENDER, "contrôle du film avant dépôt", "            output_validator(rendered)\n", "            pass\n"),
    (RENDER, "contrôle de la copie isolée", '        preflight_fn(baseline_snapshot,snapshot/"index.html")\n', ""),
    (RENDER, "contrôle du projet", "    preflight_fn(baseline,candidate)\n", ""),
    (RENDER, "arrêt des processus restants", "    left = stop_token_holders()", "    left = []"),
    (RENDER, "réseau coupé", "(deny network-outbound)", ""),
)  # fmt: skip

# Alertes de parole et leur réécoute (issue 133), groupées ici avec les tests qui les tiennent.
TOOLS["recette.py"] += ("test_reecouter",)
TOOLS["controler_narration.py"] += ("test_reecouter",)
TOOLS["reecouter.py"] = ("test_reecouter",)
OTHERS += (
    ("controler_narration.py", "instant booléen", "if isinstance(instant, bool):", "if False:"),
    ("controler_narration.py", "mots entendus en liste", 'not isinstance(resultat.get("words"), list)', 'resultat.get("words") is None'),
    ("recette.py", "extrait calé sur le film", '"aresample=async=1:first_pts=0:min_hard_comp=0.001"', '"anull"'),
    ("recette.py", "son tardif comblé", "async=1:first_pts=0", "async=1"),
    ("recette.py", "petits trous comblés", ":min_hard_comp=0.001", ""),
    ("recette.py", "repère hors MP4", "if not en_mp4:", "if False:"),
    ("recette.py", "format reconnu à son nom entier", '["format_name"].split(",")', '["format_name"]'),
    ("recette.py", "départ booléen", 'float(str(lu["format"]["start_time"]))', 'float(lu["format"]["start_time"])'),
    ("recette.py", "repère à plusieurs pistes", "if pistes != 1:", "if False:"),
    ("recette.py", "repère à départ décalé", "if not abs(depart) <= 1 / IMAGES_PAR_SECONDE:", "if False:"),
    ("recette.py", "départ qui n'est pas un nombre", "if not abs(depart) <= 1 /", "if abs(depart) > 1 /"),
    ("recette.py", "instant avant l'extrait", 'if not 0 <= round(ecart["instant_s"] * 1000)', 'if not round(ecart["instant_s"] * 1000)'),
    ("recette.py", "instant après l'extrait", " <= round(duree * 1000) + 5:", ":"),
    ("recette.py", "instant infini", "            OverflowError,\n", ""),
    ("recette.py", "repère estimé", '"mesuré" if ecart["entendu"] else "estimé"', '"mesuré"'),
    ("recette.py", "phrase hors de tout film", "if not obstacle and instant_film >= INSTANT_MAXIMAL:", "if False:"),
    ("recette.py", "résultat d'écoute d'une autre phrase", 'if [clip["nom"] for clip in rapport["clips"]] != noms:', "if False:"),
    ("recette.py", "parole non mesurée", "    alertes_parole = None\n    if not", "    alertes_parole = []\n    if not"),
    ("recette.py", "texte impossible à écrire", '"utf-8", "backslashreplace"', '"utf-8"'),
    ("reecouter.py", "alerte illisible", "if not lisible(alerte, empreinte):", "if False:"),
    ("reecouter.py", "alerte d'un autre film", 'or alerte["film_sha256"] != empreinte', ""),
    ("reecouter.py", "écart sans différence", 'or alerte["prevu"] == alerte["entendu"]', ""),
    ("reecouter.py", "nature du repère", 'alerte["repere"] == nature', "True"),
    ("reecouter.py", "instants qui se contredisent", '<= alerte["instant_film_s"]', ""),
    ("reecouter.py", "instant relatif négatif", '0\n        <= alerte["instant_extrait_s"]', 'alerte["instant_extrait_s"]'),
    ("reecouter.py", "instant au-delà d'un film", "        < recette.INSTANT_MAXIMAL\n", ""),
    ("reecouter.py", "clé répétée", "if len(dict(paires)) < len(paires):", "if False:"),
    ("reecouter.py", "une phrase, une scène", 'if alerte["scene"] != scene or (', "if ("),
    ("reecouter.py", "une phrase, un début", "max(debuts) - min(debuts) > 1", "False"),
    ("reecouter.py", "contrôle et alertes contraires", "if paroles != [attendu]:", "if False:"),
    ("reecouter.py", "identifiant en double", 'if len({alerte["id"] for alerte in alertes}) < len(alertes):', "if False:"),
    ("reecouter.py", "carnet abîmé", "if not carnet_lisible(etat, empreinte):", "if False:"),
    ("reecouter.py", "entrée illisible du carnet", 'and all(suivi_lisible(suivi, empreinte) for suivi in etat["alertes"])', ""),
    ("reecouter.py", "entrée du carnet en double", "and all(alertes.count(alerte) == 1 for alerte in alertes)", ""),
    ("reecouter.py", "place abîmée", 'and etat["position"] in [alerte["id"] for alerte in alertes]', ""),
    ("reecouter.py", "décision d'une alerte changée", 'if s["alerte"] == alerte', 'if s["alerte"]["id"] == alerte["id"]'),
    ("reecouter.py", "accord sans écoute", 'and (suivi["ecoutee"] or suivi["decision"] != DECISIONS["accepter"])', ""),
    ("reecouter.py", "écoute sans repère", 'and not (suivi["ecoutee"] and suivi["alerte"]["instant_film_s"] is None)', ""),
    ("reecouter.py", "autre film annoncé", "non repris\", autres)", "non repris\", 0)"),
    ("reecouter.py", "écart changé annoncé", "                changees,\n", "                0,\n"),
    ("reecouter.py", "place perdue annoncée", "if options.place_perdue:", "if False:"),
    ("reecouter.py", "place gardée avant la lecture", "        inscrire(carnet, empreinte, alerte)\n", ""),
    ("reecouter.py", "contexte borné au début", "max(0.0, instant - contexte)", "instant - contexte"),
    ("reecouter.py", "carnet recopié sous un autre nom", "{'[0-9a-f]' * 16}", "*"),
    ("reecouter.py", "contexte minimal", "if contexte >= CONTEXTE_MINIMAL:", "if True:"),
    ("reecouter.py", "lecture allée au bout", ".returncode == 0", ".returncode >= 0"),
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
