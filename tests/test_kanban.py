#!/usr/bin/env python3
"""Cas de skills/kanban/kanban.py : la page du kanban, sur de petits kanbans fabriqués.

    python3 tests/test_kanban.py
"""
import contextlib
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

sys.dont_write_bytecode = True
RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE / "skills" / "kanban"))
import kanban  # noqa: E402

echecs = []
TMP = Path(tempfile.mkdtemp())


def verifier(nom, condition):
    print(("ok   " if condition else "ÉCHEC ") + nom)
    if not condition:
        echecs.append(nom)


def projet(nom, texte, **fichiers):
    racine = TMP / nom
    (racine / "pilotage").mkdir(parents=True)
    (racine / "pilotage" / "kanban.md").write_text(texte, encoding="utf-8")
    for chemin, contenu in fichiers.items():
        chemin = {"claude": "CLAUDE.md", "equipe": "pilotage/equipe.md", "reglages": "pilotage/kanban-page.json"}[chemin]
        (racine / chemin).write_text(contenu, encoding="utf-8")
    return racine


def construire(nom, texte, **fichiers):
    return kanban.construire(projet(nom, texte, **fichiers))[0]


def lancer(racine):
    sortie, erreurs = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(sortie), contextlib.redirect_stderr(erreurs):
        code = kanban.main(["--projet", str(racine), "--sortie", str(racine / "page")])
    return code, sortie.getvalue() + erreurs.getvalue()


def titres(cartes):
    return [c["t"] for c in cartes]


# Kanban vide, tel que /demarrer le pose : le modèle de carte n'est pas une carte.
gabarit = (RACINE / "skills" / "demarrer" / "gabarit-kanban.md").read_text(encoding="utf-8")
vide = projet("vide", gabarit)
code, dit = lancer(vide)
page = (vide / "page" / "index.html").read_text(encoding="utf-8")
verifier("kanban neuf : page fabriquée, 0 carte", code == 0 and "Cartes : 0 dans le fichier" in dit)
verifier("kanban neuf : la page dit quoi faire", "/imperatrice:brief" in page and '"total": 0' in page)
verifier("kanban neuf : Attend ta décision à défaut de pilote", ">Attend ta décision<" in page)
verifier("modèle hors bloc de code : pas une carte",
         construire("modele", "## Validé\n- [NNN-titre](missions/NNN-titre.md) · depuis le cycle N\n")["total"] == 0)

plein = """# Kanban de Essai
## Bac à sable
_Idées à trier._
**Un groupe**
- Une idée sans lien
## Validé
- (en attente de Pascal) [001-choix](missions/001-choix.md) · Choisir la couleur
- [002](missions/002-x.md) · depuis le cycle 1
  - Homme : dev
  - État : lancée le 2026-01-01
## Planifié
- [003-suite](missions/003-suite.md) — Titre au tiret long — dépend de : 002
  - Mission : la suite
    - détail profond
ligne de continuation
- **023** `dev` · photos rangées · [fiche](missions/023.md)
- [essais] Essais de Pascal : export
- Rien n'est pas lancée ici
## En cours
- Carte de la colonne
## En revue
- Carte en revue
## Fait
- Carte faite
## Abandonné
- Carte lâchée
## Livraisons
- cycle 1 · livraison
"""
d = construire("plein", plein, claude="d'Accompagnement. **Pascal garde les rênes, la décision.**\n")
verifier("toutes les cartes, sans les livraisons", d["total"] == 11)
verifier("pilote lu dans CLAUDE.md", d["pilote"] == "Pascal")
verifier("attend : marque d'attente et essais du pilote",
         titres(d["attend"]) == ["Choisir la couleur", "Essais de Pascal : export"])
verifier("en cours : carte marquée lancée et colonne En cours",
         titres(d["encours"]) == ["x", "Carte de la colonne"])
verifier("ensuite : le reste, avec « pas lancée »", len(d["ensuite"]) == 3 and "Rien n'est pas lancée ici" in titres(d["ensuite"]))
suite = d["ensuite"][0]
verifier("tiret long et dépendance", suite["n"] == "003" and suite["t"] == "Titre au tiret long" and suite["a"] == ["002"])
verifier("détail indenté et continuation gardés", suite["s"][-2:] == ["détail profond", "ligne de continuation"])
verifier("carte sans lien à numéro en gras", d["ensuite"][1]["n"] == "023" and "photos" in d["ensuite"][1]["t"])
verifier("lien sans titre : numéro gardé", d["encours"][0]["n"] == "002")
verifier("colonne inconnue sous son nom", [x["nom"] for x in d["autres"]] == ["En revue"])
verifier("Fait = terminées, idées avec leur groupe",
         titres(d["finies"]) == ["Carte faite"] and d["idees"][0]["g"] == "Un groupe" and len(d["abandon"]) == 1)
verifier("un seul projet : aucune mention", not any(c["p"] for c in d["ensuite"] + d["attend"]))

verifier("pilote : ligne « Pilote : » d'equipe.md",
         construire("pilote", "## Validé\n- a\n  - Homme : Ada\n", equipe="- **Pilote** : Ada\n")["pilote"] == "Ada")
verifier("« Homme : <pilote> » attend",
         titres(construire("homme", "## Planifié\n- a\n  - Homme : Ada\n", equipe="Pilote : Ada\n")["attend"]) == ["a"])

