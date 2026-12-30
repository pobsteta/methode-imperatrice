# Mission NNN — titre court

> Gabarit (fiches n° 9 et 15 de la méthode). Rempli par l’orchestrateur
> **avant** de confier la mission ; relu à chaque point. Une mission =
> une phrase = une branche = une PR.

## Mission

**En une phrase (quoi, et pourquoi) :** *…*

**Redite par l’agent :** *à compléter par l’agent avant d’agir — s’il
n’y arrive pas, il s’arrête.*

## Les trois questions (règle de staffing)

| Question                                                          | Réponse   | Conséquence |
|-------------------------------------------------------------------|-----------|-------------|
| Peut-il redire la mission en une phrase, avec son but ?           | oui / non |             |
| Sait-il comment faire ? (sources, conventions nommées ci-dessous) | oui / non |             |
| A-t-il les moyens ? (outils, données d’essai, tests)              | oui / non |             |

**Temps de la main :** prendre / donner / rendre — *et pourquoi.*
(Rendre : décision de Pascal seulement. Une fiche ancienne qui dit tenir
/ appuyer / lâcher se lit prendre / donner / rendre.)

**Degré de la main :** le chef tranche / sollicitation d’avis / partage
d’intention — *écrit avant de confier, pour cette mission seulement
(fiche n° 9). Partage d’intention : seulement dans la portée d’une
délégation, et pour ce qui ne touche que le dépôt.*

## Ma réponse d’abord

*Rempli par Pascal seul, avant de lire le travail de l’agent : ce qu’il
attend de la mission, et le résultat qu’il prévoit. Une ligne suffit.
L’orchestrateur ne le remplit pas.*

**Ce qui me ferait changer d’avis :** *rempli par Pascal seul, en même
temps : le fait, le chiffre ou le retour du terrain qui lui ferait
revoir sa réponse. « Rien » est une réponse, et une alerte : une
certitude entière se vérifie avant de s’exécuter (règle propre au
plugin, hors livre : skill `methode`, « Le doute »).*

## L’Homme

- **Agent :** `dev` / `testeur` / `afficheur` / …
- **Modèle :** *sonnet par défaut ; opus si la mission engage
  l’architecture.*
- **Ce qui ne lui est pas demandé :** *…*

## Harnais

- **Peut (périmètre) :** *les fichiers et dossiers que l’agent écrit.
  Aucun en commun avec une mission qui tourne en même temps.*
- **Câblé (ne peut pas) :** *ce que les hooks refusent : pas de `main`,
  pas de « terminé » sans tests verts, journal en ajout seul ; plus ceux
  du projet. Ce qui ne doit jamais arriver se câble : une consigne
  écrite n’est qu’une suggestion.*
- **Ne doit pas (écrit) :** *ce qui dépend du contexte : sortir du
  périmètre, inventer un code, …*
- **Sources autorisées :** *fichiers, référentiels, ADR à lire — juste
  le nécessaire. Et celles qui sont fermées.*

## Journal

- **Ce que l’agent inscrit :** *une ligne par rendu et par aller-retour,
  proposée à l’orchestrateur, dans `pilotage/journal.md` (ajout seul) :
  ce qu’il a vu, ce qu’il a fait, ce qui permettrait de le défaire.*

## Valeur provisoire (chiffre, réglage)

*Si la mission fixe ou reprend une valeur (seuil, couleur, durée,
taille, format, délai…) qu’on n’a pas encore mesurée, la dire ici ;
sinon écrire « aucune » (une ligne suffit).*

- **Valeur provisoire :** *la valeur retenue pour avancer, marquée «
  provisoire » partout où elle apparaît.*
- **Mesurée par :** *l’outil tiers, l’essai ou la personne qui la
  mesurera, et à quelle date.*
- **Gel :** *avant quelle étape elle doit être mesurée (ADR, spec,
  publication) ; la valeur ne se grave pas avant.*

