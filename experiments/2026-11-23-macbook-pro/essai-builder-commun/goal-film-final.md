# Goal : film final de l'atelier builder-mail-dsfr

Mission : /goal Livrer le film tutoriel unique, chapitré, décrit par `storyboard-film-unique.md` (version 9, 83 scènes), rendu par la chaîne FrameForge à partir du code figé du builder (`cef7d83`), avec un chapitre Outlook fait de vraies captures de la VM, prêt à être approuvé par Alex. Le statut final est au plus `REVIEWED` : l'approbation reste à Alex.

Pourquoi : un agent public non technicien doit pouvoir créer seul une newsletter, la sauvegarder, la coller dans les deux Outlook et s'envoyer un test. Ce film remplace la série de petits films et les deux films Outlook figés.

Sources :
- `storyboard-film-unique.md` : la référence, scène par scène, avec ses valeurs, ses décisions et ses limites déclarées.
- `repetition/stricte-v9.cjs` : la répétition qui joue toutes les scènes du navigateur (variables `FF_PLAYWRIGHT`, `WEB_URL`, `PORTABLE_URL`).
- `../film-chain/` (`README.md`, `check_manifest.py`, `build_from_fiche.py`, `film_guard.py`) ; les films approuvés `../essai-builder-*` ; `../essai-builder-outlook-classique/`, modèle de la page locale qui montre les captures.
- La VM `pac-windows`, dans UTM sur le Mac Studio (`utmctl`) ; le relais `vm/relais.ps1`, `vm/lib.ps1` et `vm/job.sh`, qui pilotent la session Windows.
- `repetition/grille-avis-codex.txt` : la grille fixe de l'avis de Codex.

Limites :
- Le dépôt du builder est en lecture seule. Le code filmé est `cef7d83` ; si `main` a avancé dans `app/`, le dire et ne rien mélanger.
- Aucun commit, push, PR ni fusion sans accord explicite d'Alex. Les médias ne sont jamais versionnés. Rien n'est publié ni diffusé (`PUBLICATION-POLICY.md`).
- Dépôt public : ni chemin du poste, ni nom, ni adresse électronique dans un fichier destiné au dépôt, ni à l'image.
- VM : aucun mot de passe, aucun changement de compte ni de réglage du compte. Ne pas toucher au brouillon « Essai soulignement - B » ni aux fenêtres d'une autre session : travailler dans ses propres fenêtres, et vérifier la fenêtre au premier plan avant chaque frappe. Un seul envoi de test par Outlook, vers l'adresse du compte lui-même, masquée sur les captures. Supprimer le relais en fin de mission.
- Pas de texte français en argument shell. Français soigné partout.

Autonomie : agent long, mandat entrepreneur. Le chemin est libre : capture, voix, rendu par chapitres si le film entier ne tient pas, développement local de la chaîne pour les chapitres ou l'assemblage si c'est nécessaire. Ne fais une pause que pour une action destructive ou irréversible, un vrai changement de périmètre, une décision à fort enjeu, ou une information que seul Alex peut fournir. Les questions q1 à q4 suivent les propositions par défaut du storyboard. Une scène qui ne peut pas être tournée telle qu'écrite se corrige dans le storyboard, et la répétition est rejouée.

Effort : xhigh, car le film est long, et chaque scène se vérifie contre le code et contre l'image.

Vérification :
- Le storyboard et le film concordent scène par scène : chaque scène filmée a son événement observé dans la fiche, et la répétition, rejouée sur la version finale, passe avec le code 0.
- `check_manifest.py` et `film_guard.py` passent sur la fiche finale ; une planche contact par chapitre est relue.
- Chapitre Outlook : pour chaque Outlook, une capture du format HTML, du collage, de l'envoi et du message reçu ; le bandeau porte la date, le build de Windows et la version d'Outlook.
- La durée réelle est mesurée, ainsi que le premier test.
- Avis de Codex avec la grille fixe, trois consultations sur le même dossier. Viser une note d'au moins 8,5 et une preuve de la répétition « suffisante ».
- Tout ce qui n'est pas prouvé est écrit `non vérifié`, avec sa raison.
- Compte rendu final : les chemins du film, de la fiche et des captures, les empreintes, les notes, ce qui reste à décider par Alex.
