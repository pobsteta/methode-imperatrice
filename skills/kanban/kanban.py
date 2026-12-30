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
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

ICI = Path(__file__).resolve().parent
PUCE = re.compile(r"(?:(?:[-*+–]|\d{1,3}[.)])[ \t]+|•[ \t]*)")
NUMEROTEE = re.compile(r"(?:\(en attente[^)]*\)\s*)?\**\[\d{3}\w*-")  # « [012-titre » : une carte, même indentée
DATE = re.compile(r"(\d{4})-(\d\d)-(\d\d)")
SEPARATEUR = re.compile(r" (?:·|—) ")
META = re.compile(r"(lancée?s?|en cours|fusionnée|terminée|validée|brief validé|depuis |dépend de|après |dès |avant |"
                  r"échéance|en attente|PR |versée|journal |état|#\d|v?20\d\d|\d+(,\d+)? \$)", re.I)
# Colonnes connues, sous leurs différents noms. Toute autre colonne est montrée sous le sien.
COLONNES = {"bac à sable": "idees", "idées": "idees", "validé": "valide", "planifié": "planifie",
            "en cours": "encours", "terminé": "finies", "terminées": "finies", "fait": "finies",
            "abandonné": "abandon", "abandonnées": "abandon", "abandonnés": "abandon", "validés": "valide",
            "planifiés": "planifie", "terminés": "finies"}
HORS_CARTES = "livraisons"  # ce titre exact ; « Livraisons à faire » est une colonne


class Erreur(Exception):
    pass


def modele(corps):
    """La carte d'exemple du gabarit (« NNN-titre ») n'en est pas une."""
    return re.match(r"\**\[?NNN-titre\b", corps) is not None


def nom_colonne(titre):
    return re.sub(r"\s*\(\d+\)$", "", titre.replace("*", "").strip(" #:")).strip(" #:")


def compter(texte):
    """Numéros des lignes qui sont à coup sûr des cartes.

    Contrôle de lire(), écrit à part avec ses propres règles : toute ligne rendue ici doit
    être devenue une carte. Ne pas factoriser les deux.
    """
    vues, colonne, cloture, commentaire = [], None, "", False
    for n, ligne in enumerate(texte.split("\n"), 1):
        s = ligne.strip()
        if commentaire:
            commentaire = "-->" not in s
        elif cloture:
            if s.startswith(cloture) and not s.strip(cloture[0]):
                cloture = ""
        elif re.match(r"`{3,}[^`]*$|~{3,}", s):
            cloture = s[:len(s) - len(s.lstrip(s[0]))]
        elif s.startswith("<!--"):
            commentaire = "-->" not in s
        elif re.match(r" {0,3}##(?!#)", ligne):
            colonne = s[2:].replace("*", "").strip().lower()
        elif colonne is None or not re.fullmatch(r"livraisons[\s#:]*(?:\(\d+\)[\s#:]*)?", colonne):
            numerotee = re.match(r"(?:(?:[-*+–•]|\d{1,3}[.)])\s*|\|\s*)(?:\(en attente[^)]*\)\s*)?\**\[\d{3}\w*-", s)
            puce = colonne is not None and re.match(r"(?:(?:[-+–]|\*(?!\s*\*)|\d{1,3}[.)])\s+|•)(?!\**\[?NNN-titre)", ligne)
            if (numerotee and not (s.startswith("|") and ligne[0].isspace())) or (puce and not re.fullmatch(r"([-*_] *){3,}", s)):
                vues.append(n)
    return vues


