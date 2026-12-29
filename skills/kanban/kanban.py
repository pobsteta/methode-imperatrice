#!/usr/bin/env python3
"""Page du kanban, tirée de pilotage/kanban.md (seule source : la page ne fait qu'afficher).

usage : python3 -I kanban.py [--projet DOSSIER] [--sortie DOSSIER]

Écrit index.html (gabarit.html et les cartes), hors du dépôt par défaut, et dit combien de
cartes elle a lues. Aucune carte ne disparaît : un écart avec le fichier arrête la fabrication.
Bibliothèque standard de Python seulement.
"""
import argparse
import hashlib
import html
import json
import os
import re
import subprocess
import sys
from datetime import datetime
from pathlib import Path

ICI = Path(__file__).resolve().parent
PUCE = re.compile(r"(?:[-*+]|\d{1,2}[.)])[ \t]+")
SEPARATEUR = re.compile(r" (?:·|—) ")
META = re.compile(r"(lancée?s?|en cours|fusionnée|terminée|validée|brief validé|depuis |dépend de|après |dès |avant |"
                  r"échéance|PR |versée|journal |état|#\d|v?20\d\d|\d+(,\d+)? \$)", re.I)
# Colonnes connues, sous leurs différents noms. Toute autre colonne est montrée sous le sien.
COLONNES = {"bac à sable": "idees", "idées": "idees", "validé": "valide", "planifié": "planifie",
            "en cours": "encours", "terminé": "finies", "terminées": "finies", "fait": "finies",
            "abandonné": "abandon", "abandonnées": "abandon"}
HORS_CARTES = ("livraisons",)


class Erreur(Exception):
    pass


def lignes_utiles(texte):
    """Les lignes hors blocs de code et hors commentaires HTML. Un bloc non fermé arrête tout."""
    bloc = commentaire = False
    for ligne in texte.split("\n"):
        nue = ligne.strip()
        if commentaire:
            commentaire = "-->" not in nue
        elif nue.startswith("```"):
            bloc = not bloc
        elif bloc:
            continue
        elif nue.startswith("<!--"):
            commentaire = "-->" not in nue
        else:
            yield ligne.rstrip()
    if bloc or commentaire:
        raise Erreur("kanban.md : un bloc de code ou un commentaire n'est pas fermé ; des cartes seraient cachées.")


def modele(corps):
    """La carte d'exemple du gabarit (« NNN-titre ») n'en est pas une."""
    return re.match(r"\**\[?NNN-titre\b", corps) is not None


def compter(texte):
    """Compte des cartes du fichier, fait à part de la lecture, pour la contrôler."""
    total, colonne, ouverte = 0, None, False
    for ligne in lignes_utiles(texte):
        if ligne.startswith("## "):
            colonne, ouverte = ligne[3:].strip(), False
        elif ligne.startswith("#") or re.fullmatch(r"\*\*[^*]+\*\*", ligne):
            ouverte = False
        elif colonne and not colonne.lower().startswith(HORS_CARTES):
            puce = PUCE.match(ligne.lstrip())
            if puce and (not ligne[0].isspace() or not ouverte):
                ouverte = True
                total += not modele(ligne.lstrip()[puce.end():])
    return total


def lire(texte):
    """[(colonne, [(tête, suite, groupe)])] ; les lignes indentées complètent la carte au-dessus."""
    colonnes, cartes, groupe, carte = [], None, "", None
    for ligne in lignes_utiles(texte):
        nue = ligne.strip()
        if ligne.startswith("## "):
            nom, groupe, carte = ligne[3:].strip(), "", None
            cartes = None if nom.lower().startswith(HORS_CARTES) else []
            if cartes is not None:
                colonnes.append((nom, cartes))
        elif ligne.startswith("#") or re.fullmatch(r"\*\*[^*]+\*\*", ligne):
            groupe, carte = nue.strip("#* "), None
        elif cartes is None or not nue:
            continue
        elif PUCE.match(nue) and (not ligne[0].isspace() or carte is None):
            corps = nue[PUCE.match(nue).end():]
            carte = [corps, [], groupe]
            if not modele(corps):
                cartes.append(carte)
        elif carte and (ligne[0].isspace() or not nue.startswith("_")):
            carte[1].append(nue)
    return colonnes


