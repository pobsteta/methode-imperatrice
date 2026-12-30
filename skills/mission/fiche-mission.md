# Mission NNN — titre court

> Gabarit (fiches n° 9 et 15 de la méthode). Rempli par l'orchestrateur **avant** de
> confier la mission ; relu à chaque point. Une mission = une phrase = une branche = une PR.

## Mission

**En une phrase (quoi, et pourquoi) :** _…_

**Redite par l'agent :** _à compléter par l'agent avant d'agir — s'il n'y arrive pas, il s'arrête._

## Les trois questions (règle de staffing)

| Question | Réponse | Conséquence |
|---|---|---|
| Peut-il redire la mission en une phrase, avec son but ? | oui / non | |
| Sait-il comment faire ? (sources, conventions nommées ci-dessous) | oui / non | |
| A-t-il les moyens ? (outils, données d'essai, tests) | oui / non | |

**Temps de la main :** prendre / donner / rendre — _et pourquoi._ (Rendre : décision de
Pascal seulement. Une fiche ancienne qui dit tenir / appuyer / lâcher se lit prendre /
donner / rendre.)

**Degré de la main :** le chef tranche / sollicitation d'avis / partage d'intention —
_écrit avant de confier, pour cette mission seulement (fiche n° 9). Partage d'intention :
seulement dans la portée d'une délégation, et pour ce qui ne touche que le dépôt._

## Ma réponse d'abord

_Rempli par Pascal seul, avant de lire le travail de l'agent : ce qu'il attend de la
mission, et le résultat qu'il prévoit. Une ligne suffit. L'orchestrateur ne le remplit
pas._

**Ce qui me ferait changer d'avis :** _rempli par Pascal seul, en même temps : le fait,
le chiffre ou le retour du terrain qui lui ferait revoir sa réponse. « Rien » est une
réponse, et une alerte : une certitude entière se vérifie avant de s'exécuter (règle
propre au plugin, hors livre : skill `methode`, « Le doute »)._

## L'Homme

- **Agent :** `dev` / `testeur` / `afficheur` / …
- **Modèle :** _sonnet par défaut ; opus si la mission engage l'architecture._
- **Ce qui ne lui est pas demandé :** _…_

## Harnais

- **Peut (périmètre) :** _les fichiers et dossiers que l'agent écrit. Aucun en commun avec
  une mission qui tourne en même temps._
- **Câblé (ne peut pas) :** _ce que les hooks refusent : pas de `main`, pas de « terminé »
  sans tests verts, journal en ajout seul ; plus ceux du projet. Ce qui ne doit jamais
  arriver se câble : une consigne écrite n'est qu'une suggestion._
- **Ne doit pas (écrit) :** _ce qui dépend du contexte : sortir du périmètre, inventer un
  code, …_
- **Sources autorisées :** _fichiers, référentiels, ADR à lire — juste le nécessaire. Et
  celles qui sont fermées._

## Journal

- **Ce que l'agent inscrit :** _une ligne par rendu et par aller-retour, proposée à
  l'orchestrateur, dans `pilotage/journal.md` (ajout seul) : ce qu'il a vu, ce qu'il a
  fait, ce qui permettrait de le défaire._

## Valeur provisoire (chiffre, réglage)

_Si la mission fixe ou reprend une valeur (seuil, couleur, durée, taille, format, délai…) qu'on n'a
pas encore mesurée, la dire ici ; sinon écrire « aucune » (une ligne suffit)._

- **Valeur provisoire :** _la valeur retenue pour avancer, marquée « provisoire » partout où elle apparaît._
- **Mesurée par :** _l'outil tiers, l'essai ou la personne qui la mesurera, et à quelle date._
- **Gel :** _avant quelle étape elle doit être mesurée (ADR, spec, publication) ; la valeur ne se grave pas avant._

**Si la mesure est dans les moyens de la mission, elle en est la première tâche**, avant
d'écrire ce qui en dépend. Si elle revient à un autre (essai de Pascal, outil tiers
absent), elle devient une mission préalable (règle de staffing, « non à la 3e question »),
ou la valeur reste provisoire jusqu'à sa date et rien de ce qui en dépend ne gèle avant.
Qui juge la mesure suffisante : Pascal (« Qui tranche »).

## Dépend de / rouge attendu jusqu'à

_Si la mission s'appuie sur une autre qui n'est pas encore fusionnée (branche empilée, tests
écrits avant le code, code dont le test n'a pas encore de quoi passer), le dire ici ; sinon
écrire « aucune » (une ligne suffit)._

- **Dépend de :** _les missions (ou PR) dont celle-ci a besoin, et de quelle branche elle part._
- **Ordre de fusion :** _l'ordre écrit (A → B → C), ou « groupée » si elles fusionnent ensemble._
- **PR en brouillon jusqu'à :** _l'événement qui la sort du brouillon (fusion de A, par exemple)._
- **CI rouge attendue :** _quel test ou quelle étape est rouge, **pourquoi**, et jusqu'à quand
  (« rouge justifiée » : jusqu'à la fusion de B). Une CI rouge qui n'est pas écrite ici est
  un écart (carnet des écarts)._

L'orchestrateur reporte cette rubrique en tête de la PR ; le relecteur vérifie que le rouge
constaté est bien celui qui est annoncé, ni plus, ni moins.

## État de la source

_Si la mission s'appuie sur une source locale (fichier, règle, brouillon), l'état git où
elle a été lue ; sinon écrire « aucune » (une ligne suffit). L'agent le redit dans son
rapport, relu au moment de rendre._

- **Source et état :** _commit ou tag et `git status` (« arbre propre »), ou « copie de
  travail non commitée »._

## Tests

- **Comment saura-t-on que c'est juste :** _tests automatiques attendus, critères d'acceptation._

## Si ça s'arrête en route

_Exigée dès que la mission touche un calcul long, une écriture de données ou une
publication (hors livre) ; sinon « sans objet », une ligne. Une ligne par cas : le
comportement attendu, et un test par cas. Cas sans objet : le dire, avec sa raison._

| Cas | Comportement attendu | Test |
|---|---|---|
| Interrompu au milieu | | |
| Relancé | | |
| Lancé deux fois en même temps | | |
| Service extérieur en panne ou lent | | |
| Numéro sauté ou déjà pris | | |

## Chemin de l'utilisateur

_Exigée dès qu'un écran, un message ou un document change ; sinon « sans objet », une
ligne. Ce que la personne fait, clic par clic, sur de vraies données, et ce qu'elle lit.
Un contrôle au moins suit ce chemin entier._

## Terrain

- **Échantillon que Pascal vérifiera :** _un écran, un export, un cas réel, sur le terrain._

## Qui veille, qui tranche

- **Relecteur :** `relecteur`, puis Pascal.
- **Critère d'arrêt de la relecture :** _3 allers-retours par défaut (fiche n° 15 : « Fixer
  d'avance quand la boucle de relecture s'arrête ») ; au-delà, la décision remonte à
  Pascal._
- **Point de suivi :** _à quel moment l'orchestrateur fait le point._
- **Qui tranche :** Pascal. _Si l'action touche d'autres personnes que l'équipe
  (utilisateurs, terrain, autre projet) : le moment où Pascal leur pose le fait, avant
  de trancher._

## Comment saura-t-on que ça marche ?

_Un signe concret, et quand on le regarde._