def lire(texte):
    """([(colonne, [carte])], avis). Une carte : {ligne, tete, suite, groupe}.

    Toute ligne non vide sous une colonne va à une carte, est une note (italique, citation,
    trait, commentaire), ou est signalée dans les avis avec son numéro.
    """
    colonnes, avis, cartes, carte, hors = [], [], None, None, False
    groupe, cloture, commentaire, note, base, ouvert = "", "", False, False, 0, 0
    paragraphe = None  # dernière ligne du paragraphe déjà signalé

    def signaler(n, motif):
        avis.append(f"ligne {n} : {motif}")

    lignes = texte.split("\n")
    for n, brute in enumerate(lignes, 1):
        nue = brute.strip()
        indent = len(brute) - len(brute.lstrip())
        if commentaire:
            commentaire = "-->" not in nue
            continue
        if cloture:
            if nue.startswith(cloture) and not nue.strip(cloture[0]):
                cloture = ""
            elif carte and indent > base:
                carte["suite"].append(nue)
            continue
        m = re.match(r"(`{3,})[^`]*$|(~{3,})", nue)
        if m:
            cloture, ouvert = m.group(1) or m.group(2), n
            if cartes is not None and not (carte and indent > base):
                signaler(n, "bloc de code sous une colonne, son contenu n'est pas lu")
            continue
        if nue.startswith("<!--"):
            commentaire, ouvert = "-->" not in nue, n
            continue
        if not nue:
            note = False
            continue
        titre = re.match(r" {0,3}##(?!#)\s*(.*)", brute)
        if titre:
            nom, groupe, carte, note = nom_colonne(titre.group(1)), "", None, False
            hors = nom.lower() == HORS_CARTES
            cartes = None if hors else []
            if not hors:
                colonnes.append((nom, cartes))
            continue
        if hors:
            continue
        puce = PUCE.match(nue)
        if re.fullmatch(r"([-*_] *){3,}", nue):
            carte, note = None, False
            continue
        if cartes is None:  # avant la première colonne
            if puce and not modele(nue[puce.end():]):
                signaler(n, "puce avant la première colonne, non montrée")
            continue
        if re.match(r"(#{3,6}|#)\s", brute) or re.fullmatch(r"\*\*[^*]+\*\*", brute.rstrip()):
            groupe, carte, note = nue.strip("#* "), None, False
            continue
        if nue.startswith("|") and not (carte and indent > base):  # indenté dans une carte : son détail
            suivante = lignes[n].strip() if n < len(lignes) else ""
            separateur = r"\|[ :|-]*-[ :|-]*"
            if not re.fullmatch(separateur, nue) and not re.fullmatch(separateur, suivante):
                cellules = [x.strip() for x in nue.strip("|").split("|") if x.strip()]
                if cellules:
                    cartes.append({"ligne": n, "tete": " · ".join(cellules), "suite": [], "groupe": groupe})
            carte, note = None, False
            continue
        if puce:
            corps = nue[puce.end():]
            numerotee = NUMEROTEE.match(corps)
            if carte is None or indent <= base or numerotee:
                if carte is None or indent <= base:
                    base = indent
                carte, note = {"ligne": n, "tete": corps, "suite": [], "groupe": groupe}, False
                if not modele(corps):
                    cartes.append(carte)
                continue
        colle = bool(lignes[n - 2].strip())  # « > » ou « *mot* » collé à la carte : sa suite
        if carte and (indent > base or (not note and not nue.startswith("_") and (colle or not nue.startswith((">", "*"))))):
            carte["suite"].append(nue)
        elif note or re.match(r"_|>|\*(?![*\s])", nue):
            carte, note = None, True
        else:
            if paragraphe != n - 1:  # un avis par paragraphe
                signaler(n, "texte rattaché à aucune carte : " + nue[:60])
            paragraphe, carte = n, None
    if cloture or commentaire:
        raise Erreur(f"kanban.md : le bloc de code ou le commentaire ouvert ligne {ouvert} n'est pas fermé ; "
                     "des cartes seraient cachées.")
    return colonnes, avis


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
    moi = re.escape(nom) if nom else None
    # Sans pilote connu, « en attente de Marie » compte : un nom propre suffit.
    qui = (r"(?:(?i:" + moi + r")|" if moi else r"(?:[A-ZÀ-Ý][\w-]+|") + r"(?i:ta décision|décision|essai))"
    attente = (r"(?i:\ben attente (?:de |d'|d’))(?i:(?:(?:la |une |un |l'|l’|ton |ta )?"
               r"(?:validation|accord|avis|décision|feu vert|réponse|essai) (?:de |d'|d’))?)"
               r"(?i:la |une |un |l'|l’|ton |ta )?" + qui)
    texte = sans_markdown(tete)
    etats = [x for x in suite if re.match(r"(?i)[-*+ ]*\**(état|statut|lancée?|homme)\b", x)]
    marques = r"\b(attend (ta|une|la) décision|à décider|à essayer|à trancher par" + (r"|reste à " + moi if moi else "") + r")"
    # « n'est plus en attente », « était en attente » : ce n'est plus vrai.
    present = re.sub(r"(?i)(?:\bn['’](?:est|était) (?:plus|pas)|\bplus|\bétait|\ba été|\bavait été) en attente[^·—.;,\n]*",
                     "", sans_markdown("\n".join([tete, *suite])))
    if (re.search(attente, present)
            or re.search(marques, "\n".join([tete, *[x for x in etats if not re.match(r"(?i)\W*homme", x)]]), re.I)
            or re.match(r"(?i)à (décider|essayer)\b", groupe)):
        return "attend"
    lancee = (r"(?i)(?:^|· |— |\(|, |; |: )\**(?:lancée?s?|en cours)\b"
              r"(?!\s+(?:dès|quand|après|lorsque|une fois|si|avant)\b)")
    for x in [tete, *etats]:
        if re.search(lancee, re.sub(r"(?i)dépend de[^·—]*", "", sans_markdown(x))):
            return "encours"
    homme = r"(?im)^[-*+ ]*Homme\s*:\s*\**(à décider" + (r"|" + moi + r"\b" if moi else "") + r")"
    if re.search(homme, "\n".join(suite)):
        return "attend"
    if moi:
        nu = re.sub(r"^(\[[^\]]*\]\s*|\(\d{4}-\d\d-\d\d\)\s*|\d{3}\w*(?:-[\w-]+)?\s*[·—:]?\s*)+", "", texte)
        # Suivi d'une date ou d'un passé composé, le nom cite le pilote sans rien lui demander.
        passe = r"(?!\s*(?:\d|le \d|(?:a|avait) \w+(?:é|is|it)\b))"
        roles = r"(?:orchestrateur|claude|dev|testeur|relecteur|afficheur|acquereur|archiviste|analyste|contradicteur)"
        agit = (r"(?i)^(?:" + moi + r"(?:\s*[,:]" + passe + r"|\s+(?:puis|et)\b)|Essais de " + moi
                + r"\b|" + roles + r"\s+(?:puis|et) " + moi + r"\s*[,:]" + passe + r")")
        if any(re.search(agit, x) for x in [nu, *SEPARATEUR.split(nu)[:2]]):
            return "attend"
    return "ensuite"


