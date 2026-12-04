#!/usr/bin/env python3
"""Hook PreToolUse (Bash) : le plafond humain est câblé.

Méthode de l'Impératrice, fiche n° 13 : « la toupie ne se fatigue pas, mais les Hommes
si ». Le nombre de PR qui attendent Pascal est plafonné dans `pilotage/equipe.md`
(« PR ouvertes en même temps, au plus »). Jusqu'à la 1.1.0, ce plafond était une consigne
de `/boucle` : un interdit écrit au crayon (fiche n° 15). Ce hook le câble.

Refuse : `gh pr create` (hors brouillon) et `gh pr ready` quand le nombre de PR ouvertes
hors brouillon atteint le plafond. Une PR en brouillon n'attend pas encore Pascal : elle
passe, et c'est sa sortie du brouillon qui est comptée.

Laisse passer, sans rien dire, quand il ne sait pas : pas de `pilotage/equipe.md`, pas de
plafond chiffré, ou `gh` qui ne répond pas (la commande de l'agent échouera alors
d'elle-même). Une PR ouverte autrement que par `gh` dans Bash lui échappe.
Code de sortie 2 = l'action est bloquée ; le message part vers l'agent.
"""
import json
import os
import re
import shlex
import subprocess
import sys

PLAFOND = re.compile(r"PR ouvertes en même temps, au plus\s*:\s*\*\*\s*(\d+)")


def mots_de(morceau):
    try:
        return shlex.split(morceau)
    except ValueError:
        return morceau.split()


def resoudre(base, chemin):
    chemin = os.path.expandvars(os.path.expanduser(chemin))
    return os.path.normpath(os.path.join(base or os.getcwd(), chemin))


def racine(cwd):
    """Racine du dépôt (ou du worktree) qui contient `cwd`, ou None."""
    try:
        r = subprocess.run(["git", "rev-parse", "--show-toplevel"],
                           cwd=cwd, capture_output=True, text=True, timeout=5)
    except Exception:
        return None
    return r.stdout.strip() if r.returncode == 0 and r.stdout.strip() else None


def plafond(cwd):
    """Le plafond écrit dans pilotage/equipe.md, ou None s'il n'y en a pas."""
    base = racine(cwd)
    if not base:
        return None
    try:
        with open(os.path.join(base, "pilotage", "equipe.md"), encoding="utf-8") as f:
            trouve = PLAFOND.search(f.read())
    except OSError:
        return None
    return int(trouve.group(1)) if trouve else None


def pr_en_attente(cwd):
    """Nombre de PR ouvertes hors brouillon, ou None si `gh` ne répond pas."""
    try:
        r = subprocess.run(
            ["gh", "pr", "list", "--state", "open", "--limit", "200",
             "--json", "number,isDraft"],
            cwd=cwd, capture_output=True, text=True, timeout=20,
        )
        if r.returncode != 0:
            return None
        return sum(1 for pr in json.loads(r.stdout) if not pr.get("isDraft"))
    except Exception:
        return None


def demande_une_relecture(mots):
    """`gh pr create` hors brouillon, ou `gh pr ready` (hors --undo)."""
    if len(mots) < 3 or mots[0] != "gh" or mots[1] != "pr":
        return False
    if mots[2] in ("create", "new"):
        return not any(a in ("-d", "--draft") or a.startswith("--draft=") for a in mots[3:])
    if mots[2] == "ready":
        return "--undo" not in mots[3:]
    return False


def main():
    try:
        entree = json.load(sys.stdin)
    except Exception:
        sys.exit(0)
    commande = (entree.get("tool_input") or {}).get("command", "") or ""
    cwd = entree.get("cwd") or None

    for morceau in re.split(r"&&|\|\||;|\n", commande):
        mots = mots_de(morceau.strip())
        if not mots:
            continue
        if mots[0] == "cd":
            cwd = resoudre(cwd, mots[1] if len(mots) > 1 else "~")
            continue
        if not demande_une_relecture(mots):
            continue
        limite = plafond(cwd)
        if limite is None:
            continue
        en_attente = pr_en_attente(cwd)
        if en_attente is None or en_attente < limite:
            continue
        print(
            f"PR refusée : {en_attente} PR attendent déjà Pascal, et le plafond humain "
            f"de pilotage/equipe.md est de {limite}. La toupie ne se fatigue pas, mais "
            "les Hommes si : n'ouvre rien, dis-le à Pascal en quatre temps et propose de "
            "relire plutôt que de produire. Une PR en brouillon (--draft) reste permise. "
            "Le plafond ne se change que dans pilotage/equipe.md, par Pascal.",
            file=sys.stderr,
        )
        sys.exit(2)
    sys.exit(0)


if __name__ == "__main__":
    main()