multi = """```
- [NNN-titre](missions/NNN-titre.md) · dépôt · depuis le cycle N
```
## Planifié
- [004-a](missions/004-a.md) · alpha · Première · depuis le cycle 1
- [005-b](missions/005-b.md) · beta — Deuxième
- Troisième · alpha · depuis le cycle 2
- Quatrième · beta · depuis le cycle 2
"""
d = construire("multi", multi)
verifier("plusieurs projets, lus par le champ « dépôt » du modèle",
         [c["p"] for c in d["ensuite"]] == ["alpha", "beta", "alpha", "beta"]
         and titres(d["ensuite"]) == ["Première", "Deuxième", "Troisième", "Quatrième"])
d = construire("declares", "## Planifié\n- Une chose · gamma\n", reglages=json.dumps({"url": "u", "projets": ["gamma"]}))
verifier("projets déclarés dans kanban-page.json", d["ensuite"][0]["p"] == "gamma")

d = construire("tetes", "## Planifié\n- (2026-01-02) Sujet daté\n- **017** `dev` (sonnet) · vrai titre\n")
verifier("date et agent ne sont pas le titre", titres(d["ensuite"]) == ["Sujet daté", "vrai titre"])

# Texte piégé : ni le script ni la page ne doivent le laisser vivre.
piege = projet("piege", "# Kanban de <b>x</b>\n## Validé\n- </script><img src=x onerror=alert(1)> /*DONNEES*/null\n")
code, dit = lancer(piege)
page = (piege / "page" / "index.html").read_text(encoding="utf-8")
verifier("piège : aucune balise ne sort des données",
         code == 0 and "<img src=x" not in page and page.count("</script>") == 1 and "<b>x</b>" not in page)

# Écart de compte : la fabrication s'arrête, sans page.
ecart = projet("ecart", "## Validé\n- a\n- b\n")
vraie = kanban.lire
kanban.lire = lambda texte: ([(n, c[:-1]) for n, c in vraie(texte)[0]], [])
code, dit = lancer(ecart)
kanban.lire = vraie
verifier("écart : arrêt qui le dit, aucune page",
         code == 1 and "carte perdue" in dit and not (ecart / "page").exists())
code, dit = lancer(projet("ouvert", "## Validé\n```\n- cachée\n"))
verifier("bloc de code non fermé : arrêt", code == 1 and "pas fermé" in dit)
code, dit = lancer(TMP / "absent")
verifier("kanban absent : message clair", code == 1 and "est absent" in dit)

# Lancé comme la commande le fait, par python3 -I, depuis un dépôt : page hors du dépôt.
depot = projet("depot", "## Validé\n- a\n")
r = subprocess.run([sys.executable, "-I", str(RACINE / "skills" / "kanban" / "kanban.py"), "--projet", str(depot)],
                   capture_output=True, text=True, env=dict(os.environ, XDG_CACHE_HOME=str(TMP / "cache")))
chemin = re.search(r"Page : (.+)", r.stdout)
verifier("page par défaut hors du projet, chemin complet dit",
         r.returncode == 0 and chemin is not None and chemin.group(1).startswith(str(TMP / "cache"))
         and Path(chemin.group(1)).is_file())

# Le JavaScript de la page s'exécute-t-il ? Vérifié si node est là.
if shutil.which("node"):
    script = re.search(r"<script>(.*)</script>", page, re.S).group(1)
    (TMP / "s.js").write_text(script, encoding="utf-8")
    verifier("script de la page : syntaxe valide",
             subprocess.run(["node", "--check", str(TMP / "s.js")]).returncode == 0)

for skill in ("mission", "boucle", "bilan"):
    texte = (RACINE / "skills" / skill / "SKILL.md").read_text(encoding="utf-8")
    verifier(f"/{skill} remet la page à jour", "remets la page à jour" in texte)

# --- Reprise 1 (relecture de la PR 35) ---------------------------------------------------
def essai(nom, fonction):
    """Un cas qui plante est un échec, pas la fin de la suite."""
    try:
        verifier(nom, fonction())
    except Exception as e:
        verifier(f"{nom} [{type(e).__name__}: {e}]", False)


def tout(d):
    return [c for k in ("attend", "encours", "ensuite", "finies", "idees", "abandon") for c in d[k]] + \
        [c for x in d["autres"] for c in x["cartes"]]


def cas(texte, **fichiers):
    cas.n += 1
    return construire(f"reprise{cas.n}", texte, **fichiers)


cas.n = 0


def arret(texte, attendu):
    cas.n += 1
    code, dit = lancer(projet(f"arret{cas.n}", texte))
    return code == 1 and attendu in dit


def avis(texte, ligne):
    return any(a.startswith(f"ligne {ligne} ") for a in cas(texte)["avis"])


