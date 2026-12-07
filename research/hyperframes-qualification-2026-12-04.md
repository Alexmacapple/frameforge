# HyperFrames — qualification locale du 4 décembre 2026

**Premier essai, avant l’exception npm.** Le contrôle de la référence 0.8.33 est exécuté sur le Mac Studio. La configuration npm de cette machine impose trois jours d’ancienneté. Le paquet 0.10.10, publié le 2 décembre à 14 h 58 UTC, atteint ce seuil le **5 décembre vers 15 h 58 à Paris**. L’installation isolée a été refusée par npm avant la résolution des dépendances transitives. Les deux machines, le cache froid et les contrôles du nouveau moteur restent à qualifier. [Ticket #87](https://github.com/Alexmacapple/frameforge/issues/87) · [Version 0.10.10](https://github.com/heygen-com/hyperframes/releases/tag/v0.10.10)

## Reprise après exception npm ciblée

**Verdict sur le Mac Studio — conserver 0.8.33 pour les films approuvés.** HyperFrames 0.10.10 produit deux MP4 identiques sur cette machine, avec des images et un PCM différents de la référence contemporaine 0.8.33. Le garde rejette le candidat pour `film_output_video_changed`. La comparaison sur le second Mac et la recette éditoriale restent à faire.

- Installation dans le dossier d’essai avec `--min-release-age=3 --min-release-age-exclude=hyperframes --ignore-scripts`. La comparaison utilise ce dossier et son verrou npm, SHA-256 `8c1ad62f6b73070653c9f61628b201a913227ad9bfa7d172c6082d74d12f6e77`. L’exclusion n’a pas été ajoutée à `~/.npmrc`.
- **FAIL par défaut sous le bac réseau existant.** Sur les deux rendus, Chromium 152.0.7977.30 s’arrête au démarrage sur `SIGTRAP`. La commande de contrôle retourne une erreur d’exécution, zéro échantillon de mise en page et zéro contraste mesuré.
- **PASS avec les paramètres Chromium de la référence.** Sur cette copie locale, `HYPERFRAMES_CHROME_SANDBOX=0` remet Chromium dans la configuration de 0.8.33. Le bac réseau macOS et la coupure de la télémétrie s’appliquent aux deux versions. Le contrôle normal réussit avec neuf échantillons de mise en page et quatre contrastes. Le contre-essai reprend les sous-titres illisibles de la suite existante et échoue à `contrast_failed:0/4`. `--strict` sort à 1 sur le film normal à cause de l’avertissement `timeline_track_too_dense`, avec les quatre contrastes mesurés.
- **PASS pour les deux MP4 neufs sur le Studio.** Le film dure 54 s, comporte 1 620 images à 30 i/s, et les pistes se décodent intégralement. Le contrôle de contenu du témoin accepte les deux fichiers. Les MP4 ont tous deux le SHA-256 `98f5d65277c3b19be93111a8df6b9fa89b99e9870a0fc3029d02e20fc14fe4b6`.
- **FAIL pour la substitution au film approuvé.** Les 1 620 images décodées diffèrent à la fois de l’archive approuvée et du témoin neuf 0.8.33. Les comparaisons à 48 s montrent un cadrage et un texte concordants sur cet échantillon. Le PCM diffère de 0.8.33. Le niveau intégré et la crête restent respectivement −20,0 LUFS et −5,0 dBTP à la précision de la mesure. L’ampleur perceptive des écarts sur le film complet reste à vérifier.

- **FAIL pour la retouche directe.** Le cartouche final change les 168 images attendues, mais aussi 60 images hors scène, comme dans l’essai 0.8.33. Le PCM de la retouche est identique à celui du rendu normal 0.10.10. Le montage sans perte de la section #10 demeure la preuve locale de préservation des images approuvées.

## Version et conditions

- FrameForge local `384ff3822d2ebd3d5967b753ec35afe01f90bdaa`, `main` distant à `a388b6881e23126a9a7d564621e001696d8e5bb6`. Mac Studio, macOS 27.0, Node 24.22.1, Chromium 152.0.7977.30, FFmpeg 9.0.2.
- Référence 0.8.33, tag `6e3308be4f2ab886597fcee7c5896a5f842ec4b6`. Candidat 0.10.10, tag `792b8494b922c6748f8617c8e858ef8d9f2aaa83`. Les paquets déclarent Apache-2.0. L’archive 0.10.10 correspond au SHA-512 du registre npm et le manifeste racine ne déclare aucun script d’installation. L’archive a été lue statiquement. Provenance des dépendances transitives et comportement d’exécution du candidat à vérifier après résolution.
- Le bac à sable de rendu autorise la boucle locale et refuse la connexion à `example.com:443`. Le même accès a réussi hors bac à sable. Le test vérifie l’effet de la restriction réseau. Les journaux consignent les commandes, les fichiers copiés et les empreintes des outils et des polices. [Ticket #65](https://github.com/Alexmacapple/frameforge/issues/65)

## Référence avec le film des fenêtres modales

| Contrôle | Résultat observé |
|---|---|
| Composition | PASS, rapport de `check --json` lu avec le parseur du garde |
| Durée, fréquence, nombre d’images | PASS, 54 s, 30 images/s et 1 620 images sur chaque rendu |
| Reproductibilité sur deux rendus neufs | Les deux MP4 expérimentaux sont identiques à l’octet. Empreinte du premier rendu `2c542016ece9e3b91c4c67eff1c833d67d8dbcf6ce9798b75c0a64264ea21d79` |
| Concordance avec le film approuvé | FAIL pixel à pixel. Images décodées différentes, son PCM identique. Les encodeurs FFmpeg déclarés diffèrent aussi, sans attribution de cause. L’empreinte du film approuvé est inchangée. |
| Décodage et contenu | PASS sur les deux rendus et 59 tests existants réussis, avec contraste, garde et intégrité du brouillon |
| Contre-essais réels | Le MP4 tronqué à environ une demi-seconde est refusé pour sa durée. La variante muette est refusée pour le silence et les sept voix manquantes. La version approuvée passe les deux contrôles. |

[Contrôle du témoin #78](https://github.com/Alexmacapple/frameforge/issues/78) · [Reproductibilité sur les deux Mac #67](https://github.com/Alexmacapple/frameforge/issues/67)

## Retouche d’une scène — #10

Le cartouche final du film 47 a reçu un fond bleu nuit sur la seule fenêtre de 46,400 s à 51,975 s. La première proposition de style a été refusée par le contrôle de contraste. La seconde a passé le contrôle. Le reste de la composition, le SRT, le VTT et la transcription sont identiques sur les copies. Le PCM produit est identique.

Le rendu direct a modifié **168 images dans la scène et 60 hors de celle-ci**, sur 1620 images comparées en SHA-256 après décodage. Les deux rendus de référence sans geste donnent le même SHA-256.

Un assemblage expérimental sans perte reprend les images retouchées dans la fenêtre et les images du film approuvé ailleurs, avec la piste audio copiée. Le contrôle final retrouve **168 images modifiées dans la scène et 0 hors scène**. Le PCM est identique. L’assemblage reste une preuve locale de préservation, à examiner dans la suite de FF-10.

Les images avant et après à 48 s et l’intégralité des journaux sont conservées localement sur le Mac Studio, hors du dépôt. La lisibilité éditoriale de la retouche et l’écoute humaine restent à vérifier. [Reprise, cache et reproductibilité #10](https://github.com/Alexmacapple/frameforge/issues/10)