def jour(texte):
    return DATE.sub(r"\3/\2/\1", texte) if texte else None


def mesures(tout):
    """Plafond, coût, date de fin et ancienneté, quand la carte les donne."""
    def lu(motif, ou=tout):
        m = re.search(motif, ou, re.I)
        return next((x for x in m.groups() if x), None) if m else None

    fin = re.search(r"(?i)\b(?:fusionnée?|terminée?|livrée?)\b[^·\n]{0,80}?(\d{4}-\d\d-\d\d)", tout)
    montant = r"(\d+(?:,\d+)?) \$"
    plafond = lu(r"plafond\s*(?:de |:)?\s*" + montant + r"|" + montant + r" (?:au plus|au maximum)")
    cout = lu(r"co[uû]t(?:é)?\s*:?\s*" + montant)
    if not cout and fin:
        cout = lu(montant + r"(?! au (?:plus|maximum))", tout[fin.start():])
    return {"max": plafond, "cout": cout, "fin": fin.group(1) if fin else None,
            "depuis": lu(r"depuis le (\d{4}-\d\d-\d\d)"), "cycle": lu(r"depuis le cycle (\d+)")}


def dependances(textes):
    """(missions attendues, mentions « dépend de » sans numéro lisible, à montrer telles quelles)."""
    trouve, brut = [], []
    for x in textes:
        for m in re.finditer(r"(?i)\bdépend de\b(?:[^·—.\n]|\.(?!\s|$))*", x):
            # Ni les parenthèses, ni les PR, dates, montants, versions et cycles ne sont des missions.
            reste = re.sub(r"(?i)\([^)]*\)|(?:\b(?:PR|issue)\s*(?:[\w-]+\s+)?)?#\d+|\bPR\s*\d+|\d{4}-\d\d-\d\d"
                           r"|\d\d/\d\d/\d{4}|\d+(?:,\d+)? \$|\bv?\d+(?:\.\d+)+|\bcycle \d+", " ", m.group(0))
            numeros = re.findall(r"\b\d{3}(?:bis|ter|quater)?\b", reste)
            trouve += numeros
            if not numeros:
                brut.append(m.group(0).strip())
    return list(dict.fromkeys(trouve)), " ; ".join(dict.fromkeys(brut))