# 1. Rien n'est ignoré en silence.
essai("colonne entièrement indentée", lambda: titres(cas("## Validé\n  - a\n  - b\n    - détail\n  - c\n")["ensuite"]) == ["a", "b", "c"])
essai("puce indentée [NNN-…] : une carte", lambda: cas("## Validé\n- a\n  - [012-x](missions/012-x.md) · b\n")["total"] == 2)
essai("```x``` sur une ligne n'ouvre pas de bloc", lambda: cas("## Validé\n```x```\n- a\n")["total"] == 1)
essai("bloc ~~~ : son contenu n'est pas une carte", lambda: cas("## Validé\n~~~\n- exemple\n~~~\n- a\n")["total"] == 1)
essai("bloc de code sous une colonne : signalé", lambda: avis("## Validé\n~~~\n- exemple\n~~~\n", 2))
essai("##Validé sans espace", lambda: cas("##Validé\n- a\n")["total"] == 1)
essai("carte numérotée avant la première colonne : arrêt", lambda: arret("- [012-x](missions/012-x.md)\n## Validé\n- a\n", "ligne 1"))
essai("puce avant la première colonne : signalée", lambda: avis("- perdue ?\n## Validé\n- a\n", 1))
essai("« Livraisons à faire » est une colonne", lambda: cas("## Livraisons à faire\n- a\n## Livraisons\n- b\n")["total"] == 1)
essai("cartes en tableau", lambda: [c["n"] for c in cas("## Validé\n| Carte | Qui |\n|---|---|\n| [012-x](missions/012-x.md) | dev |\n| Autre | dev |\n")["ensuite"]] == ["012", None])
for puce in ("•", "–", "*", "+", "1.", "2)"):
    essai(f"puce « {puce} »", lambda puce=puce: titres(cas(f"## Validé\n{puce} a\n{puce} b\n")["ensuite"]) == ["a", "b"])
essai("prose sans carte : signalée avec sa ligne", lambda: avis("## Validé\n\nUne phrase isolée.\n", 3))
essai("note en italique sur deux lignes : sans avis", lambda: cas("## Validé\n_Une note\nsur deux lignes._\n> citation\n---\n")["avis"] == [])
essai("#180 en tête de ligne reste dans la carte", lambda: cas("## Validé\n- a\n#180 suite\n")["ensuite"][0]["s"] == ["#180 suite"])


def compte_independant():
    vraie = kanban.lire
    def ampute(texte):
        colonnes, avertis = vraie(texte)
        return [(n, c[:-1]) for n, c in colonnes], avertis
    kanban.lire = ampute
    try:
        return arret("## Validé\n- a\n- b\n", "ligne 3")
    finally:
        kanban.lire = vraie


essai("carte perdue à la lecture : arrêt avec son numéro", compte_independant)

# 2 et 4. Accord avant la mise en ligne, adresse versionnée.
for skill in ("kanban", "mission", "boucle", "bilan"):
    texte = " ".join((RACINE / "skills" / skill / "SKILL.md").read_text(encoding="utf-8").split())
    essai(f"/{skill} : la condition est une url dans kanban-page.json", lambda: "kanban-page.json` contient une `url`" in texte)
skill = " ".join((RACINE / "skills" / "kanban" / "SKILL.md").read_text(encoding="utf-8").split())
essai("écrire l'url garde les autres champs", lambda: "garde les autres champs" in skill and "projets" in skill)
essai("adresse versionnée, par PR, lisible si dépôt public",
      lambda: "Versionne" in skill and "PR" in skill and "dépôt est public" in skill)

# 3. Ce qui attend le pilote.
EQ = "Pilote : Pascal\n"
for tete in ("Pascal : ouvrir l'issue", "**Pascal** : ouvrir", "Pascal, essai de la release", "Orchestrateur puis Pascal, release",
             "x · en attente de validation de Pascal", "x · en attente de l'accord de Pascal",
             "x\n  - en attente de l'accord de Pascal", "x\n  - En attente de Pascal"):
    essai(f"attend : {tete!r}", lambda tete=tete: len(cas(f"## Planifié\n- {tete}\n", equipe=EQ)["attend"]) == 1)
for tete in ("x · demandé par Pascal", "x · validée par Pascal le 2026-01-01", "x\n  - demandé par Pascal"):
    essai(f"n'attend pas : {tete!r}", lambda tete=tete: cas(f"## Planifié\n- {tete}\n", equipe=EQ)["attend"] == [])
essai("lancée avec « Homme : Pascal » : en cours",
      lambda: len(cas("## Validé\n- x · lancée\n  - Homme : Pascal\n", equipe=EQ)["encours"]) == 1)
essai("pilote inconnu : « en attente de Marie » compte et se lit", lambda: (lambda d: len(d["attend"]) == 1
      and "en attente de Marie" in d["attend"][0]["d"])(cas("## Validé\n- (en attente de Marie) x\n")))

# 5. Aspect du modèle.
ASPECT = """## Validé
- (en attente de Pascal) (2026-12-29) choix · 4 $ au plus
- (en attente de Pascal) essai · depuis le cycle 3
## Terminé
- [010-c](missions/010-c.md) · carte · fusionnée le 2026-12-20 · 1,5 $
"""
d5 = cas(ASPECT, equipe=EQ)
essai("plafond, depuis, fin et coût lus", lambda: (d5["attend"][0]["max"], d5["attend"][0]["le"], d5["attend"][1]["cycle"],
      d5["finies"][0]["le"], d5["finies"][0]["cout"]) == ("4", "29/12/2026", "3", "20/12/2026", "1,5"))
essai("heure de Paris", lambda: d5["vu"].endswith("heure de Paris"))

BOUCHON = """const els = {};
const el = () => ({innerHTML: '', textContent: '', value: '', hidden: false, h: {}, addEventListener(n, f) { this.h[n] = f; },
  insertAdjacentHTML(_, x) { this.innerHTML += x; },
  querySelectorAll: () => [], classList: {toggle() {}, contains: () => false}, style: {}, setAttribute() {}, removeAttribute() {}});
globalThis.ResizeObserver = class { observe() {} disconnect() {} };
globalThis.document = {title: 't', getElementById: i => els[i] || (els[i] = el())};
globalThis.localStorage = {getItem: () => null, setItem: () => {}};
"""


