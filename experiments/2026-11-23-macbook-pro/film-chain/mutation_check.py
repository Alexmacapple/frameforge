"""Mesure si les tests voient la suppression d'un contrôle.

Né de la contre-revue du 23 novembre 2026 (issue 15, constat 7) : huit contrôles sur quatorze
pouvaient disparaître sans qu'aucun test ne rougisse.

Le script copie les dossiers utiles dans un dossier temporaire, y neutralise un contrôle à la fois,
lance les suites de tests et note les mutants que personne n'a vus. Rien n'est modifié dans
le dépôt. Le garde et la fiche sont essayés avec toutes les suites, chaque autre outil avec les
siennes (mutants_outils.py). Plusieurs copies travaillent en même temps.

  python3 mutation_check.py                    tous les mutants ; code 1 s'il reste un survivant non justifié
  python3 mutation_check.py --fichier NOM.py   un seul outil ; option répétable
  python3 mutation_check.py --copies 6         nombre de copies en même temps
  python3 mutation_check.py --list             liste les mutants sans rien lancer

Les mutants de capture_lib.cjs demandent Playwright (FF_PLAYWRIGHT) : sans lui, leurs tests sont
sautés et ces mutants survivent.

Un mutant survivant est un contrôle que l'on peut retirer sans qu'un test échoue : soit il manque
un test, soit le contrôle est redondant. Les redondances assumées sont listées dans ACCEPTED, avec
leur raison.
"""

import argparse
import ast
import json
import re
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from mutants_outils import TOOLS, tool_mutants

CHAIN = Path(__file__).resolve().parent
EXPERIMENTS = CHAIN.parent
COPIED = (
    "film-chain",
    "ff10-hyperframes-guarded-integration",
    "ff04-room-booking-film",
    "ff10-second-web-demo-transfer",
    "ff10-web-workflow-entrypoint",
    # Témoin de test_outils_fiche : sans lui, la suite échouerait au chargement et chaque mutant
    # serait compté comme vu.
    "ff47-film-fenetres-modales",
    # Deux vrais journaux du moteur, lus par test_presence.
    "ff10-targeted-resume",
)
SUITES = (
    (
        "film-chain",
        (
            "test_film_guard",
            "test_repin",
            "test_fiche_checks",
            "test_habillage_v2",
            "test_guard_main",
            "test_rendu_garde",
            "test_interruption",
            "test_review_findings",
            "test_codex_findings",
            "test_outils_fiche",
            "test_soustitres_v3",
            "test_inserts_v4",
            "test_rendu_hors_ligne",
            "test_content_check",
            # Le reste de test_composition_check n'est pas rejoué ici : aucun mutant ne touche
            # composition_check.py, et ses trois tests avec le vrai HyperFrames ajouteraient près
            # de quatre minutes à chacun des mutants.
            "test_composition_check.Witness",
            # Seuls tests des refus de la première référence ajoutés par #126.
            "test_presence",
        ),
    ),
    (
        "ff10-second-web-demo-transfer/form-pilot-kokoro",
        (
            "test_manifest",
            "test_build_from_fiche",
            "test_kokoro_guard",
            "test_gesture_alignment",
        ),
    ),
    ("ff04-room-booking-film", ("test_room_booking",)),
)
# Mutants que l'on accepte de voir survivre, avec la raison. Le numéro de ligne en fait partie :
# si le fichier change, la raison est à relire.
ACCEPTED = {
    "capture_lib.cjs:L183": "sans ce refus, la ligne suivante refuse : la cible n'est pas vue",
}