def sans_markdown(t):
    t = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", t)
    return re.sub(r"\*\*|`", "", t).strip()


def pilote(racine):
    """Le nom du pilote, lu dans le projet ; None s'il n'y est pas."""
    motifs = [("pilotage/equipe.md", r"^[-* ]*\**Pilote\**\s*:\**\s*(.+)$"),
              ("CLAUDE.md", r"^[-* ]*\**Pilote\**\s*:\**\s*(.+)$"),
              ("CLAUDE.md", r"\*\*([^*\n]+?) garde les rênes"),
              ("pilotage/equipe.md", r"\*\*Validée? par\s*:\*\*\s*(.+)$")]
    for fichier, motif in motifs:
        chemin = racine / fichier
        if not chemin.is_file():
            continue
        m = re.search(motif, chemin.read_text(encoding="utf-8", errors="replace"), re.M)
        if m:
            nom = re.split(r"[,(;·—.]| le \d", sans_markdown(m.group(1)))[0].strip(" _")
            if re.fullmatch(r"[A-ZÀ-Ý][\w' -]{1,30}", nom) and nom != "NOM":
                return nom
    return None


def classer(colonne, tete, suite, groupe, nom):
    """Bloc de la page où va une carte."""
    bloc = COLONNES.get(colonne.lower(), "autre")
    if bloc not in ("valide", "planifie"):
        return bloc
    qui = r"(?:" + re.escape(nom) + r"|" if nom else r"(?:"
    qui += r"ta décision|une décision|la décision|décision|essai|l'essai|un essai|ton essai)"
    attente = (r"\b(en attente (de|d')\s*" + qui + r"|attend " + qui + r"|à décider|à essayer|à trancher par"
               + (r"|reste à " + re.escape(nom) if nom else "") + r")"
               + (r"|^(?:\[[^\]]*\]\s*)?\**Essais de " + re.escape(nom) if nom else ""))
    homme = r"(?im)^[-*+ ]*Homme\s*:\s*\**(à décider" + (r"|" + re.escape(nom) + r"\b" if nom else "") + r")"
    etats = [x for x in suite if re.match(r"(?i)[-*+ ]*\**(état|statut|lancée?)\b", x)]
    if (re.search(attente, "\n".join([tete, *etats]), re.I) or re.match(r"(?i)à (décider|essayer)\b", groupe)
            or re.search(homme, "\n".join(suite))):
        return "attend"
    lancee = r"(?i)(?:^|· |— |\(|, |: )\**(lancée?s?|en cours)\b"
    if re.search(lancee, tete) or any(re.search(lancee, x) for x in etats):
        return "encours"
    return "ensuite"


def carte(tete, suite, groupe):
    """Une puce du kanban : numéro, titre, champs, détail, dépendances, fiche."""
    corps = re.sub(r"^\(en attente de [^)]*\)\s*", "", tete)
    numero = slug = fiche = None
    lien = re.match(r"\**\[([^\]]*)\](?:\(([^)]*)\))?\**\s*", corps)
    if lien:
        m = re.fullmatch(r"(\d{3}\w*)(?:-(.*))?", lien.group(1))
        numero, slug = (m.group(1), m.group(2)) if m else (None, None)
        if m:
            fiche, corps = lien.group(2), corps[lien.end():]
        elif lien.group(2) is None:  # « [étiquette] texte » : l'étiquette n'est pas le titre
            corps = corps[lien.end():]
    else:
        m = re.match(r"\**(\d{3}(?:bis|ter)?)\**(?: ?:)? ", corps)
        if m:
            numero, corps = m.group(1), corps[m.end():]
    if not fiche:
        m = re.search(r"\]\((missions/[^)\s]+)\)", tete)
        fiche = m.group(1) if m else None
    role = re.match(r"`[\w-]+`(?: \([^)]*\))?\s*(?:·|—)\s*", corps)  # « `dev` · titre » : l'agent n'est pas le titre
    if role:
        corps = corps[role.end():]
    date = re.match(r"\((\d{4}-\d\d-\d\d)\)\s*", corps)  # la date n'est pas le titre
    if date:
        corps = corps[date.end():]
    champs = [c for c in (sans_markdown(x).strip(" ·—:") for x in SEPARATEUR.split(" " + corps)) if c]
    titre = next((c for c in champs if not META.match(c)), "")
    if titre:
        champs.remove(titre)
    if slug and (not titre or titre.isdigit()):
        titre = slug.replace("-", " ") + (" (" + titre + ")" if titre else "")
    titre = titre or (champs.pop(0) if champs and not numero else "") or ("Mission " + numero if numero else "Carte")
    texte = " · ".join(champs + ([date.group(1)] if date else []))
    detail = [sans_markdown(PUCE.sub("", x, count=1) if PUCE.match(x) else x) for x in suite]
    attend = []
    for x in [*champs, *detail]:
        m = re.search(r"(?i)\bdépend de(?: la| :)?\s*:?\s*([^·.;]*)", x)
        if m:
            attend += re.findall(r"\b\d{3}(?:bis|ter|quater)?\b", re.sub(r"#\d+", "", m.group(1)))
    return {"n": numero, "p": "", "t": titre, "d": texte, "s": detail, "g": sans_markdown(groupe),
            "a": list(dict.fromkeys(attend)), "fiche": fiche, "tete": sans_markdown(tete)}