def afficher(donnees, mot=""):
    """Exécute le script de la page avec un document factice et rend ce qu'il a écrit."""
    script = re.search(r"<script>(.*)</script>", kanban.page(donnees, "x"), re.S).group(1)
    fin = (f"\nels.mot.value = {json.dumps(mot)}; if (els.mot.value) els.filtres.h.input();\n"
           "console.log(JSON.stringify(Object.fromEntries(Object.entries(els).map(([k, v]) => [k, v.innerHTML]))));\n")
    (TMP / "a.js").write_text(BOUCHON + script + fin, encoding="utf-8")
    return json.loads(subprocess.run(["node", str(TMP / "a.js")], capture_output=True, text=True, check=True).stdout)


if shutil.which("node"):
    essai("page : Plafond 4 $ et Depuis le", lambda: (lambda h: "Plafond 4 $" in h and "Depuis le 29/12/2026" in h
          and "Depuis le cycle 3" in h)(afficher(d5)["attend"]))
    essai("page : colonnes Fin et Coût", lambda: (lambda h: ">Fin<" in h and ">Coût<" in h and "20/12/2026" in h
          and "1,5 $" in h)(afficher(d5)["finies"]))
    essai("page : sans Fin ni Coût quand le kanban ne les donne pas",
          lambda: ">Fin<" not in afficher(cas("## Terminé\n- a\n"))["finies"])
    essai("page : colonne vide sans filtre", lambda: "Rien pour l’instant." in afficher(d5)["encours"])
    essai("page : colonne vide avec filtre", lambda: "Rien ici avec ce filtre." in afficher(d5, "zzz")["encours"])
essai("Terminées ouverte", lambda: '<details id="d-finies" open>' in kanban.page(d5, "x"))

# 7 à 10. Titre, en cours, dépendances, colonnes.
essai("« (À ficher) » n'est pas un titre", lambda: titres(cas("## Validé\n- **009** (À ficher) · Le vrai titre\n")["ensuite"]) == ["Le vrai titre"])
essai("sans texte utile : nom de la fiche",
      lambda: titres(cas("## Validé\n- **009** (À ficher) · [fiche](missions/009-ranger-photos.md)\n")["ensuite"]) != ["(À ficher)"]
      and "ranger photos" in titres(cas("## Validé\n- **009** (À ficher) [fiche](missions/009-ranger-photos.md)\n")["ensuite"])[0])
for tete in ("x · dépend de : 380, en cours", "x · lancée dès que la 381 est fusionnée"):
    essai(f"pas en cours : {tete!r}", lambda tete=tete: cas(f"## Validé\n- {tete}\n")["encours"] == [])
essai("« Homme : … ; lancé le » : en cours",
      lambda: len(cas("## Validé\n- x\n  - Homme : dev ; lancé le 2026-11-21\n")["encours"]) == 1)
essai("dépend de : 012 ; 013", lambda: cas("## Validé\n- x · dépend de : 012 ; 013\n")["ensuite"][0]["a"] == ["012", "013"])
essai("« 012 (PR 345) » ne prend pas 345", lambda: cas("## Validé\n- x · dépend de : 012 (PR 345)\n")["ensuite"][0]["a"] == ["012"])
for colonne, bloc in (("Validés", "ensuite"), ("Terminé (3)", "finies"), ("**Planifié**", "ensuite")):
    essai(f"colonne {colonne!r}", lambda colonne=colonne, bloc=bloc: len(cas(f"## {colonne}\n- a\n")[bloc]) == 1)

essai("« en attente de … » n'est pas un titre",
      lambda: titres(cas("## Validé\n- [125-poser-le-serveur](missions/125-poser-le-serveur.md) · en attente de Pascal\n", equipe=EQ)["attend"]) == ["poser le serveur"])
essai("date de tête : dite une seule fois dans Attend", lambda: (lambda c: (c["le"], c["d"]) == ("26/12/2026", ""))(
      cas("## Validé\n- (en attente de Pascal) (2026-12-26) sujet\n", equipe=EQ)["attend"][0]))

essai("plusieurs projets : date et montant ne sont pas répétés", lambda: (lambda c: (c["t"], c["le"], c["d"], c["max"])
      == ("Choisir", "29/12/2026", "", "4"))(cas("## Validé\n- (en attente de Pascal) x-web · (2026-12-29) Choisir · 4 $ au plus\n",
      equipe=EQ, reglages=json.dumps({"projets": ["x-web"]}))["attend"][0]))

# 11 et 12.
essai("titre contenant le repère des données", lambda: (lambda h: "<h1>Kanban /*DONNEES*/null __ATTEND__</h1>" in h
      and h.count('"total"') == 1)(kanban.page(d5, "/*DONNEES*/null __ATTEND__")))
essai("la release attend la CI, qui lance les tests", lambda: (lambda w:
      "tests/test_kanban.py" in (w / "ci.yml").read_text(encoding="utf-8")
      and "workflows: [ CI, Site ]" in (w / "release.yml").read_text(encoding="utf-8"))(RACINE / ".github" / "workflows"))

# --- Reprise 2 ----------------------------------------------------------------------------
for titre in ("Livraisons :", "Livraisons ##", "Livraisons (3) :"):
    essai(f"A : « ## {titre} » n'arrête pas", lambda titre=titre: cas(f"## Validé\n- a\n## {titre}\n- [012-x](missions/012-x.md)\n")["total"] == 1)