def carte(tete, suite, groupe):
    """Une carte du kanban : numéro, titre, champs, détail, mesures, dépendances, fiche."""
    mention = re.match(r"\((en attente [^)]*)\)\s*", tete)
    corps = tete[mention.end():] if mention else tete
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
        m = re.search(r"\]\((missions/[^)\s]+)\)", " ".join([tete, *suite]))
        fiche = m.group(1) if m else None
    role = re.match(r"`[\w-]+`(?: \([^)]*\))?\s*(?:·|—)\s*", corps)  # « `dev` · titre » : l'agent n'est pas le titre
    if role:
        corps = corps[role.end():]
    date = re.match(r"\((\d{4}-\d\d-\d\d)\)\s*", corps)  # la date n'est pas le titre
    if date:
        corps = corps[date.end():]
    champs = [c for c in (sans_markdown(x).strip(" ·—:") for x in SEPARATEUR.split(" " + corps)) if c]
    # « (À ficher) » seul n'est pas un titre ; devant un texte, il reste dans le détail.
    utile = [re.sub(r"^\([^()]*\)[\s:]*", "", c) for c in champs]
    i = next((i for i, c in enumerate(utile) if c and not META.match(c) and c.lower() != "fiche"), None)
    titre = ""
    if i is not None:
        titre, mentionne = utile[i], champs[i][:len(champs[i]) - len(utile[i])].strip(" :")
        champs[i:i + 1] = [mentionne] if mentionne else []
    if slug and (not titre or titre.isdigit()):
        titre = slug.replace("-", " ") + (" (" + titre + ")" if titre else "")
    if not titre and fiche:
        titre = re.sub(r"^\d{3}\w*-", "", fiche.rsplit("/", 1)[-1].removesuffix(".md")).replace("-", " ")
    titre = titre or ("Mission " + numero if numero else champs.pop(0) if champs else "Carte")
    detail = [sans_markdown(x[PUCE.match(x).end():] if PUCE.match(x) else x) for x in suite]
    attend, brut = dependances([sans_markdown(corps), *detail])
    m = mesures(sans_markdown("\n".join([tete, *suite])))
    depuis = m["depuis"] or (date.group(1) if date else None)
    texte = " · ".join(([mention.group(1)] if mention else []) + champs + ([jour(date.group(1))] if date else []))
    return {"n": numero, "p": "", "t": titre, "d": texte, "s": detail, "g": sans_markdown(groupe),
            "a": attend, "brut": brut, "fiche": fiche, "tete": sans_markdown(tete), "max": m["max"], "cout": m["cout"],
            "fin": m["fin"], "depuis": depuis, "cycle": m["cycle"]}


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
        date = re.match(r"\((\d{4}-\d\d-\d\d)\)\s*", c["t"])  # la date n'est pas le titre
        if date:
            c["t"], c["depuis"] = c["t"][date.end():], c["depuis"] or date.group(1)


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


