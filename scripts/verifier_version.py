#!/usr/bin/env python3
"""Décision de version, rejouée par la CI et avant chaque release.

    python3 scripts/verifier_version.py

VERSION est la seule source de vérité.
- X.9000 (développement) : X est la dernière version publiée, le manifeste garde X ; rien ne part.
- AAAA.M.N (stable) : manifeste et tête de CHANGELOG.md identiques, N à la suite des tags ;
  la release part après une CI verte. Une fois le tag posé, le plugin ne change plus sous
  ce numéro. VERSION, CHANGELOG.md, README.md, LICENSE, .claude/, .github/, scripts/, tests/,
  docs/ et pilotage/ ne comptent pas comme changement du plugin.
"""
import json
import os
import re
import subprocess
import sys

HORS_PLUGIN = ("VERSION", "CHANGELOG.md", "README.md", "LICENSE", ".claude/", ".github/",
               "scripts/", "tests/", "docs/", "pilotage/")
CALENDAIRE = r"(20\d\d)\.([1-9]|1[0-2])\.([1-9]\d*)"


def echouer(message):
    print(f"::error::{message}")
    sys.exit(1)


def git(*args):
    return subprocess.run(["git", *args], capture_output=True, text=True, check=True).stdout


def lire(chemin):
    with open(chemin, encoding="utf-8") as f:
        return f.read()


def main():
    version = lire("VERSION").strip()
    manifeste = json.loads(lire(".claude-plugin/plugin.json")).get("version", "")
    tags = set(git("tag", "--list", "v*").split())
    publiees = sorted(tuple(map(int, m.groups())) for t in tags
                      if (m := re.fullmatch("v" + CALENDAIRE, t)))
    dev = version.endswith(".9000")
    base = version.removesuffix(".9000")
    calendaire = re.fullmatch(CALENDAIRE, base)
    # Les anciens numéros (1.7.0) ne valent que comme base d'un .9000.
    if not calendaire and not (dev and re.fullmatch(r"[01]\.\d+\.\d+", base)):
        echouer(f"VERSION « {version} » : attendu AAAA.M.N ou AAAA.M.N.9000 (mois sans zéro).")
    if manifeste != base:
        echouer(f"manifeste plugin.json en {manifeste}, attendu {base} d'après VERSION.")
    for p in json.loads(lire(".claude-plugin/marketplace.json")).get("plugins", []):
        if p.get("version") not in (None, base):
            echouer(f"marketplace.json fixe {p['name']} en {p['version']}, attendu {base}.")

    if dev:
        if f"v{base}" not in tags:
            echouer(f"{version} : {base} n'a jamais été publiée.")
        if publiees and base != ".".join(map(str, publiees[-1])):
            echouer(f"{version} : le dernier tag est v{'.'.join(map(str, publiees[-1]))}.")
    else:
        tete = re.search(r"^## +(\S+)", lire("CHANGELOG.md"), re.M)
        if not tete or tete[1] != version:
            echouer(f"CHANGELOG.md doit avoir « ## {version} » en tête.")
        if f"v{version}" in tags:
            changes = [f for f in git("diff", "--name-only", f"v{version}").splitlines()
                       if not f.startswith(HORS_PLUGIN)]
            if changes:
                echouer(f"le plugin a changé depuis v{version} ({', '.join(changes)}) : "
                        f"mettez VERSION en {version}.9000.")
        else:
            annee, mois, n = map(int, calendaire.groups())
            suivant = max((t[2] for t in publiees if t[:2] == (annee, mois)), default=0) + 1
            if publiees and (annee, mois) < publiees[-1][:2]:
                echouer(f"{version} est antérieur au dernier tag.")
            if n != suivant:
                echouer(f"{version} : attendu {annee}.{mois}.{suivant}.")

    sortie = f"version={base}\npublier={'false' if dev else 'true'}\n"
    print(sortie, end="")
    if os.environ.get("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as f:
            f.write(sortie)


if __name__ == "__main__":
    main()
