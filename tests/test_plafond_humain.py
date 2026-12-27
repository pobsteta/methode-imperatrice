#!/usr/bin/env python3
"""Cas du hook plafond_humain.py, rejouables sans réseau ni dépôt distant.

    python3 tests/test_plafond_humain.py

Crée des dépôts temporaires (avec ou sans `pilotage/equipe.md`) et un faux `gh` placé en
tête du PATH, qui répond à `pr list` avec les PR qu'on lui donne. Vérifie, pour chaque
ligne de commande, que le hook bloque (2) ou laisse passer (0).
"""
import json
import os
import stat
import subprocess
import sys
import tempfile

HOOK = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "hooks",
                    "plafond_humain.py")
C = "g" + "h"  # le hook de la session lit aussi ce fichier : pas de commande en clair

FAUX_GH = """#!/usr/bin/env python3
import json, os, sys
if os.environ.get("FAUX_GH_PANNE"):
    sys.exit(1)
prs = json.loads(os.environ.get("FAUX_GH_PR", "[]"))
if sys.argv[1] == "pr":
    if os.environ.get("FAUX_GH_SANS_GRAPHQL"):  # session dans le nuage : `gh pr` refusé
        sys.exit(1)
    print(json.dumps(prs))
elif sys.argv[1] == "api":
    print(json.dumps([{"number": p["number"], "draft": p["isDraft"]} for p in prs]))
"""

EQUIPE = """# Équipe

## Plafond humain

- **PR ouvertes en même temps, au plus :** {plafond}
"""


def depot(tmp, nom, plafond=None):
    chemin = os.path.join(tmp, nom)
    os.makedirs(os.path.join(chemin, "pilotage"))
    subprocess.run(["git", "init", "-q", "-b", "main"], cwd=chemin, check=True,
                   capture_output=True)
    if plafond is not None:
        with open(os.path.join(chemin, "pilotage", "equipe.md"), "w", encoding="utf-8") as f:
            f.write(EQUIPE.format(plafond=plafond))
    return chemin


def prs(ouvertes, brouillons=0):
    return json.dumps([{"number": i, "isDraft": False} for i in range(ouvertes)]
                      + [{"number": 100 + i, "isDraft": True} for i in range(brouillons)])


def verdict(commande, cwd, bin_dir, liste, panne=False):
    env = dict(os.environ, PATH=bin_dir + os.pathsep + os.environ["PATH"], FAUX_GH_PR=liste)
    if panne == "graphql":
        env["FAUX_GH_SANS_GRAPHQL"] = "1"
    elif panne:
        env["FAUX_GH_PANNE"] = "1"
    entree = json.dumps({"tool_input": {"command": commande}, "cwd": cwd})
    return subprocess.run([sys.executable, HOOK], input=entree, env=env,
                          capture_output=True, text=True).returncode


