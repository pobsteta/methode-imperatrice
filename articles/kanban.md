# /kanban — voir où l'on en est

> Montre pilotage/kanban.md en une page lisible en dix secondes (ce qui
> attend le pilote, en cours, ensuite avec les dépendances) et la met à
> jour à la même adresse. Règle propre au plugin, hors livre.

Règle propre au plugin, hors livre. `pilotage/kanban.md` reste **la
seule source** : la page ne fait que l’afficher, on n’y modifie rien. Le
kanban lui-même (cinq colonnes, gabarit) ne change pas, et tu ne le
retouches pas pour que la page soit plus jolie.

## 1. Fabriquer

    python3 -I "${CLAUDE_PLUGIN_ROOT}/skills/kanban/kanban.py" --projet "<racine du projet>"

(le script et son gabarit sont à côté de ce fichier). La sortie donne le
titre, le compte des cartes par bloc, les projets et le chemin de la
page, écrite hors du dépôt. Si le script refuse (écart de compte, bloc
de code non fermé, kanban absent), dis-le avec son message et arrête-toi
là : **ne publie pas une page incomplète** et ne contourne pas le
contrôle. Les lignes « Avertissement : ligne N » ne bloquent pas :
rapporte-les, ce texte n’est pas sur la page.

## 2. Mettre en ligne

- **La session n’a pas d’outil de pages en ligne** (outil `Artifact` ou
  équivalent) : donne le chemin complet de `index.html` à ouvrir dans un
  navigateur. Ce n’est pas une erreur. N’écris pas `kanban-page.json`.

- **`pilotage/kanban-page.json` ne contient pas d’`url`** (fichier
  absent, ou avec seulement `projets`) : c’est la première création.
  Montre d’abord ce qui serait mis en ligne (titre, nombre de cartes par
  bloc, projets ; le texte des cartes et leur détail partent avec) et
  **demande l’accord** de Pascal. Un kanban d’un dépôt privé peut être
  confidentiel. Sans son oui, rien ne part : donne le chemin de la page
  locale. Avec son oui : mets `index.html` en ligne, en page privée,
  puis ajoute l’`url` à `pilotage/kanban-page.json`. Écrire l’`url`
  garde les autres champs, dont `projets` :

  ``` json
  { "url": "<adresse rendue par l'outil>", "projets": ["…s'il y était déjà"] }
  ```

  Versionne ce fichier et amène-le sur la branche principale par la voie
  du projet (PR, jamais de push direct) : sans cela, une autre session
  créerait une seconde page. Préviens Pascal : si le dépôt est public,
  l’adresse y sera lisible (la page, elle, reste privée).

- **`pilotage/kanban-page.json` contient une `url`** : mets la page à
  jour **à cette adresse** (paramètre `url` de l’outil), sans
  redemander. Ne crée jamais une seconde page à sa place : si l’adresse
  est refusée, dis-le et demande quoi faire.

Dis « mise à jour », jamais « publiée » : la page est privée, et c’est
son propriétaire qui la partage.

## Après /mission, /boucle et /bilan

Ces commandes suivent les étapes ci-dessus juste après avoir changé le
kanban, **seulement si `pilotage/kanban-page.json` contient une `url`**
; aucune page n’est créée sans demande. Un échec (script ou mise en
ligne) ne bloque jamais leur travail : dis-le en une phrase et continue.

## Le bilan

Une ligne sous les filtres dit le dernier bilan, le compte depuis et
l’échéance ; à 80 % de la limite la page produit la carte « Bilan à
prévoir », à la limite « Bilan à faire ». N’écris jamais ces cartes-là à
la main. Une carte « Bilan du AAAA-MM-JJ … » (skill `imperatrice:bilan`)
les remplace : en tête de sa colonne, avec le grand mot « Bilan », la
date et la question (encadrée de rouge quand elle attend une réponse).

- Limite : « Bilan au plus tard tous les : N missions » de
  `pilotage/equipe.md` (50 missions si la ligne manque). L’ancienne
  forme « N cycles » compte les lignes `cycle` de « Livraisons » écrites
  après la dernière ligne `bilan du`.
- Dernier bilan : la plus récente ligne `bilan du AAAA-MM-JJ` de «
  Livraisons ».
- Missions depuis : les cartes de « Terminées » finies après ce jour.
  Celles du jour même comptent avec ce bilan, sauf numéro au-delà de ce
  que sa ligne dit couvrir (« missions X à Y »).
- Date de fin : celle qui suit « terminée le », sinon la dernière après
  un mot de fin. Une date impossible est ignorée et dite.
- Une carte sans date est rangée par ses voisines datées. Tout en bas
  d’une liste rangée du plus récent au plus ancien, sous une carte du
  jour du bilan ou d’avant, elle compte avec lui. Dans le doute, ou s’il
  manque des numéros, la page dit « au moins N ». Si ces cartes sans
  date pouvaient faire atteindre la limite : « Échéance du bilan
  impossible à juger », carte « Bilan à vérifier ».
- Seul un bilan inscrit et une limite atteinte pour sûr arrêtent
  `/boucle`.

## Ce que la page lit

- **Attend** : cartes de Validé et Planifié marquées en attente de
  décision, d’accord ou d’essai (« en attente de … », « à décider », « à
  essayer », « Homme : »), ou dont le titre désigne le pilote (« : … »,
  « Orchestrateur puis , … »). Une carte lancée va dans « En cours »,
  même si « Homme : ». Le nom du pilote vient d’une ligne `Pilote : Nom`
  de `pilotage/equipe.md` ou du `CLAUDE.md`, ou de « **Nom garde les
  rênes** » ; à défaut la page dit « Attend ta décision ».
- « Attend », « En cours » et « Ensuite » montrent trois cartes, le
  reste par un ascenseur : tiens « Planifié » dans l’ordre de départ,
  seules les premières cartes se voient.
- **En cours** : la colonne de ce nom, et les cartes de Validé et
  Planifié marquées « lancée » ou « en cours ». **Ensuite** : le reste
  de Validé et Planifié.
- Terminé, Bac à sable et Abandonné sont repliés ; une colonne inconnue
  garde son nom ; « Livraisons » n’est pas une colonne de cartes.
- Plusieurs projets : un champ « dépôt » ou « projet » dans le modèle de
  carte du kanban suffit ; sinon la liste `"projets": ["a", "b"]` de
  `kanban-page.json`.

------------------------------------------------------------------------

Source :
[`skills/kanban/SKILL.md`](https://github.com/pobsteta/methode-imperatrice/blob/main/skills/kanban/SKILL.md)
