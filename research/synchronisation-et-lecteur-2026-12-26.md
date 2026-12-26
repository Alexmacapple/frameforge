# Synchronisation et lecteur : ce que les outils font déjà

Relevé du 26 décembre 2026, Mac Studio, FrameForge `90dce06`, HyperFrames 0.8.33, agent-browser 0.31.1. Aides lues dans le terminal ; aucun composant ajouté. Répond aux questions restées ouvertes dans #6 et #7.

## Synchroniser la voix, les gestes et le résultat

**Verdict : garder la chaîne actuelle.**

- HyperFrames place chaque élément à l'instant écrit dans la composition. `beats` détecte le rythme d'une musique, `keyframes` inspecte les animations, `snapshot` prend des images à des instants choisis et `transcribe` date les mots d'un audio. L'aide de ces commandes ne montre rien qui relie une phrase à un geste filmé.
- agent-browser enregistre une vidéo (`record`), une trace et les échanges réseau (`har`). Son aide ne montre pas de journal daté des gestes et de leurs résultats.
- FrameForge a déjà ce lien : `capture_lib.cjs` écrit l'instant réel du geste et du résultat, `place_cues.py` pose les repères depuis la durée mesurée des voix, et `check_manifest.py` refuse les repères incohérents.

`transcribe` propose par défaut un modèle anglais. L'écoute locale en français existe déjà (`controler_narration.py`) : pas de second moteur.

## Attentes raccourcies

La chaîne joue la capture en continu et n'a aucune fonction de coupe. Une attente ne peut donc pas être raccourcie par ses outils. Si une coupe est faite ailleurs, la recette compare le film à la capture et refuse le décalage. Si un film a un jour besoin de raccourcir une attente, il faudra l'annoncer à l'écran, par exemple « Après le traitement », puis montrer le résultat réellement filmé.

## Lecteur avec transcription consultable

**Verdict : rien à développer maintenant.** YouTube est la destination choisie (#37 et #38, fermées) et propose un affichage de la transcription pour les vidéos sous-titrées (connu, non revérifié ce jour). Chaque film garde aussi son SRT, son VTT et sa transcription, lisibles sans la vidéo. À rouvrir si un film doit être publié hors de YouTube.

## Limite

Ce relevé porte sur les aides des commandes, pas sur un essai de chacune.