MOIS = ("janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre", "octobre",
        "novembre", "décembre")
# Pas collée à un mot ni à un tiret : « release-2026-11-55 » est un nom de version, pas une date.
UNE_DATE = (r"(?<![\w-])(\d{4}-\d\d-\d\d|\d{1,2}/\d\d/\d{4}|\d{1,2}(?:er)? (?:" + "|".join(MOIS)
            + r") \d{4})(?![\w-])")


def iso(date):
    """AAAA-MM-JJ, depuis les trois écritures lues ; None si ce jour n'existe pas."""
    try:
        if "/" in date:
            j, m, a = date.split("/")
        elif " " in date:
            j, m, a = date.split()
            j, m = j.removesuffix("er"), MOIS.index(m.lower()) + 1
        else:
            a, m, j = date.split("-")
        return datetime(int(a), int(m), int(j)).strftime("%Y-%m-%d")
    except ValueError:
        return None


def date_fin(texte):
    """(date de fin ou None, dates impossibles). « terminée le » d'abord, sinon la dernière après un mot de fin."""
    impossibles = [d for d in re.findall(UNE_DATE, texte) if not iso(d)]
    mots = r"fusionnée?s?|terminée?s?|livrée?s?|faite?s?|finie?s?|close?s?|clos|mergée?s?|publiée?s?|installée?s?|versée?s?"
    for motif in (r"\bterminée?s? le " + UNE_DATE, r"\b(?:" + mots + r")\b[^·\n]{0,80}?" + UNE_DATE):
        dates = []
        for m in re.finditer("(?i)" + motif, texte):
            # les dates qui suivent le mot, jusqu'au prochain « · » : « fusionnée le …, puis le … »
            suite = re.match(r"[^·\n]*", texte[m.end():]).group()
            dates += [iso(m.group(1))] + ([] if "terminée" in motif else [iso(d) for d in re.findall(UNE_DATE, suite)])
        dates = [d for d in dates if d]
        if dates:
            return dates[-1], impossibles
    return None, impossibles


def lire_bilan(texte):
    """(jour, suite) d'un « bilan du … », sous ses écritures ; None si ce n'en est pas un ou si le jour n'existe pas."""
    m = re.match(r"(?i)bilan(?: n ?[°o]\.? ?\d+)? du " + UNE_DATE + r"[\s·:—]*(.*)", sans_markdown(texte).lstrip("#[ "))
    return (iso(m.group(1)), m.group(2)) if m and iso(m.group(1)) else None


def livraisons(texte):
    """Lignes de la rubrique « Livraisons », dans l'ordre du fichier, suites comprises."""
    texte = re.sub(r"(?ms)<!--.*?-->|^\s*(`{3,}|~{3,}).*?^\s*\1\s*$", "", texte)
    lignes, dedans = [], False
    for brute in texte.split("\n"):
        titre = re.match(r" {0,3}##(?!#)\s*(.*)", brute)
        if titre:
            dedans = nom_colonne(titre.group(1)).lower() == HORS_CARTES
        elif dedans and brute.strip():
            puce = PUCE.match(brute)
            if puce:
                lignes.append([brute[puce.end():].strip()])
            elif re.match(r"(?i)(\*\*|\[|#+ )?bilan\**\]? (du|n)", brute):  # sans puce
                lignes.append([brute.strip()])
            elif lignes and brute[0].isspace():
                lignes[-1].append(brute.strip())
    return lignes


def regle_bilan(racine):
    """(limite, « missions » ou « cycles », par défaut ?)."""
    try:
        equipe = (racine / "pilotage" / "equipe.md").read_text(encoding="utf-8", errors="replace")
    except OSError:
        equipe = ""
    m = re.search(r"(?i)bilan au plus tard tous les\s*\**\s*:\s*\**\s*(\d+)\s*(cycle|mission)", equipe)
    if m and int(m.group(1)):
        return int(m.group(1)), m.group(2).lower() + "s", False
    return 50, "missions", True


