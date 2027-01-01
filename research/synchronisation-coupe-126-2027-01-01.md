# Synchronisation du son après une coupe et protection des sources

[Issue nº 126](https://github.com/Alexmacapple/frameforge/issues/126), parties A et C, et complément de veille du 1er janvier 2027. La partie B (première référence, abandon de couche, présence des éléments) n'est pas dans cette branche : sa correction a été retirée le 2 janvier 2027 après trois refus de la vérification indépendante.

- **Premier tour** : départ `c8eca68`, tests rouges `b67abe1`, correctif `99b45d5`. Refusé par la relecture indépendante.
- **Première reprise** : départ `b547e18`, tests rouges `f359c62`, correctif `bf8079f`. Refusée par la relecture indépendante.
- **Seconde reprise** : départ `dce3b74`, tests rouges `90881ec`, correctif `18ac3cd`. Pas encore relue.

Essais avec FFmpeg 9.0.2 et Python 3.12.14, sans HyperFrames.

## Résultat

- **Partie A : corrigée, avec des limites écrites.** Un son en avance de 0,31 s après une coupe donne `FAIL`, avec prévu, mesuré, écart et tolérance. Les huit films abîmés que le premier correctif acceptait encore donnent `FAIL` ou `UNVERIFIED`. Les deux films sains qu'il refusait ne sont plus refusés. Les sept films que la première reprise acceptait à tort donnent `UNVERIFIED` au comparateur ; la recette seule en accepte encore un, limite écrite plus bas.
- **Complément de veille : en partie déjà couvert.** Le contrôle ajouté voit une voix retirée encore présente, un son coupé ailleurs que l'image et deux scènes interverties. Les autres cas relèvent de contrôles existants.
- **Partie C : REUSE_EXISTING.** Aucun code ajouté.
- **Aucun film existant ne déclare sa tolérance ni ses repères.** Le contrôle y rend donc `UNVERIFIED`. Il ne protégera un film réel qu'une fois cette déclaration écrite.

## Ce que dit un PASS

**Ce qu'un `PASS` affirme** : le MP4 a une seule piste vidéo et une seule piste son, en mono ou en stéréo. Sous 1 kHz environ, les voix de la fiche, chacune à sa place à la tolérance près, expliquent tout le son, sauf ce qui reste sous -50 dBFS ou plus de 13 dB sous la voix qui l'entoure. À chaque instant déclaré, l'image change, à la tolérance près, et une seule fois à moins de 0,5 s. Dans chaque scène, et de chaque côté d'une coupe déclarée, au moins une voix et une image sont mesurées à cet endroit du film. **Ce qu'il n'affirme pas** : que les instants déclarés sont les bons, que l'image qui apparaît est celle attendue, que le volume convient, ni qu'une personne perçoit le film comme synchrone.

La même phrase est dans le [README de la chaîne](../experiments/2026-11-23-macbook-pro/film-chain/README.md).

## Relecture indépendante

Codex a relu le premier correctif, puis la première reprise, le 1er janvier 2027. **Verdict : FAIL, deux fois.**

- **Premier tour** : huit films abîmés passaient, deux films sains étaient refusés, six contrôles n'étaient tenus par aucun test, et ce rapport affirmait plus que les essais.
- **Second tour** : les huit films du premier tour ne passaient plus, mais sept autres passaient. Trois contrôles n'étaient tenus par aucun test, la mire à trois segments ne gardait pas le dernier entier, et plusieurs phrases de ce rapport allaient trop loin.

### Premier tour, films abîmés acceptés

« Avant » est le résultat à `b547e18`, « Après » à `bf8079f`, pour la recette puis pour le comparateur.

| Cas | Cause | Avant | Après | Test |
|---|---|---|---|---|
| Zone muette entre deux coupes | La voix comptait au début de sa phrase, pas là où elle s'entend | PASS, PASS | UNVERIFIED, UNVERIFIED | `test_zone_muette_entre_deux_coupes` |
| Autre changement à l'instant du résultat, lui-même en retard de cinq images | Le premier changement suffisait | PASS, PASS | UNVERIFIED, UNVERIFIED | `test_autre_changement_a_l_instant_du_resultat_retarde` |
| Syllabe de 60 ms en retard de 100 ms | Une demi-seconde ressemblante cachait un fragment déplacé | PASS, PASS | FAIL, FAIL | `test_syllabe_deplacee_dans_la_phrase` |
| Voix retirée à 30 % sous une autre | La ressemblance ne voit pas une voix couverte | PASS, PASS | FAIL, FAIL | `test_voix_retiree_encore_la_sous_une_autre` |
| Tolérance relevée à 100 ms par le film jugé | Le film jugé fixait seul sa tolérance | PASS, PASS | UNVERIFIED, FAIL | `test_tolerance_relevee_par_le_film_juge` |
| Origines à `null` | `null` était converti en texte | PASS, PASS | UNVERIFIED, UNVERIFIED | `test_origine_sans_texte_lisible` |
| Un changement d'image pour deux instants déclarés | Aucun appariement | PASS, PASS | UNVERIFIED, UNVERIFIED | `test_un_changement_pour_deux_instants_declares` |
| Déclaration perdue par le film jugé | Seule la sienne était consultée | UNVERIFIED, PASS | UNVERIFIED, UNVERIFIED | `test_declaration_perdue_par_le_film_juge` |

### Premier tour, films sains refusés

| Cas | Cause | Avant | Après | Test |
|---|---|---|---|---|
| Phrase répétée dans deux scènes, fond sonore sous la seconde | La recherche prenait la première occurrence | FAIL, 2 000 ms d'avance | UNVERIFIED | `test_phrase_repetee_sous_un_fond_sonore` |
| Clip retiré qui sert aussi dans une scène gardée | La ressemblance n'attribue pas un son à un segment | FAIL | PASS | `test_clip_retire_qui_sert_aussi_ailleurs` |

### Premier tour, contrôles qu'aucun test ne tenait

| Contrôle | Test ajouté | Au commit rouge |
|---|---|---|
| Dernier morceau du clip | `test_derniere_syllabe_deplacee` | Passe déjà |
| Voix muette dans son clip | `test_voix_de_la_fiche_presque_muette` | Passe déjà |
| Voix muette dans le film | `test_voix_presque_muette_dans_le_film` | Échoue |
| Origine des images | `test_origine_sans_texte_lisible` | Échoue |
| Silence initial compté une fois | `test_silence_initial_compte_une_fois` | Passe déjà |
| Film absent ou illisible, dans la recette | `test_film_absent_ou_illisible_dans_la_recette` | Passe déjà |

Deux de ces tests, « Voix muette dans le film » et « Origine des images », échouaient déjà sur le code de départ : y retirer le contrôle ne montrait donc rien. À `18ac3cd`, les six tests passent, et chacun des six contrôles, retiré seul, fait échouer une assertion.

### Premier tour, affirmations retirées

- **« Deux scènes en avance » sur le film de réservation** : il n'y en a qu'une, `reservation-confirmee`. L'essai est refait plus bas.
- **« Trois segments reconnaissables »** : la première mire n'avait que deux scènes, et du silence à la place du troisième segment. Elle ne prouvait pas un retrait. Elle est refaite.
- **« Chaque contrôle ajouté fait échouer un test »** : c'était trop général. Les essais sont décrits dans « Preuves et rejeu », avec leur périmètre.

### Second tour, films acceptés à tort

« Avant » est le résultat à `dce3b74`, « Après » à `18ac3cd`, pour la recette puis pour le comparateur.

| Cas | Cause | Avant | Après | Test |
|---|---|---|---|---|
| Coupe suivie d'un silence, voix prévue après elle mais entendue avant : trois films | Un repère comptait du côté où il était prévu | PASS, PASS | UNVERIFIED, UNVERIFIED | `test_voix_prevue_apres_la_coupe_mais_entendue_avant` |
| Image prévue sur la coupe, vue une image plus tôt : deux films | La même | PASS, PASS | UNVERIFIED, UNVERIFIED | `test_image_prevue_a_la_coupe_mais_vue_avant` |
| Son ajouté dans le canal de graves d'un film en 5.1 | La mesure n'écoute que deux canaux | PASS, PASS | UNVERIFIED, UNVERIFIED | `test_grave_ajoute_au_film_et_absent_de_sa_reference` |
| Film en retard de 80 ms, refusé à 34 ms : tolérance relevée à 100 ms, empreintes recalculées | Le film jugé servait de témoin à sa propre déclaration | PASS, PASS | PASS, UNVERIFIED | `test_tolerance_elargie_puis_empreintes_recalculees` |

Le message nomme le côté sans repère mesuré, la disposition des canaux ou la tolérance en cause. Le dernier cas reste accepté par la recette : elle n'a que le dossier récrit sous les yeux. C'est une limite, détaillée dans « Méthode ».

### Second tour, contrôles qu'aucun test ne tenait

| Contrôle | Test |
|---|---|
| Voix entendue dans les 50 ms qui suivent un reste | `test_voix_a_moins_de_50_ms_avant_ou_apres_le_reste` |
| Recherche dans tout le film par le morceau le plus fort | `test_recherche_dans_tout_le_film_par_le_morceau_le_plus_fort` |
| Seuil de présence proportionnel au volume de la voix | `test_voix_ailleurs_et_encore_a_sa_place`, complété |

Ces contrôles étaient justes : leurs tests passent déjà au commit rouge. Le seuil de présence lui-même n'était pas justifié ; il l'est dans « Seuils ».

### Second tour, affirmations corrigées

- **« Une voix et une image mesurées de chaque côté d'une coupe »** : c'était faux tant qu'un repère comptait là où il était prévu. C'est corrigé à `18ac3cd`.
- **« Tout le son sous 1 kHz »** : vrai en mono et en stéréo seulement.
- **« Figée avec un film rendu »** : les empreintes se tiennent, elles ne prouvent pas que la déclaration existait avant le rendu.
- **« Celui du milieu est retiré »** : la mire perdait aussi la dernière seconde du troisième segment.
- **« Transcription en lecture seule »** : l'outil écrit un rapport et, sur demande, un cache.
- **Fins de sous-titre comme repères d'image** : ce choix laisse la plupart des films réels sans verdict.

## Pourquoi le défaut passait

- La recette vérifie que chaque voix reste dans son créneau. Or les clips réels commencent par un court silence : une avance de 0,31 s tient dans cette marge.
- Le comparateur tolère toute différence dans une scène annoncée changée, et ne voit rien si les deux films ont le même défaut.

## Méthode

**Voix.** La fiche donne la place prévue, les clips de voix donnent le son attendu. Aucun des deux ne vient du film jugé. Chaque clip est découpé en morceaux d'une demi-seconde à une seconde, cherchés dans le son du MP4, placé selon ses horodatages. Un morceau trouvé est retranché du son. Le reste est ensuite lu par passages de 50 ms :

- il est faible : le passage est à sa place ;
- il ressemble au passage manquant, posé à moins d'une seconde : le décalage est mesuré ;
- autrement, le son est signalé comme inexpliqué, avec ses instants, et le statut est `UNVERIFIED`.

Une voix introuvable près de sa place est cherchée dans tout le film, mais seulement dans ce qu'aucune autre voix n'explique. Une voix retirée aussi : un même clip peut donc servir ailleurs.

**Images.** Le montage déclare les instants où l'image doit changer. Il faut un seul changement mesuré à moins de 0,5 s de chacun. L'instant zéro est celui de la première image du film.

**Repères exigés.** Au moins une voix et une image de chaque côté d'une coupe déclarée, et dans chaque scène de la fiche. Un repère compte là où il est mesuré, pas là où il était prévu :

- **Voix** : un passage de 50 ms doit s'entendre en entier à 20 ms au moins de la coupe. Le filtre de mesure étale un son : la trace d'une voix qui s'arrête net dure encore 15,4 ms. Plus près, ou à cheval, le passage ne prouve aucun côté.
- **Image** : un changement sur la coupe appartient au côté qui commence. Une demi-milliseconde de marge couvre l'arrondi d'une coupe écrite à la milliseconde.

Pour dire si le son et l'image sont restés ensemble, ils sont toujours comparés selon leur place prévue : ce contrôle n'a pas changé.

**Tolérance.** Le film jugé ne la fixe plus seul :

- **Comparateur** : la plus petite des deux tolérances s'applique, celle du film jugé ou celle de sa référence. Au-delà d'une image (34 ms), la référence doit avoir déclaré et figé la sienne : celle du film jugé ne compte pas. Un repère que la référence déclare et que le film jugé ne déclare plus donne `UNVERIFIED`.
- **Recette** : jusqu'à une image, la déclaration du film suffit. Au-delà, elle doit être figée avec un film rendu : la fiche porte l'empreinte du MP4 et celle de ses entrées, déclaration comprise.
- **Plafond** : 0,1 s, valeur à laquelle la recette refuse déjà un son hors de son créneau.

**Ce que ces empreintes protègent.** Une modification accidentelle : elles ne se tiennent plus. Pas une réécriture voulue, qui les recalcule toutes. Un film peut alors cacher un écart allant jusqu'au plafond de 100 ms : devant la recette, si son dossier est récrit ; devant le comparateur, si celui de la référence l'est aussi. Trois choses le montrent : la comparaison à une référence intacte, l'historique Git, la relecture de la déclaration par une personne.

**Approbation existante.** Elle couvre la déclaration, sans mécanisme ajouté, si celle-ci est figée avec les entrées. Le document d'approbation d'un film `REVIEWED` nomme l'empreinte de la fiche, qui contient celle des entrées. Déclaration récrite et empreintes recalculées : le contrôle `fiche` échoue, `test_declaration_recrite_apres_l_approbation`. Un brouillon n'a pas cette protection, et le document d'approbation peut être récrit lui aussi.

**Pistes multiples.** `UNVERIFIED` plutôt qu'une limite écrite. Le garde exige déjà une piste vidéo et une piste son, mais un MP4 retouché après lui n'y repasse pas, et un lecteur peut jouer la seconde piste. L'inventaire des pistes reste l'objet de l'issue nº 131.

**Canaux.** Seuls le mono et la stéréo sont jugés. Autre disposition, disposition que le fichier n'écrit pas ou qui change en cours de piste : `UNVERIFIED`, avec la raison. `une_piste_de_chaque` demande ces informations dans l'appel à `ffprobe` qu'elle faisait déjà.

## Seuils

Relevé en lecture seule sur les 47 films du dépôt dont le MP4 et les clips sont sur la machine. Une commande de « Preuves et rejeu » le refait.

| Mesure | 46 films sains | Film révoqué | Seuil |
|---|---|---|---|
| Morceaux audibles retrouvés sans ambiguïté | 2 812 sur 2 812 | 19 sur 20 | Sans objet |
| Écart à la place prévue | 0,02 ms au plus | 50 ms | La tolérance du film |
| Ressemblance à la place prévue, la plus faible | 0,9989 | -0,51 | 0,9 |
| Reste audible, face à la voix qui l'entoure | -23,4 dB au plus | -7,9 dB | -13 dB, soit 5 % de l'énergie |
| Reste dans un silence | -66,4 dBFS au plus | -68,5 dBFS | -50 dBFS |

Les films réels permettraient des seuils plus serrés. La marge couvre d'autres codages : une mire passée par Opus puis AAC laisse un reste plus fort, que `test_le_codage_des_mires_garde_sa_marge` tient sous -16 dB.

La fenêtre de 0,5 s autour d'un repère d'image dépasse les 0,3 s après lesquels le contrôle « gestes » voit un résultat en retard.

**Seuil de présence, 0,5.** Une voix retrouvée ailleurs n'est dite déplacée que si moins de la moitié d'elle reste à sa place. Relevé sur les 2 812 morceaux des 46 films sains, chacun recouvert d'un autre morceau du même film : à sa place, une voix garde une part de 0,52 au moins.

| Seuil | Voix absente, dite présente | Voix présente, dite absente |
|---|---|---|
| 0,3 | 256 | 0 |
| 0,4 | 134 | 0 |
| 0,5 | 88 | 0 |
| 0,6 | 58 | 2 |
| 0,7 | 45 | 11 |
| 0,8 | 33 | 31 |

0,5 est la plus haute de ces valeurs qui ne dit jamais absente une voix présente. Plus haut, un film sain risquerait un `FAIL` ; plus bas, un décalage prouvé deviendrait plus souvent un simple doute. Ce seuil choisit entre `FAIL` et `UNVERIFIED`, jamais `PASS`.

**Film avec un fond sonore : `UNVERIFIED`.** Le fond n'est expliqué par aucune voix. Aucun des 46 films sains n'en a au-dessus de -50 dBFS.

## Mesures sur les mires

Mires de quatre secondes, coupe à 2,000 s, tolérance de 34 ms, soit une image à 30 images par seconde, écrite dans le test avant l'essai. Une commande de « Preuves et rejeu » refait ces mesures. « Départ » est le résultat à `b67abe1`, avant le premier correctif ; « accepté » veut dire qu'aucun contrôle n'était en échec.

| Cas | Repère | Prévu | Mesuré | Écart | Départ | Après |
|---|---|---|---|---|---|---|
| WAV sain | Voix, `scene-2` | 2,900 s | 2,900 s | 0 ms | Accepté | PASS |
| WebM continu | Voix, `scene-2` | 2,900 s | 2,900 s | 0 ms | Accepté | PASS |
| WebM à lacune, mal recollé | Voix, `scene-2` | 2,900 s | 2,587 s | 314 ms d'avance | Accepté | FAIL |
| WebM à lacune, bien recalé | Voix, `scene-2` | 2,900 s | 2,901 s | Moins de 1 ms | Accepté | PASS |
| Avance volontaire | Voix, `scene-2` | 2,900 s | 2,700 s | 200 ms d'avance | Accepté | FAIL |
| Retard après la coupe seule | Voix, `scene-2` | 2,900 s | 3,100 s | 200 ms de retard | Accepté | FAIL |
| Retard juste au-delà | Voix, `scene-2` | 2,900 s | 2,950 s | 50 ms de retard | Accepté | FAIL |
| Image en retard | Image, `scene-2` | 3,000 s | 3,200 s | 200 ms de retard | Accepté | FAIL |
| Voix en avance de 25 ms, image en retard de 33 ms | Les deux | Ensemble | Séparées | 58 ms | Accepté | FAIL |
| Trou d'horodatage après la coupe | Voix, `scene-2` | 2,900 s | 3,100 s | 200 ms de retard | Accepté | FAIL |
| Quatre trous de 20 ms | Voix, `scene-2` | 2,900 s | 2,980 s | 80 ms de retard | Accepté | FAIL |

Les instants diffèrent de la première version de ce rapport : ils donnent maintenant le moment où la voix s'entend, 2,900 s, et non le début du clip, 2,500 s, qui commence par du silence.

L'étude nº 124 mesurait de 313 à 320 ms d'avance avec HyperFrames. Ici, FFmpeg seul refait le même défaut : la différence vient de la façon de recoller.

**Piste son qui commence après l'image.** Réellement en retard : `FAIL`, avec l'écart mesuré. Bien placée, début muet non codé : acceptée ; la recette la refusait à tort avant le premier correctif.

**Comparateur.** Scène annoncée changée et désynchronisée, ou deux films égaux mais désynchronisés : `FAIL`. Scène annoncée changée sans déclaration : `UNVERIFIED` et code 2. Ces trois cas donnaient `PASS` à `b67abe1`.

## Retrait d'un sous-titre et vraie coupe

La source dure sept secondes : trois segments, de 0 à 2 s, de 2 à 5 s et de 5 à 7 s. Chacun a sa voix, sa bande de sous-titre incrustée, son geste et son sous-titre. Celui du milieu est retiré seul.

- **Image et voix** : `test_la_mire_contient_trois_segments_et_le_film_deux` les lit sans passer par l'outil. Le premier et le dernier segment ont autant d'images dans le film que dans la source. Le deuxième n'y est plus, sa voix non plus.
- **Textes** : `test_les_trois_documents_perdent_la_seule_replique_du_milieu` lit la transcription, le SRT et le VTT. Les trois passent de trois répliques à deux, et la dernière avance de trois secondes. Un document de la source oublié à côté du film coupé est refusé par le contrôle `fiche`.

La mire précédente durait huit secondes, et le film perdait la dernière.

| Opération | Résultat | Décision |
|---|---|---|
| Vraie coupe, repères recalés | PASS, voix retirée absente | Témoin sain |
| Son du segment retiré gardé à la place du suivant | FAIL | Contrôle ajouté |
| Voix retirée à 30 % sous la suivante | FAIL | Contrôle ajouté |
| Son coupé 200 ms plus loin que l'image | FAIL | Contrôle ajouté |
| Voix de deux scènes interverties | FAIL | Contrôle ajouté |
| Image du segment retiré gardée sous la bonne voix | PASS de la synchronisation, FAIL des gestes (résultat de la scène 2 absent). Sans geste dans la scène, rien ne le verrait : limite écrite, faute de contrôle de présence depuis le retrait de la partie B | REUSE_EXISTING, `test_image_du_segment_retire_gardee` |
| Sous-titre retiré des fichiers SRT et VTT, voix et image gardées | FAIL du contrôle `fiche` | REUSE_EXISTING, `test_retrait_du_seul_repere_de_sous_titre` |
| Segment retiré de la fiche, pas du film | FAIL du contrôle `duree`, 210 images au lieu de 120 | REUSE_EXISTING, `test_segment_retire_de_la_fiche_mais_pas_du_film` |

Le contrat est donc net : la fiche impose un sous-titre par phrase. Aucune opération « retirer le texte seul » n'est prévue.

**`ffmpeg-skill` 5.7.0 : EXTRACT_ONLY.** Seule l'idée est reprise : distinguer les deux opérations. Le dépôt ne contient ni son code ni ses notes de version. Le correctif annoncé, sa révision et sa licence restent UNVERIFIED. Rien n'a été installé ni téléchargé.

## Autres attaques de l'auteur

### Première reprise

« Avant » et « Après » donnent le statut de la synchronisation, à `b547e18` puis à `bf8079f`. Sauf mention contraire, c'est celui de la recette.

| Attaque | Avant | Après | Test |
|---|---|---|---|
| Trou de 60 ms dans une phrase | PASS | UNVERIFIED | `test_trou_de_60_ms_dans_une_phrase` |
| Voix retirée à 30 %, sans déclaration | PASS | UNVERIFIED | `test_voix_retiree_encore_la_sous_une_autre` |
| Tolérance relevée dans le film et dans sa référence | PASS du comparateur | UNVERIFIED | `test_tolerance_relevee_dans_les_deux_films` |
| Seconde piste son, ou seconde piste vidéo | PASS | UNVERIFIED | `test_plusieurs_pistes_ou_aucune` |
| Voix retirée en opposition de phase, qui s'annule en mono | PASS | UNVERIFIED | `test_son_different_a_gauche_et_a_droite` |
| Voix d'un seul côté | PASS | UNVERIFIED | `test_son_different_a_gauche_et_a_droite` |
| Film sain dont la piste son s'arrête avant l'image | UNVERIFIED | PASS | `test_piste_son_qui_finit_avant_l_image` |
| Même film, phrase coupée au milieu | UNVERIFIED | UNVERIFIED | `test_piste_son_qui_finit_avant_l_image` |
| Autre voix de même durée, voix à l'envers, polarité inversée | UNVERIFIED | UNVERIFIED | `test_voix_remplacee_inversee_ou_a_l_envers` |
| Son ralenti de 3 % | UNVERIFIED | FAIL | `test_son_ralenti_coupe_ou_coupes_rapprochees` |
| Phrase coupée au milieu, ou deux coupes à 0,2 s d'écart | UNVERIFIED | UNVERIFIED | `test_son_ralenti_coupe_ou_coupes_rapprochees` |
| Image figée après la coupe | UNVERIFIED | UNVERIFIED | `test_image_figee_apres_la_coupe` |
| Film d'une seconde de trop, ou à 25 images par seconde | FAIL de `duree` | FAIL de `duree` | `test_film_trop_long_ou_a_une_autre_cadence` |
| Voix affaiblie de 20 dB, reste 20 dB sous la voix, sifflement à 3 kHz | PASS | PASS, limite écrite | `test_sons_que_la_mesure_n_entend_pas` |
| Autre changement à l'instant prévu, résultat 0,6 s plus tard | PASS, `gestes` en FAIL | PASS, `gestes` en FAIL, limite écrite | `test_autre_changement_et_resultat_bien_plus_tard` |
| Repères récrits dans le film et dans sa référence | PASS du comparateur | PASS, limite écrite | `test_reperes_recrits_dans_les_deux_films` |

### Seconde reprise

« Avant » à `dce3b74`, « Après » à `18ac3cd`. « Commande » renvoie à « Attaques sans test », dans « Preuves et rejeu ».

| Attaque | Avant | Après | Test |
|---|---|---|---|
| Voix forte qui s'arrête net sur la coupe | PASS | UNVERIFIED | `test_voix_forte_qui_s_arrete_net_sur_la_coupe` |
| Voix prévue avant la coupe, entendue après | UNVERIFIED, mais pour l'autre côté | UNVERIFIED | `test_voix_prevue_avant_la_coupe_mais_entendue_apres` |
| Image prévue avant la coupe, vue dessus | PASS | UNVERIFIED | `test_image_prevue_avant_la_coupe_mais_vue_dessus` |
| Image sur une coupe écrite à la milliseconde, 0,3 ms avant elle | PASS | PASS, film sain | `test_image_sur_une_coupe_ecrite_a_la_milliseconde` |
| Seule voix d'un côté, retrouvée de l'autre à plus que la tolérance | FAIL | FAIL | `test_voix_d_un_cote_retrouvee_de_l_autre` |
| Voix de 70 ms à cheval sur la coupe | PASS | UNVERIFIED | Commande |
| Voix dont seuls les 50 derniers millièmes sont après la coupe | PASS | UNVERIFIED | Commande |
| Voix dont les 70 derniers millièmes sont après la coupe | PASS | PASS | Commande |
| Coupe déclarée à 0 s, à la fin du film, ou deux coupes à 20 ms l'une de l'autre | UNVERIFIED | UNVERIFIED | Commande |
| Canal de graves sonore en 5.1 ou en 7.1 | PASS | UNVERIFIED | `test_autre_disposition_que_mono_ou_stereo` |
| Canal de graves sonore en 2.1, canal arrière sonore en 5.1 | UNVERIFIED, mais pour un autre motif | UNVERIFIED | `test_autre_disposition_que_mono_ou_stereo` |
| Film sain en 3.0 ou en 5.1 | PASS | UNVERIFIED, non mesuré | `test_autre_disposition_que_mono_ou_stereo` |
| Disposition des canaux que le fichier n'écrit pas | PASS | UNVERIFIED | `test_disposition_que_le_film_n_ecrit_pas` |
| Piste AC-3 qui passe de la stéréo au 5.1 | FAIL à tort | UNVERIFIED | `test_disposition_qui_change_en_cours_de_piste` |
| Stéréo dont un côté est muet, quatre canaux dont deux muets | UNVERIFIED | UNVERIFIED | Commande |
| Stéréo et mono à 8 kHz, mono à 44,1 kHz | PASS | PASS, films sains | `test_mono_et_stereo_acceptes` |
| Mono à 96 kHz, voix de la mire en bruit | UNVERIFIED | UNVERIFIED, film sain non jugé | Commande |
| Tolérance de 100 ms ajoutée à la référence, sans ses empreintes | PASS du comparateur | UNVERIFIED | `test_tolerance_elargie_puis_empreintes_recalculees` |
| Film et référence récrits, toutes les empreintes recalculées | PASS du comparateur | PASS, limite écrite | `test_tolerance_elargie_puis_empreintes_recalculees` |
| Tolérance de la référence plus large que celle du film en retard | FAIL | FAIL | `test_reference_plus_large_que_le_film` |

## Essai sur les films réels

Copies jetables des 47 films, déclaration écrite pour l'essai : 34 ms de tolérance, aucune coupe, et un repère d'image à la fin de chaque sous-titre de la fiche. Une commande de « Preuves et rejeu » le refait.

- **Films intacts** : sur les 46 films sains, 15 `PASS`, 31 `UNVERIFIED`, aucun `FAIL`. Les 31 n'ont pas de repère d'image unique à tous les instants choisis. Le film révoqué donne `FAIL`. La fin d'un sous-titre n'est donc pas un repère fiable en général : il faut choisir, scène par scène, un changement net et isolé.
- **Son avancé de 0,32 s à partir du milieu** : `FAIL` pour les 47 films. Film 47 : quatre scènes en avance de 320 ms. Clavier : deux. Réservation : **une seule**, `reservation-confirmee`. Le premier rapport en annonçait deux.

Ces résultats sont les mêmes à `bf8079f` et à `18ac3cd`.

Sans déclaration, la recette des films 47, réservation et clavier donne les mêmes statuts à `bf8079f` qu'à `b547e18`, et avec le `comparer_rendus.py` de `18ac3cd` qu'avec celui de `dce3b74` : aucun `FAIL`, synchronisation `UNVERIFIED`.

## Partie C, protection des sources

Inventaire des écritures de `film-chain` et du garde, face aux familles citées par l'issue :

| Famille | Chemin dans FrameForge | Preuve du refus d'écraser |
|---|---|---|
| Rendu | `guarded_hyperframes_v2.py` | `test_existing_film_is_never_replaced` |
| Témoin | `witness_reference.py` | `test_composition_check.py`, refus « témoin existant, non écrasé » |
| Retouche | `retouche_locale.py` | `test_remplace_exactement_trois_images_et_conserve_la_piste_audio` |
| Capture | `capture_lib.cjs` | `test_second_capture_is_refused_and_the_first_is_kept`, `test_raw_take_never_goes_through_a_link` |
| Transcription | `controler_narration.py` | Ne modifie pas les voix. Écrit un rapport et refuse d'en remplacer un : `test_rapport_existant_conserve`. Avec `--ecoutes`, écrit aussi un cache, dont le nom vient de l'empreinte de la voix |
| Génération de voix | Les trois synthèses | `test_existing_clip_is_never_overwritten` et `test_existing_clip_is_preserved_when_it_appears_during_publication` |
| Mesures | `measure_audio.py`, `recette.py`, `comparer_rendus.py` | Aucun fichier écrit ; `test_existing_report_is_kept` ; `test_exit_code_follows_the_verdict` |
| Planche d'images | `contact_sheet.py` | `test_une_planche_existante_n_est_pas_ecrasee` |
| Détourage | Aucun code trouvé | NOT_APPLICABLE |
| Téléchargement | Aucun dans `film-chain`, seul un appel au moteur d'écoute local | NOT_APPLICABLE |

**Collisions rejouées.** Le script de l'étude nº 124 pour le garde et une commande par cas pour la retouche locale : destination neuve acceptée ; source visée directement, par lien symbolique et par lien physique refusée. Les empreintes des sources sont inchangées.

`ff59-insert-anime/render_insert.py`, script propre à un film, refuse aussi une sortie existante : vu à la lecture, sans test.

## Ce que le contrôle ne prouve pas

- **Repère d'image trompeur** : il dit que l'image change, pas ce qui apparaît. Un autre changement à l'instant prévu passe, si le résultat attendu arrive plus d'une demi-seconde après. Le contrôle « gestes » de la recette voit ce retard pour un geste de la fiche ; le comparateur seul, non.
- **Image entre deux repères** : non mesurée. Une coupe oubliée au milieu d'une scène n'est pas signalée pour l'image.
- **Déclaration faite après coup** : un repère relevé sur un film abîmé valide son défaut. Une déclaration récrite dans le film et dans sa référence aussi. L'origine doit être écrite ; sa vérité n'est pas contrôlée.
- **Tolérance relevée après coup** : jusqu'au plafond de 100 ms, si toutes les empreintes sont recalculées. La recette ne le voit pas ; le comparateur non plus, si la référence est récrite de même. Voir « Ce que ces empreintes protègent ».
- **Son près d'une coupe** : à moins de 20 ms, une voix ne prouve aucun côté. Un côté qui n'a qu'une voix de moins de 70 ms contre la coupe reste `UNVERIFIED`.
- **Autre disposition que le mono ou la stéréo** : rien n'est jugé, même si le film est sain.
- **Son discret** : un son en trop, ou une syllabe absente ou déplacée, passe sous -50 dBFS, à plus de 13 dB sous la voix qui l'entoure, ou au-dessus de 1 kHz environ. Le codage laisse lui-même jusqu'à -23,4 dB sur les films du dépôt.
- **Volume** : une voix affaiblie passe tant qu'elle dépasse -50 dBFS.
- **Clip de voix ou fiche faux** : ils servent de référence. L'empreinte du clip est contrôlée par la fiche, pas ici.
- **Plusieurs pistes** : rien n'est jugé, voir l'issue nº 131.
- **Film sain sans verdict** : musique, bruit de fond, voix compressée ou égalisée au montage, son différent à gauche et à droite, débit de codage trop faible pour le son, image qui bouge autour d'un repère, coupe déclarée à 0 s ou à la fin du film. Le résultat est `UNVERIFIED`, et une personne regarde.
- **Repère déplacé exprès dans une scène changée** : le comparateur rend `UNVERIFIED`. Il ne sait pas si c'était voulu.
- **Première référence** : `witness_reference.py` ne lance pas ce contrôle ; la recette le fait sur le film livré.
- **HyperFrames** : aucun rendu réel. Le défaut est celui de l'étude nº 124, refait par FFmpeg.
- **Perception du décalage, écoute, VoiceOver, NVDA** : UNVERIFIED, aucun essai humain.

## Preuves et rejeu

Toutes les commandes se lancent depuis le dossier de la chaîne.

```bash
cd "$(git rev-parse --show-toplevel)/experiments/2026-11-23-macbook-pro/film-chain"
python3 -B -m unittest test_synchronisation test_comparer_rendus
python3 -B -m unittest
```

**Première reprise.**

- **À `f359c62`, tests rouges** : `Ran 81 tests in 173.089s`, `FAILED (failures=56)`, aucune erreur. 24 tests échouent. Neuf nouveaux tests y passent déjà : ils tiennent des contrôles que rien ne tenait, ou des cas confiés à un contrôle existant.
- **À `bf8079f`** : les mêmes fichiers donnent `Ran 119 tests in 161.465s`, `OK`. Les 38 tests de plus, écrits avec le correctif, n'ont pas d'état rouge commité. Ils couvrent les deux côtés de chaque seuil, les autres attaques et les limites écrites.
- **Suite complète à `bf8079f`** : `Ran 692 tests in 569.780s`, `OK (skipped=16)`. La référence à `b547e18` était de 626 tests, dont 16 sautés. Un test a changé de nom avec sa mire, `test_segment_retire_de_la_fiche_mais_pas_du_film` ; aucun n'a disparu.
- **Contrôles retirés un à un** : `mutation_check.py --list` déclare 77 retraits pour `comparer_rendus.py`. Joués un par un dans cette reprise, tous sont vus : 74 par une assertion, 3 par une erreur. Ces trois-là, film ou texte absent et piste vidéo absente, datent d'avant l'issue. Trois retraits de `recette.py` liés à cette partie sont vus aussi. `mutation_check.py` lui-même n'a pas été lancé, et les contrôles qu'il ne déclare pas ne sont pas garantis.

**Seconde reprise.**

- **À `90881ec`, tests rouges** : les deux modules donnent `Ran 138 tests`, `FAILED (failures=26)`, aucune erreur. 13 tests échouent, dont trois qui existaient et attendent davantage. Neuf des nouveaux tests y passent déjà : trois tiennent un contrôle juste que rien ne tenait, ou un calcul à ne pas changer ; les autres décrivent des cas déjà bien jugés.
- **À `18ac3cd`** : les mêmes fichiers donnent `Ran 140 tests`, `OK`. Les deux tests de plus, écrits avec le correctif, sont `test_disposition_que_le_film_n_ecrit_pas` et `test_piste_son_avant_la_piste_image`.
- **Suite complète à `18ac3cd`** : `Ran 729 tests`, `OK (skipped=16)`. La référence à `4448191` était de 708 tests, dont 16 sautés : les 21 de plus sont ceux de cette reprise, aucun n'a disparu.
- **Contrôles retirés un à un** : `mutation_check.py --list --fichier comparer_rendus.py` en déclare 91. Joués un par un à `18ac3cd`, tous font échouer une assertion, y compris les trois que la première reprise ne voyait que par une erreur. Les retraits essayés par la relecture, et d'autres sur chaque ligne changée (comparaisons, constantes, bornes), sont vus aussi. `mutation_check.py` lui-même n'a pas été lancé en entier, et les contrôles qu'il ne déclare pas ne sont pas garantis.

Assertions existantes adaptées dans `test_synchronisation.py`, seconde reprise : la place d'un passage dans sa zone, comptée là où il est mesuré ; la mire à trois segments ; la tolérance figée par la référence seule. Première reprise : les instants, comptés là où la voix s'entend ; « mouvement déjà commencé », remplacé par le nombre de changements trouvés ; la mire du segment retiré, refaite.

**Mesures des mires.**

```bash
python3 -B - <<'FIN'
import test_synchronisation as t

def image(instant):
    return f"{t.mires.FOND},{t.mires.PREMIER}," + t.mires.SECOND.replace("gte(t,3)", f"gte(t,{instant})")

def retards(*instants, duree):
    trous = "+".join(f"gte(PTS*TB,{i})" for i in instants)
    return "-bsf:a", f"setts=ts='PTS+({trous})*{duree}/TB'"

for nom, film, horodatage in (
    ("WAV sain", {}, None),
    ("WebM continu", {"webm": True}, None),
    ("WebM à lacune, mal recollé", {"webm": True, "trou": True, "recoller": t.COLLE}, None),
    ("WebM à lacune, bien recalé", {"webm": True, "trou": True, "recoller": t.CALE}, None),
    ("Avance volontaire", {"second": 5.3}, None),
    ("Retard après la coupe seule", {"second": 5.7}, None),
    ("Retard juste au-delà", {"second": 5.55}, None),
    ("Image en retard", {"image": image(3.2)}, None),
    ("Voix en avance, image en retard", {"second": 5.475, "image": image(3.03)}, None),
    ("Trou d'horodatage", {}, retards(2, duree=0.2)),
    ("Quatre trous de 20 ms", {}, retards(1.8, 1.9, 2.0, 2.1, duree=0.02)),
):
    mire = t.Mire()
    mire.setUp()
    mire.monter(**film)
    if horodatage:
        mire.copier_pistes(*horodatage)
    problemes, manques, mesures = mire.mesurer()
    print(nom, "FAIL" if problemes else "UNVERIFIED" if manques else "PASS", *problemes, *manques, mesures, sep="\n  ")
    mire.doCleanups()
FIN
```

**Relevé des seuils.** Une ligne par film : morceaux retrouvés, plus grand écart, plus faible ressemblance, plus fort reste sous une voix, plus fort reste dans un silence. Le film révoqué est la ligne `local`.

```bash
python3 -B - <<'FIN'
import json, math
from pathlib import Path
import comparer_rendus as c

def db(x):
    return 10 * math.log10(x) if x else -math.inf

for fiche in sorted(Path("../..").rglob("provenance-manifest.json")):
    film, scenes = json.loads(fiche.read_text()), None
    if "film" not in film:
        continue
    video = fiche.parent / film["film"]["output_ref"]
    voix = [(fiche.parent / s["narration"]["audio_ref"], s["narration"]["start_s"]) for s in film["scenes"]]
    if not all(f.is_file() for f in (video, *(v for v, _ in voix))):
        continue
    clips = [(c.son_date(v, c.FINESSE), c.unites(t)) for v, t in voix]
    son = c.son_date(video)
    bande = c.Bande(son, len(son) + c.RECHERCHE)
    forts = [(m, t + m[1] * c.FINESSE) for clip, t in clips for m in c.audibles(clip)]
    dates = [bande.autour(m, t, c.unites(0.034)) for m, t in forts]
    ecart = max(abs(d[0] - t) for d, (_, t) in zip(dates, forts) if d) / c.UNITE * 1000
    note = min(max(bande.note(m, t + e)[0] for e in range(-12, 13)) for m, t in forts)
    c.dater(bande, clips, c.unites(0.034))
    bouts = [bande.reste_et_voix(r, c.PAS) for r in range(0, len(bande.reste), c.PAS)]
    sous = max((db(r / v) for r, v in bouts if r > c.AUDIBLE), default=-math.inf)
    seul = max(db(r) for r, v in bouts if v < c.AUDIBLE)
    print(fiche.parent.name, f"{sum(d is not None for d in dates)}/{len(forts)} {ecart:.2f} ms {note:.4f} {sous:.1f} dB {seul:.1f} dBFS", flush=True)
FIN
```

**Essai sur les films réels.** L'argument est l'avance donnée au son à partir du milieu du film, en secondes ; `0` juge le film intact.

```bash
python3 -B - 0.32 <<'FIN'
import json, subprocess, sys, tempfile
from pathlib import Path
import comparer_rendus as c

avance = float(sys.argv[1])
for fiche in sorted(Path("../..").rglob("provenance-manifest.json")):
    film = json.loads(fiche.read_text())
    if "film" not in film:
        continue
    noms = [film["film"]["output_ref"], *(s["narration"]["audio_ref"] for s in film["scenes"])]
    if not all((fiche.parent / nom).is_file() for nom in noms):
        continue
    with tempfile.TemporaryDirectory() as copie:
        for lien in (Path(copie) / nom for nom in (fiche.name, *noms)):
            lien.parent.mkdir(parents=True, exist_ok=True)
            lien.symlink_to((fiche.parent / lien.relative_to(copie)).resolve())
        mp4, source, duree = Path(copie) / noms[0], fiche.parent / noms[0], film["film"]["duration_s"]
        if avance:
            mp4.unlink()
            filtre = (f"[0:a]asplit[a][b];[a]atrim=0:{duree / 2},asetpts=PTS-STARTPTS[c];"
                      f"[b]atrim={duree / 2 + avance},asetpts=PTS-STARTPTS[d];[c][d]concat=v=0:a=1,apad[s]")
            subprocess.run(["ffmpeg", "-v", "error", "-i", source, "-filter_complex", filtre, "-map", "0:v", "-map", "[s]",
                            "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-t", str(duree), mp4], check=True)
        (Path(copie) / c.SYNCHRO).write_text(json.dumps({
            "version": 1, "tolerance_s": 0.034, "tolerance_origin": "une image", "cuts_s": [],
            "images_s": [s["caption"]["end_s"] for s in film["scenes"]], "images_origin": "fins de sous-titre"}))
        problemes, manques, _ = c.synchronisation(copie, mp4)
    print(fiche.parent.name, "FAIL" if problemes else "UNVERIFIED" if manques else "PASS", *problemes, *manques, sep="\n  ")
FIN
```

**Seuil de présence.** La part la plus faible d'une voix à sa place, puis une ligne par seuil.

```bash
python3 -B - <<'FIN'
import json
from pathlib import Path
import comparer_rendus as c

absentes, presentes = [], []
for fiche in sorted(Path("../..").rglob("provenance-manifest.json")):
    film = json.loads(fiche.read_text())
    if "film" not in film or film["film"]["approval"]["status"] == "REVOKED":
        continue
    video = fiche.parent / film["film"]["output_ref"]
    voix = [(fiche.parent / s["narration"]["audio_ref"], s["narration"]["start_s"]) for s in film["scenes"]]
    if not all(f.is_file() for f in (video, *(v for v, _ in voix))):
        continue
    son = [0.0] * 2000 + c.son_date(video) + [0.0] * 4000
    forts = [(m, c.unites(t) + (2000 + m[1]) * c.FINESSE) for v, t in voix for m in c.audibles(c.son_date(v, c.FINESSE))]
    for n, (m, place) in enumerate(forts):
        # Le morceau à sa place, puis un autre de la même voix pris ailleurs dans le film.
        duree, ici = m[2] - m[1] + 2 * c.PAS, c.PAS * c.FINESSE + place % c.FINESSE
        vrai, autre = (son[p // c.FINESSE - c.PAS :][:duree] for p in (place, forts[(n + 1) % len(forts)][1]))
        gain = c.Bande(vrai, duree).note(m, ici)[2]
        absentes.append(c.Bande(autre, duree).part(m, ici, c.unites(0.034)) / gain)
        presentes.append(c.Bande([a + b for a, b in zip(vrai, autre)], duree).part(m, ici, c.unites(0.034)) / gain)
print(len(presentes), "morceaux, part la plus faible d'une voix à sa place :", round(min(presentes), 2))
for seuil in (0.3, 0.4, 0.5, 0.6, 0.7, 0.8):
    print(seuil, "absente dite présente :", sum(p >= seuil for p in absentes), "; présente dite absente :", sum(p < seuil for p in presentes))
FIN
```

**Trace d'un son qui s'arrête net.**

```bash
python3 -B - <<'FIN'
import tempfile
from pathlib import Path
import comparer_rendus as c
import test_recette as mires

with tempfile.TemporaryDirectory() as dossier:
    clip = Path(dossier) / "net.wav"
    # Son constant de 0,25 à 0,5 s, arrêté net.
    mires.ffmpeg("-f", "lavfi", "-i", "aevalsrc='0.9*between(n,12000,23999)':s=48000:d=1", "-c:a", "pcm_f32le", str(clip))
    son = c.son_date(clip, c.FINESSE)
    print(f"trace jusqu'à {1000 * max(i for i, x in enumerate(son) if abs(x) > 1e-9) / c.UNITE - 500:.1f} ms après la fin")
FIN
```

**Attaques sans test.** À lancer aussi à `dce3b74` pour la colonne « Avant ».

```bash
python3 -B - <<'FIN'
import comparer_rendus as c
import test_synchronisation as t

def fort(duree, silence):
    return f"anoisesrc=r=48000:a=1:c=pink:seed=5:d={duree},volume=2,adelay={silence}:all=1"

for nom, clip, film, declaration in (
    ("Voix finie 50 ms après la coupe", (0.35, 200), {}, {"cuts_s": [3.0]}),
    ("Voix finie 70 ms après la coupe", (0.37, 200), {}, {"cuts_s": [3.0]}),
    ("Voix de 70 ms à cheval sur la coupe", (0.07, 460), {}, {"cuts_s": [3.0]}),
    ("Coupe déclarée à 0 s", None, {}, {"cuts_s": [0, 2.0]}),
    ("Coupe déclarée à la fin du film", None, {}, {"cuts_s": [2.0, 4.0]}),
    ("Deux coupes à 20 ms l'une de l'autre", None, {}, {"cuts_s": [2.98, 3.0]}),
    ("Son d'un seul côté", None, {"apres": "pan=stereo|c0=c0|c1=0*c0"}, {}),
    ("Quatre canaux, deux muets", None, {"apres": "pan=quad|c0=c0|c1=c0|c2=0*c0|c3=0*c0"}, {}),
    ("Mono à 8 kHz", None, {"apres": "aresample=8000"}, {}),
    ("Mono à 96 kHz", None, {"apres": "aresample=96000"}, {}),
):
    mire = t.Mire()
    mire.setUp()
    if clip:
        mire.clip("voice2.wav", fort(*clip))
        mire.base.figer()
    mire.monter(**film)
    problemes, manques, _ = mire.mesurer(**declaration)
    print(nom, "FAIL" if problemes else "UNVERIFIED" if manques else "PASS", *problemes, *manques, sep="\n  ")
    mire.doCleanups()
FIN
```