def deps(texte):
    return cas(f"## Validé\n- x · {texte}\n")["ensuite"][0]


for texte, attendu in (("dépend de la 380 et de la 381", ["380", "381"]), ("dépend de : 380 fusionnée, 381", ["380", "381"]),
                       ("dépend de : nemeton 376", ["376"]), ("dépend de : #345, 012", ["012"]),
                       ("dépend de : 012 (PR 345)", ["012"]), ("dépend de : 012 fusionnée le 2026-12-20, PR #345", ["012"])):
    essai(f"B : {texte!r}", lambda texte=texte, attendu=attendu: deps(texte)["a"] == attendu)
essai("B : sans numéro lisible, le texte brut", lambda: (lambda c: c["a"] == [] and c["brut"] == "dépend de la carte des sols")(
      deps("dépend de la carte des sols")))
if shutil.which("node"):
    essai("B : la page ne dit pas « Peut partir » sans numéro lisible", lambda: (lambda h: "dépend de la carte" in h and "Peut partir" not in h)(
          afficher(cas("## Validé\n- x · dépend de la carte des sols · dépend de : 001\n## Terminé\n- [001-a](missions/001-a.md)\n"))["ensuite"]))

for tete in ("Deux · Pascal, 2026-12-20", "x · n'est plus en attente de Pascal", "x · était en attente de Pascal, tranché le 2026-12-01",
             "Pascal : a validé le 2026-12-01", "Idée de Luc et Pascal, à creuser"):
    essai(f"C : n'attend pas {tete!r}", lambda tete=tete: cas(f"## Validé\n- {tete}\n", equipe=EQ)["attend"] == [])

D = "## Validé\n- a\n  | Carte | Qui |\n  |---|---|\n  | [012-x](missions/012-x.md) | dev |\n  - après\n"
essai("D : tableau indenté et sous-puce restent le détail",
      lambda: (lambda d: d["total"] == 1 and "après" in d["ensuite"][0]["s"] and any("012-x" in x or "| x |" in x for x in d["ensuite"][0]["s"]))(cas(D)))
for ligne in ("> citation", "*mot* suite"):
    essai(f"E : {ligne!r} gardée ou signalée", lambda ligne=ligne: (lambda d: any(ligne in x for x in d["ensuite"][0]["s"]) or d["avis"])(
          cas(f"## Validé\n- a\n{ligne}\n")))
essai("F : un avis par paragraphe", lambda: len(cas("## Validé\n\nune\ndeux\ntrois\n\nquatre\n")["avis"]) == 2)


# Trois cartes visibles dans « Attend », « En cours » et « Ensuite », le reste par ascenseur
# (mission 407). La page est jouée dans Chrome, quand il est là.
SONDE = """(async () => {
  const q = i => document.getElementById(i), pause = () => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(() => setTimeout(r, 150))));
  const vu = () => Object.fromEntries(['attend', 'encours', 'ensuite', 'idees'].map(id => {
    const b = q(id), a = [...b.querySelectorAll('article')], r = b.getBoundingClientRect();
    return [id, {total: q('n-' + id).textContent, entieres: a.filter(x => { const c = x.getBoundingClientRect(); return c.top >= r.top - 1 && c.bottom <= r.bottom + 1; }).length,
      defile: b.scrollHeight > b.clientHeight + 1, haut: b.scrollTop, clavier: b.getAttribute('tabindex'), role: b.getAttribute('role'), nom: b.getAttribute('aria-labelledby'),
      barre: getComputedStyle(b).overflowY}];
  }));
  const r = {depart: vu()};
  const d = q('ensuite').querySelector('details'); if (d) d.open = true; await pause(); r.detail = vu();
  q('ensuite').scrollTop = 200; q('mot').value = 'carte'; q('mot').dispatchEvent(new Event('input', {bubbles: true})); await pause(); r.filtre = vu();
  q('mot').value = 'introuvable'; q('mot').dispatchEvent(new Event('input', {bubbles: true})); await pause(); r.rien = vu();
  return r;
})()"""
# Chrome est piloté en temps réel : sans images dessinées, la hauteur ne suivrait pas.
PILOTE = r"""
const {spawn} = require('child_process'), fs = require('fs');
const [chrome, profil, url, largeur, sonde] = process.argv.slice(2);
const dodo = t => new Promise(r => setTimeout(r, t));
const c = spawn(chrome, ['--headless=new', '--disable-gpu', '--no-sandbox', '--remote-debugging-port=0', '--user-data-dir=' + profil, 'about:blank'], {stdio: 'ignore'});
(async () => {
  let port;
  for (let i = 0; i < 200 && !port; i++) { await dodo(100); try { port = fs.readFileSync(profil + '/DevToolsActivePort', 'utf8').split('\n')[0]; } catch {} }
  const cible = (await (await fetch('http://127.0.0.1:' + port + '/json/list')).json()).find(x => x.type === 'page');
  const ws = new WebSocket(cible.webSocketDebuggerUrl);
  await new Promise(r => ws.onopen = r);
  let n = 0; const attente = {};
  ws.onmessage = m => { const d = JSON.parse(m.data); if (d.method === 'Page.loadEventFired' && attente.charge) attente.charge(); if (attente[d.id]) attente[d.id](d.result); };
  const dire = (method, params) => new Promise(r => { attente[++n] = r; ws.send(JSON.stringify({id: n, method, params})); });
  await dire('Emulation.setDeviceMetricsOverride', {width: +largeur, height: 900, deviceScaleFactor: 1, mobile: +largeur < 620});
  await dire('Page.enable', {});
  const charge = new Promise(r => attente.charge = r);
  await dire('Page.navigate', {url});
  await charge;
  const r = await dire('Runtime.evaluate', {expression: sonde, awaitPromise: true, returnByValue: true});
  console.log(JSON.stringify(r.result.value));
})().finally(() => c.kill());
"""
chrome = shutil.which("google-chrome") or shutil.which("chromium")


