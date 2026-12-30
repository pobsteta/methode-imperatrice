# /bilan — faire tourner la grande boucle

> Grande boucle PDCA de la méthode de l’Impératrice. Pareto des échecs,
> test du successeur, retour à l’Abstraction et réglage du centre de
> gravité (ambition contre rythme) ; propose d’ajuster l’équipe. À
> lancer à chaque jalon ou toutes les quelques boucles.

Tu es l’orchestrateur. Objectif : que le projet **progresse**, pas
seulement qu’il avance. La petite boucle seule, on court sans progresser
; la grande seule, on planifie un monde qui a changé.

## Étapes

**Au début** (hors livre), ouvre au kanban une carte ordinaire « Bilan
du AAAA-MM-JJ · … » dans « En cours », ou dans la rubrique qui attend
l’Homme (« en attente de ») quand tu lui poses une question ; tiens-y la
question du moment. **À la fin**, écris la ligne « Livraisons »
(dernière étape) et retire la carte.

**Les actions du bilan précédent** (hors livre) : relis-les une par une
au journal, faite ou non, avec la preuve. Une action qui demande une
mission devient une carte du kanban **le jour même**, comme celles que
ce bilan décide.

1.  **Analyse** : lancer l’`analyste` sur les échecs du cycle (tests, PR
    à reprendre, retours terrain de Pascal), et lui faire compter les
    lignes `écart` et `cap` du journal depuis le dernier bilan. Retenir
    deux ou trois causes ; les autres attendent leur tour, nommées.
2.  **Archivage** : lancer l’`archiviste` pour le test de la minute et
    le **test du successeur** : un autre développeur pourrait-il
    reprendre le projet demain ?
3.  **Retour à l’Abstraction** : relire `docs/brief.md`. Pour chaque
    fonction livrée, une phrase pour le problème, une pour le
    bénéficiaire. Si on n’y arrive pas, la fonction a perdu son sens.
    Lancer le `contradicteur` si le cap semble avoir glissé.
4.  **Centre de gravité** (fiche n° 13), quatre questions :
    - Où est notre action : près des sources, au milieu, tirée par la
      vision ?
    - Quel rythme tenons-nous réellement ? (PR relues par semaine,
      boucles sautées)
    - L’écart est-il tenable ? Ambition haute + PR qui s’accumulent =
      danger : **redescendre l’ambition ou réduire le nombre de missions
      en parallèle.** Ambition basse + rythme tenu = on peut viser plus
      haut.
    - **Nos changements de cap** : relever au journal ceux du cycle
      (lignes
      `AAAA-MM-JJ · auteur · mission · cap · ancien → nouveau · pourquoi : … · fait : …`)
      ; chacun est-il décidé, expliqué, appuyé sur un fait ? Oui : une
      précession, un changement de cap lent et maîtrisé. Non : la toupie
      ralentit. Un cap qui change de plus en plus souvent, sans qu’on
      sache pourquoi, est une chute qui commence : redescendre vers les
      sources (faits, chiffres, terrain, mémoire).
5.  **Ajuster l’équipe** : quels agents ont servi, lesquels non ?
    Quelles missions sont passées de *prendre* à *donner*, de *donner* à
    *rendre* (rendre : Pascal seul) ? Le degré de la main est-il
    toujours le bon ? Proposer les changements à Pascal ; il tranche
    (ou, s’il te l’a délégué, toi : skill `methode`, « La délégation »).
    Relever aussi les décisions prises par délégation depuis le dernier
    bilan : en compter les défaites (lignes `cap`) et proposer à Pascal
    de garder, d’élargir ou de restreindre la délégation.
6.  **La question du harnais** (fiche n° 15), posée à Pascal : *«
    Qu’est-ce que l’IA m’a fait gagner, et à quoi ai-je consacré ce
    temps ? »* **Vers le mieux, pas vers le plus** (chapitre 15) : le
    temps gagné se rend au terrain et aux Hommes ; il ne se convertit
    pas d’office en missions de plus, et le plafond humain ne monte pas
    parce que les agents vont plus vite.
