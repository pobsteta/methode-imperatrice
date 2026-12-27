#!/usr/bin/env python3
"""Cas de scripts/site.py : le site est assemblé depuis les sources, sans copie.

    python3 tests/test_site.py
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPT = os.path.join(RACINE, "scripts", "site.py")
echecs = []


def verifier(nom, condition):
    print(("ok   " if condition else "ÉCHEC ") + nom)
    if not condition:
        echecs.append(nom)


def lire(*chemin):
    with open(os.path.join(*chemin), encoding="utf-8") as f:
        return f.read()


def ecrire(racine, chemin, contenu):
    complet = os.path.join(racine, chemin)
    os.makedirs(os.path.dirname(complet), exist_ok=True)
    with open(complet, "w", encoding="utf-8") as f:
        f.write(contenu)


def assembler(racine, sortie):
    return subprocess.run([sys.executable, SCRIPT, "--racine", racine, "--sortie", sortie],
                          capture_output=True, text=True).returncode


def derniere_ligne(chemin):
    """La dernière ligne non vide d'une source : elle doit se retrouver dans l'article."""
    return [ligne for ligne in lire(chemin).splitlines() if ligne.strip()][-1].strip()


with tempfile.TemporaryDirectory() as tmp:
    sortie = os.path.join(tmp, "site")
    verifier("le dépôt s'assemble", assembler(RACINE, sortie) == 0)
    menus = lire(sortie, "_pkgdown.yml")

    attendus = {}
    for skill in os.listdir(os.path.join(RACINE, "skills")):
        attendus[f"skills/{skill}/SKILL.md"] = skill
    for fichier in os.listdir(os.path.join(RACINE, "agents")):
        attendus[f"agents/{fichier}"] = f"agent-{fichier[:-3]}"
    for source, page in sorted(attendus.items()):
        chemin = os.path.join(sortie, "vignettes", f"{page}.Rmd")
        verifier(f"article de {source}, avec son texte et au menu",
                 os.path.isfile(chemin)
                 and derniere_ligne(os.path.join(RACINE, source)) in lire(chemin)
                 and f"articles/{page}.html" in menus)
        verifier(f"en-tête YAML de {source} retiré",
                 os.path.isfile(chemin) and "\nname: " not in lire(chemin))

    version = json.loads(lire(RACINE, ".claude-plugin", "plugin.json"))["version"]
    verifier("DESCRIPTION à la version du plugin",
             f"Version: {version}\n" in lire(sortie, "DESCRIPTION"))
    verifier("aucun DESCRIPTION versionné", not os.path.exists(os.path.join(RACINE, "DESCRIPTION")))
    gardes = lire(sortie, "vignettes", "garde-fous.Rmd")
    for script in ("garde_main", "plafond_humain", "journal_ajout_seul", "tests_obligatoires", "journal_intact"):
        verifier(f"garde-fou {script} décrit", f"## {script}" in gardes)
    verifier("lien relatif du README mené à GitHub", "](LICENSE)" not in lire(sortie, "README.md"))
    verifier("la sortie s'ignore elle-même", lire(sortie, ".gitignore") == "*\n")
    verifier("un second assemblage repart de zéro", assembler(RACINE, sortie) == 0)

    # Contre-épreuve : sources ajoutées et changées dans une copie, site non touché.
    copie = os.path.join(tmp, "copie")
    for nom in (".claude-plugin", "agents", "docs", "hooks", "skills"):
        shutil.copytree(os.path.join(RACINE, nom), os.path.join(copie, nom))
    shutil.copy(os.path.join(RACINE, "README.md"), copie)
    ecrire(copie, "skills/essai/SKILL.md",
           "---\nname: essai\ndescription: Skill d'essai.\n---\n\n# Essai\n\nTexte témoin 7421.\n")
    ecrire(copie, "agents/temoin.md",
           "---\nname: temoin\ndescription: Agent d'essai.\nmodel: sonnet\n---\n\nTexte témoin 9135.\n")
    seconde = os.path.join(tmp, "site2")
    verifier("la copie s'assemble", assembler(copie, seconde) == 0)
    for page, temoin in (("essai", "Texte témoin 7421."), ("agent-temoin", "Texte témoin 9135.")):
        verifier(f"{page} ajouté : son article et son menu apparaissent",
                 temoin in lire(seconde, "vignettes", f"{page}.Rmd")
                 and f"articles/{page}.html" in lire(seconde, "_pkgdown.yml"))

    ecrire(copie, "agents/temoin.md", "---\nname: temoin\n---\n\nValeur : `r 1 + 1`.\n")
    verifier("du code R dans une source est refusé", assembler(copie, seconde) == 1)

    ailleurs = os.path.join(tmp, "ailleurs")
    ecrire(ailleurs, "a_garder.txt", "x")
    verifier("un dossier étranger n'est pas effacé",
             assembler(RACINE, ailleurs) == 1
             and os.path.exists(os.path.join(ailleurs, "a_garder.txt")))

if echecs:
    print(f"\n{len(echecs)} échec(s).")
    sys.exit(1)
print("\nTous les cas passent.")