def jouer(nombre, largeur, texte=None, sonde=SONDE):
    if texte is None:
        detail = "\n  Une précision assez longue pour tenir sur plusieurs lignes de la carte." * 3
        cartes = lambda debut, suite: "".join(f"- [{debut + i:03d}] carte {i} {suite}{detail}\n" for i in range(nombre))
        texte = ("# Kanban\n\n## Validé\n" + cartes(100, "en attente de décision") + cartes(200, "(lancée)") + cartes(300, "à faire")
                 + "\n## Bac à sable\n" + cartes(400, "idée"))
    racine = projet(f"defile-{nombre}-{largeur}", texte)
    lancer(racine)
    page = racine / "page" / "index.html"
    html = re.sub(r'<link rel="stylesheet"[^>]*>', "", page.read_text(encoding="utf-8"))
    page.write_text(html, encoding="utf-8")
    (racine / "pilote.js").write_text(PILOTE, encoding="utf-8")
    fait = subprocess.run(["node", str(racine / "pilote.js"), chrome, str(racine / "profil"), page.as_uri(), str(largeur), sonde],
                          capture_output=True, text=True, timeout=120)
    return json.loads(fait.stdout) if fait.returncode == 0 and fait.stdout.startswith(("{", "[")) else None


if not chrome or not shutil.which("node"):
    print("sauté : Chrome ou node absent, l'ascenseur des colonnes n'est pas joué")
else:
    for largeur in (1280, 800, 390):
        for nombre in (0, 3, 4, 20):
            r = jouer(nombre, largeur)
            nom = f"{nombre} cartes, {largeur} px"
            verifier(f"{nom} : la page a répondu", r is not None)
            if r is None:
                continue
            for etape in ("depart", "detail", "filtre"):
                for col in ("attend", "encours", "ensuite"):
                    c = r[etape][col]
                    if nombre > 3:
                        bon = (c["entieres"] == 3 and c["defile"] and c["clavier"] == "0" and c["role"] == "region"
                               and c["nom"] and c["barre"] == "auto" and c["total"] == str(nombre))
                    else:
                        bon = not c["defile"] and c["clavier"] is None and c["role"] is None and c["total"] == str(nombre)
                    verifier(f"{nom}, {etape}, {col} : trois cartes au plus", bool(bon))
            verifier(f"{nom} : un filtre remonte en haut", r["filtre"]["ensuite"]["haut"] == 0)
            verifier(f"{nom} : filtre sans résultat, pas d'ascenseur",
                     not r["rien"]["ensuite"]["defile"] and r["rien"]["ensuite"]["clavier"] is None)
            verifier(f"{nom} : les idées ne changent pas",
                     not r["depart"]["idees"]["defile"] and r["depart"]["idees"]["clavier"] is None)

SONDE_BILAN = r"""['attend', 'encours'].map(id => { const a = document.querySelector('#' + id + ' > article');
  return {mot: a.querySelector('.num.mot')?.textContent || '', titre: a.querySelector('h3').textContent,
    question: a.querySelector('h3 + p')?.textContent || '', cadre: getComputedStyle(a).borderLeftWidth,
    rouge: a.querySelector('.num.mot') ? getComputedStyle(a.querySelector('.num.mot')).color : '',
    habits: !!a.querySelector('.proj, .groupe')}; })"""
if chrome and shutil.which("node"):
    texte = ("# Kanban\n\n## Validé\n### À décider par Marie\n- [101] autre\n- Bilan du 2026-12-20 · Question une ?\n"
             "## En cours\n- [201] autre (lancée)\n- Bilan du 2026-12-20 · Question deux ?\n")
    for largeur in (1280, 390):
        r = jouer("bilan", largeur, texte, SONDE_BILAN)
        nom = f"carte du bilan en préparation, {largeur} px"
        verifier(f"{nom} : la page a répondu", r is not None)
        if r is None:
            continue
        for c, q, cadre in zip(r, ("Question une ?", "Question deux ?"), ("3px", "0px")):
            verifier(f"{nom}, {q} : en tête, grand mot rouge, date, question",
                     c["mot"] == "Bilan" and c["titre"].startswith("Bilan du 20 décembre") and c["question"] == q
                     and c["rouge"] == "rgb(209, 0, 32)" and c["cadre"] == cadre and not c["habits"])

# --- le bilan (mission 409) ---
def bk(faites, livr=("2026-12-20",), encours="", regle="50 missions", nom=[0], cartes=None):
    nom[0] += 1
    if cartes is None:
        cartes = [f"- [{500 + i}-m](missions/{500 + i}-m.md) · m{i} · terminée le 2026-12-21" for i in range(faites)]
    t = "# Kanban de Essai\n## En cours\n" + encours + "\n## Terminé\n" + "\n".join(cartes) + "\n"
    if livr is not None:
        t += "## Livraisons\n" + "".join(f"- bilan du {d} · texte {i} <img src=x> · pour Marie\n" for i, d in enumerate(livr))
    f = {"equipe": f"- **Bilan au plus tard tous les :** {regle}\n"} if regle else {}
    return construire(f"bilan{nom[0]}", t, **f)


