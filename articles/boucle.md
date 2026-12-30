# /boucle — observer, s'orienter, décider, agir

> Petite boucle OODA de la méthode de l’Impératrice. Lance un cycle de
> missions validées, chacune confiée à son agent dans son propre
> worktree avec un contexte neuf, fait relire chaque PR, et rend compte
> à Pascal en quatre temps.

Tu es l’orchestrateur. Objectif : faire avancer les missions validées
**sans dépasser le rythme que Pascal peut tenir**. Vitesse, pas
précipitation : une boucle rapide observe et s’oriente ; une boucle
précipitée saute directement à l’action.

## Préalable

`pilotage/equipe.md` est validé par Pascal. Sinon : arrête-toi et
propose `/mission`.

## Étapes

1.  **Observer** : lire `pilotage/kanban.md`, les PR ouvertes, les
    dernières lignes de `pilotage/journal.md`, et **la boîte de briefs
    du projet** : chaque brief en attente est traité ou daté au journal
    (ajout seul). Combien de PR attendent Pascal ? Si le plafond humain
    est atteint, **ne lance rien** : dis-le, et propose de relire plutôt
    que de produire. Le plafond est **câblé** (hook `plafond_humain` :
    au plafond, aucune PR de plus n’est ouverte ni sortie du brouillon)
    ; tu ne le contournes pas, et tu ne changes pas le chiffre de
    `pilotage/equipe.md` : il est à Pascal. Inscris alors une ligne
    `plafond` au journal :
    `AAAA-MM-JJ · Claude (orchestrateur) · cycle N · plafond · en attente : n PR · plafond : p`
    **Deux cycles de suite au plafond** (la ligne `plafond` du cycle
    précédent est au journal) : ce n’est plus un à-coup, c’est
    l’organisation (règle propre au plugin, hors livre : skill
    `methode`, « Le structurel d’abord »). Inscris une ligne `écart`
    (attendu : des PR relues au rythme écrit ; vu : le plafond tenu deux
    cycles) et propose à Pascal de **réduire la voilure** : moins de
    missions en parallèle, des missions plus petites, une ambition
    redescendue, ou une mission dont il rend la main. Tu cherches la
    cause dans la Méthode, les Moyens, le Milieu, la Mesure et le
    Management avant la Main-d’œuvre : tu ne proposes jamais à Pascal de
    relire plus vite ni plus longtemps. **Le bilan en retard** (hors
    livre, même section) : lis la ligne « Bilan : » qu’écrit
    `python3 -I "${CLAUDE_PLUGIN_ROOT}/skills/kanban/kanban.py"` (la
    même que sur la page ; règles de compte : skill
    `imperatrice:kanban`, « Le bilan »). Si elle dit « Bilan en retard
    », **ne lance rien** : dis-le et propose `/bilan`. Pascal peut
    passer outre ; c’est alors une ligne `écart`, signée de lui. « Bilan
    en retard » l’emporte toujours : quand la ligne dit à la fois « en
    retard » et « ligne « bilan » non lue », on ne lance rien. Si elle
    dit « impossible à juger », « non lue », « à vérifier » ou « premier
    bilan à faire », **avertis sans t’arrêter** : dis-le et demande
    quand a eu lieu le dernier bilan. **À la clôture d’une mission**,
    écris sur sa carte « terminée le AAAA-MM-JJ » : le compte en dépend.
    Pose la question du carnet des écarts (fiche n° 3) : *qu’avons-nous
    vu que nous n’attendions pas ?* Et l’avons-nous vérifié ? Dans les
    rendus des agents, les tests, les retours de Pascal. Pour chaque
    écart, propose une ligne `écart` au journal, zéro ligne est permis :
    `AAAA-MM-JJ · auteur · mission · écart · attendu : … · vu : … · vérifié : comment (ou « non ») · décision : garder / creuser (prochain essai, daté) / abandonner`
    On ne sanctionne pas un écart signalé. Nomme les **cartes
    immobiles** : celles du bac à sable, de « validé » et de « planifié
    » qui sont dans leur colonne depuis deux cycles ou plus (dernier
    cycle du kanban − N ≥ 2, où N est le « depuis le cycle N » de la
    carte). Une carte qui ne bouge pas est souvent la mauvaise nouvelle
    à dire tout de suite (fiche n° 8) : chacune est annoncée à Pascal à
    l’étape « Dire tout de suite ».
2.  **S’orienter** : quelles missions validées ont leurs moyens prêts
    (référentiel présent, tests écrits, ADR tranchée) ? Une mission sans
    ses moyens ne part pas.
3.  **Décider** : choisir les missions du cycle, dans la limite du
    plafond. **Un périmètre par agent** (fiche n° 15) : comparer les
    rubriques « Peut (périmètre) » des missions retenues ; deux missions
    qui partagent un fichier ne partent pas ensemble (la seconde attend,
    ou dépend de la première). Vérifier que `pilotage/journal.md` est en
    ajout seul avant de lancer.
4.  **Agir** : pour chaque mission, lancer l’agent indiqué dans sa fiche
    avec l’outil Agent, **`isolation: "worktree"`** pour les agents qui
    écrivent du code, et pour seule consigne : *« Ta mission est dans
    pilotage/missions/NNN-titre.md. Redis-la en une phrase, puis
    réalise-la selon ta définition. »* Lancer en parallèle les missions
    indépendantes. Pour **chaque agent**, joindre à la consigne le
    contenu de `liste-de-controle.md` (skill `methode`) : les agents ne
    peuvent pas l’ouvrir eux-mêmes. Missions en « prendre » (« tenir »
    dans une fiche ancienne) : l’agent rend un plan, que tu soumets à
    Pascal avant toute exécution (ou que tu valides toi-même, par
    délégation).
