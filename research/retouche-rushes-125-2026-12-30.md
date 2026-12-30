# Retirer le bon câble sans toucher au premier plan

[Étude nº 125](https://github.com/Alexmacapple/frameforge/issues/125) · 30 décembre 2026 · Mac Studio

**Décision proposée · EXTRACT_ONLY.** Conserver la méthode de comparaison image par image. L’assembleur vérifie que le brouillon reproduit l’extrait reçu au bon endroit et préserve le reste du film. Il ne sait pas si cet extrait retire le bon objet. Le statut `DRAFT` ne vaut donc pas validation de la demande.

Sur trois mires synthétiques de 10 secondes, le masque adapté à la mire donne **300 images sur 300 identiques aux témoins**. Aucun film approuvé, aucun téléchargement de modèle, aucune intégration au moteur.

| Scénario | Résultat et contre-exemple |
|---|---|
| C1 · Câble isolé | Le rectangle et le masque réussissent. Une sélection décalée de deux pixels laisse un morceau du câble sur 40 images. Un extrait inchangé est refusé. |
| C2 · Câble partiellement caché | Le filtre rectangulaire altère le premier plan sur 20 images, de 4 à 6 secondes. Le masque préserve l’objet rouge. |
| C3 · Deux câbles | Le prototype de test attend une précision. Après sélection du câble de droite, les témoins concordent. Un extrait volontairement inversé est assemblé mais échoue à la comparaison sur 40 images. |

**Limites.** Les positions sont connues et la clarification est simulée. La détection d’objets en situation réelle, la compréhension libre d’une demande, l’autonomie avec VoiceOver et la qualité perceptive restent à vérifier. L’issue reste ouverte pour ces essais.

## Ce qui a été mesuré

Les trois mires de 160 × 96 pixels sont à 10 images par seconde, au format YUV 4:2:0. Le câble mesure 8 × 64 pixels. L’intervalle autorisé va de l’image 30 à l’image 69 incluses, à partir de zéro. Un repère bleu apparaît à 5 secondes. Un objet rouge recouvre une partie du câble sur les images 40 à 59 de C2.

Le filtre `delogo` de FFmpeg estime le fond dans un rectangle. Le masque expérimental ne remplace que la luminance noire du câble dans sa zone déclarée, par celle du fond blanc voisin. Il reconstruit 20 480 échantillons de luminance pour chacun des cas C1 et C3, et 17 600 pour C2. Cette règle est propre à ces mires. Les données reconstruites ne prouvent aucun fait filmé.

Le premier témoin fixe à 235 la luminance des seuls pixels du câble visible, selon la géométrie attendue. Le second recompose la scène depuis un fond vide avec des bornes exprimées en secondes. Les deux contrôles concordent. Ils partagent la description de la scène et le décodeur.

- **PASS · Préservation.** Les trois sources et les fichiers externes SRT et texte gardent leur empreinte. Les reçus contrôlent les horodatages, les paquets audio et le son décodé. Chaque brouillon masqué conserve les 960 000 octets PCM de sa source. Le signal consiste en une impulsion par seconde. Le retour à chaque original est vérifié sur ses 100 images et son audio.
- **FAIL · Débordement.** Avec le rectangle de C2, 5 120 échantillons diffèrent hors cible. Dans un autre essai, le remplacement volontaire de toute la boîte modifie 2 880 échantillons hors cible. Le premier essai de génération a aussi été refusé car le rapport de forme des pixels manquait. Préciser 1:1 comme sur la source a permis de reprendre sans modifier les contrôles.
- **UNVERIFIED · Utilisation.** Une séquence de commandes au clavier a simulé comparaison, sélection et annulation. Aucun participant n’a évalué ces commandes. Les aides nécessaires, le temps utilisateur et le gain d’autonomie sont inconnus.
- **NOT_APPLICABLE · Diffusion.** Aucun média publié. Les brouillons restent locaux.

Les contre-revues documentaires de Fable et d’Antigravity ont conduit à ajouter le décalage de deux pixels, à vérifier le retour à l’original et à préciser les limites d’une scène synthétique. Le second essai local a pris 7,58 secondes, hors vérification indépendante, avec Python 3.12.14, NumPy 2.4.4 et FFmpeg 9.0.2. Ce temps ne mesure pas celui d’une personne qui effectue une retouche.

## Reproduction du cas décisif

Depuis la racine du dépôt à la révision `f3f058da39793ed144e2a54dacb519d0b5d69653`, avec Python 3.12.14 et FFmpeg 9.0.2 équipé de libx264. Cette variante minimale de C3 utilise une piste silencieuse et deux traits noirs sur fond blanc. La consigne est toujours de retirer le câble de droite de 3 secondes incluses à 7 secondes exclues. Le premier extrait est la référence correcte, le deuxième retire le câble de gauche, le troisième laisse les deux en place.

```bash
set -eu
outil="$PWD/experiments/2026-11-23-macbook-pro/film-chain/retouche_locale.py"
cd "$(mktemp -d)"
fond="color=white:s=160x96:r=10:d=10,format=yuv420p"
gauche="drawbox=44:16:8:64:black:fill"
droite="drawbox=108:16:8:64:black:fill"
ffmpeg -v error -f lavfi -i "$fond,$gauche,$droite" -f lavfi \
  -i anullsrc=r=48000:cl=mono:d=10 -c:v libx264 -qp 0 -c:a aac source.mp4
for choix in droite gauche aucun
do
  case "$choix" in
    droite) reste="$gauche" ;;
    gauche) reste="$droite" ;;
    aucun) reste="$gauche,$droite" ;;
  esac
  ffmpeg -v error -f lavfi -i "$fond,$reste" -frames:v 40 \
    -c:v libx264 -qp 0 "$choix.mp4"
  if python3 -B "$outil" source.mp4 "$choix.mp4" "sortie-$choix.mp4" \
      --debut-image 30 --fin-image-exclue 70 > "$choix.json" 2> "$choix.err"
  then
    test "$choix" != aucun
    python3 - "$choix" <<'PY'
import json, subprocess, sys
name = sys.argv[1]
def frames(path):
    data = subprocess.check_output(['ffmpeg','-v','error','-i',path,
        '-map','0:v','-f','rawvideo','-pix_fmt','yuv420p','-'])
    return [data[i:i+23040] for i in range(0,len(data),23040)]
source = frames('source.mp4')
expected = source[:30] + frames('droite.mp4') + source[70:]
actual = frames('sortie-'+name+'.mp4')
assert len(actual) == len(expected) == 100
bad = [i for i in range(100) if expected[i] != actual[i]]
print(name, json.load(open(name+'.json'))['statut'], len(bad), 'images en écart')
assert bad == ([] if name=='droite' else list(range(30,70)))
PY
  else
    test "$?" -eq 2
    test "$choix" = aucun
    grep -q 'aucune image' aucun.err
    test ! -e sortie-aucun.mp4
    echo 'aucun changement : refus sans brouillon'
  fi
done
```

Sortie observée sur la version de référence.

```text
droite DRAFT 0 images en écart
gauche DRAFT 40 images en écart
aucun changement : refus sans brouillon
```

Le contrôle exige les 100 images attendues, compare chaque image décodée et exige un refus sans fichier de sortie quand le changement est omis. Les deux extraits modifiés produisent un brouillon. Seule la comparaison avec le résultat attendu identifie l’inversion.

## Suite de l’étude

Vérifier la clarification et l’annulation avec une personne utilisant VoiceOver, puis évaluer un rush autorisé avec une référence indépendante. Conserver séparément les contrôles des sous-titres du [nº 123](https://github.com/Alexmacapple/frameforge/issues/123) et les contrôles audio et de rendu partiel du [nº 124](https://github.com/Alexmacapple/frameforge/issues/124).
