# Les garde-fous

> Garde-fous de la méthode de l’Impératrice : main protégée, journal en
> ajout seul (filtre des commandes et invariant à l’arrêt), pas de «
> terminé » sans tests verts.

## garde_main

**Branché sur :** PreToolUse (Bash)

``` text
Hook PreToolUse (Bash) : main est protégée.

Méthode de l'Impératrice : tout passe par une PR que Pascal valide.
Refuse : un commit fait directement sur main/master, un push vers main/master,
et tout push forcé.
Code de sortie 2 = l'action est bloquée ; le message part vers l'agent.
```

Source :
[`hooks/garde_main.py`](https://github.com/pobsteta/methode-imperatrice/blob/main/hooks/garde_main.py)

## journal_ajout_seul

**Branché sur :** PreToolUse (Edit, MultiEdit, Write, NotebookEdit,
Bash, PowerShell)

``` text
Hook PreToolUse (Edit|MultiEdit|Write|NotebookEdit|Bash|PowerShell) : pilotage/journal.md
est en ajout seul.

Règle du sommier (méthode de l'Impératrice, fiche n° 11) : on n'efface pas, on ajoute.
Une correction est une nouvelle ligne datée qui renvoie à l'ancienne.
Un déplacement par `git mv` garde le contenu et l'historique : il est permis.
L'ancien emplacement docs/journal.md reste protégé pour les projets pas encore rangés.
Code de sortie 2 = l'action est bloquée ; le message part vers l'agent.

Ce filtre est un premier rempart : il lit les commandes, et une commande peut cacher le
journal (variable, script). Le résultat, lui, est vérifié par journal_intact.py, à
l'arrêt de chaque agent et en CI.
```

Source :
[`hooks/journal_ajout_seul.py`](https://github.com/pobsteta/methode-imperatrice/blob/main/hooks/journal_ajout_seul.py)

## tests_obligatoires

**Branché sur :** Stop ; SubagentStop

``` text
Hook Stop / SubagentStop : pas de « terminé » sans tests verts.

Méthode de l'Impératrice, fiche n° 15 : « avec l'IA, et surtout avec elle, les tests
sont obligatoires ». Si du code a changé (hors docs/, pilotage/ et .claude/) et que la commande
de tests du projet est définie dans .claude/test-command, on la lance ; si elle
échoue, l'agent ne peut pas s'arrêter et reçoit la sortie des tests.
Au second arrêt (l'agent repart déjà à cause de ce hook), on le laisse finir pour éviter
la boucle sans fin, mais si les tests sont encore rouges, on l'inscrit au journal
(arbitrage de Pascal, brief v0.2.0) : la mission n'est pas vérifiée, et cela se voit.
Si un autre lancement des tests tient le verrou au-delà du budget, le hook le traite
comme des tests trop longs : arrêt bloqué en le disant, ou inscrit au journal au second.
Tant que la stack n'est pas choisie (pas de .claude/test-command), le hook ne fait rien.
Les tests tournent dans leur propre session (groupe de processus) : au délai, et si le hook
est lui-même interrompu (SIGTERM, SIGINT, SIGHUP), tout le groupe reçoit SIGTERM puis SIGKILL,
petits-enfants compris (mission 354) ; aucune suite ne survit au hook.
L'arbre testé est celui de `cwd` de la session (CLAUDE_PROJECT_DIR ne sert qu'à lire
.claude/test-command) : depuis un worktree de run, ce sont ses fichiers modifiés qui comptent.
Le hook ne connaît aucun domaine : l'environnement propre au projet (ANDROID_HOME par
exemple) s'écrit dans sa commande de tests ou dans ses réglages locaux (ADR 0001).
```

Source :
[`hooks/tests_obligatoires.py`](https://github.com/pobsteta/methode-imperatrice/blob/main/hooks/tests_obligatoires.py)

## journal_intact

**Branché sur :** Stop ; SubagentStop

``` text
Hook Stop / SubagentStop, et contrôle CI : le journal commence par ce qu'il était.

Règle du sommier (méthode de l'Impératrice, fiche n° 11) : on n'efface pas, on ajoute.
Le filtre PreToolUse (journal_ajout_seul.py) regarde les commandes ; il ne verra jamais
tout (variable, script, glob). Ce contrôle-ci regarde le résultat : le journal
d'aujourd'hui doit commencer, octet pour octet, par sa version de référence.

- À l'arrêt d'un agent : la référence est le dernier commit, et, si la branche a un
  amont, le dernier état commun avec lui (un historique poussé puis réécrit se voit).
  Si l'invariant est rompu, l'arrêt est refusé une fois ; au second arrêt on laisse
  finir (pas de boucle sans fin) : la CI garde.
- En CI : `python3 hooks/journal_intact.py --depuis origin/main` compare le journal du
  dernier commit à celui de la base commune avec la référence ; code 1 s'il est rompu.

Un journal absent de la référence n'est pas contrôlé (il est nouveau).
```

Source :
[`hooks/journal_intact.py`](https://github.com/pobsteta/methode-imperatrice/blob/main/hooks/journal_intact.py)

La décision qui rend le hook de tests générique : [ADR
0001](https://pobsteta.github.io/methode-imperatrice/articles/adr-0001-hook-tests-generique.md).
