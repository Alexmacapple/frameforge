# HyperFrames `snapshot --elements` : étude de l'issue 101

26 décembre 2026. Lecture de code seulement : rien d'amont n'a été installé ni exécuté.

## Verdict : NO_CHANGE

`snapshot --elements` décrit le texte et les médias que le DOM semble peindre à quelques instants choisis. Il ne lit ni les pixels, ni le MP4. Il ignore l'occultation et la couleur du texte.

Pour FrameForge, l'apport est faible. Dans la plupart des films, l'interface filmée est une balise `<video>` : l'inventaire n'en donne que le cadre. L'insert animé du film 59 est en HTML ; son montage est déjà contrôlé par la fiche. Les titres et sous-titres sont déjà comparés à la fiche et contrôlés par `composition_check.py`. L'option est absente de la version 0.8.33, donc l'utiliser imposerait la migration écartée avec #87.

À rouvrir si l'un de ces faits survient :

- une migration d'HyperFrames est décidée pour une autre raison ;
- FrameForge produit des films composés de nombreux éléments HTML, et non d'une capture d'écran.

## Révisions lues

- FrameForge : `90dce06f56fb51c5b100847c224c3dfd8112a21b`.
- HyperFrames v0.10.35 : `01415e27c87b93f167ad17b7b84b7a2fca2f04cd`. Tous les renvois « amont » ci-dessous portent sur ce commit.
- PR 10004 (`snapshot --elements`) : `f20e7eaaca8f7302e5ee6e6590757861c43f6147`.
- HyperFrames v0.10.36 : `e10d4a3f0c79324c1d8a193bce9e3f42e17c9394`.
- PR 9940 (compositions non montées) : `49075fbccf34bf66671c2a2eb15152f3d15d7f90`.
- HyperFrames v0.8.33, version retenue : `6e3308be4f2ab886597fcee7c5896a5f842ec4b6`.
- Licence amont : Apache 2.0 (`LICENSE`, et champ `license` de `packages/cli/package.json`).
- La PR 10004 ne modifie aucun `package.json` : pas de dépendance ajoutée.

## Ce que « visible » mesure

Fichiers : `packages/cli/src/commands/snapshotElements.ts` (noté SE) et `packages/cli/src/commands/layout-audit.browser.js` (noté LA).

### Format de sortie

- JSON `{version: 1, frames: [{path, time, width, height, elements}]}` (SE:105-116).
- Chaque élément porte `kind` (`text`, `media`, `block`), `tag`, `selector`, `label` et `box` (SE:32-38).
- `box` est en fractions de l'image, bornée entre 0 et 1 (SE:88-97).
- `label` est coupé à 120 caractères (SE:99-103).
- Un ancien fichier est supprimé avant la capture (SE:118-128).
- L'option est refusée avec `--zoom` (`snapshot.ts:1888`).

### Critères pris en compte

- **DOM** : tous les éléments sous `body`, texte propre ou média `IMG`, `VIDEO`, `CANVAS`, `SVG` (LA:1287-1288 et 3177 et suivantes).
- **Masquage** : `display: none`, `visibility: hidden` ou `collapse`, contenu non rendu (LA:211-238).
- **Opacité** : élément écarté si lui-même ou un ancêtre est sous 0,05 (LA:159-165, appel dans LA:3177 et suivantes).
- **Géométrie** : largeur et hauteur supérieures à 0,5 pixel (LA:211-238).
- **Découpe** : `overflow`, `clip-path` et masques en dégradé réduisent le cadre (LA:324-343).
- **Hors cadre** : un cadre de surface nulle après bornage est retiré (SE:78).

### Ce qui n'est pas mesuré

- **Superposition.** Un texte caché par un élément opaque reste listé. La détection existe ailleurs (`occludedTextIssue`, LA:2058), mais l'inventaire ne l'appelle pas. `elementFromPoint` n'y sert que si un `clip-path` est actif (LA:203-209).
- **Couleur.** Un texte transparent, ou de la couleur du fond, reste listé. `invisibleTextIssue` (LA:2459) n'est pas appelé non plus.
- **Opacité cumulée.** Le seuil s'applique à chaque ancêtre, pas à leur produit. Deux niveaux à 0,1 donnent 1 % d'opacité réelle et passent.
- **Contenu d'une vidéo, d'un canvas ou d'une image.** Seul le cadre est donné, avec `label: null` (SE:83).
- **Fond CSS.** Un élément sans texte, dessiné par `background-image`, n'est ni texte ni média : il n'est pas listé.
- **Éléments ignorés sur demande.** `data-layout-ignore` retire l'élément de la liste (LA:128-130, 213). `data-layout-check="ignore"` a le même effet. `data-layout-allow-caption-zone` retire l'entrée `text`, et `data-layout-allow-safe-zone` retire le texte de l'entrée `block` (LA:3198 et 3203).
- **Sous-titres « scène ».** Sous `#caption-stage`, `.caption-layer` ou `data-composition-id="captions"`, seul un bloc global est rendu (LA:3144 et 3194). Les sous-titres FrameForge ont des identifiants `caption1`, `caption2` : ils ne sont pas concernés.
- **Temps.** La liste ne vaut que pour les instants capturés. Une disparition entre deux instants est invisible.
- **Simultanéité.** L'image est prise d'abord (`snapshot.ts:1604`), la liste est lue ensuite (`snapshot.ts:1609`). La PR affirme que la liste est « exactement ce que montre le PNG » : le code ne compare pas les deux.
- **MP4 final.** Ni encodage, ni son, ni sous-titres SRT ou VTT.

### Tests amont