def mutants():
    """Rend (identifiant, fichier, ancien texte, nouveau texte, rang de l'occurrence)."""
    out = []
    guard = (CHAIN / "film_guard.py").read_text()
    for rank, match in enumerate(
        re.finditer(r'raise self\.refuse\(\s*("[a-z_:]+)?', guard)
    ):
        out.append(
            (
                f"garde:{(match.group(1) or '?').strip(chr(34))}#{rank}",
                "film_guard.py",
                "raise self.refuse(",
                "self.refuse(",
                rank,
            )
        )
    check = (CHAIN / "check_manifest.py").read_text()
    for rank, _ in enumerate(re.finditer(r"problems\.append\(", check)):
        line = (
            check[
                : [m.start() for m in re.finditer(r"problems\.append\(", check)][rank]
            ].count("\n")
            + 1
        )
        out.append(
            (
                f"fiche:append#{rank}@L{line}",
                "check_manifest.py",
                "problems.append(",
                "(lambda *_: None)(",
                rank,
            )
        )
    # Contrôles écrits en « problems += [ … ] » : la liste ajoutée est rendue vide.
    for rank, match in enumerate(re.finditer(r"problems \+= \[", check)):
        line = check[: match.start()].count("\n") + 1
        out.append(
            (
                f"fiche:ajout#{rank}@L{line}",
                "check_manifest.py",
                "problems += [",
                "problems += [] and [",
                rank,
            )
        )
    # Refus des autres outils : chaque « raise ValueError( » devient une simple expression.
    for name in (
        "repin.py",
        "build_from_fiche.py",
        "witness_reference.py",
        "place_cues.py",
    ):
        text = (CHAIN / name).read_text()
        for rank, match in enumerate(re.finditer(r"raise ValueError\(", text)):
            line = text[: match.start()].count("\n") + 1
            out.append(
                (
                    f"{name}:refus#{rank}@L{line}",
                    name,
                    "raise ValueError(",
                    "ValueError(",
                    rank,
                )
            )
    # Écriture remise en place : une panne tronquerait de nouveau le fichier précédent.
    for name in ("witness_reference.py", "build_from_fiche.py", "place_cues.py"):
        out.append(
            (
                f"{name}:écriture",
                name,
                "atomic_text.write_text(",
                "Path.write_text(",
                0,
            )
        )
    out.append(
        (
            "witness_reference.py:cadence",
            "witness_reference.py",
            "retouche_locale.cadence(",
            "(lambda *_: None)(",
            0,
        )
    )
    header = "    def verdict(check, problems):\n"
    for name in re.findall(r'verdict(?:_or_unverified)?\(\s*"(\w+)"', check):
        patch = header + f'        if check == "{name}":\n            problems = []\n'
        out.append((f"fiche:contrôle {name}", "check_manifest.py", header, patch, 0))
    return out + tool_mutants()


def apply(path, old, new, rank):
    text = path.read_text()
    starts = [m.start() for m in re.finditer(re.escape(old), text)]
    if rank >= len(starts):
        raise ValueError(f"occurrence {rank} de {old!r} introuvable dans {path.name}")
    at = starts[rank]
    if old.startswith("raise "):
        text = without_cause(text, at)
    mutated = text[:at] + new + text[at + len(old) :]
    if path.suffix == ".py":
        # Un mutant qui ne se compile pas fait échouer les tests à l'import : il serait compté
        # comme vu alors qu'aucun test n'a exercé le contrôle retiré.
        try:
            # compile, pas seulement ast.parse : un « break » hors boucle s'analyse sans se compiler.
            compile(mutated, path.name, "exec")
        except SyntaxError as exc:
            raise ValueError(f"mutant illisible dans {path.name} : {exc}") from exc
    path.write_text(mutated)
    if path.suffix == ".cjs":
        done = subprocess.run(["node", "--check", path], capture_output=True)
        if done.returncode:
            raise ValueError(f"mutant illisible dans {path.name}")


def without_cause(text, at):
    """Retire le « from … » du raise placé à cette position.

    « raise X(…) from exc » sans son raise n'est plus du Python : la cause part avec lui.
    """
    lines = text.splitlines(keepends=True)

    def offset(lineno, col):
        # ast compte les colonnes en octets UTF-8.
        line = lines[lineno - 1].encode()[:col].decode()
        return sum(len(x) for x in lines[: lineno - 1]) + len(line)

    for node in ast.walk(ast.parse(text)):
        if (
            isinstance(node, ast.Raise)
            and node.cause is not None
            and offset(node.lineno, node.col_offset) == at
        ):
            # De « from » à la fin de l'instruction ; ce qui précède, parenthèses comprises, reste.
            exc_end = offset(node.exc.end_lineno, node.exc.end_col_offset)
            cause = offset(node.cause.lineno, node.cause.col_offset)
            start = text.rindex("from", exc_end, cause)
            return (
                text[:start].rstrip(" \t")
                + text[offset(node.end_lineno, node.end_col_offset) :]
            )
    return text


def suites_for(name):
    """Suites qui doivent voir un contrôle retiré de ce fichier."""
    if name in TOOLS:
        return (("film-chain", TOOLS[name]),)
    return SUITES


