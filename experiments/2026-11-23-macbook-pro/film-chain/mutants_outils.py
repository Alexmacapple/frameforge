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
    "recette.py": ("test_recette", "test_presence", "test_synchronisation"),
    "comparer_rendus.py": ("test_comparer_rendus", "test_synchronisation"),
    "content_check.py": ("test_content_check", "test_presence", "test_recette"),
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
    RENDER: (
        "test_rendu_garde",
        "test_rendu_hors_ligne",
        "test_presence",
        "test_interruption",
    ),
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
    ("comparer_rendus.py", "scène changée et désynchronisée", "ecarts += decales", "ecarts += []"),
    ("comparer_rendus.py", "synchronisation sans preuve", '"UNVERIFIED" if non_verifies', '"PASS" if non_verifies'),
    ("comparer_rendus.py", "code d'échec", '{"FAIL": 1, "UNVERIFIED"', '{"FAIL": 0, "UNVERIFIED"'),
    ("comparer_rendus.py", "code non vérifié", '"UNVERIFIED": 2, "PASS"', '"UNVERIFIED": 0, "PASS"'),
    ("comparer_rendus.py", "repères lus sans scène changée", " or (apres / SYNCHRO).is_file()", ""),
    ("comparer_rendus.py", "déclaration disparue du film jugé", " or (avant / SYNCHRO).is_file():", ":"),
    ("comparer_rendus.py", "origine lisible", "any(c.isalnum() for c in texte)", "bool(texte.strip())"),
    ("comparer_rendus.py", "origine des images", ' or not visible(plan["images_origin"]):', ":"),
    ("comparer_rendus.py", "tolérance bornée par la référence", '        fixee = min(fixee, avant["tolerance_s"])\n', ""),
    ("comparer_rendus.py", "repère perdu par le film jugé", "            if perdus:", "            if False:"),
    ("comparer_rendus.py", "tolérance d'une image sans film rendu", "if fixee > UNE_IMAGE and not fixe:", "if False:"),
    ("comparer_rendus.py", "tolérance figée par la référence", "figee(*(reference or (film, video)))", "figee(film, video)"),
    ("comparer_rendus.py", "déclaration figée avec les entrées", "pins[SYNCHRO] == sha(film / SYNCHRO)\n            and ", ""),
    ("comparer_rendus.py", "entrées figées avec le film", '            and fiche["film"]["inputs_sha256"] == inputs_fingerprint(pins)\n', ""),
    ("comparer_rendus.py", "film figé", '            and fiche["film"]["output_sha256"] == sha(video)\n', ""),
    ("comparer_rendus.py", "une seule piste", "        une_piste_de_chaque(video)\n", ""),
    ("comparer_rendus.py", "son différent à gauche et à droite", "if any(puissance(ecart[i : i + PAS]) > AUDIBLE", "if any(False"),
    ("comparer_rendus.py", "ni mono ni stéréo", 'if son["channels"] != 1 and disposition != "stereo":', "if False:"),
    ("comparer_rendus.py", "mono sans disposition écrite", 'if son["channels"] != 1 and disposition', "if disposition"),
    ("comparer_rendus.py", "stéréo sans disposition écrite", '"disposition inconnue"', '"stereo"'),
    ("comparer_rendus.py", "disposition qui change en route", '"-reinit_filter", "0", ', ""),
    ("comparer_rendus.py", "trous d'horodatage", "aresample=async=1:min_hard_comp=0.001:first_pts=0,", ""),
    ("comparer_rendus.py", "petits trous d'horodatage", "min_hard_comp=0.001:", ""),
    ("comparer_rendus.py", "clip qui s'arrête net", "if finesse > 1:", "if False:"),
    ("comparer_rendus.py", "dernier morceau du clip", "pairwise(bornes)]", "pairwise(bornes[:-1] if combien > 1 else bornes)]"),
    ("comparer_rendus.py", "voix muette dans son clip", "puissance(grille(m, 0)[1]) > AUDIBLE]", "puissance(grille(m, 0)[1]) > 0]"),
    ("comparer_rendus.py", "voix muette dans le film", "if energie > n * AUDIBLE:", "if energie > 0:"),
    ("comparer_rendus.py", "film muet après sa piste son", "[*son, *[0.0] * (longueur - len(son))]", "[*son]"),
    ("comparer_rendus.py", "son peu ressemblant", "note < RESSEMBLANCE or ", ""),
    ("comparer_rendus.py", "son aussi ressemblant ailleurs", " or rivale >= RESSEMBLANCE", ""),
    ("comparer_rendus.py", "son cherché dans tout le film", "for partout in (False, True):", "for partout in (False,):"),
    ("comparer_rendus.py", "reste audible", "return reste > AUDIBLE and reste", "return reste"),
    ("comparer_rendus.py", "reste couvert par une voix", "and reste > RESTE * voix", "and reste > voix"),
    ("comparer_rendus.py", "voix juste avant le reste", "max(0, rang - PAS), max(0, rang + n + PAS)", "max(0, rang), max(0, rang + n + PAS)"),
    ("comparer_rendus.py", "voix juste après le reste", "max(0, rang - PAS), max(0, rang + n + PAS)", "max(0, rang - PAS), max(0, rang + n)"),
    ("comparer_rendus.py", "morceau le plus fort", "fort = max(forts, key=lambda m: puissance(grille(m, 0)[1]))", "fort = forts[0]"),
    ("comparer_rendus.py", "syllabe déplacée seule", "if a_chercher else None", "if False else None"),
    ("comparer_rendus.py", "passage entier à sa place", "or reste <= RESTE * attendu)", "or True)"),
    ("comparer_rendus.py", "voix encore à sa place", "            doubles.append(numero)\n            continue\n", "            pass\n"),
    ("comparer_rendus.py", "présence pondérée par le gain", ">= PRESENTE * gain", ">= PRESENTE"),
    ("comparer_rendus.py", "son inexpliqué", "    if autres:\n", "    if False:\n"),
    ("comparer_rendus.py", "voix retirée deux fois présente", "0, len(bande.reste), math.inf)", "0, len(bande.reste), tolerance)"),
    ("comparer_rendus.py", "départ de l'image", "depart = unites(instants[0])", "depart = 0"),
    ("comparer_rendus.py", "écart au-delà de la tolérance", "if abs(ecart) > tolerance:", "if abs(ecart) > 2 * tolerance:"),
    ("comparer_rendus.py", "plusieurs changements d'image", "if len(trouves) != 1:", "if not trouves:"),
    ("comparer_rendus.py", "changement d'image partagé", "elif proches.count(trouves) > 1:", "elif False:"),
    ("comparer_rendus.py", "voix comptée là où elle est mesurée", "debut + ETALEMENT <= a + e and b + e <= fin", "debut + ETALEMENT <= a and b <= fin"),
    ("comparer_rendus.py", "image comptée là où elle est mesurée", "debut <= a + e + ARRONDI < fin", "debut <= a + ARRONDI < fin"),
    ("comparer_rendus.py", "son trop près d'une coupe", "ETALEMENT = UNITE // 50", "ETALEMENT = 0"),
    ("comparer_rendus.py", "coupe écrite à la milliseconde", "ARRONDI = UNITE // 2000", "ARRONDI = 0"),
    ("comparer_rendus.py", "passage entier dans sa zone", "if debut <= a and b <= fin]", "if debut <= a < fin]"),
    ("comparer_rendus.py", "repères par coupe", "zones = [*pairwise(coupees), *pairwise(jouees)]", "zones = [*pairwise(jouees)]"),
    ("comparer_rendus.py", "repères par scène", "zones = [*pairwise(coupees), *pairwise(jouees)]", "zones = [*pairwise(coupees)]"),
    ("comparer_rendus.py", "son et image ensemble", "if seuls and pire > tolerance:", "if False:"),
    ("recette.py", "silence avant la piste son", "if debut_son > 0:", "if False:"),
    ("recette.py", "silence initial compté une fois", "((max(a, debut_son), b) for a, b in silences)", "((a, b) for a, b in silences)"),
    ("recette.py", "synchronisation sans film lisible", '"presence", "synchronisation", "metadonnees"', '"presence", "metadonnees"'),
    ("composition_check.py", "règle du contrôle", 'out = [f"lint_error:{code}" for code in lint_errors]', "out = []"),
    ("retouche_locale.py", "sortie retirée sans reçu", "            output.unlink()\n", "            pass\n"),
    ("atomic_text.py", "reste partiel retiré", "Path(partial).unlink(missing_ok=True)", "pass"),
    ("capture_lib.cjs", "capture retirée sans journal", "fs.unlinkSync(path.join(outDir, mediaRef));", ""),
    ("capture_lib.cjs", "prise brute jamais écrasée", "for (let n = 2; taken(raw); n++)", "for (let n = 2; false; n++)"),
    ("capture_lib.cjs", "dossier de travail retiré", "fs.rmSync(work, { recursive: true, force: true });", ""),
    ("capture_lib.cjs", "page qui couvre le cadre", "if (!await underPointer(await frame.frameElement())) return false;", ""),
    ("capture_lib.cjs", "élément sous le pointeur", "if (!await underPointer(handle)) return false;", ""),
    ("content_check.py", "élément sans repère", "        if frames:\n            gaps.append(", "        if frames:\n            (lambda *_: None)("),
    ("content_check.py", "repère inutilisable", 'gaps.append(f"{name} : repère inutilisable', '(lambda *_: None)(f"{name} : repère inutilisable'),
    ("content_check.py", "images absentes de la fin", "return lost + list(frames[len(seen) :])", "return lost"),
    ("content_check.py", "cadence des images", "retouche_locale.cadence(", "(lambda *_: None)("),
    ("content_check.py", "autre cadence", "if period * FPS != 1:", "if False:"),
    ("content_check.py", "rectangle de l'élément", "for column in range(min(columns), max(columns) + 1)", "for column in range(min(columns), max(columns) + 1) if row * width + column in cells"),
    ("content_check.py", "trois couleurs", "for color in range(3)\n", "for color in range(3) if gaps[3 * (row * width + column) + color] > comparer_rendus.ECART_IMAGE\n"),
    ("content_check.py", "seuil de perte", "zip(frames, worst) if gap > comparer_rendus.ECART_IMAGE]", "zip(frames, worst) if gap > 32]"),
    ("content_check.py", "origine visible", 'comparer_rendus.visible(mark["origin"])', 'str(mark["origin"]).strip()'),
    ("content_check.py", "nom visible", "comparer_rendus.visible(name)", "str(name).strip()"),
    ("content_check.py", "scène visible", "comparer_rendus.visible(scene)", "str(scene).strip()"),
    ("content_check.py", "repère opaque", "if min(alpha) < 255:", "if False:"),
    ("content_check.py", "repère opaque, borne", "if min(alpha) < 255:", "if min(alpha) < 254:"),
    ("content_check.py", "pistes du film", 'film_guard.one_video_one_sound(film_guard.probe(draft)["streams"])', "True"),
    ("content_check.py", "cadence déjà mesurée", "period = period or ", "period = "),
    ("content_check.py", "seuil de perte, borne", "zip(frames, worst) if gap > ", "zip(frames, worst) if gap >= "),
    ("content_check.py", "élément assez contrasté, borne", "if gap > comparer_rendus.ECART_IMAGE]\n    if not cells", "if gap >= comparer_rendus.ECART_IMAGE]\n    if not cells"),
    ("content_check.py", "instant qui est un nombre", "timed = check_manifest.is_time(start) and check_manifest.is_time(end)", "timed = True"),
    ("content_check.py", "élément assez contrasté", "if gap > comparer_rendus.ECART_IMAGE]\n    if not cells", "if gap > 32]\n    if not cells"),
    ("content_check.py", "fenêtre arrondie", "(scene, *shown(*times))", "(scene, *times)"),
    ("content_check.py", "élément perdu, commande", "reasons = [*reasons, *lost]", "reasons = [*reasons]"),
    ("witness_reference.py", "élément perdu", "            reasons, unproven, _ =", "            _, unproven, _ ="),
    ("witness_reference.py", "élément non vérifié", "[*gaps, *unproven]", "[*gaps]"),
    ("witness_reference.py", "journal absent", 'return ["abandon de couche : aucun journal du moteur"]', "return []"),
    ("witness_reference.py", "journal interrompu", 'return ["abandon de couche : journal sans fin de rendu"]', "return []"),
    ("witness_reference.py", "statut non vérifié", '"UNVERIFIED" if gaps', '"PASS" if gaps'),
    ("witness_reference.py", "journal du rendu jugé", "gaps = journal_gaps(journal)\n", "gaps = []\n"),
    ("witness_reference.py", "couche perdue", "    film_guard.wrapper.refuse_layer_loss(log)\n    if", "    if"),
    ("witness_reference.py", "pistes du témoin", 'if not film_guard.one_video_one_sound(probe["streams"]):', "if False:"),
    ("witness_reference.py", "moteur en échec", "            check=True,\n            stdout=log", "            stdout=log"),
    ("witness_reference.py", "sortie standard du moteur", "stdout=log,\n            stderr=subprocess.STDOUT", "stdout=subprocess.DEVNULL,\n            stderr=log"),
    ("witness_reference.py", "sortie du moteur en direct", "                sys.stderr.write(decoder.decode(log.read()))\n", ""),
    ("witness_reference.py", "terminal fermé", "contextlib.suppress(OSError, ValueError)", "contextlib.nullcontext()"),
    ("witness_reference.py", "affichage fini", "        screen.join(timeout=SCREEN_GRACE)\n", ""),
    ("witness_reference.py", "attente de l'écran bornée", "timeout=SCREEN_GRACE", "timeout=None"),
    ("witness_reference.py", "octets illisibles", 'journal.read_text(errors="replace")', "journal.read_text()"),
    ("witness_reference.py", "octets illisibles affichés", '("utf-8")("replace")', '("utf-8")()'),
    ("witness_reference.py", "délai du rendu", "timeout=film_guard.wrapper.RENDER_TIMEOUT", "timeout=None"),
    (RENDER, "mots coupés par le terminal", '(text, TERMINAL.sub("", text))', "(text,)"),
    (RENDER, "mots cachés au terminal", '(text, TERMINAL.sub("", text))', '(TERMINAL.sub("", text),)'),
    (RENDER, "mots en majuscules", '"", form).lower()', '"", form)'),
    (RENDER, "mots espacés ou coupés", 're.sub(r"[^!-~]|', 're.sub(r"[^ -~]|'),
    (RENDER, "mots échappés", 'chr(int(found[1], 16)) if found[1] else ""', "found[0]"),
    (RENDER, "mots dans des données citées", r'[^!-~]|\\"', '[^!-~]"'),
    (RENDER, "fin du rendu, niveau", 'if (level == "INFO" and ', "if ("),
    (RENDER, "fin du rendu, message", ' and data.get("message") == "artifact validated"', ""),
    (RENDER, "fin du rendu, phase", ' and data.get("phase", "pipeline") == "pipeline"', ""),
    (RENDER, "fin du rendu, identifiant", ' and data.get("renderJobId") == job)', ")"),
    (RENDER, "suite après la fin du rendu", 'return AFTER_END.fullmatch("\\n".join(line for line, *_ in entries)) is not None', "return True"),
    (RENDER, "message coupé au début", '("layerdecode/blitfailed", "skippingoverlay")', '("layerdecode/blitfailed",)'),
    (RENDER, "message coupé à la fin", '("layerdecode/blitfailed", "skippingoverlay")', '("skippingoverlay",)'),
    (RENDER, "commande illisible du terminal", r"[\x9b\ufffd]", r"\x9b"),
    (RENDER, "données illisibles", 'if data is None or level == "ERROR":', 'data = data or {}\n        if level == "ERROR":'),
    (RENDER, "données trop imbriquées", "except (ValueError, RecursionError):", "except ValueError:"),
    (RENDER, "erreur avant la fin du rendu", 'if data is None or level == "ERROR":', "if data is None:"),
    (RENDER, "autre rendu", 'if data.get("renderJobId", job) != job:', "if False:"),
    (RENDER, "couche perdue", "            refuse_layer_loss(log)\n", ""),
    (RENDER, "deux sorties du moteur", "stderr=subprocess.STDOUT,env", "stderr=subprocess.DEVNULL,env"),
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
