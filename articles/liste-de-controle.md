# Liste de contrôle avant de dire « prêt »

> Auto-relecture de **tous les agents qui rendent un document**
> (acquéreur, afficheur, analyste, archiviste, contradicteur, dev,
> relecteur, testeur) **et de l’orchestrateur** (fiches n° 5 et 15 de la
> méthode), à remplir **avant** de rendre le travail, avant de soumettre
> un fait à Pascal et avant de dire « prêt », pas seulement avant le
> merge. Tirée du bilan n° 1 du projet terrain, 2026-10-23, où 28 % des
> « à reprendre » tenaient à des sources ou des chiffres incomplets,
> puis du bilan n° 3 de Marculus, 2026-11-27 : 10 incidents sur 26, dont
> six écarts de l’orchestrateur et quatre de documents d’agents (brief
> du 2026-11-27, journal de Marculus l. 396, état du commit 0c6b889).
> Cocher un point, c’est l’avoir fait, pas croire l’avoir fait. **Tout
> fait soumis porte sa preuve ; sans preuve, il est dit « non vérifié
> ».**

## 1. Chaque chiffre a sa source, et son emplacement

Pour chaque valeur (couleur, seuil, code, ratio) : la **source**, la
**page ou la ligne exacte**, la **version** et la **date de
consultation**. Une valeur sans source n’entre pas, sauf valeur
provisoire nommée dans la fiche, avec sa mesure et sa date ; sinon elle
est signalée, pas gardée.

Les URL réellement consultées sont inscrites, avec la méthode quand elle
compte.

Une référence qui change avec la version (bibliothèque, standard, jar)
est **datée par cette version**, et ce qu’on en dit est vrai pour elle.

Tout emplacement cité (ligne, section, commit) a été **relu sur la
version à jour**.

## 2. Les décomptes sont complets

Tout ce qui se compte a été **compté en entier**, pas sur un
échantillon. Le nombre inscrit est celui de la commande de comptage,
relancée avant le rendu.

Une correction de décompte corrige **les deux termes** : ce qui change
et ce qui reste identique.

Un tableau ou une liste ne **omet** aucune entrée de sa série.

## 3. Les termes sont exacts

Les bornes et plages sont recopiées **de la mesure**, pas de mémoire.

Une valeur ajoutée à un endroit est **ajoutée partout où elle se
retrouve** : comparaisons, récapitulatifs, numérotation des sections.

Les limites sont dites : ce qu’on écrête, ce qui n’est lisible qu’à un
seul endroit.

## 4. Le statut est dit tel qu’il est

Ouvert, fusionné, levé, à trancher : chaque élément porte son **état du
jour**, et une réserve levée est dite levée.

Les **dépendances entre PR** sont écrites et la branche est à jour de
`main`.

## 5. L’état git de la source est dit

La preuve a été **relue sur l’état cité** (commit ou tag, résultat de
`git status`) **au moment de rendre**, pas sur un souvenir.

Le message, la fiche ou le rapport **dit cet état** (« commit abc1234,
arbre propre »). Sinon il dit « copie de travail non commitée » : une
règle lue dans un fichier jamais commité n’est pas donnée comme publiée.

## 6. Le contrôle terrain parle l’unité de l’écran

Le contrôle est écrit **dans l’unité que l’écran affiche** (la classe de
diamètre, pas la circonférence), pas dans celle du calcul.

Il comporte **un cas qui fait jouer la règle** : un cas où la règle ne
change rien ne prouve rien.

## 7. La boîte entrante est relevée, les briefs sortants sont déposés

La boîte de briefs du projet a été **lue** (à chaque `/boucle`, étape
Observer, et avant de dire « prêt ») ; chaque brief en attente est
**traité ou daté** dans le journal (ajout seul).

Les briefs sortants **approuvés par Pascal** sont déposés dans la boîte
du destinataire.

## 8. Pour le testeur, en plus

Une assertion **exacte** : un test trop large laisse passer l’erreur
qu’il devait attraper.

Ce qui n’est pas compilé ou pas branché est dit : un vert ne prouve rien
là-dessus.

Les questions qui relèvent de Pascal (conventions, refus, périmètre)
sont **posées**, pas tranchées.

Avant de rendre : relire la liste, une ligne à la fois, puis écrire dans
le rendu « liste de contrôle passée » ou les points non cochés et
pourquoi.

------------------------------------------------------------------------

Source :
[`skills/methode/liste-de-controle.md`](https://github.com/pobsteta/methode-imperatrice/blob/main/skills/methode/liste-de-controle.md)