def etat(d):
    return d["bilan"]["n"], d["bilan"]["etat"]


for n, attendu in ((0, ""), (39, ""), (40, "prevoir"), (49, "prevoir"), (50, "retard"), (108, "retard")):
    verifier(f"bilan : {n} missions depuis", etat(bk(n)) == (n, attendu))
d = bk(32)
verifier("bilan : la ligne", d["bilan"]["ligne"] ==
         "Dernier bilan : 20 décembre · 32 missions depuis · Prochain à 50 missions au plus tard")
verifier("bilan : à prévoir, dit", bk(40)["bilan"]["ligne"].endswith("Bilan à prévoir"))
verifier("bilan : en retard, dit", bk(50)["bilan"]["ligne"].endswith("Bilan en retard : il était dû à 50"))
verifier("bilan : la carte de la page", bk(39)["bilan"]["carte"] is None and bk(40)["bilan"]["carte"] == "ensuite"
         and bk(50)["bilan"]["carte"] == "attend")
d = bk(3, livr=())
verifier("bilan : aucun inscrit", etat(d) == (3, "") and d["bilan"]["ligne"].startswith("Aucun bilan inscrit · 3 missions"))
verifier("bilan : kanban sans rubrique Livraisons", etat(bk(41, livr=None)) == (41, "prevoir"))
d = bk(1, livr=("2026-12-20", "2026-12-20"))
verifier("bilan : deux le même jour, une entrée, deux paragraphes",
         len(d["bilan"]["faits"]) == 1 and len(d["bilan"]["faits"][0]["s"]) == 2)
verifier("bilan : une ligne bilan n'est pas une mission", d["total"] == 1)
for rubrique in ("", "en attente de Marie"):
    d = bk(50, encours=f"- Bilan du 2026-12-30 · quelle cause ? {rubrique}")
    verifier("bilan en préparation : une seule carte " + rubrique, d["bilan"]["carte"] is None
             and d["bilan"]["n"] == 50 and sum(c.get("bilan", False) for c in d["encours"] + d["attend"]) == 1)
d = bk(50, encours="- Bilan du 2026-12-20 · Question 1 sur 4 : quoi d'abord ?")
verifier("bilan en préparation : la date en titre, la question dessous",
         [(c["t"].startswith("Bilan du 20 décembre"), c["d"]) for c in d["encours"]] == [(True, "Question 1 sur 4 : quoi d'abord ?")])
verifier("bilan : sans règle, 50 par défaut, dit", "50 missions au plus tard (par défaut)" in bk(1, regle="")["bilan"]["ligne"])
cycles = "## Terminé\n## Livraisons\n- cycle 1 · a\n- bilan du 2026-12-20 · b\n" + "".join(f"- cycle {i} · c\n" for i in range(2, 7))
d = construire("cycles", cycles, equipe="- **Bilan au plus tard tous les :** 5 cycles\n")
verifier("bilan : ancienne règle en cycles", etat(d) == (5, "retard") and "5 cycles depuis" in d["bilan"]["ligne"])
formes = ["faite le 2026-12-22", "installée le 22/12/2026 à 01 h", "terminée le 22 décembre 2026", "close le 2026-12-22"]
verifier("bilan : autres formes de date", bk(0, cartes=[f"- m{i} · {f}" for i, f in enumerate(formes)])["bilan"]["n"] == 4)
jours = ["- a · terminée le 2026-12-22", "- sans date", "- c · terminée le 2026-12-21", "- jour même · terminée le 2026-12-20",
         "- sans date avant", "- d · terminée le 2026-12-19"]
d = bk(0, cartes=jours)
verifier("bilan : sans date rangée par sa place, jour du bilan compté avec lui", etat(d)[0] == 3 and not d["bilan"]["moins"])
bas = ["- sans date", "- encore sans date"]
d = bk(0, cartes=["- a · terminée le 2026-12-20", *bas])
verifier("bilan : sans date en bas, sous une carte du jour du bilan ou d'avant, comptée avant",
         "0 mission depuis" in d["bilan"]["ligne"] and "au " not in d["bilan"]["ligne"].split("depuis")[0])
d = bk(0, cartes=["- a · terminée le 2026-12-22", *bas], regle="2 missions")
verifier("bilan : sans date en bas, sous une carte postérieure au bilan, impossible à juger", etat(d)[1] == "verifier")
d = bk(0, cartes=["- a · terminée le 2026-12-19", "- z · terminée le 2026-12-20", "- sans date"], regle="2 missions")
verifier("bilan : sans date en bas d'une liste rangée à l'envers, pas comptée avant", "au plus 1 mission depuis" in d["bilan"]["ligne"])
d = bk(0, cartes=["- a · terminée le 2026-12-22", "- sans date", "- d · terminée le 2026-12-19"])
verifier("bilan : date douteuse, au moins N", "au moins 1 mission depuis" in d["bilan"]["ligne"])
d = bk(0, cartes=["- [503-c](x) · terminée le 2026-12-22", "- [501-a](x) · terminée le 2026-12-21",
                  "- [500-z](x) · terminée le 2026-12-19"])