def failing_suite(root, suites):
    """Première suite qui échoue, au premier test qui échoue ; None si toutes passent."""
    for folder, modules in suites:
        for module in modules:
            # Un module de test absent ne doit pas passer pour une suite verte.
            if not (root / folder / f"{module.split('.')[0]}.py").is_file():
                raise ValueError(f"suite de tests absente dans {folder} : {module}")
            try:
                done = subprocess.run(
                    [sys.executable, "-B", "-m", "unittest", "-f", module],
                    cwd=root / folder,
                    check=False,
                    capture_output=True,
                    stdin=subprocess.DEVNULL,
                    timeout=600,
                )
            except subprocess.TimeoutExpired:
                # Un mutant qui fait tourner les tests sans fin est vu : il est tenu pour tué.
                return module
            if done.returncode != 0:
                return module
    return None


def working_copy(tmp):
    """Copie les dossiers utiles, et la fiche des autres films avec ses documents ; rend l'équivalent d'EXPERIMENTS.

    Deux niveaux sous tmp, comme dans le dépôt : un test cherche les fiches de tous les films en
    remontant de deux dossiers, et parcourrait sinon le dossier temporaire du Mac.
    """
    root = tmp / "experiments" / EXPERIMENTS.name
    for name in COPIED:
        shutil.copytree(
            EXPERIMENTS / name,
            root / name,
            ignore=shutil.ignore_patterns("__pycache__", ".ruff_cache", "*.webm"),
        )
    for fiche in EXPERIMENTS.rglob("provenance-manifest.json"):
        folder = root / fiche.parent.relative_to(EXPERIMENTS)
        folder.mkdir(parents=True, exist_ok=True)
        # Les tests lisent aussi le document d'approbation que la fiche nomme.
        for source in (fiche, *fiche.parent.glob("*.md")):
            if not (folder / source.name).exists():
                shutil.copyfile(source, folder / source.name)
    # Les tests des voix cherchent leur moteur à la racine du dépôt ; sans lui, ils sont sautés.
    for venv in EXPERIMENTS.parents[1].glob(".venv-*"):
        (tmp / venv.name).symlink_to(venv)
    return root


def lots(todo, size=12):
    """Lots de mutants vus par les mêmes suites : une copie ne vérifie que les tests qui lui servent."""
    groups = {}
    for mutant in todo:
        groups.setdefault(suites_for(mutant[1]), []).append(mutant)
    return [g[i : i + size] for g in groups.values() for i in range(0, len(g), size)]


def try_all(todo):
    """Essaie un lot dans sa propre copie ; rend (survivants, suite qui échoue sans mutation)."""
    suites = suites_for(todo[0][1])
    survivors = []
    with tempfile.TemporaryDirectory(prefix="frameforge-mutation-") as tmp:
        root = working_copy(Path(tmp))
        if broken := failing_suite(root, suites):
            return [], broken
        for ident, name, old, new, rank in todo:
            target = root / "film-chain" / name
            original = target.read_text()
            try:
                apply(target, old, new, rank)
                killed = failing_suite(root, suites) is not None
            finally:
                # Le fichier est remis en état même si le contrôle est interrompu.
                target.write_text(original)
            print(("tué       " if killed else "SURVIVANT ") + ident, flush=True)
            if not killed:
                survivors.append(ident)
        # Un test instable aurait tué des mutants par hasard : il doit encore passer à la fin.
        return survivors, failing_suite(root, suites)


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--list", action="store_true")
    parser.add_argument("--fichier", action="append", metavar="NOM")
    parser.add_argument("--copies", type=int, default=6)
    args = parser.parse_args()
    todo = [m for m in mutants() if not args.fichier or Path(m[1]).name in args.fichier]
    if args.list:
        print("\n".join(m[0] for m in todo))
        return 0
    if not todo or args.copies < 1:
        parser.error("aucun contrôle à essayer")
    with ProcessPoolExecutor(args.copies) as pool:
        results = list(pool.map(try_all, lots(todo)))
    broken = sorted({suite for _, suite in results if suite})
    if broken:
        reason = f"les tests échouent déjà sans mutation : {', '.join(broken)}"
        print(json.dumps({"status": "BLOCKED", "reason": reason}, ensure_ascii=False))
        return 2
    survivors = [ident for lot, _ in results for ident in lot]
    unjustified = [s for s in survivors if s not in ACCEPTED]
    print(
        json.dumps(
            {
                "mutants": len(todo),
                "survivants": survivors,
                "non_justifiés": unjustified,
                "status": "FAIL" if unjustified else "PASS",
            },
            ensure_ascii=False,
        )
    )
    return 1 if unjustified else 0


if __name__ == "__main__":
    sys.exit(main())