`snapshot.elements.browser.test.ts` couvre le hors-cadre, `visibility: hidden`, le rognage, un `clip-path` nul, un élément tardif et la balise vidéo (lignes 56 à 113 et 166 à 207). Aucun cas d'occultation, de texte transparent ou de comparaison avec les pixels. Cette absence est un constat de lecture.

### Compositions non montées (0.10.36)

`check` nomme chaque fichier `compositions/*.html` non monté, sous le code `composition_unmounted`. C'est un avertissement qui ne fait jamais échouer la commande, même avec `--strict` (corps de la PR 9940). Un code de sortie 0 ne prouve donc rien ici.

## Recouvrements et lacunes

Chemins relatifs à `experiments/2026-11-23-macbook-pro/film-chain/`.

- **Texte et repères des sous-titres** : déjà couvert. `check_manifest.py:400-433` compare transcription, SRT et VTT à la fiche.
- **Titre et sous-titres dans la page** : déjà couvert pour la source. `film_guard.py:204` refuse un fichier qui ne sort pas de la fiche.
- **Texte qui déborde ou illisible** (#70) : déjà couvert. `composition_check.py:66-73` refuse aussi une mesure absente.
- **Insert non monté** : déjà couvert, et bloquant. `check_manifest.py:456-463` compare les `data-composition-src` à la fiche. Test `test_composition_sans_l_insert_est_refusee`, `test_inserts_v4.py:162`.
- **Voix hors de son sous-titre** : déjà couvert. `check_manifest.py:508`.
- **Film muet, noir, figé ou sans une voix** : déjà couvert sur le MP4. `content_check.py:113-134`.
- **Cadence (#68), durée, nombre d'images, son** : déjà couvert sur le MP4. `film_guard.py:252-309`.
- **Texte de composition masqué par un autre élément** : non prouvé par FrameForge à chaque sous-titre. L'inventaire amont ne le voit pas non plus.
- **Résultat métier dans l'interface filmée** : non couvert par l'image. Le journal de capture en porte l'observation. L'inventaire amont n'aide pas.
- **Présence d'un sous-titre à chaque instant du MP4** : non mesurée. L'inventaire amont donnerait un indice DOM à certains instants, pas une preuve.

La seule nouveauté utilisable est donc un indice DOM horodaté. Il ne ferme aucune lacune démontrée.

## Tests discriminants proposés

À n'exécuter qu'après un arbitrage séparé. Composition synthétique de 4 s, 1920 × 1080, 30 images par seconde.

**Oracle indépendant.** Décoder le MP4 avec FFmpeg à l'instant voulu. Rendre une seconde composition identique, sans l'élément testé. Compter les pixels différents dans la zone attendue. L'élément est « présent à l'image » si ce compte dépasse un seuil fixé avant l'essai sur le témoin. L'oracle ne lit ni le DOM, ni la sortie de `snapshot`.

Résultats attendus, déduits du code et non mesurés :

1. **Titre visible (témoin)** : inventaire présent ; pixels présents.
2. **Titre en `visibility: hidden`** : inventaire absent ; pixels absents.
3. **Titre en `opacity: 0`** : inventaire absent ; pixels absents.
4. **Titre en `color: transparent`** : inventaire présent ; pixels absents. Faux positif attendu.
5. **Deux ancêtres à 0,1 d'opacité** : inventaire présent ; pixels presque nuls. Faux positif attendu.
6. **Titre hors cadre** : inventaire absent ; pixels absents.
7. **Texte sous un rectangle opaque** : inventaire présent ; pixels absents. Faux positif attendu.
8. **Titre qui disparaît à 1,5 s au lieu de 3 s, relevés à 1 s et 3,5 s** : inventaire inchangé ; l'oracle voit l'absence à 2 s.
9. **Sous-titre décalé d'une seconde** : l'inventaire donne la position à l'instant relevé. L'erreur ne se voit qu'en comparant avec la fiche.
10. **Composition non montée** : inventaire sans l'élément, sans explication ; `check` 0.10.36 avertit, code 0.
11. **Inventaire juste, MP4 faux** : remplacer les images 60 à 90 du MP4 par du noir après le rendu. L'inventaire reste identique ; l'oracle échoue. Ce cas interdit tout PASS fondé sur `snapshot` seul.

Quatre notions à garder séparées dans le compte rendu : présence dans le DOM, présence à l'image, lisibilité (contraste et durée), synchronisation avec la voix.

## Restitution accessible

Le JSON se convertit sans difficulté en listes Markdown lisibles avec VoiceOver. Trois données manquent dans la sortie amont et seraient à ajouter : version ou SHA du moteur, empreinte de la composition, statut lorsque la mesure est impossible. Le code omet une image sans relevé (SE:110-113) : un lecteur du JSON ne verrait pas ce manque sans comparer avec la liste des images. Il faudrait écrire `UNVERIFIED` dans ce cas.

## Limites et UNVERIFIED

- UNVERIFIED : comportement réel des onze cas. Aucun n'a été exécuté.
- UNVERIFIED : fréquence réelle d'un écart entre le PNG et la liste.
- UNVERIFIED : liens transitifs et licences des dépendances d'HyperFrames 0.10.35.
- Contre-revue indépendante faite le 26 décembre 2026 par un second agent, en lecture seule : verdict confirmé, corrections demandées reportées dans ce document.
- L'absence de l'option en 0.8.33 est constatée par une recherche : zéro occurrence de `--elements` dans `packages/cli/src/commands/snapshot.ts` au commit `6e3308be4f2ab886597fcee7c5896a5f842ec4b6`.

## Sources

- <https://github.com/heygen-com/hyperframes/pull/10004>
- <https://github.com/heygen-com/hyperframes/pull/9940>
- <https://github.com/heygen-com/hyperframes/releases/tag/v0.10.35>
- <https://github.com/heygen-com/hyperframes/releases/tag/v0.10.36>
