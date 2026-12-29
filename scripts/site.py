#!/usr/bin/env python3
"""Assemble les sources du site pkgdown à partir des fichiers du dépôt, sans les recopier.

    python3 scripts/site.py                # écrit dans _site_src/ (ignoré par git)
    Rscript -e 'pkgdown::build_site("_site_src", new_process = FALSE, install = FALSE)'

Le texte de la méthode reste dans skills/, agents/, hooks/, docs/adr/ et README.md : ce
script le met en forme d'articles au moment de la construction. Le DESCRIPTION dont
pkgdown a besoin est lui aussi écrit ici, depuis .claude-plugin/plugin.json : la version
n'existe qu'à un endroit. Bibliothèque standard de Python seulement.
"""
import argparse
import ast
import json
import os
import posixpath
import re
import shutil
import sys

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MARQUE = ".assemble-par-site-py"
DEROULE = ["demarrer", "brief", "mission", "boucle", "bilan", "kanban"]
MENUS = [("methode", "La méthode"), ("deroule", "Le déroulé"), ("agents", "Les agents"),
         ("gardefous", "Garde-fous"), ("gabarits", "Gabarits"), ("decisions", "Décisions")]


class Erreur(Exception):
    pass


def lire(racine, chemin):
    with open(os.path.join(racine, chemin), encoding="utf-8") as f:
        return f.read()


def ecrire(chemin, contenu):
    os.makedirs(os.path.dirname(chemin), exist_ok=True)
    with open(chemin, "w", encoding="utf-8") as f:
        f.write(contenu)


def lister(racine, dossier):
    complet = os.path.join(racine, dossier)
    return sorted(os.listdir(complet)) if os.path.isdir(complet) else []


def entete(texte):
    """Sépare l'en-tête YAML (lignes « clé: valeur ») du corps."""
    m = re.match(r"\A---\n(.*?)\n---\n", texte, re.S)
    if not m:
        return {}, texte
    champs = dict(ligne.split(":", 1) for ligne in m.group(1).splitlines() if ":" in ligne)
    return {k.strip(): v.strip() for k, v in champs.items()}, texte[m.end():]


def titre_et_corps(corps, defaut):
    """Le premier titre « # » devient le titre de la page."""
    m = re.match(r"\A\s*# +(.+)\n", corps)
    return (m.group(1).strip(), corps[m.end():]) if m else (defaut, corps)


def depot(racine):
    return json.loads(lire(racine, ".claude-plugin/plugin.json"))["repository"].rstrip("/")


def relier(texte, source, pages, url_depot, prefixe=""):
    """Un lien relatif mène à l'article du fichier visé, sinon au fichier sur GitHub."""
    def remplacer(m):
        cible = m.group(1)
        if cible.startswith("#") or re.match(r"[a-z][a-z0-9+.-]*:", cible, re.I):
            return m.group(0)
        chemin, diese, ancre = cible.partition("#")
        chemin = posixpath.normpath(posixpath.join(posixpath.dirname(source), chemin))
        if chemin in pages:
            url = f"{prefixe}{pages[chemin]}.html"
        else:
            url = f"{url_depot}/blob/main/{chemin}"
        return f"]({url}{diese}{ancre})"
    return re.sub(r"\]\(([^)\s]+)\)", remplacer, texte)


def inventaire(racine):
    """Les articles tirés d'un fichier Markdown : (menu, nom de page, chemin source)."""
    articles = []
    for skill in lister(racine, "skills"):
        for fichier in lister(racine, f"skills/{skill}"):
            if not fichier.endswith(".md"):
                continue
            source = f"skills/{skill}/{fichier}"
            radical = fichier[:-3]
            if fichier == "SKILL.md":
                menu, page = ("methode" if skill == "methode" else "deroule"), skill
            elif skill == "methode":
                menu, page = "methode", radical
            else:
                menu = "gabarits"
                page = radical if radical.startswith("gabarit-") else f"gabarit-{radical}"
            articles.append((menu, page, source))
    articles += [("agents", f"agent-{f[:-3]}", f"agents/{f}")
                 for f in lister(racine, "agents") if f.endswith(".md")]
    articles += [("decisions", f"adr-{f[:-3]}", f"docs/adr/{f}")
                 for f in lister(racine, "docs/adr") if f.endswith(".md")]

    def rang(article):
        menu, page, source = article
        if menu == "deroule":
            return (DEROULE.index(page) if page in DEROULE else len(DEROULE), page)
        return (0 if source.endswith("/SKILL.md") else 1, page)

    return sorted(articles, key=rang)


def rmd(titre, corps):
    # Un article pkgdown est un .Rmd : du code R y serait exécuté à la construction.
    if re.search(r"^\s*(```+|~~~+)\s*\{|`r[\s#]", corps, re.M):
        raise Erreur(f"« {titre} » : la source contient du code que R exécuterait.")
    return ("---\n"
            f"title: {json.dumps(titre, ensure_ascii=False)}\n"
            "output:\n"
            "  rmarkdown::html_vignette:\n"
            "    md_extensions: +lists_without_preceding_blankline\n"
            "vignette: >\n"
            f"  %\\VignetteIndexEntry{{{titre}}}\n"
            "  %\\VignetteEngine{knitr::rmarkdown}\n"
            "  %\\VignetteEncoding{UTF-8}\n"
            "---\n\n"
            f"{corps.strip()}\n")