verifier("bilan : numéro sans carte, au moins N", "au moins 2 missions depuis ·" in d["bilan"]["ligne"] and "sans carte" not in d["bilan"]["ligne"])
t = ("## Terminé\n- [301-c](x) · terminée le 2026-12-20\n- [300-b](x) · terminée le 2026-12-20\n"
     "- [298-a](x) · terminée le 2026-12-20\n## Livraisons\n- bilan du 2026-12-20 (missions 280 à 298) · a\n")
d = construire("couvert", t)
verifier("bilan : le jour même, au-delà des numéros couverts, comptée après", etat(d)[0] == 2
         and d["bilan"]["moins"])
html_bilan = projet("bilanhtml", "## Terminé\n## Livraisons\n- bilan du 2026-12-20 · </script><img src=x>\n")
lancer(html_bilan)
page = (html_bilan / "page" / "index.html").read_text(encoding="utf-8")
verifier("bilan : HTML du texte neutralisé", "<img src=x" not in page and "u003cimg src=x" in page)
verifier("bilan : la ligne ne dépend pas du filtre projet, la carte bilan le traverse",
         'id="bilan"' in page and "c.bilan ||" in page)
code, dit = lancer(projet("biland", "## Terminé\n- a · terminée le 2026-12-22\n"))
verifier("bilan : la commande le dit", "Bilan : Aucun bilan inscrit · 1 mission depuis" in dit)


# --- reprise 1 : jamais calme à tort ---
vieux = [f"- [{600 + i}-m](missions/{600 + i}-m.md) · m{i} · depuis le cycle 3" for i in range(60)]
b = bk(0, cartes=vieux)["bilan"]
verifier("sans date après un bilan : impossible à juger, carte à vérifier", b["etat"] == "verifier" and b["carte"] == "ensuite"
         and "Échéance du bilan impossible à juger : 60 missions terminées sans date" in b["ligne"]
         and "0 mission " not in b["ligne"] and not b["bloque"])
verifier("sans date sous la limite : jamais 0 mission", "au plus 3 missions depuis" in bk(0, cartes=vieux[:3])["bilan"]["ligne"])
b = bk(50, livr=())["bilan"]
verifier("aucun bilan à la limite : premier bilan à faire, sans bloquer", b["carte"] == "attend" and not b["bloque"]
         and b["ligne"].startswith("Aucun bilan inscrit, 50 missions terminées : premier bilan à faire"))
verifier("bilan inscrit et limite sûre : bloque", bk(50)["bilan"]["bloque"])


def lu(ligne, n=1, carte=""):
    t = "## En cours\n" + carte + "\n## Terminé\n" + "".join(f"- m{i} · terminée le 2026-12-22\n" for i in range(n))
    nom = f"lu{len(os.listdir(TMP))}"
    return construire(nom, t + "## Livraisons\n" + ligne + "\n")


for forme in ("- bilan du 20 décembre 2026 · a", "- bilan n° 2 du 2026-12-20 · a", "- [bilan du 2026-12-20](b.md) · a",
              "- **Bilan** du [20/12/2026](b.md)", "bilan du 2026-12-20 · sans puce"):
    b = lu(forme)["bilan"]
    verifier("ligne de bilan lue : " + forme, [f["iso"] for f in b["faits"]] == ["2026-12-20"])
for forme in ("- bilan de décembre · a", "- bilan du 2026-13-45 · a"):
    d = lu(forme, 50)
    b = d["bilan"]
    verifier("ligne de bilan non lue, dite : " + forme, "non lue" in b["ligne"] and "Aucun bilan" not in b["ligne"]
             and not b["bloque"] and any("bilan" in a for a in d["avis"]))
b = lu("- bilan du 2026-12-01 · a\n- bilan d'hier · b", 50)["bilan"]
verifier("non lue après la dernière lue : ne bloque pas", b["etat"] == "verifier" and not b["bloque"] and "non lue" in b["ligne"])
for titre in ("Bilan n° 2 du 2026-12-30", "Bilan du 30 décembre 2026", "[Bilan du 2026-12-30](b.md)"):
    verifier("carte en préparation : " + titre, lu("", 50, "- " + titre + " · question")["bilan"]["carte"] is None)
for texte, attendu in (("terminée le 2026-12-22 ; installée le 2026-12-25", "2026-12-22"),
                       ("fusionnée le 2026-12-01, reprise, terminée le 2026-12-22", "2026-12-22"),
                       ("fusionnée le 2026-12-01 puis livrée le 2026-12-23", "2026-12-23")):
    verifier("deux dates : " + texte, kanban.date_fin(texte)[0] == attendu)
d = construire("impossible", "## Terminé\n- a · terminée le 2026-13-45\n")
verifier("date impossible : ignorée et dite", d["finies"][0]["iso"] is None and "date impossible" in d["bilan"]["ligne"]
         and any("2026-13-45" in a for a in d["avis"]))
verifier("un nom de version n'est pas une date",
         kanban.date_fin("terminée : voir 120-release-2026-11-55.md, release-2026-11-05") == (None, []))
lancer(projet("lien", "## Terminé\n- a\n## Livraisons\n- bilan du 2026-12-20\n"))
page = (TMP / "lien" / "page" / "index.html").read_text(encoding="utf-8")
verifier("page : grand mot Bilan, lien vers le dernier bilan", "num mot" in page and 'href="#dernier-bilan"' in page)


shutil.rmtree(TMP, ignore_errors=True)
print(f"{len(echecs)} échec(s)")
sys.exit(1 if echecs else 0)
