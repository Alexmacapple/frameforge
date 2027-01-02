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
        r"\b(?:problemes|problems|alertes|missing|manques|ecarts|reasons|reserves)\.append\(",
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
    ("comparer_rendus.py", "lecture sans faute", '["-xerror"] if avant_mono', "[] if avant_mono"),
    ("comparer_rendus.py", "chaque canal", "in range(canaux)", "in range(1)"),
    ("comparer_rendus.py", "nombre de canaux changé", 'if canaux != b["canaux"]', "if False"),
    ("comparer_rendus.py", "plus de deux canaux", "if canaux not in (1, 2)", "if False"),
    ("comparer_rendus.py", "son trop faible", "if force <= SON_JUGEABLE_DBFS", "if False"),
    ("comparer_rendus.py", "marge du son trop faible", "ECART_SON_DBFS + 6", "ECART_SON_DBFS"),
    ("comparer_rendus.py", "paquets comparés", "if raison and not memes_paquets(avant, apres, a, b)", "if False"),
    ("comparer_rendus.py", "paquets introuvables", "bool(attendus) and ", ""),
    ("comparer_rendus.py", "paquets illisibles", "CalledProcessError:\n        return False", "CalledProcessError:\n        return True"),
    ("content_check.py", "refus avant toute mesure", "<= set(kinds) and not single", "<= set(kinds) and False"),
    ("comparer_rendus.py", "son différent", "if sons[s][rang] > ECART_SON_DBFS", "if False"),
    ("comparer_rendus.py", "sous-titres collés", 're.sub(COLLE, r"\\1\\n", "\\n" + contenu)', "contenu"),
    ("comparer_rendus.py", "sous-titre collé à la scène annoncée", 'lu["autres"] += ["sous-titres collés", *dit.split("\\n")]', "pass"),
    ("check_manifest.py", "bloc sans minutage", 'out.append((None, None, "", written, "", ""))', "pass"),
    ("check_manifest.py", "réglages du sous-titre", "lines[at][len(line) :] if read", '"" if read'),
    ("comparer_rendus.py", "scène annoncée mise à part", "if not any(a - 0.002 <= debut", "if True or not any(a - 0.002 <= debut"),
    ("comparer_rendus.py", "réglages comparés", '"texte": dit, **reglages(suite)}', '"texte": dit}'),
    ("comparer_rendus.py", "minutage écrit", '{"temps": temps, ', "{"),
    ("comparer_rendus.py", "réglage inconnu gardé", "            autres.append(mot)\n", "            pass\n"),
    ("comparer_rendus.py", "feuille illisible gardée", 'if net(re.sub(regle, "", feuille))', "if False"),
    ("comparer_rendus.py", "style lu", 'elif actif and titre == "STYLE"', "elif False"),
    ("comparer_rendus.py", "style placé trop tard", 'elif actif and titre == "STYLE"', 'elif titre == "STYLE"'),
    ("comparer_rendus.py", "région lue", 'elif actif and titre == "REGION"', "elif False"),
    ("comparer_rendus.py", "région placée trop tard", 'elif actif and titre == "REGION"', 'elif titre == "REGION"'),
    ("comparer_rendus.py", "bloc inconnu gardé", 'lu["autres"] += ["bloc", *lignes]', "pass"),
    ("comparer_rendus.py", "en-tête gardé", 'lu["autres"] += lignes[1:] and ["en-tête", *lignes[1:]]', "pass"),
    ("comparer_rendus.py", "WEBVTT perdu", 'if a["webvtt"] != b["webvtt"]', "if False"),
    ("comparer_rendus.py", "valeur longue ou privée", 'r"(?:[^/\\\\@]|</){1,80}"', 'r"(?s:.)+"'),
    ("comparer_rendus.py", "valeur réécrite", "change = autre_sens(styles_a[cle], styles_b[cle])", "change = True"),
    ("comparer_rendus.py", "valeur changée", "change = autre_sens(styles_a[cle], styles_b[cle])", "change = False"),
    ("comparer_rendus.py", "raccourci de style", "autres and (mots <= autres or autres <= mots)", "False"),
    ("comparer_rendus.py", "valeur vide ailleurs", "autres and (mots <= autres or autres <= mots)", "(mots <= autres or autres <= mots)"),
    ("comparer_rendus.py", "sous-titre visé", "return change and any(cible and cible <= mots for cible in cibles for mots in vises)", "return change"),
    ("comparer_rendus.py", "classe ou voix de même nom", 'MOTS = r"[.#]?', 'MOTS = r"'),
    ("comparer_rendus.py", "identifiant visé", 'if ident_a != ident_b and "#" in selecteurs', "if False"),
    ("comparer_rendus.py", "région citée", '"" if region in citees else', '"" if True else'),
    ("comparer_rendus.py", "ordre des règles", 'if styles_a == styles_b and a["styles"] != b["styles"]', "if False"),
    ("comparer_rendus.py", "défauts de sous-titres", "ecarts + etablis, reserves + doutes", "ecarts, reserves + doutes"),
    ("comparer_rendus.py", "doutes de sous-titres", "ecarts + etablis, reserves + doutes", "ecarts + etablis, reserves"),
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