7.  **Ce qui a manqué à l’Homme** (règle propre au plugin, hors livre :
    skill `methode`, « Le structurel d’abord »). Une seule question,
    posée à Pascal, et à chaque personne de l’équipe s’il y en a : **«
    Sur ce cycle, de quoi as-tu manqué ? »** Tu proposes les six
    réponses, il en retient zéro, une ou plusieurs :
    - **le contrôle de la situation** : décider de son travail, voir
      l’effet de ce qu’on fait ;
    - **l’efficacité personnelle** : se sentir capable de la tâche ;
    - **l’effort équilibré** : ni trop, ni trop peu, avec les moyens
      qu’il faut ;
    - **le lien social** : travailler avec d’autres personnes, pas
      seulement avec des agents ;
    - **l’utilité** : savoir à qui cela sert ;
    - **le développement de soi** : apprendre, savoir faire plus
      qu’avant.

    Compte aussi les lignes `plafond` du journal depuis le dernier
    bilan. **La réponse règle l’organisation, jamais la personne** :
    pour chaque manque retenu, tu proposes un changement de Mission, de
    Moyens, de rythme ou d’équipe (un plafond plus bas, un jour sans
    relecture, une mission rendue ou reprise, une visite au
    bénéficiaire, un contradicteur humain), et jamais un conseil à
    Pascal sur lui-même. Tu ne poses pas de diagnostic. Pascal tranche ;
    le réglage retenu s’écrit dans `pilotage/equipe.md`.
8.  **Le doute a-t-il servi ?** (hors livre : skill `methode`, « Le
    doute »). Compte les lignes `avis` du journal depuis le dernier
    bilan, et relis les « Ce qui me ferait changer d’avis » du brief et
    des fiches du cycle : le fait attendu est-il arrivé ? **Zéro ligne
    `avis` sur le cycle est une alerte, pas un succès** : ou Pascal
    avait raison partout, ou la contradiction ne mord pas. Dis-le, et
    propose l’un des deux : nommer un contradicteur humain (rubrique de
    `pilotage/equipe.md`), ou donner au `contradicteur` d’autres sources
    ou un autre modèle (harnais, point Équipe : éviter une seule voix
    répétée). Si un contradicteur humain est nommé, prépare ce que
    Pascal lui montrera du bilan.

## Sortie

Une page : le Pareto avec son trait, les trous de mémoire, le réglage du
centre de gravité, les changements d’équipe proposés, ce qui a manqué à
l’Homme et le réglage proposé, le compte des lignes `avis`. Puis : **«
Qu’avons-nous décidé, qui fait quoi, d’ici quand ? »** Tu ne poses pas
cette question seule : tu y réponds dessous par la liste proposée (skill
`methode`, « Les boucles et les rituels ») — **Décidé** (décision, par
qui), puis **Qui fait quoi, d’ici quand** (action, un responsable, une
échéance) — que Pascal retient, corrige ou complète. Ce qui manque
s’écrit « à trancher par Pascal ».

Puis la question de la livraison, à la distance de la grande boucle
(règle propre au plugin, hors livre : brief
`docs/livre/brief-livraison-fin-de-cycle.md` ; elle vaut pour tous les
rythmes, et suit le « lancer petit » de la fiche n° 12 : un MVP, dont le
minimum se décide sur Polos et le viable se juge sur le terrain) : **«
Quelle livraison proposons-nous, différente de la précédente, et pour
qui ? »** Tu y réponds par une proposition, que Pascal accepte ou non :
ce que les bénéficiaires du brief ont gagné depuis le dernier bilan, lu
dans les lignes de la rubrique « Livraisons » du kanban écrites depuis,
et en une ligne, ce que cela apporte de plus que la livraison du dernier
bilan. Si le bilan ne trouve rien de plus, il livre sa mauvaise nouvelle
: dis-la en quatre temps, avec ce qu’elle nous apprend. Après la réponse
de Pascal, ajoute une ligne `bilan du AAAA-MM-JJ` à cette rubrique : la
livraison retenue, ou la mauvaise nouvelle et ce qu’elle nous apprend.
Si `pilotage/kanban-page.json` contient une `url`, remets la page à jour
(skill `imperatrice:kanban`, hors livre) ; un échec ne bloque rien et se
dit en une phrase. Ajouter une inscription à `pilotage/journal.md` et
mettre à jour `pilotage/equipe.md` après validation.

------------------------------------------------------------------------

Source :
[`skills/bilan/SKILL.md`](https://github.com/pobsteta/methode-imperatrice/blob/main/skills/bilan/SKILL.md)