def projets(texte, cartes, declares):
    """Projet de chaque carte : liste de kanban-page.json, ou champ « dépôt »/« projet » du modèle de carte."""
    noms = list(declares)
    if not noms and re.search(r"(?m)^\s*- \[?NNN-titre.*?(·|—) *(dépôt|projet) *(·|—|$)", texte):
        vus = {}
        for c in cartes:
            for champ in dict.fromkeys(SEPARATEUR.split(" " + c["tete"])[:4]):
                champ = champ.strip()
                if re.fullmatch(r"[A-Za-z][\w-]{2,39}", champ) and not META.match(champ + " "):
                    vus[champ] = vus.get(champ, 0) + 1
        noms = [n for n, fois in vus.items() if fois >= 2]
    if not noms:
        return
    motif = re.compile(r"(?<![\w-])(" + "|".join(map(re.escape, sorted(noms, key=len, reverse=True))) + r")(?![\w-])")
    for c in cartes:
        champs = [x.strip() for x in SEPARATEUR.split(" " + c["tete"])[:4]]
        trouve = next((x for x in champs if x in noms), None)
        if not trouve:
            m = motif.search(" · ".join(champs))
            trouve = m.group(1) if m else ""
        c["p"] = trouve
        if c["t"] == trouve:
            reste = [x for x in c["d"].split(" · ") if x]
            c["t"] = next((x for x in reste if not META.match(x)), c["t"])
        c["d"] = " · ".join(x for x in c["d"].split(" · ") if x and x not in (trouve, c["t"]))


def git(racine, *args):
    try:
        r = subprocess.run(["git", *args], cwd=racine, capture_output=True, text=True, timeout=30)
    except (OSError, subprocess.TimeoutExpired):
        return ""
    return r.stdout.strip() if r.returncode == 0 else ""


def liens(racine, cartes):
    """Lien vers la fiche, seulement si elle est sur origin/main d'un dépôt GitHub."""
    m = re.search(r"github\.com[:/]([\w.-]+/[\w.-]+?)(?:\.git)?/?$", git(racine, "remote", "get-url", "origin"))
    publiees = set(git(racine, "ls-tree", "-r", "--name-only", "origin/main", "--", "pilotage/missions").split("\n"))
    for c in cartes:
        fiche = c.pop("fiche")
        chemin = "pilotage/" + fiche if fiche else ""
        c["f"] = f"https://github.com/{m.group(1)}/blob/main/{chemin}" if m and chemin in publiees else None
        del c["tete"]