**Si la mesure est dans les moyens de la mission, elle en est la
première tâche**, avant d’écrire ce qui en dépend. Si elle revient à un
autre (essai de Pascal, outil tiers absent), elle devient une mission
préalable (règle de staffing, « non à la 3e question »), ou la valeur
reste provisoire jusqu’à sa date et rien de ce qui en dépend ne gèle
avant. Qui juge la mesure suffisante : Pascal (« Qui tranche »).

## Dépend de / rouge attendu jusqu’à

*Si la mission s’appuie sur une autre qui n’est pas encore fusionnée
(branche empilée, tests écrits avant le code, code dont le test n’a pas
encore de quoi passer), le dire ici ; sinon écrire « aucune » (une ligne
suffit).*

- **Dépend de :** *les missions (ou PR) dont celle-ci a besoin, et de
  quelle branche elle part.*
- **Ordre de fusion :** *l’ordre écrit (A → B → C), ou « groupée » si
  elles fusionnent ensemble.*
- **PR en brouillon jusqu’à :** *l’événement qui la sort du brouillon
  (fusion de A, par exemple).*
- **CI rouge attendue :** *quel test ou quelle étape est rouge,
  **pourquoi**, et jusqu’à quand (« rouge justifiée » : jusqu’à la
  fusion de B). Une CI rouge qui n’est pas écrite ici est un écart
  (carnet des écarts).*

L’orchestrateur reporte cette rubrique en tête de la PR ; le relecteur
vérifie que le rouge constaté est bien celui qui est annoncé, ni plus,
ni moins.

## État de la source

*Si la mission s’appuie sur une source locale (fichier, règle,
brouillon), l’état git où elle a été lue ; sinon écrire « aucune » (une
ligne suffit). L’agent le redit dans son rapport, relu au moment de
rendre.*

- **Source et état :** *commit ou tag et `git status` (« arbre propre
  »), ou « copie de travail non commitée ».*

## Tests

- **Comment saura-t-on que c’est juste :** *tests automatiques attendus,
  critères d’acceptation.*

## Si ça s’arrête en route

*Exigée dès que la mission touche un calcul long, une écriture de
données ou une publication (hors livre) ; sinon « sans objet », une
ligne. Une ligne par cas : le comportement attendu, et un test par cas.
Cas sans objet : le dire, avec sa raison.*

| Cas                                | Comportement attendu | Test |
|------------------------------------|----------------------|------|
| Interrompu au milieu               |                      |      |
| Relancé                            |                      |      |
| Lancé deux fois en même temps      |                      |      |
| Service extérieur en panne ou lent |                      |      |
| Numéro sauté ou déjà pris          |                      |      |

## Chemin de l’utilisateur

*Exigée dès qu’un écran, un message ou un document change ; sinon « sans
objet », une ligne. Ce que la personne fait, clic par clic, sur de
vraies données, et ce qu’elle lit. Un contrôle au moins suit ce chemin
entier.*

## Terrain

- **Échantillon que Pascal vérifiera :** *un écran, un export, un cas
  réel, sur le terrain.*

## Qui veille, qui tranche

- **Relecteur :** `relecteur`, puis Pascal.
- **Critère d’arrêt de la relecture :** *3 allers-retours par défaut
  (fiche n° 15 : « Fixer d’avance quand la boucle de relecture s’arrête
  ») ; au-delà, la décision remonte à Pascal.*
- **Point de suivi :** *à quel moment l’orchestrateur fait le point.*
- **Qui tranche :** Pascal. *Si l’action touche d’autres personnes que
  l’équipe (utilisateurs, terrain, autre projet) : le moment où Pascal
  leur pose le fait, avant de trancher.*

## Comment saura-t-on que ça marche ?

*Un signe concret, et quand on le regarde.*

------------------------------------------------------------------------

Source :
[`skills/mission/fiche-mission.md`](https://github.com/pobsteta/methode-imperatrice/blob/main/skills/mission/fiche-mission.md)