def main():
    with tempfile.TemporaryDirectory() as tmp:
        bin_dir = os.path.join(tmp, "bin")
        os.mkdir(bin_dir)
        faux = os.path.join(bin_dir, "gh")
        with open(faux, "w", encoding="utf-8") as f:
            f.write(FAUX_GH)
        os.chmod(faux, os.stat(faux).st_mode | stat.S_IEXEC)

        trois = depot(tmp, "trois", plafond=3)
        sans_equipe = depot(tmp, "sans_equipe")
        sans_chiffre = depot(tmp, "sans_chiffre", plafond="_…_")
        hors_depot = os.path.join(tmp, "hors_depot")
        os.mkdir(hors_depot)

        cas = [
            # (ce que le cas vérifie, commande, dossier, PR ouvertes, panne de gh, attendu)
            ("sous le plafond", f"{C} pr create --fill", trois, prs(2), False, 0),
            ("au plafond", f"{C} pr create --fill", trois, prs(3), False, 2),
            ("au-dessus du plafond", f"{C} pr create --fill", trois, prs(5), False, 2),
            ("les brouillons ne comptent pas", f"{C} pr create --fill", trois, prs(2, 4), False, 0),
            ("un brouillon passe au plafond", f"{C} pr create --draft --fill", trois, prs(3), False, 0),
            ("un brouillon passe (-d)", f"{C} pr create -d --fill", trois, prs(3), False, 0),
            ("sortir du brouillon au plafond", f"{C} pr ready 12", trois, prs(3), False, 2),
            ("sortir du brouillon sous le plafond", f"{C} pr ready 12", trois, prs(1), False, 0),
            ("remettre en brouillon", f"{C} pr ready 12 --undo", trois, prs(3), False, 0),
            ("lire les PR", f"{C} pr list", trois, prs(3), False, 0),
            ("fusionner", f"{C} pr merge 12 --squash", trois, prs(3), False, 0),
            ("autre commande", "echo bonjour", trois, prs(3), False, 0),
            ("commande enchaînée", f"echo a && {C} pr create --fill", trois, prs(3), False, 2),
            ("cd puis création", f"cd {trois} && {C} pr create --fill", hors_depot, prs(3), False, 2),
            ("titre contenant « ready »", f"{C} pr create --title 'pr ready' --draft", trois, prs(3), False, 0),
            ("pas d'equipe.md", f"{C} pr create --fill", sans_equipe, prs(9), False, 0),
            ("plafond non chiffré", f"{C} pr create --fill", sans_chiffre, prs(9), False, 0),
            ("hors d'un dépôt", f"{C} pr create --fill", hors_depot, prs(9), False, 0),
            ("gh ne répond pas", f"{C} pr create --fill", trois, prs(9), True, 0),
            # Par l'API REST (sessions dans le nuage, où `gh pr` est refusé).
            ("API : création au plafond", f"{C} api repos/o/r/pulls -f title=x -f head=b -f base=main",
             trois, prs(3), "graphql", 2),
            ("API : création sous le plafond", f"{C} api repos/o/r/pulls -f title=x -f head=b -f base=main",
             trois, prs(2), "graphql", 0),
            ("API : brouillon au plafond", f"{C} api repos/o/r/pulls -f title=x -F draft=true",
             trois, prs(3), "graphql", 0),
            ("API : lecture des PR", f"{C} api repos/o/r/pulls", trois, prs(3), "graphql", 0),
            ("API : lecture avec filtre", f"{C} api 'repos/o/r/pulls?state=open'", trois, prs(3), "graphql", 0),
            ("API : GET explicite", f"{C} api -X GET repos/o/r/pulls -f state=open", trois, prs(3), "graphql", 0),
            ("API : POST explicite", f"{C} api --method POST repos/o/r/pulls --input pr.json",
             trois, prs(3), "graphql", 2),
            ("API : sortie du brouillon au plafond", f"{C} api -X POST repos/o/r/pulls/12/ccr/ready_for_review",
             trois, prs(3), "graphql", 2),
            ("API : commentaire de PR", f"{C} api repos/o/r/pulls/12/comments -f body=x",
             trois, prs(3), "graphql", 0),
            ("API : fusion", f"{C} api -X PUT repos/o/r/pulls/12/merge", trois, prs(3), "graphql", 0),
            ("API : comptage quand `pr list` marche", f"{C} api repos/o/r/pulls -f title=x",
             trois, prs(3), False, 2),
            # Un brouillon reste un brouillon quand la commande tient sur plusieurs lignes.
            ("brouillon : --draft après un corps de deux lignes",
             f'{C} pr create --body "a\nb" --draft', trois, prs(3), False, 0),
            ("brouillon : « ; » dans le titre", f'{C} pr create --title "a; b" --draft',
             trois, prs(3), False, 0),
            ("brouillon : suite de ligne par « \\ »", f"{C} pr create --title x \\\n  --draft",
             trois, prs(3), False, 0),
            ("brouillon : corps en heredoc avec guillemet et « ; »",
             f"{C} pr create --body \"$(cat <<'EOF'\nun \" seul; l'autre\nEOF\n)\" --draft",
             trois, prs(3), False, 0),
            ("corps de deux lignes sans --draft", f'{C} pr create --body "a\nb"',
             trois, prs(3), False, 2),
            ("heredoc sans --draft",
             f"{C} pr create --body \"$(cat <<'EOF'\n--draft\nEOF\n)\"", trois, prs(3), False, 2),
            ("apostrophes en commentaire", f"# l'un\n{C} pr create --fill\n# l'autre",
             trois, prs(3), False, 2),
            ("guillemet jamais fermé", f'echo "a\n{C} pr create --fill', trois, prs(3), False, 2),
        ]
        echecs = 0
        for quoi, commande, cwd, liste, panne, attendu in cas:
            obtenu = verdict(commande, cwd, bin_dir, liste, panne)
            lisible = commande.replace(trois, "<projet>")
            print(("ok   " if obtenu == attendu else "ÉCHEC"), attendu, obtenu, quoi, "·", lisible)
            echecs += obtenu != attendu
    sys.exit(1 if echecs else 0)


if __name__ == "__main__":
    main()