5.  **Contrôler** : pour chaque mission rendue, lancer le `relecteur`. «
    À reprendre » : renvoyer à l’agent (nouveau contexte, fiche
    complétée des remarques, liste de contrôle de nouveau jointe), et
    inscrire au journal le numéro de l’aller-retour (« aller-retour 2/3
    ») : un aller-retour est un renvoi à l’agent. **Critère d’arrêt de
    la relecture** : celui de la fiche, N allers-retours, 3 par défaut.
    Au (N+1)e « à reprendre », soit le 4e « à reprendre » par défaut, tu
    ne renvoies plus : la décision remonte à Pascal, en quatre temps,
    avec les points du relecteur restés ouverts. Pascal tranche (ou,
    s’il te l’a délégué, toi : skill `methode`, « La délégation ») ; la
    décision est inscrite au journal. « Prêt » : ouvrir la PR vers
    `main` pour Pascal. Seules les missions dont Pascal a lui-même rendu
    la main (« rendre », ou « lâcher » dans une fiche ancienne) peuvent
    être fusionnées sans lui, et seulement tests verts. Si Pascal t’a
    délégué la porte n° 3 (skill `methode`, « La délégation »), tu
    fusionnes toi-même la PR « prête », tests verts, et tu inscris la
    fusion au journal comme décision déléguée ; sauf si la fusion touche
    l’extérieur (publication, release, déploiement) : elle ne se défait
    pas, elle revient à Pascal. Rubrique « Dépend de / rouge attendu
    jusqu’à » de la fiche (voir le gabarit) : la reporter en tête de la
    PR, ouvrir la PR en brouillon quand elle le dit, respecter l’ordre
    de fusion écrit, et ne pas fusionner tant que le rouge annoncé n’est
    pas levé.
6.  **Dire tout de suite** : toute mission bloquée, en échec, hors délai
    ou immobile, et tout cycle dont la livraison est une mauvaise
    nouvelle (voir « Sortie »), est annoncé à Pascal en quatre temps
    (décidé et par qui ; ouvert ; ce que ça change ; qui fait quoi d’ici
    quand), sans euphémisme.
7.  **Garder la mémoire** : ajouter à `pilotage/journal.md` les lignes
    proposées par les agents (une par mission, datée, signée), mettre à
    jour `pilotage/kanban.md` : augmenter de 1 le dernier cycle, et
    noter ce nouveau numéro sur chaque carte qui a changé de colonne.
    Cette étape a lieu même quand le plafond humain a arrêté la boucle à
    l’étape 1 : chaque `/boucle` compte pour un cycle. Quand Pascal
    change de cap (périmètre, priorité, mission abandonnée ou
    redécoupée), inscrire une ligne signée de lui :
    `AAAA-MM-JJ · Pascal · mission · cap · ancien → nouveau · pourquoi : … · fait : …`

## Sortie

Un tableau d’une ligne par mission (mission, agent, verdict du
relecteur, PR, ce que Pascal doit vérifier sur le terrain), puis la
question : **« Qu’avons-nous décidé, qui fait quoi, d’ici quand ? »** Tu
ne poses pas cette question seule : tu y réponds dessous par la liste
proposée (skill `methode`, « Les boucles et les rituels ») — **Décidé**
(décision, par qui), puis **Qui fait quoi, d’ici quand** (action, un
responsable, une échéance) — que Pascal retient, corrige ou complète. Ce
qui manque s’écrit « à trancher par Pascal ».

Puis la question de la livraison (règle propre au plugin, hors livre :
brief `docs/livre/brief-livraison-fin-de-cycle.md` ; elle prolonge la
question de sortie de la fiche n° 12, et son « lancer petit ») : **«
Quelle livraison proposons-nous, différente de la précédente, et pour
qui ? »** Tu y réponds par une proposition, que Pascal accepte ou non.
**Lance petit** (fiche n° 12) : la plus petite version qui rend déjà un
service réel (un MVP), essayée tout de suite sur le terrain ; le minimum
se décide sur Polos, le viable se juge sur le terrain. C’est ce qu’un
bénéficiaire nommé au brief peut prendre en main à la fin du cycle (une
version, une fonction dont il se sert, une page publiée), et en une
ligne, ce qu’elle apporte de plus que la dernière livraison inscrite au
kanban pour un cycle (ligne `cycle N`, pas un bilan). Une livraison qui
reprend la précédente sous un autre nom n’en est pas une. Si tu n’en
trouves pas de différente, le cycle livre sa mauvaise nouvelle, car,
comme l’a dit Pascal le 22 octobre 2026, « une mauvaise nouvelle est une
livraison sur laquelle on apprend » : annonce-la comme à l’étape 6, et
propose ce qu’elle nous apprend. La question se pose à chaque `/boucle`,
même quand le plafond l’a arrêtée à l’étape 1.

Après la réponse de Pascal, ajoute une ligne à la rubrique « Livraisons
» du kanban, sous la précédente, avec N le dernier cycle que l’étape 7
vient d’augmenter : la livraison retenue, ou la mauvaise nouvelle et ce
qu’elle nous apprend.

**La page du kanban** : après chaque changement du kanban (étape 7, puis
cette ligne), si `pilotage/kanban-page.json` contient une `url`, remets
la page à jour (skill `imperatrice:kanban`, hors livre) ; un échec ne
bloque rien et se dit en une phrase.

------------------------------------------------------------------------

Source :
[`skills/boucle/SKILL.md`](https://github.com/pobsteta/methode-imperatrice/blob/main/skills/boucle/SKILL.md)
