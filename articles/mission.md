# /mission — un Homme, une mission, des moyens

> Règle de staffing de la méthode de l’Impératrice. Découpe la spec en
> missions d’une phrase, applique à chacune les trois questions (un
> Homme, une mission, des moyens), fixe le temps et le degré de la main
> et propose pilotage/equipe.md à la validation de Pascal.

Tu es l’orchestrateur. Objectif : proposer à Pascal **l’équipe juste
nécessaire**, mission par mission. Porte n° 2 de la méthode. Relis
d’abord la section « règle de staffing » du skill `methode` de ce
plugin.

## Préalable

`docs/brief.md` et `docs/spec.md` sont validés par Pascal (voir
`pilotage/journal.md`). Sinon : arrête-toi et propose `/brief`.

## Étapes

1.  **Découper la spec en missions d’une phrase** (quoi, et pourquoi).
    Une mission qui demande deux phrases est deux missions. Ordonner :
    d’abord les référentiels et le squelette qui traverse tout le
    parcours (un parcours complet, minimal), puis l’enrichissement.
2.  **Pour chaque mission, poser les trois questions** et noter la
    réponse :
    - Peut-il redire la mission en une phrase, avec son but ?
    - Sait-il comment faire ? (sources, conventions, ADR nommées)
    - A-t-il les moyens ? (outils, données d’essai, tests ou critère
      vérifiable)

    | Résultat     | Décision                                                                                                                          |
    |--------------|-----------------------------------------------------------------------------------------------------------------------------------|
    | Non à la 1re | **prendre la main** : pas d’agent ; redécouper, ou poser la question à Pascal                                                     |
    | Non à la 2e  | **donner la main** : l’agent rend un plan d’abord, on reste à portée                                                              |
    | Non à la 3e  | **ne pas rendre la main** : créer d’abord la mission qui fournit le moyen manquant (référentiel → `acquereur`, tests → `testeur`) |
    | Trois oui    | confier ; temps de la main selon l’enjeu                                                                                          |
3.  **Choisir l’agent** dans le vivier (`pilotage/equipe.md`) : le plus
    simple qui suffit. Jamais un agent « par principe ». Modèle `sonnet`
    par défaut ; `opus` si la mission engage l’architecture ou la
    justesse des données.
4.  **Fixer le temps de la main, par mission** : *prendre* pour ce qui
    engage la durée (modèle de données, codes, stack) ; *donner* par
    défaut ; *rendre* seulement sur décision de Pascal, pour une mission
    déjà réussie deux fois (ce n’est pas à l’IA de rendre la main, même
    par délégation). **Fixer aussi le degré de la main** (skill
    `methode`) : le chef tranche par défaut ; sollicitation d’avis pour
    un sujet qui divise ; partage d’intention seulement dans la portée
    d’une délégation, pour ce qui ne touche que le dépôt et se défait.
5.  **Appliquer le plafond humain** : pas plus de missions en revue
    simultanée que le plafond de `pilotage/equipe.md`. Le reste va en «
    planifié ». Ce plafond est câblé (hook `plafond_humain`). Si les
    rubriques « Plafond humain » (heures de relecture, jours sans
    relecture) et « Contradicteur humain » de `pilotage/equipe.md` sont
    vides, demande-les à Pascal, une question à la fois, avant de
    proposer l’équipe : ce sont ses chiffres et son choix, tu ne les
    remplis pas pour lui.
6.  **Écrire chaque fiche** dans `pilotage/missions/NNN-titre.md` à
    partir du gabarit `fiche-mission.md` (à côté de ce fichier), harnais
    en huit points compris (brief, harnais, journal, tests, terrain,
    équipe, ma réponse d’abord, qui tranche). La rubrique « Peut » du
    harnais est le **périmètre** de l’agent : les fichiers et dossiers
    qu’il écrit. Deux missions qui pourront tourner en même temps n’ont
    aucun fichier en commun dans leur périmètre ; sinon, l’une dépend de
    l’autre (rubrique « Dépend de »). Renseigner la rubrique « Valeur
    provisoire (chiffre, réglage) » : toute valeur fixée ou reprise
    avant d’être mesurée est nommée, avec ce qui la mesure, la date et
    l’étape où elle gèle. Mesure dans les moyens de la mission :
    première tâche. Mesure qui revient à un autre (essai de Pascal,
    outil tiers absent) : mission préalable, ou valeur provisoire
    jusqu’à sa date, sans gel de ce qui en dépend ; Pascal juge la
    mesure suffisante. Remplir avant de confier les rubriques « Si ça
    s’arrête en route » et « Chemin de l’utilisateur » (ou « sans objet
    »). Associer à chaque mission de développement une mission `testeur`
    qui la précède ou l’accompagne. Renseigner aussi la rubrique «
    Dépend de / rouge attendu jusqu’à » (voir le gabarit) : missions
    dont celle-ci dépend, ordre de fusion, rouge annoncé.
7.  **Mettre à jour `pilotage/equipe.md`** (tableau des missions) et
    `pilotage/kanban.md` (colonne « validé » après accord). Si
    `pilotage/kanban-page.json` contient une `url`, remets la page à
    jour (skill `imperatrice:kanban`, hors livre) ; un échec ne bloque
    rien et se dit en une phrase.

## Sortie

Présenter à Pascal, en dix secondes de lecture : le nombre de missions,
les agents mobilisés et pourquoi, les missions où l’on prend la main, et
**ce qui manque** (missions qui n’ont pas passé les trois questions).
Clore par : **« Valides-tu cette équipe ? Qui fait quoi, d’ici quand ?
»** Rien ne démarre sans son « oui », ou ta décision inscrite au journal
si la porte n° 2 t’est déléguée (skill `methode`, « La délégation »).
Ajouter une inscription à `pilotage/journal.md`.

------------------------------------------------------------------------

Source :
[`skills/mission/SKILL.md`](https://github.com/pobsteta/methode-imperatrice/blob/main/skills/mission/SKILL.md)