def bilan(racine, texte, finies, toutes, en_preparation, impossibles):
    """Ce que la page dit du bilan : la ligne, la carte à produire, les bilans faits."""
    faits, cycles, non_lues, apres_lue = {}, 0, [], False
    for ligne in livraisons(texte):
        lu = lire_bilan(ligne[0])
        if lu:
            faits.setdefault(lu[0], []).append(sans_markdown(" ".join([lu[1], *ligne[1:]])))
            cycles, apres_lue = 0, False
        elif re.match(r"(?i)\W*bilan\b", ligne[0]) and "AAAA-MM-JJ" not in ligne[0]:
            non_lues.append(sans_markdown(ligne[0])[:60])
            apres_lue = True
        elif re.match(r"(?i)\**cycle \d", ligne[0]):
            cycles += 1
    dernier = max(faits, default=None)
    limite, unite, defaut = regle_bilan(racine)
    missions = [c for c in finies if not c.get("bilan")]
    dates = [c["iso"] for c in missions]
    n, sans_date, sans_carte = 0, 0, 0
    if unite == "cycles":
        n = cycles
    elif dernier is None:
        n = len(missions)
    else:
        # Finie le jour du bilan : comptée avec lui, sauf si sa ligne dit « missions X à Y » et que le numéro
        # dépasse Y : elle n'a pas pu y être.
        apres, avant = [], []
        couvert = max((int(y) for y in re.findall(r"\bmissions \d{3} à (\d{3})\b", " ".join(faits[dernier]))),
                      default=None)
        numero = lambda c: int(c["n"][:3]) if c["n"] else 0
        datees = [d for d in dates if d]
        recent_en_tete = bool(datees) and datees[0] >= datees[-1]
        for i, c in enumerate(missions):
            if c["iso"]:
                hors = couvert and c["iso"] == dernier and numero(c) > couvert
                (apres if c["iso"] > dernier or hors else avant).append(c)
                continue
            # Sans date : rangée par ses voisines datées, seulement si les deux disent la même chose.
            voisines = [next((d for d in cote if d), None) for cote in (reversed(dates[:i]), dates[i + 1:])]
            cotes = {d > dernier for d in voisines if d}
            if None not in voisines and len(cotes) == 1:
                (apres if cotes.pop() else avant).append(c)
            elif recent_en_tete and voisines[1] is None and voisines[0] and voisines[0] <= dernier:
                avant.append(c)  # tout en bas : plus ancienne qu'une carte que le bilan a comptée
            else:
                sans_date += 1
        n = len(apres)
        # Numéros entre la dernière mission d'avant et la plus haute d'après, sans aucune carte.
        bas, haut = couvert or max(map(numero, avant), default=0), max(map(numero, apres), default=0)
        presents = {int(m.group(1)) for c in toutes if (m := re.match(r"\**\[?(\d{3})", c["n"] or c["tete"]))}
        if bas:
            sans_carte = len(set(range(bas + 1, haut)) - presents)
    annee = max([d for d in dates if d] + [dernier or ""])[:4]

    def en_clair(d):
        a, m, j = d.split("-")
        mois = MOIS[int(m) - 1] if 0 < int(m) <= 12 else m
        return f"{'1er' if int(j) == 1 else int(j)} {mois}" + ("" if a == annee else " " + a)

    def nombre(x, quoi=unite):
        return f"{x} {quoi if x > 1 else quoi[:-1]}"

    incertain = n < limite <= n + sans_date
    moins = bool(sans_date or sans_carte)
    etat = ("verifier" if incertain or (apres_lue and dernier and n >= limite) or (non_lues and not dernier and n >= limite)
            else "retard" if n >= limite else "prevoir" if n * 5 >= limite * 4 else "")
    compte = ("au moins " if moins and n else "") + nombre(n) + " depuis"
    if sans_date and not n:
        compte = f"au plus {nombre(sans_date)} depuis"
    terminees = f"{nombre(n)} " + ("terminée" + ("s" if n > 1 else "") if unite == "missions" else "écrit" + ("s" if n > 1 else ""))
    echeance = f"Prochain à {limite} {unite} au plus tard" + (" (par défaut)" if defaut else "")
    tete = f"Dernier bilan : {en_clair(dernier)}" if dernier else "Aucun bilan inscrit"
    if non_lues and not dernier:
        tete, compte = "Ligne « bilan » de « Livraisons » non lue", terminees
    if incertain:
        compte = (f"{sans_date} mission{'s' if sans_date > 1 else ''} terminée{'s' if sans_date > 1 else ''} sans date")
        morceaux = [tete, "Échéance du bilan impossible à juger : " + compte]
    elif etat == "retard" and not dernier:
        compte = terminees
        morceaux = [f"{tete}, {terminees} : premier bilan à faire" + (" (limite par défaut)" if defaut else "")]
    elif etat == "retard":
        morceaux = [tete, compte, f"Bilan en retard : il était dû à {limite}" + (" (par défaut)" if defaut else "")]
    else:
        morceaux = [tete, compte, echeance]
        if etat:
            morceaux.append("Bilan à prévoir" if etat == "prevoir" else "Échéance du bilan à vérifier")
    if non_lues and dernier:
        morceaux.append("une ligne « bilan » non lue")
    if impossibles:
        morceaux.append(f"{len(impossibles)} date{'s' if len(impossibles) > 1 else ''} impossible"
                        f"{'s' if len(impossibles) > 1 else ''} ignorée{'s' if len(impossibles) > 1 else ''}")
    avis = [f"ligne « bilan » de « Livraisons » non lue : {x}" for x in non_lues]
    avis += [f"date impossible ignorée : {d}" for d in impossibles]
    return {"n": n, "moins": moins, "etat": etat, "ligne": " · ".join(morceaux), "compte": compte, "avis": avis,
            "bloque": bool(dernier) and etat == "retard",
            "carte": None if en_preparation else {"retard": "attend", "prevoir": "ensuite", "verifier": "ensuite"}.get(etat),
            "faits": [{"iso": d, "le": jour(d), "t": "Bilan du " + en_clair(d), "s": faits[d]}
                      for d in sorted(faits, reverse=True)]}


