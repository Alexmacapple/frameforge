# Étude documentaire de l’export XMEML (#91), 5 décembre 2026

## Portée

Étude sans installation ni exécution du code amont, demandée par Alex pour #91. ffmpeg-skill a été cloné en lecture seule dans le dossier temporaire de la session. Aucun test amont n’a été lancé. Aucun logiciel de montage n’est installé sur le Mac Studio. FrameForge est lu depuis `1513f62` (`origin/main`).

## Références figées

| Élément | Valeur |
| --- | --- |
| ffmpeg-skill v4.40.6 | `e95e3b11ef057eb6533495ffb92de332f12a5379`, 4 décembre 2026 |
| PR 865 (export XMEML) | fusionnée en `39cad463d5fa041f5132f12d1d6563f71a5cdb95`, incluse dans v4.40.6 |
| Issue 849 amont | ouverte : la PR n’en livre qu’une première tranche |
| `main` amont au moment de l’étude | `213d61c1f1528e1c801f97fc6bcce846929ac9b3`, 6 commits après la release ; un seul touche `render.py` (`cc507d97`, écriture des fichiers annexes), aucun `timeline.py` |
| Licence | MIT, fichier `LICENSE` au SHA figé et métadonnée GitHub |
| HyperFrames de référence | 0.8.33 |

## Ce que fait l’export amont

`render.py project.json --export-timeline edit.xml` appelle `to_xmeml()` dans `scripts/_common/timeline.py`. La fonction lit la timeline neutre de `build()`, commune aux formats EDL, FCPXML et OTIO.

- XMEML version 5 : plans en V1, audio lié en A1, une seule musique sur sa propre piste, fondus enchaînés centrés sur la coupe, marqueurs de chapitre, vitesse constante par l’effet Time Remap.
- Chaque fichier source déclare sa propre cadence et son timecode de départ. Une cadence que XMEML ne peut pas écrire est refusée par son nom, sans arrondi silencieux.
- Ce que le format ne porte pas est listé dans `not_exported` : sous-titres, habillage, incrustations, recadrage, traitements audio, loudness.
- Les incrustations sur pistes supérieures et les zooms par images clés, demandés dans l’issue 849, ne sont pas livrés.
- Tests amont nommés dans la décision de conception : `test_xmeml_round_trip_matches_the_cut`, avec comparaison à FCPXML, les tests de cadence, de timecode source, de durée inconnue, de vitesse maximale et d’audio seul. Il y a 14 tests `test_xmeml_*` dans `tests/test_orchestration.py`. Ils n’ont pas été exécutés.

## Écart avec le modèle de FrameForge

Un film FrameForge n’est pas une suite de plans. C’est une capture continue (`capture.mp4`), des narrations placées à des instants précis (`scenes[].narration.start_s`), des sous-titres incrustés et un habillage HTML rendu par HyperFrames.

| Élément FrameForge | Dans le modèle `build()` amont | Conséquence |
| --- | --- | --- |
| Capture ou rushes | plans successifs avec entrée et sortie | représentable |
| Narration par scène, à un instant donné | absent : seule une musique part de 0 | non représentable sans étendre `build()` ; la transmettre comme plan déplacerait les phrases |
| Sous-titres | `not_exported` | SRT et transcription à livrer à part, comme le prévoit #91 |
| Habillage HTML, inserts, pointeur | `not_exported` | à aplatir en segments pré-rendus |
| Cadence 30 im/s | acceptée | aucun risque de refus |

Réutiliser l’outil amont tel quel ferait perdre en silence le placement de la narration. C’est l’écart exact que le ticket interdit.

## Exports déjà disponibles

- FrameForge n’a aucun export de timeline.
- HyperFrames 0.8.33 n’exporte aucune timeline. Il peut rendre en MOV ProRes 4444 avec couche alpha, présenté comme utilisable dans Final Cut Pro et DaVinci Resolve. C’est le moyen naturel de fournir l’habillage en segment pré-rendu sur une piste supérieure. Il resterait aplati et non éditable.

## Prise en charge par les logiciels

| Logiciel | Constat documentaire | Statut |
| --- | --- | --- |
| Premiere Pro | Adobe liste le XML de Final Cut Pro parmi les formats de projet. Son tutoriel de migration indique que Premiere lit le XML de FCP 7 et pas le FCPXML. | UNVERIFIED : logiciel absent, version non testée |
| DaVinci Resolve | Import par Fichier > Importer une timeline (AAF, EDL, XML). Les sources secondaires citent FCP 7 XML v5 depuis Resolve 16. Matrice officielle de Blackmagic non consultée. | UNVERIFIED : logiciel absent, version non testée |

## Verdict

**EXTRACT_ONLY confirmé.** La licence MIT permet de reprendre la méthode. Le code ne correspond pas au modèle de FrameForge. Éléments à extraire :

1. Les conventions d’écriture XMEML : `<rate>` avec `timebase` et `ntsc`, timecode et durée propres à chaque fichier, `pathurl` en URL de fichier, liens vidéo et audio, cadre de coupe explicite plutôt que `-1`. La décision amont signale un décalage d’une image avec l’adaptateur FCP 7 d’OpenTimelineIO 0.18.1.
2. La règle `not_exported` : tout ce qui ne passe pas est nommé dans le résultat.
3. Le test aller-retour : relire le XML produit et comparer chaque entrée, sortie et durée à la timeline source, à l’image près.
4. Le refus explicite d’une cadence impossible à écrire.

## Esquisse d’un essai, si Alex l’autorise

Un écrivain local dans `film-chain`, sans dépendance, qui lit une fiche et produit :

- V1 : la capture ou les rushes ;
- V2 (option) : l’habillage pré-rendu par HyperFrames en ProRes 4444 avec alpha, déclaré aplati ;
- A1 à An : une narration par scène, à son `start_s` ;
- à part : le SRT, le VTT et la transcription ;
- un manifeste des médias avec leurs SHA-256, et un XML identique d’un export à l’autre.

Le film approuvé, sa référence et le garde ne changent pas : l’export est seulement une sortie supplémentaire.

## Ce qui bloque l’essai

- Contre-revue indépendante, puis décision d’Alex, exigées par #91.
- Deux rushes autorisés, comme pour #48.
- Premiere Pro ou DaVinci Resolve, avec sa version, pour l’import réel. Sans eux, l’import reste UNVERIFIED.
- Recette VoiceOver de l’import, à faire par une personne.

## Sources

- [Release v4.40.6](https://github.com/kajisho5/ffmpeg-skill/releases/tag/v4.40.6), [issue 849](https://github.com/kajisho5/ffmpeg-skill/issues/849), [PR 865](https://github.com/kajisho5/ffmpeg-skill/pull/865)
- Code lu au SHA figé : `scripts/_common/timeline.py` (`build`, `to_xmeml`), `docs/design-decisions.d/2026-12-03-849-xmeml-timeline.md`, `LICENSE`
- [Formats pris en charge par Premiere Pro](https://helpx.adobe.com/premiere-pro/using/supported-file-formats/supported-file-formats.html), [migration depuis Final Cut Pro](https://www.adobe.com/learn/premiere-pro/web/migrate-from-final-cut-pro)
- [Import AAF et XML dans Resolve, Emerson College](https://support.emerson.edu/hc/en-us/articles/21709259981723-Importing-an-AAF-XML-into-Resolve), [export Resolve de PluralEyes](https://help.maxon.net/rg/en-us/Content/html/Pluraleyes-export-to-resolve.html) : sources secondaires