def article(racine, menu, source, pages, url_depot):
    champs, corps = entete(lire(racine, source))
    nom = champs.get("name", posixpath.basename(source)[:-3])
    titre, corps = titre_et_corps(corps, f"Agent {nom}" if menu == "agents" else nom)
    chapeau = []
    if champs.get("description"):
        chapeau.append(f"> {champs['description']}")
    if menu == "agents":
        chapeau.append(f"**Modèle :** {champs.get('model', 'non précisé')} · "
                       f"**Outils :** {champs.get('tools', 'non précisés')}")
    pied = f"---\n\nSource : [`{source}`]({url_depot}/blob/main/{source})"
    corps = "\n\n".join(chapeau + [relier(corps, source, pages, url_depot).strip(), pied])
    return titre, rmd(titre, corps)


def garde_fous(racine, pages, url_depot):
    """Ce que hooks.json branche, expliqué par l'en-tête de chaque script."""
    config = json.loads(lire(racine, "hooks/hooks.json"))
    branchements = {}
    for evenement, groupes in config["hooks"].items():
        for groupe in groupes:
            for hook in groupe["hooks"]:
                m = re.search(r"/hooks/([\w-]+\.py)", hook["command"])
                if not m:
                    raise Erreur(f"hooks.json : commande sans script reconnu : {hook['command']}")
                outils = groupe.get("matcher")
                quand = f"{evenement} ({outils.replace('|', ', ')})" if outils else evenement
                branchements.setdefault(m.group(1), []).append(quand)
    parties = [f"> {config['description']}"]
    for script, quand in branchements.items():
        source = f"hooks/{script}"
        explication = ast.get_docstring(ast.parse(lire(racine, source)))
        if not explication:
            raise Erreur(f"{source} : pas de texte d'en-tête à publier.")
        parties.append(f"## {script[:-3]}\n\n**Branché sur :** {' ; '.join(quand)}\n\n"
                       f"~~~~ text\n{explication}\n~~~~\n\n"
                       f"Source : [`{source}`]({url_depot}/blob/main/{source})")
    adr = [p for s, p in sorted(pages.items()) if s.startswith("docs/adr/0001-")]
    if adr:
        parties.append(f"La décision qui rend le hook de tests générique : [ADR 0001]({adr[0]}.html).")
    return rmd("Les garde-fous", "\n\n".join(parties))


def description(racine):
    plugin = json.loads(lire(racine, ".claude-plugin/plugin.json"))
    titre, _ = titre_et_corps(lire(racine, "README.md"), plugin["name"])
    prenom, nom = plugin["author"]["name"].split(" ", 1)
    reglages = lire(RACINE, "scripts/_pkgdown.yml")
    url = re.search(r"^url: (\S+)", reglages, re.M).group(1)
    return (f"Package: {plugin['name']}\n"
            f"Version: {plugin['version']}\n"
            f"Title: {titre.split(' — ')[0]}\n"
            f"Description: {plugin['description']}\n"
            f"Authors@R: person({json.dumps(prenom, ensure_ascii=False)}, "
            f"{json.dumps(nom, ensure_ascii=False)}, role = c(\"aut\", \"cre\"))\n"
            "License: GPL (>= 3)\n"
            f"URL: {url}, {depot(racine)}\n"
            "Language: fr\n"
            "Encoding: UTF-8\n")


def preparer(sortie):
    """N'efface que le dossier que ce script a lui-même écrit."""
    if os.path.isdir(sortie) and os.listdir(sortie):
        if not os.path.exists(os.path.join(sortie, MARQUE)):
            raise Erreur(f"{sortie} existe et n'a pas été écrit par ce script : rien n'est effacé.")
        shutil.rmtree(sortie)
    ecrire(os.path.join(sortie, MARQUE), "")
    ecrire(os.path.join(sortie, ".gitignore"), "*\n")


def assembler(racine, sortie):
    preparer(sortie)
    url_depot = depot(racine)
    articles = inventaire(racine)
    pages = {source: page for _, page, source in articles}
    noms = list(pages.values()) + ["garde-fous"]
    doubles = sorted({n for n in noms if noms.count(n) > 1})
    if doubles:
        raise Erreur(f"deux sources donnent la même page : {', '.join(doubles)}.")

    menus = {cle: [] for cle, _ in MENUS}
    menus["gardefous"].append({"text": "Les garde-fous", "href": "articles/garde-fous.html"})
    for menu, page, source in articles:
        titre, contenu = article(racine, menu, source, pages, url_depot)
        ecrire(os.path.join(sortie, "vignettes", f"{page}.Rmd"), contenu)
        menus[menu].append({"text": titre.replace("`", ""), "href": f"articles/{page}.html"})
    ecrire(os.path.join(sortie, "vignettes", "garde-fous.Rmd"),
           garde_fous(racine, pages, url_depot))

    ecrire(os.path.join(sortie, "README.md"),
           relier(lire(racine, "README.md"), "README.md", pages, url_depot, "articles/"))
    ecrire(os.path.join(sortie, "DESCRIPTION"), description(racine))
    presents = [(cle, texte) for cle, texte in MENUS if menus[cle]]
    navbar = {
        "structure": {"left": [c for c, _ in presents], "right": ["search", "github"]},
        "components": {c: {"text": t, "menu": menus[c]} for c, t in presents},
    }
    # Du JSON est du YAML : pas de dépendance pour l'écrire.
    ecrire(os.path.join(sortie, "_pkgdown.yml"),
           lire(RACINE, "scripts/_pkgdown.yml")
           + f"navbar: {json.dumps(navbar, ensure_ascii=False)}\n")


def main(argv=None):
    analyse = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    analyse.add_argument("--racine", default=RACINE, help="dépôt à lire")
    analyse.add_argument("--sortie", help="dossier à écrire (défaut : <racine>/_site_src)")
    args = analyse.parse_args(argv)
    sortie = args.sortie or os.path.join(args.racine, "_site_src")
    try:
        assembler(args.racine, sortie)
    except Erreur as e:
        print(f"::error::{e}")
        return 1
    print(f"Sources du site écrites dans {sortie}.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
