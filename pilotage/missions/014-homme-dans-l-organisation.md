# Mission 014 — l'Homme d'abord dans l'organisation (version 1.2.0)

> Fiche de mission (gabarit 1.2.0). Trois règles propres au plugin, hors livre, menées en
> une seule PR à la demande de Pascal.

## Mission

**En une phrase (quoi, et pourquoi) :** appliquer à l'homme qui pilote ce que la méthode
applique déjà aux agents (plafond câblé, organisation avant la personne, contradiction
qui sert), parce qu'une lecture de la méthode au crible de la théorie de
l'autodétermination, des six sentiments de Cog'X et des entretiens d'Albert Moukheiber a
montré trois manques : un remède à la fatigue qui repose sur la vigilance, un plafond
écrit au crayon, un pivot sans contradicteur humain.

**Redite par l'agent :** le plugin protège l'homme par des consignes ; il le protégera
aussi par un garde-fou, par un réglage de l'organisation au bilan, et par un doute écrit.

## Les trois questions (règle de staffing)

| Question | Réponse | Conséquence |
|---|---|---|
| Peut-il redire la mission en une phrase, avec son but ? | oui | |
| Sait-il comment faire ? (sources, conventions nommées ci-dessous) | oui | |
| A-t-il les moyens ? (outils, données d'essai, tests) | oui | faux `gh` pour tester le hook sans réseau |

**Temps de la main :** prendre — c'est le texte de la méthode ; Pascal a lu les sept
changements proposés avant de demander la PR.

**Degré de la main :** le chef tranche — la fusion publie la 1.2.0 ; elle revient à Pascal.

## Ma réponse d'abord

> « Oui ouvre la PR » — Pascal, le 4 décembre 2026, en réponse à la liste des sept
> changements proposés (points 3, 4 et 5 de la lecture de Moukheiber).

**Ce qui me ferait changer d'avis :** _non recueilli : la rubrique naît de cette mission.
À Pascal de l'écrire à la relecture, s'il le veut._

## L'Homme

- **Agent :** l'orchestrateur (Claude), à la demande directe de Pascal.
- **Ce qui ne lui est pas demandé :** toucher aux formules du livre ; fusionner ; publier.

## Harnais

- **Peut (périmètre) :** `hooks/plafond_humain.py`, `hooks/hooks.json`, `skills/`,
  `tests/test_plafond_humain.py`, `tests/test_alignement_livre.py`, `README.md`,
  `.github/workflows/ci.yml` (une étape de test), `.claude-plugin/plugin.json`,
  `pilotage/missions/014-homme-dans-l-organisation.md`, `pilotage/journal.md` (ajout seul).
- **Câblé (ne peut pas) :** `main` (protégée), journal en ajout seul (CI).
- **Ne doit pas (écrit) :** modifier les autres hooks, les agents, `LICENSE` ; attribuer
  au livre ce qui n'y est pas ; réécrire les fiches et le journal passés.
- **Sources autorisées :** le livre (PDF KDP du 7 novembre 2026 : chapitres 6, 8, 9, 13
  et 15) ; les trois documents du module 6 fournis par Pascal (théorie de
  l'autodétermination ; Cog'X, « L'engagement au travail : un problème de motivation ? »
  et « Sentiment d'appartenance : le lien social au centre de la motivation au
  travail ») ; Albert Moukheiber, entretiens publiés (Welcome to the Jungle, 11 décembre
  2024 ; « Psycho Boulot » sur le doute ; Bon Pote, 2024). *Neuromania* n'a pas été lu en
  entier : seuls son sommaire et ces entretiens ont servi.

## Journal

- **Ce que l'agent inscrit :** une ligne pour la mission et une pour la version, dans
  `pilotage/journal.md`.

## Valeur provisoire (chiffre, réglage)

- **Valeur provisoire :** « Bilan au plus tard tous les : 5 cycles » (gabarit de
  l'équipe). Provisoire : aucun projet ne l'a encore mesurée.
- **Mesurée par :** le premier `/bilan` de Surculus après la mise à jour (combien de
  cycles séparent réellement deux bilans ?).
- **Gel :** aucun ; chaque projet l'écrit dans son `pilotage/equipe.md`.

## Dépend de / rouge attendu jusqu'à

aucune

## Tests

- `python3 tests/test_plafond_humain.py` (30 cas, faux `gh`, sans réseau ; plus un essai à la main contre le vrai `gh`, plafond à 1 puis à 2 avec une PR ouverte),
  `python3 tests/test_alignement_livre.py` (marqueurs 1.2.0), les autres tests des hooks,
  `python3 scripts/verifier_version.py`, `claude plugin validate .` (version épinglée de la CI).

## Terrain

- **Échantillon que Pascal vérifiera :** dans Surculus, après `/plugin marketplace update
  pobsteta` : avec trois PR ouvertes hors brouillon, un `gh pr create` est refusé et un
  `gh pr create --draft` passe ; `/bilan` pose « Sur ce cycle, de quoi as-tu manqué ? »
  et propose un réglage de l'organisation.

## Qui veille, qui tranche

- **Relecteur :** Pascal.
- **Critère d'arrêt de la relecture :** 3 allers-retours.
- **Qui tranche :** Pascal. La fusion publie la release v1.2.0 (ce qui touche
  l'extérieur) : elle n'est pas faite par l'agent.

## Comment saura-t-on que ça marche ?

La CI est verte ; au premier `/bilan` de Surculus après la mise à jour, Pascal a répondu
à la question des six sentiments et un réglage est écrit dans `pilotage/equipe.md` ; au
second, on compte les lignes `avis` et `plafond`.