def construire(racine):
    """Données de la page et nom du projet."""
    source = racine / "pilotage" / "kanban.md"
    if not source.is_file():
        raise Erreur(f"{source} est absent. Posez-le avec /imperatrice:demarrer.")
    texte = source.read_text(encoding="utf-8-sig")
    colonnes, avis = lire(texte)
    if not colonnes:
        raise Erreur("kanban.md n'a aucune colonne (titre « ## ») : rien à montrer.")
    nom = pilote(racine)
    blocs = {b: [] for b in ("attend", "encours", "ensuite", "finies", "idees", "abandon")}
    autres = {}
    cartes = []
    for colonne, liste in colonnes:
        for brute in liste:
            tete, suite, groupe = brute["tete"], brute["suite"], brute["groupe"]
            c = carte(tete, suite, groupe)
            bloc = classer(colonne, tete, suite, groupe, nom)
            c["bloc"] = bloc
            (autres.setdefault(colonne, []) if bloc == "autre" else blocs[bloc]).append(c)
            cartes.append(c)
    try:
        reglages = json.loads((racine / "pilotage" / "kanban-page.json").read_text(encoding="utf-8"))
        declares = [p for p in reglages.get("projets", []) if isinstance(p, str) and p]
    except (OSError, ValueError, AttributeError, TypeError):
        declares = []
    projets(texte, cartes, declares)
    for c in cartes:
        c["bilan"] = bool(lire_bilan(c["t"]))
    impossibles = []
    for c in blocs["finies"]:
        c["iso"], fausses = date_fin(sans_markdown("\n".join([c["tete"], *c["s"]])))
        impossibles += fausses
    etat_bilan = bilan(racine, texte, blocs["finies"], cartes, any(
        c["bilan"] for b, liste in [*blocs.items(), *autres.items()] if b not in ("finies", "idees", "abandon")
        for c in liste), impossibles)
    avis += etat_bilan.pop("avis")
    for c in cartes:  # le bilan en préparation : sa date en titre, la question dessous
        if c["bilan"] and c["bloc"] != "finies":
            d, question = lire_bilan(c["t"])
            a, m, j = d.split("-")
            an = "" if a == str(datetime.now().year) else " " + a
            c["t"] = f"Bilan du {'1er' if int(j) == 1 else int(j)} {MOIS[int(m) - 1]}{an}"
            c["d"] = " · ".join(x for x in (question, c["d"]) if x)
    for c in cartes:
        brute = c.pop("fin")
        fin = c.get("iso") or (brute if brute and iso(brute) else None)
        c["le"] = jour(fin if c["bloc"] == "finies" else c["depuis"])  # fin, ou depuis quand elle attend
        if c.pop("bloc") == "attend":  # la page le dit déjà : date, plafond, « Attend <pilote> »
            redites = r"\d+(?:,\d+)? \$ au plus" + (r"|en attente de " + re.escape(nom) if nom else "")
            c["d"] = " · ".join(x for x in c["d"].split(" · ")
                                if x != c["le"] and not re.fullmatch(redites, x, re.I))
        del c["depuis"]
    liens(racine, cartes)
    lues = {x["ligne"] for _, liste in colonnes for x in liste}
    perdues = [n for n in compter(texte) if n not in lues]
    if perdues:
        raise Erreur("carte perdue à la lecture, ligne " + ", ligne ".join(map(str, perdues[:10]))
                     + " de kanban.md. Page non fabriquée.")
    attendu = len(lues)
    montre = sum(map(len, blocs.values())) + sum(map(len, autres.values()))
    if montre != attendu:
        raise Erreur(f"écart : {attendu} cartes dans kanban.md, {montre} dans la page. Page non fabriquée.")
    finies = sorted({c["n"] for c in blocs["finies"] if c["n"]})
    m = re.search(r"(?m)^# Kanban (?:de |d'|du |— )?(.+)$", texte)
    titre = sans_markdown(m.group(1)) if m else ""
    if not titre or titre == "NOM":
        titre = Path(git(racine, "rev-parse", "--path-format=absolute", "--git-common-dir") or racine / ".git").parent.name
    try:
        maintenant, zone = datetime.now(ZoneInfo("Europe/Paris")), ", heure de Paris"
    except ZoneInfoNotFoundError:  # système sans base des fuseaux
        maintenant, zone = datetime.now(), ""
    donnees = dict(blocs, autres=[{"nom": n, "cartes": c} for n, c in autres.items() if c],
                   finis=finies, total=montre, bilan=etat_bilan, pilote=nom, avis=avis,
                   vu=f"{maintenant:%d/%m/%Y} à {maintenant.hour} h {maintenant:%M}{zone}")
    return donnees, titre


def page(donnees, titre):
    gabarit = (ICI / "gabarit.html").read_text(encoding="utf-8")
    # « < » en \u003c : aucun texte de carte ne peut fermer le script ni ouvrir une balise.
    brut = json.dumps(donnees, ensure_ascii=False).replace("<", "\\u003c")
    attend = "Attend " + (donnees["pilote"] or "ta décision")
    valeurs = {"__TITRE__": html.escape("Kanban " + titre), "__ATTEND__": html.escape(attend), "/*DONNEES*/null": brut}
    # En une seule passe : un titre qui contient un repère n'est pas relu.
    return re.sub("|".join(map(re.escape, valeurs)), lambda m: valeurs[m.group()], gabarit)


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
    print("Bilan : " + donnees["bilan"]["ligne"])
    for ligne in donnees["avis"]:
        print("Avertissement : " + ligne)
    print(f"Page : {sortie / 'index.html'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
