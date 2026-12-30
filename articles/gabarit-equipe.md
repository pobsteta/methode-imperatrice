# Équipe de NOM

> Produit par l’orchestrateur avec `/imperatrice:mission`, **validé par
> Pascal** avant tout démarrage. Règle de staffing : un agent par
> mission qui passe les trois questions, jamais un agent « par principe
> ».

- **Statut :** proposée
- **Validée par :** *…*

## Plafond humain

> Règle propre au plugin, hors livre (skill `methode`, « Le structurel
> d’abord ») : le plafond se règle sur ce que Pascal peut tenir, pas sur
> ce que les agents produisent. La première ligne est **câblée** (hook
> `plafond_humain`) : au plafond, aucune PR de plus n’est ouverte ni
> sortie du brouillon. Seul Pascal change ces chiffres.

- **PR ouvertes en même temps, au plus :** 3
- **Heures de relecture par semaine, au plus :** *…*
- **Jours sans relecture :** *…*
- **Bilan au plus tard tous les :** 50 missions
- **Rythme de relecture de Pascal :** *…*

## Contradicteur humain

> Règle propre au plugin, hors livre (skill `methode`, « Le doute »). Le
> `contradicteur` est une IA que Pascal règle lui-même : une personne
> lui manque. « Aucun » est une réponse, mais c’est un sacrifice : il se
> nomme et se justifie, comme au crible FRANCE.

- **Nom :** *une personne que le projet touche ou qui s’y connaît
  (utilisateur du terrain, collègue, pair), ou « aucun ».*
- **Consulté à :** *la porte n° 1 (brief et spec), et à chaque `/bilan`
  ; d’autres moments si Pascal le veut.*
- **Si « aucun », pourquoi, et jusqu’à quand :** *…*

## Délégation

> Ce que Pascal demande à l’orchestrateur de trancher à sa place (skill
> `methode`, « La délégation »). Vide : aucune délégation, Pascal
> tranche tout.

- **Portée :** *aucune*
- **Jusqu’à :** *…*
- **Réservé à Pascal :** *…* (toujours, même si rien n’est écrit : sa
  réponse d’abord ; rendre la main ; ce qui touche l’extérieur et ne se
  défait pas)
- **Inscrite au journal le :** *…*

## Le vivier (catalogue, pas une équipe)

| Agent           | A / plan            | Modèle | Écrit du code ?               |
|-----------------|---------------------|--------|-------------------------------|
| `contradicteur` | Abstraction · Polos | opus   | non                           |
| `acquereur`     | Acquisition · Ponos | sonnet | non (référentiels et données) |
| `archiviste`    | Archivage · Pontos  | sonnet | non (docs)                    |
| `analyste`      | Analyse · Ponos     | sonnet | non                           |
| `afficheur`     | Affichage · Ponos   | sonnet | oui (interface)               |
| `dev`           | réalisation · Ponos | sonnet | oui                           |
| `testeur`       | réalisation · Ponos | sonnet | oui (tests)                   |
| `relecteur`     | contrôle · C3       | opus   | non (lecture seule)           |

## Missions

| Mission | Agent | Modèle | Temps de la main | Les 3 questions | Cycle |
|---------|-------|--------|------------------|-----------------|-------|

------------------------------------------------------------------------

Source :
[`skills/demarrer/gabarit-equipe.md`](https://github.com/pobsteta/methode-imperatrice/blob/main/skills/demarrer/gabarit-equipe.md)
