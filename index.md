# La méthode de l’Impératrice — plugin Claude Code

[![CI](https://github.com/pobsteta/methode-imperatrice/actions/workflows/ci.yml/badge.svg)](https://github.com/pobsteta/methode-imperatrice/actions/workflows/ci.yml)
[![Release](https://github.com/pobsteta/methode-imperatrice/actions/workflows/release.yml/badge.svg)](https://github.com/pobsteta/methode-imperatrice/actions/workflows/release.yml)
[![Version](https://img.shields.io/github/v/release/pobsteta/methode-imperatrice?sort=semver&label=version)](https://github.com/pobsteta/methode-imperatrice/releases)
[![Dernier
tag](https://img.shields.io/github/v/tag/pobsteta/methode-imperatrice?sort=semver&label=tag)](https://github.com/pobsteta/methode-imperatrice/tags)
[![Date de
release](https://img.shields.io/github/release-date/pobsteta/methode-imperatrice?label=publi%C3%A9e)](https://github.com/pobsteta/methode-imperatrice/releases/latest)
[![Commits depuis la
release](https://img.shields.io/github/commits-since/pobsteta/methode-imperatrice/latest?sort=semver&label=commits%20depuis)](https://github.com/pobsteta/methode-imperatrice/commits/main)
![Plugin Claude
Code](https://img.shields.io/badge/Claude%20Code-plugin-D97757)[![Licence](https://img.shields.io/badge/licence-GPL--3.0-blue)](https://github.com/pobsteta/methode-imperatrice/blob/main/LICENSE)
[![Site](https://github.com/pobsteta/methode-imperatrice/actions/workflows/pkgdown.yml/badge.svg)](https://pobsteta.github.io/methode-imperatrice/)

Piloter une équipe d’agents IA selon **la méthode de l’Impératrice** de
Pascal Obstétar (*La méthode de l’Impératrice — Emmener le bureau en
forêt*, livre imprimé du 7 novembre 2026, Boîte à outils p. 207-286) :
**l’IA propose, l’homme tranche et assume.** Le plugin reprend les
formules du livre ; `tests/test_alignement_livre.py` vérifie qu’elles y
sont.

La méthode se lit aussi en ligne :
<https://pobsteta.github.io/methode-imperatrice/>.

Ce dépôt contient la méthode, et elle seule. Chaque projet garde son
produit (`docs/`) et la trace de son pilotage (`pilotage/`) ; la
méthode, les agents, les commandes et les garde-fous viennent d’ici,
sans copie.

## Ce que le plugin apporte

| Élément                         | Contenu                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                             |
|---------------------------------|---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **Commandes**                   | `/imperatrice:demarrer` (installer la méthode dans un projet), `/imperatrice:brief` (Abstraction, porte n° 1), `/imperatrice:mission` (staffing, porte n° 2), `/imperatrice:boucle` (OODA, porte n° 3), `/imperatrice:bilan` (PDCA) ; `boucle` et `bilan` se closent sur une livraison différente de la précédente ; `/imperatrice:kanban` (hors livre) montre le kanban en une page                                                                                                                                |
| **La méthode**                  | skill `imperatrice:methode` : les six A, la règle de staffing, les trois temps de la main (prendre, donner, rendre) et son degré, le harnais en huit points (dont le journal et « ma réponse d’abord »), le crible FRANCE, plier ou tenir, trois règles hors livre (le structurel d’abord, câbler pour l’Homme, le doute), la liste de contrôle d’auto-relecture avant « prêt » (`liste-de-controle.md`, pour tous les agents et l’orchestrateur : sources et preuves, état git, unité de l’écran, boîte de briefs) |
| **Agents**                      | `contradicteur`, `acquereur`, `archiviste`, `analyste`, `afficheur`, `dev`, `testeur`, `relecteur`                                                                                                                                                                                                                                                                                                                                                                                                                  |
| **Garde-fous** (hooks Python 3) | pas de commit ni de push sur `main`, pas de push forcé ; pas de PR de plus (ni sortie du brouillon) quand le plafond humain de `pilotage/equipe.md` est atteint ; `pilotage/journal.md` en ajout seul (commandes filtrées, et résultat vérifié à chaque arrêt et en CI) ; pas de « terminé » sans tests verts (`.claude/test-command`, ou `.claude/test-command-hook` pour le hook seul ; attente du verrou comprise, 630 s au plus) ; au second arrêt sans tests verts, l’agent sort mais c’est inscrit au journal |
| **Gabarits**                    | fiche de mission (ma réponse d’abord, valeur provisoire à mesurer avant gel, critère d’arrêt de la relecture), ADR au crible FRANCE (« prêts à payer ? »), `CLAUDE.md`, brief (ma réponse d’abord, ce qui me ferait changer d’avis), équipe (plafond humain, contradicteur humain), kanban (cartes, cycles et livraisons), journal (lignes `écart`, `cap`, `avis` et `plafond`)                                                                                                                                     |

## Installer dans un projet

Dans le `.claude/settings.json` du projet, versionné avec lui :

``` json
{
  "extraKnownMarketplaces": {
    "pobsteta": {
      "source": { "source": "github", "repo": "pobsteta/methode-imperatrice" }
    }
  },
  "enabledPlugins": {
    "imperatrice@pobsteta": true
  }
}
```

Claude Code propose d’installer le plugin à l’ouverture du projet. À la
main : `/plugin marketplace add pobsteta/methode-imperatrice` puis
`/plugin install imperatrice@pobsteta`.

Nouveau projet : `/imperatrice:demarrer` crée `CLAUDE.md`,
`docs/brief.md` et `pilotage/`.

## L’enchaînement des commandes dans un projet

    /demarrer → /brief (ta réponse d'abord, puis les questions) → /mission
             → /boucle ×N → /bilan → (retour à /brief ou /mission si le cap change) → /boucle …

1.  **`/imperatrice:demarrer`**, une fois : pose les fichiers et
    demande, en une seule fois, le nom du projet, ce qu’il fait, pour
    qui, et les référentiels connus.
2.  **`/imperatrice:brief`** : d’abord la réponse de Pascal, recopiée
    mot pour mot (« Qu’attends-tu de ce projet, et pourquoi ? », fiche
    n° 15), avant toute proposition ; puis Claude pose les questions du
    brief, au plus quatre par tour, avec à chacune une proposition tirée
    de la description du projet, que Pascal retient, corrige ou rejette
    et que Claude ajuste à ses réponses ; Claude rédige `docs/brief.md`
    avec ce que Pascal a retenu, et Pascal le relit (« Est-ce bien ce
    que tu as retenu ? ») ; puis le `contradicteur` critique, Pascal
    tranche, et viennent la spec, les ADR FRANCE et la commande de
    tests. L’IA propose, Pascal tranche. Rien ne passe à `/mission` sans
    le « oui » de Pascal.
3.  **`/imperatrice:mission`** : découpe la spec en missions d’une
    phrase, applique les trois questions et propose
    `pilotage/equipe.md`.
4.  **`/imperatrice:boucle`**, à chaque cycle : missions confiées, PR
    relues, compte rendu en quatre temps, livraison proposée (ou
    mauvaise nouvelle), et pour qui.
5.  **`/imperatrice:bilan`**, à chaque jalon : retour à l’Abstraction ;
    si le cap change, on repasse par `/brief` ou `/mission`.

`/imperatrice:kanban` n’est pas une étape non plus (commande hors livre)
: elle montre `pilotage/kanban.md` en une page (ce qui attend le pilote,
en cours, ensuite ; le reste replié). Elle demande l’accord avant la
première mise en ligne, la page reste privée, et `/mission`, `/boucle`
et `/bilan` la mettent ensuite à jour. Sans outil de pages en ligne,
elle écrit une page locale.

`/imperatrice:methode` n’est pas une étape : c’est le texte de
référence, à lire en cas de doute.

## Où vivent les choses dans un projet

| Information                                     | Emplacement                      |
|-------------------------------------------------|----------------------------------|
| Ce qu’on construit, pour qui                    | `docs/brief.md`, `docs/spec.md`  |
| Les décisions d’architecture                    | `docs/adr/`                      |
| L’équipe, le plafond humain                     | `pilotage/equipe.md`             |
| Les missions                                    | `pilotage/missions/NNN-titre.md` |
| L’avancement                                    | `pilotage/kanban.md`             |
| L’adresse de la page du kanban (hors livre)     | `pilotage/kanban-page.json`      |
| La mémoire, en ajout seul                       | `pilotage/journal.md`            |
| La commande de tests                            | `.claude/test-command`           |
| La commande courte du hook (facultative)        | `.claude/test-command-hook`      |
| Le rôle de l’orchestrateur et les règles métier | `CLAUDE.md`                      |

Les agents sont génériques : ce qui est propre au domaine (référentiels,
conventions publiées, règles de test comme « un point du terrain tombe
au bon endroit ») s’écrit dans le `CLAUDE.md` du projet, qu’ils lisent.
De même, les hooks ne connaissent aucun domaine : l’environnement dont
les tests ont besoin s’écrit dans la commande de tests du projet, ou
dans ses réglages locaux (voir la note de la 0.2.0 plus bas).

## Faire évoluer la méthode

Une correction de la méthode se fait ici, par PR, et profite à tous les
projets à la mise à jour du plugin
(`/plugin marketplace update pobsteta`).

## Versions et releases

Le numéro est `AAAA.M.N` (mois sans zéro, N repart à 1 chaque mois). La
seule source de vérité est le fichier
[`VERSION`](https://github.com/pobsteta/methode-imperatrice/blob/main/VERSION)
; le détail des versions est dans
[`CHANGELOG.md`](https://github.com/pobsteta/methode-imperatrice/blob/main/CHANGELOG.md).
Entre deux versions, `VERSION` porte `X.9000`, X étant la dernière
publiée (aujourd’hui `1.7.0.9000`, dernière version de l’ancienne
numérotation), et **une fusion ne publie rien**. Publier :

1.  PR qui pose `AAAA.M.N` dans `VERSION` et `plugin.json`, et
    `## AAAA.M.N — date` (heure de Paris) en tête de `CHANGELOG.md` ;
2.  à la fusion, une fois CI et Site verts, le tag `vAAAA.M.N` et la
    release partent seuls ;
3.  PR suivante : `VERSION` à `AAAA.M.N.9000` (la CI l’exige dès que le
    plugin change).

**Entre deux versions**, `plugin.json` garde le dernier numéro publié :
Claude Code compare la version comme une simple chaîne
([documentation](https://code.claude.com/docs/en/plugins/loading)), un
`-9000` serait distribué aux postes puis les figerait. Un poste déjà
installé à ce numéro garde donc sa copie en cache, sans les nouveautés
de `main`, jusqu’à la version suivante ; une installation neuve prend le
contenu de `main` sous ce même numéro.

**Ce que change la 0.2.0** : le plugin suit le livre imprimé du 20
octobre 2026 (harnais en sept points, « ma réponse d’abord » dans
`/brief` et la fiche de mission, critère d’arrêt de la relecture, cartes
immobiles nommées par `/boucle`, changements de cap au `/bilan`, carnet
des écarts au journal) ; le journal est protégé par un invariant vérifié
à chaque arrêt et en CI ; le hook de tests est testé et ne connaît plus
aucun domaine.

**Ce que change la 0.3.0** : chaque fin de cycle propose une livraison,
différente de la précédente, et pour qui : `/boucle` à la fin de chaque
cycle, `/bilan` à la distance de la grande boucle, inscrites dans la
rubrique « Livraisons » du kanban. Un cycle sans livraison neuve livre
sa mauvaise nouvelle, « une livraison sur laquelle on apprend », dite
tout de suite avec ce qu’elle nous apprend. La formule vient du brief au
livre (`docs/livre/brief-livraison-fin-de-cycle.md`), en attendant le
livre. Le hook de tests borne l’attente de son verrou : attente et tests
tiennent dans 630 s, sous le délai du hook, et un verrou resté occupé
arrête l’agent en le disant au lieu de le laisser couper sans
vérification.

**Ce que change la 0.4.0** : un « Coût complet » de brief non renseigné
s’écrit « inconnu » (gabarit du brief et `/brief`).

**Ce que change la 0.5.0** (tiré du bilan n° 1 du projet terrain,
2026-10-23) : la fiche de mission a une rubrique « Valeur provisoire
(chiffre, réglage) », mesure en première tâche ou mission préalable, et
rien ne gèle avant ; l’acquéreur et le testeur passent une liste de
contrôle (`skills/methode/liste-de-controle.md`) avant de dire « prêt »,
que l’orchestrateur joint à leur consigne dans `/boucle`.

**Ce que change la 0.6.0** (tiré du bilan n° 1 du projet terrain,
2026-10-23, cause C : missions empilées sans ordre écrit) : la fiche de
mission a une rubrique « Dépend de / rouge attendu jusqu’à » (missions
dont elle dépend, ordre de fusion, PR en brouillon jusqu’à quand, CI
rouge justifiée et sa date de fin) ; une CI rouge non annoncée dans la
fiche est un écart (carnet des écarts).

**Ce que change la 0.7.0** (demandé par Pascal) : le brief est rédigé
par Claude en questionnant Pascal. `/brief` recueille d’abord la réponse
de Pascal, mot pour mot (fiche n° 15), pose ensuite les questions du
brief (au plus quatre par tour), chacune avec une proposition de Claude
tirée de la description du projet et ajustée aux réponses de Pascal, qui
la retient, la corrige ou la rejette ; aucun chiffre proposé sans source
; Claude rédige `docs/brief.md` avec ce que Pascal a retenu et le fait
relire avant toute critique ; `/demarrer` ne demande plus à Pascal de
remplir le brief seul. Le README donne l’enchaînement des commandes dans
un projet.

**Ce que change la 0.8.0** (demandé par Pascal le 16 novembre 2026) :
Pascal peut déléguer à l’orchestrateur ses propres décisions, s’il le
demande. La délégation est écrite (rubrique « Délégation » de
`pilotage/equipe.md`, ligne `délégation` au journal signée de Pascal)
avec sa portée (une décision, une porte, ou « tout »), sa durée et ce
que Pascal se réserve ; dans cette portée, l’orchestrateur tranche,
inscrit chaque décision au journal et la dit à Pascal. Ne se délèguent
pas : la réponse d’abord de Pascal et les garde-fous (pas de push sur
`main`, tests verts, journal en ajout seul). Révocable d’un mot. Hors
délégation, rien ne change : l’IA propose, Pascal tranche.

**Ce que change la 1.0.0** (demandé par Pascal le 16 novembre 2026 ;
brief `docs/brief-v1.0.0.md`) : le plugin suit le livre du 7 novembre
2026.

- **Les trois temps de la main changent de nom** : prendre (mener),
  donner (aider, si besoin), rendre (comme le cavalier). C’est la
  rupture qui fait passer en 1.0.0 : les fiches et les commandes disent
  désormais « prendre / donner / rendre ». Les fiches écrites avant, en
  « tenir / appuyer / lâcher », restent lues comme prendre / donner /
  rendre ; on ne réécrit ni elles ni le journal.
- **Le harnais passe à huit points** : le Journal s’ajoute ; «
  l’interdit se câble, le contexte s’écrit » ; des périmètres disjoints
  dans l’équipe (`/boucle` ne lance pas ensemble deux missions qui
  partagent un fichier, la fiche a une rubrique « Peut (périmètre) ») ;
  « qui tranche » pose le fait à ceux que l’action touche. Deux pièges :
  l’interdit écrit au crayon, la donnée sans question.
- **Jamais au pivot** : les agents servent à tous les niveaux (fiche
  ENSEMBLE), mais l’IA ne prend pas la main et ce n’est pas à elle de la
  rendre. La délégation de la 0.8.0 reste, mais ne couvre plus **rendre
  la main** ni **ce qui touche l’extérieur et ne se défait pas**
  (release, tag, déploiement, message, système tiers).
- **Le degré de la main** (fiche n° 9), écrit dans la fiche de mission :
  le chef tranche (défaut), sollicitation d’avis, ou partage d’intention
  (dans la portée d’une délégation, pour ce qui ne touche que le dépôt).
- **Lancer petit** (fiche n° 12) : la livraison de fin de cycle est un
  MVP, dont le minimum se décide sur Polos et le viable se juge sur le
  terrain. La question de livraison reste une règle propre au plugin,
  hors livre.
- **`/bilan`** pose la question de contrôle exacte de la fiche n° 15 et
  la règle « vers le mieux, pas vers le plus » ; l’`analyste` connaît
  les huit M d’Ishikawa ; l’`acquereur`, le piège de la donnée sans
  question.

**Ce que change la 1.4.0** (demandé par Pascal le 4 décembre 2026 ;
fiche `pilotage/missions/014-homme-dans-l-organisation.md`) : trois
règles propres au plugin, hors livre, tirées d’une lecture de la méthode
au crible de la théorie de l’autodétermination, des six sentiments de
Cog’X et des entretiens d’Albert Moukheiber.

- **Le structurel d’abord** : le plafond humain se dit aussi en heures
  de relecture par semaine et en jours sans relecture ; deux cycles de
  suite au plafond, `/boucle` inscrit un `écart` et propose de réduire
  la voilure ; `/bilan` demande « Sur ce cycle, de quoi as-tu manqué ? »
  (six sentiments), et la réponse règle l’organisation, jamais la
  personne.
- **Câbler aussi pour l’Homme** : nouveau garde-fou `plafond_humain`,
  qui refuse `gh pr create` (hors brouillon) et `gh pr ready` quand le
  nombre de PR ouvertes hors brouillon atteint le plafond de
  `pilotage/equipe.md`, ainsi que leurs équivalents par `gh api`, seuls
  permis dans les sessions de Claude Code dans le nuage. Il laisse
  passer quand il ne sait pas (pas de plafond écrit, `gh` muet) et ne
  voit pas une PR ouverte autrement que par `gh` dans Bash. `/boucle` ne
  lance rien quand le `/bilan` est en retard (limite dans
  `pilotage/equipe.md`, 50 missions par défaut) : règle écrite, pas
  câblée.
- **Le doute** : sous « Ma réponse d’abord », Pascal écrit « Ce qui me
  ferait changer d’avis » (brief et fiche de mission) ;
  `pilotage/equipe.md` nomme un contradicteur humain (« aucun » est
  permis, nommé et justifié) ; chaque changement d’avis s’inscrit au
  journal (ligne `avis`), et zéro ligne `avis` sur un cycle est une
  alerte au `/bilan`.

Dans un projet déjà démarré, les gabarits ne sont pas recopiés : ajouter
à la main les nouvelles rubriques de `pilotage/equipe.md`. Le garde-fou,
lui, s’applique dès la mise à jour, sur le plafond déjà écrit.

Le garde-fou compte **toutes** les PR ouvertes du dépôt hors brouillon,
PR de pilotage comprises. Il ne lit le plafond que si la ligne de
`pilotage/equipe.md` est écrite telle quelle, gras compris :
`- **PR ouvertes en même temps, au plus :** 3`. Un plafond écrit
autrement n’est pas câblé.

**Ce que change la 1.7.0 — trois cartes par colonne** (mission 407, hors
livre). Sur la page du kanban, « Attend », « En cours » et « Ensuite »
montrent trois cartes entières ; le reste défile. Le compte en tête
reste le total.

**Ce que change la 1.6.0 — la page du kanban** (mission 385, hors
livre). Nouvelle commande `/imperatrice:kanban` (script Python sans
dépendance, gabarit HTML). Aucune carte ne disparaît : le compte de la
page est comparé à celui du fichier, un écart arrête la fabrication. Les
cinq colonnes et le gabarit de kanban ne changent pas.

**Note de la 1.5.1 — plus de fenêtre au lancement** (mission 360). Un
`SIGTERM`, `SIGINT` ou `SIGHUP` reçu par le hook pendant qu’il lançait
la suite pouvait la laisser orpheline. Les gestionnaires sont maintenant
posés avant le lancement. Rien d’autre ne change.

**Note de la 1.5.0 — une commande de tests rapide pour le hook**
(mission 358). Quand la suite complète dépasse 630 s, le hook ne peut
jamais conclure. Le projet peut alors écrire une commande courte dans
`.claude/test-command-hook` : le hook la lance à la place de
`.claude/test-command`. Absent ou vide, rien ne change.

- **Un vert rapide n’est pas un vert complet.** « Terminé » d’une
  mission et fusion demandent toujours `.claude/test-command`. Le
  fichier rapide ne sert qu’au hook.
- `.claude/test-command` seul définit les tests du projet : sans lui (ou
  vide), le hook ne fait rien, même si le fichier rapide existe.
- Rouge ou trop long : même blocage et même ligne au journal, la
  commande lancée étant nommée.
- Viser bien moins que 630 s : le hook tourne à chaque fin de réponse,
  en `nice 15`, sur le quart des processeurs logiques.

**Note de la 1.3.0 — plus de suite de tests orpheline, liste de contrôle
pour tous** (mission 354). Le hook de tests lance la commande dans sa
propre session : au délai de 630 s, et si le hook est lui-même
interrompu, tout le groupe de processus reçoit `SIGTERM` puis, 5 s
après, `SIGKILL` (le shell, `Rscript`, `R` et leurs sous-processus), au
lieu du seul shell. Un shell de tests qui finit en laissant un processus
de fond le voit aussi tué. Le hook teste l’arbre de `cwd` de la session
(`CLAUDE_PROJECT_DIR` ne sert qu’à lire `.claude/test-command`) : depuis
un worktree de run, ses fichiers modifiés comptent. Non repris, à
trancher par Pascal : garder un témoin tant qu’un lancement précédent
vit, ne pas relancer sur le même commit (la commande « rapide », aussi
ouverte alors, est venue en 1.5.0). La liste de contrôle « avant de dire
prêt » vaut pour tous les agents qui rendent un document et pour
l’orchestrateur ; elle gagne l’état git de la source, le contrôle
terrain dans l’unité de l’écran et la boîte de briefs relevée ; la fiche
de mission a une rubrique « État de la source ».

**Note de la 1.2.1 — le hook de tests passe en priorité basse** (mission
280). La commande de `.claude/test-command` est lancée en `nice 15` et
sur le quart des processeurs logiques disponibles (`sched_setaffinity`,
Linux ; 2 sur une machine à 8 processeurs logiques), pour qu’une fin de
session ne fasse plus chauffer la machine ; le nice et l’affinité sont
hérités par toute la descendance de la commande. Deux variables
d’environnement les règlent :

- `IMPERATRICE_NICE` : 0 à 19, défaut 15 ; `0` = comme avant ;
- `IMPERATRICE_COEURS` : nombre de processeurs logiques, défaut le quart
  (au moins 1) ; `0` = sans limite.

Sans `sched_setaffinity` (macOS), aucun cœur n’est limité. Une valeur
invalide donne un avertissement et la valeur par défaut, jamais un
blocage de l’agent.

Le délai du hook ne change pas (630 s, `BUDGET`) : avec la priorité
basse et moins de cœurs, une suite proche de ce délai peut maintenant le
dépasser. L’arrêt est alors refusé (« Tests trop longs »), puis inscrit
au journal au second essai. Remède : `IMPERATRICE_COEURS=0` (et au
besoin `IMPERATRICE_NICE=0`), ou une commande de tests plus courte.

**Note de la 0.2.0 — le hook de tests ne fixe plus `ANDROID_HOME`** (ADR
0001). Jusqu’en 0.1.0, il le fixait à `~/Android/Sdk` (ou
`~/Library/Android/sdk`) quand la variable et `local.properties`
manquaient. Un projet Android l’écrit désormais lui-même :

- dans `.claude/test-command`, par exemple
  `export ANDROID_HOME="${ANDROID_HOME:-$HOME/Android/Sdk}" && ./gradlew test`
  (sous macOS : `$HOME/Library/Android/sdk`) ;
- ou dans la clé `env` de réglages non versionnés
  (`~/.claude/settings.json` ou `.claude/settings.local.json`), avec le
  chemin écrit en entier : `env` ne développe ni `~` ni `$HOME`.

| Quand                             | Quoi                                                                                                                                                                                                      | Workflow      |
|-----------------------------------|-----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|---------------|
| Chaque PR et chaque fusion        | tests des garde-fous, validation du plugin et de la marketplace, contrôle de version : `VERSION`, `plugin.json`, `CHANGELOG.md` et les tags concordent-ils ? Un numéro stable doit être la suite des tags | `ci.yml`      |
| Chaque PR et chaque fusion        | construction du site depuis les sources (`scripts/site.py`, sans copie du texte) ; publié sur `gh-pages` à la fusion seulement                                                                            | `pkgdown.yml` |
| Après CI et Site verts sur `main` | si `VERSION` est stable : tag `vAAAA.M.N` et release GitHub, notes tirées de `CHANGELOG.md`                                                                                                               | `release.yml` |

Les fichiers hors plugin (`VERSION`, `CHANGELOG.md`, `README.md`,
`LICENSE`, `.claude/`, `.github/`, `scripts/`, `tests/`, et `docs/` et
`pilotage/`, où ce dépôt applique la méthode à lui-même) peuvent changer
même sous un numéro stable déjà publié. Les badges en tête de page se
mettent à jour seuls.

Ce que la CI rejoue, à lancer avant de pousser :

``` sh
python3 tests/test_garde_main.py
python3 tests/test_plafond_humain.py
python3 tests/test_journal_ajout_seul.py
python3 tests/test_tests_obligatoires.py
python3 tests/test_verifier_version.py
python3 tests/test_journal_intact.py
python3 tests/test_alignement_livre.py
python3 tests/test_site.py
claude plugin validate .
python3 scripts/verifier_version.py
```

## Projets qui l’utilisent

- [Surculus](https://github.com/pobsteta/surculus) — suivi des travaux
  de plantation en forêt.

## Licence

GPL-3.0-or-later
([`LICENSE`](https://github.com/pobsteta/methode-imperatrice/blob/main/LICENSE)),
comme Surculus. Le texte de la méthode est tiré de *La méthode de
l’Impératrice — Emmener le bureau en forêt*, Pascal Obstétar.