def construire(racine):
    """Données de la page et nom du projet."""
    source = racine / "pilotage" / "kanban.md"
    if not source.is_file():
        raise Erreur(f"{source} est absent. Posez-le avec /imperatrice:demarrer.")
    texte = source.read_text(encoding="utf-8-sig")
    colonnes = lire(texte)
    if not colonnes:
        raise Erreur("kanban.md n'a aucune colonne (titre « ## ») : rien à montrer.")
    nom = pilote(racine)
    blocs = {b: [] for b in ("attend", "encours", "ensuite", "finies", "idees", "abandon")}
    autres = {}
    cartes = []
    for colonne, liste in colonnes:
        for tete, suite, groupe in liste:
            c = carte(tete, suite, groupe)
            bloc = classer(colonne, tete, suite, groupe, nom)
            (autres.setdefault(colonne, []) if bloc == "autre" else blocs[bloc]).append(c)
            cartes.append(c)
    try:
        reglages = json.loads((racine / "pilotage" / "kanban-page.json").read_text(encoding="utf-8"))
        declares = [p for p in reglages.get("projets", []) if isinstance(p, str) and p]
    except (OSError, ValueError, AttributeError, TypeError):
        declares = []
    projets(texte, cartes, declares)
    liens(racine, cartes)
    attendu = compter(texte)
    montre = sum(map(len, blocs.values())) + sum(map(len, autres.values()))
    if montre != attendu:
        raise Erreur(f"écart : {attendu} cartes dans kanban.md, {montre} dans la page. Page non fabriquée.")
    finies = sorted({c["n"] for c in blocs["finies"] if c["n"]})
    m = re.search(r"(?m)^# Kanban (?:de |d'|du |— )?(.+)$", texte)
    titre = sans_markdown(m.group(1)) if m else ""
    if not titre or titre == "NOM":
        titre = Path(git(racine, "rev-parse", "--path-format=absolute", "--git-common-dir") or racine / ".git").parent.name
    maintenant = datetime.now()
    donnees = dict(blocs, autres=[{"nom": n, "cartes": c} for n, c in autres.items() if c],
                   finis=finies, total=montre, pilote=nom,
                   vu=f"{maintenant:%d/%m/%Y} à {maintenant.hour} h {maintenant:%M}")
    return donnees, titre


def page(donnees, titre):
    gabarit = (ICI / "gabarit.html").read_text(encoding="utf-8")
    # « < » en \u003c : aucun texte de carte ne peut fermer le script ni ouvrir une balise.
    brut = json.dumps(donnees, ensure_ascii=False).replace("<", "\\u003c")
    attend = "Attend " + (donnees["pilote"] or "ta décision")
    gabarit = gabarit.replace("__TITRE__", html.escape("Kanban " + titre)).replace("__ATTEND__", html.escape(attend))
    return gabarit.replace("/*DONNEES*/null", brut)


def dossier_par_defaut(racine):
    cache = Path(os.environ.get("XDG_CACHE_HOME") or Path.home() / ".cache")
    return cache / "imperatrice-kanban" / (racine.name + "-" + hashlib.sha1(str(racine).encode()).hexdigest()[:8])


def main(argv=None):
    a = argparse.ArgumentParser(description="Fabrique la page de pilotage/kanban.md.")
    a.add_argument("--projet", default=".")
    a.add_argument("--sortie")
    args = a.parse_args(argv)
    racine = Path(args.projet).resolve()
    haut = git(racine, "rev-parse", "--show-toplevel")
    if not (racine / "pilotage").is_dir() and haut:
        racine = Path(haut)
    try:
        donnees, titre = construire(racine)
        sortie = Path(args.sortie).resolve() if args.sortie else dossier_par_defaut(racine)
        sortie.mkdir(parents=True, exist_ok=True)
        (sortie / "index.html").write_text(page(donnees, titre), encoding="utf-8")
    except (Erreur, OSError, UnicodeError) as e:
        print(f"kanban : {e}", file=sys.stderr)
        return 1
    noms = sorted({c["p"] for b in ("attend", "encours", "ensuite", "finies", "idees", "abandon")
                   for c in donnees[b] if c["p"]})
    blocs = {"attend": "attend", "encours": "en cours", "ensuite": "ensuite", "finies": "terminées",
             "idees": "idées", "abandon": "abandonnées"}
    comptes = [f"{v} {len(donnees[k])}" for k, v in blocs.items()]
    comptes += [f"{x['nom']} {len(x['cartes'])}" for x in donnees["autres"]]
    print(f"Titre : Kanban {titre}")
    print(f"Cartes : {donnees['total']} dans le fichier, {donnees['total']} dans la page ({', '.join(comptes)})")
    print("Projets : " + (", ".join(noms) if noms else "un seul (mention cachée)"))
    print(f"Page : {sortie / 'index.html'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
