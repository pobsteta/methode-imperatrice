#!/usr/bin/env python3
"""Hook PreToolUse (Bash) : le plafond humain est câblé.

Méthode de l'Impératrice, fiche n° 13 : « la toupie ne se fatigue pas, mais les Hommes
si ». Le nombre de PR qui attendent Pascal est plafonné dans `pilotage/equipe.md`
(« PR ouvertes en même temps, au plus »). Jusqu'à la 1.3.0, ce plafond était une consigne
de `/boucle` : un interdit écrit au crayon (fiche n° 15). Ce hook le câble.

Refuse, quand le nombre de PR ouvertes hors brouillon atteint le plafond :
- `gh pr create` (hors brouillon) et `gh pr ready` ;
- leurs équivalents par l'API REST, seuls permis là où `gh pr` est refusé (sessions de
  Claude Code dans le nuage) : `gh api repos/O/R/pulls` avec des champs (hors
  `draft=true`) et `gh api repos/O/R/pulls/N/ccr/ready_for_review`.
Il compte TOUTES les PR ouvertes hors brouillon du dépôt, PR de pilotage comprises.
La ligne n'est lue que si elle est écrite telle quelle, gras compris, le chiffre après
les deux étoiles fermantes :
    - **PR ouvertes en même temps, au plus :** 3
Un plafond écrit autrement n'est pas câblé.

Une PR en brouillon n'attend pas encore Pascal : elle passe, et c'est sa sortie du
brouillon qui est comptée.

Compte les PR par `gh pr list`, et à défaut par l'API REST.
Laisse passer, sans rien dire, quand il ne sait pas : pas de `pilotage/equipe.md`, pas de
plafond chiffré, ou `gh` qui ne répond d'aucune des deux façons. Une PR ouverte
autrement que par `gh` dans Bash (outil MCP, site) lui échappe.
Code de sortie 2 = l'action est bloquée ; le message part vers l'agent.
"""
import json
import os
import re
import shlex
import subprocess
import sys

PLAFOND = re.compile(r"PR ouvertes en même temps, au plus\s*:\s*\*\*\s*(\d+)")
API_PULLS = re.compile(r"^/?repos/[^/]+/[^/]+/pulls/?$")
API_READY = re.compile(r"^/?repos/[^/]+/[^/]+/pulls/\d+/ccr/ready_for_review/?$")
CHAMPS = ("-f", "-F", "--field", "--raw-field", "--input")
# Le corps d'une PR écrit par `$(cat <<EOF … EOF)` : du texte, pas des commandes.
CORPS_HEREDOC = re.compile(
    r"\$\(\s*cat\s+<<-?\s*(['\"]?)(\w+)\1\n.*?\n[ \t]*\2[ \t]*\n\s*\)", re.S)


def morceaux(commande):
    """Les commandes de la ligne, coupées à `&&`, `||`, `;` et fin de ligne hors
    guillemets. Guillemet jamais fermé : on coupe partout, pour ne rien laisser caché."""
    texte = CORPS_HEREDOC.sub("corps", commande)
    trouves, courant, guillemet, i = [], "", None, 0
    while i < len(texte):
        c = texte[i]
        if c == "\\" and guillemet != "'":
            suite = texte[i:i + 2]
            courant += "" if suite == "\\\n" else suite
            i += 2
            continue
        if guillemet:
            guillemet = None if c == guillemet else guillemet
        elif c in "'\"":
            guillemet = c
        elif c == "#" and (not courant or courant[-1] in " \t"):
            while i < len(texte) and texte[i] != "\n":
                i += 1
            continue
        elif c in ";\n" or texte[i:i + 2] in ("&&", "||"):
            trouves.append(courant)
            courant = ""
            i += 1 if c in ";\n" else 2
            continue
        courant += c
        i += 1
    if guillemet:
        return re.split(r"&&|\|\||;|\n", texte)
    return trouves + [courant]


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


def gh_json(arguments, cwd):
    """La sortie JSON de `gh ARGUMENTS`, ou None s'il ne répond pas."""
    try:
        r = subprocess.run(["gh", *arguments], cwd=cwd, capture_output=True, text=True,
                           timeout=12)
        return json.loads(r.stdout) if r.returncode == 0 else None
    except Exception:
        return None


def pr_en_attente(cwd):
    """Nombre de PR ouvertes hors brouillon, ou None si `gh` ne répond pas."""
    prs = gh_json(["pr", "list", "--state", "open", "--limit", "200",
                   "--json", "number,isDraft"], cwd)
    if isinstance(prs, list):
        return sum(1 for pr in prs if not pr.get("isDraft"))
    # `gh pr` refusé (pas de GraphQL) : la même question à l'API REST.
    prs = gh_json(["api", "repos/{owner}/{repo}/pulls?state=open&per_page=100"], cwd)
    if isinstance(prs, list):
        return sum(1 for pr in prs if not pr.get("draft"))
    return None


def methode_http(arguments):
    """La méthode demandée à `gh api` (-X, --method), en majuscules, ou None."""
    for i, a in enumerate(arguments):
        if a in ("-X", "--method") and i + 1 < len(arguments):
            return arguments[i + 1].upper()
        if a.startswith("--method="):
            return a.split("=", 1)[1].upper()
        if a.startswith("-X") and len(a) > 2:
            return a[2:].upper()
    return None


def demande_une_relecture(mots):
    """Ouvrir une PR hors brouillon, ou la sortir du brouillon : par `gh pr` ou `gh api`."""
    if len(mots) < 3 or mots[0] != "gh":
        return False
    if mots[1] == "pr":
        if mots[2] in ("create", "new"):
            return not any(a in ("-d", "--draft") or a.startswith("--draft=")
                           for a in mots[3:])
        if mots[2] == "ready":
            return "--undo" not in mots[3:]
        return False
    if mots[1] != "api":
        return False
    arguments = mots[2:]
    methode = methode_http(arguments)
    if any(API_READY.match(a) for a in arguments):
        return methode in (None, "POST")
    if any(API_PULLS.match(a) for a in arguments):
        # `gh api` passe en POST dès qu'un champ est donné ; sans champ, c'est une lecture.
        ecrit = methode == "POST" or (methode is None and any(a in CHAMPS for a in arguments))
        return ecrit and "draft=true" not in arguments
    return False


def main():
    try:
        entree = json.load(sys.stdin)
    except Exception:
        sys.exit(0)
    commande = (entree.get("tool_input") or {}).get("command", "") or ""
    cwd = entree.get("cwd") or None

    for morceau in morceaux(commande):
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
            f"PR refusée : {en_attente} PR en attente de Pascal, et le plafond humain "
            f"de pilotage/equipe.md est de {limite}. La toupie ne se fatigue pas, mais "
            "les Hommes si : n'ouvre rien, dis-le à Pascal en quatre temps et propose de "
            "relire plutôt que de produire. Une PR en brouillon reste permise. "
            "Le plafond ne se change que dans pilotage/equipe.md, par Pascal.",
            file=sys.stderr,
        )
        sys.exit(2)
    sys.exit(0)


if __name__ == "__main__":
    main()
