#!/usr/bin/env python3
"""Mission 410 : la fiche pose d'avance les pannes et le chemin de l'utilisateur (hors livre).

    python3 tests/test_pannes_chemin.py
"""
import os
import re
import sys

RACINE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
PANNES, CHEMIN = "« Si ça s'arrête en route »", "« Chemin de l'utilisateur »"


def lire(chemin):
    with open(os.path.join(RACINE, chemin), encoding="utf-8") as f:
        return re.sub(r"\s+", " ", f.read())


ATTENDUS = {
    "skills/mission/fiche-mission.md": [
        "## Si ça s'arrête en route", "## Chemin de l'utilisateur", "calcul long",
        "écriture de données", "publication", "Interrompu au milieu", "Relancé",
        "Lancé deux fois en même temps", "Service extérieur en panne ou lent",
        "Numéro sauté ou déjà pris", "un test par cas", "Cas sans objet", "clic par clic",
        "vraies données", "chemin entier", "sans objet"],
    "skills/mission/SKILL.md": [PANNES, CHEMIN, "avant de confier"],
    "agents/dev.md": [PANNES, CHEMIN, "un test par cas, vu rouge"],
    "agents/testeur.md": [PANNES, CHEMIN, "un test par cas, vu rouge"],
    "agents/relecteur.md": [PANNES, CHEMIN, "un cas oublié", "code brut", "anglais",
                            "bouton qui n'existe pas"],
    "skills/bilan/SKILL.md": ["actions du bilan précédent", "une par une", "preuve",
                              "carte du kanban **le jour même**"],
    "skills/boucle/SKILL.md": ["« Bilan en retard » l'emporte toujours",
                               "« ligne « bilan » non lue »"],
    # La colonne « Mission » seule se coupe n'importe où : les autres gardent leurs mots.
    "skills/kanban/gabarit.html": ["overflow-wrap:break-word}td.m{overflow-wrap:anywhere}",
                                   '<td class="m">'],
}

erreurs = [f"{chemin} : manque « {m} »" for chemin, marques in ATTENDUS.items()
           for m in marques if m not in lire(chemin)]
for e in erreurs:
    print("ÉCHEC", e)
print(f"test_pannes_chemin : {len(erreurs)} échec(s)")
sys.exit(1 if erreurs else 0)
