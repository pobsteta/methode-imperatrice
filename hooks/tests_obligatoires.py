#!/usr/bin/env python3
"""Hook Stop / SubagentStop : pas de « terminé » sans tests verts.

Méthode de l'Impératrice, fiche n° 15 : « avec l'IA, et surtout avec elle, les tests
sont obligatoires ». Si du code a changé (hors docs/, pilotage/ et .claude/) et que la commande
de tests du projet est définie dans .claude/test-command, on la lance ; si elle
échoue, l'agent ne peut pas s'arrêter et reçoit la sortie des tests.
Au second arrêt (l'agent repart déjà à cause de ce hook), on le laisse finir pour éviter
la boucle sans fin, mais si les tests sont encore rouges, on l'inscrit au journal
(arbitrage de Pascal, brief v0.2.0) : la mission n'est pas vérifiée, et cela se voit.
Si un autre lancement des tests tient le verrou au-delà du budget, le hook le traite
comme des tests trop longs : arrêt bloqué en le disant, ou inscrit au journal au second.
Tant que la stack n'est pas choisie (pas de .claude/test-command), le hook ne fait rien.
Si .claude/test-command-hook existe et n'est pas vide, le hook lance cette commande courte à la
place (suite complète plus longue que le budget). Son vert n'est PAS le vert complet : « terminé »
d'une mission et fusion demandent toujours .claude/test-command. Seul, sans lui, il est ignoré.
Viser bien moins que 630 s : le hook tourne à chaque fin de réponse, en nice 15, sur le quart
des processeurs.
Les tests tournent dans leur propre session (groupe de processus) : au délai, et si le hook
est lui-même interrompu (SIGTERM, SIGINT, SIGHUP), tout le groupe reçoit SIGTERM puis SIGKILL,
petits-enfants compris (mission 354) ; aucune suite ne survit au hook.
L'arbre testé est celui de `cwd` de la session (CLAUDE_PROJECT_DIR ne sert qu'à lire
les fichiers de commande) : depuis un worktree de run, ce sont ses fichiers modifiés qui comptent.
Le hook ne connaît aucun domaine : l'environnement propre au projet (ANDROID_HOME par
exemple) s'écrit dans sa commande de tests ou dans ses réglages locaux (ADR 0001).
"""
import datetime
import json
import os
import signal
import subprocess
import sys
import time

# Attente du verrou et tests partagent ce budget, en secondes. Il reste sous le
# « timeout » de 660 s de hooks/hooks.json : au-delà, Claude Code couperait le hook et
# l'agent s'arrêterait sans vérification (mission 012). La variable
# IMPERATRICE_BUDGET_TESTS ne sert qu'aux tests du hook : elle ne peut que réduire le
# budget, jamais le porter au-delà de BUDGET.
BUDGET = 630
JOURNAL = os.path.join("pilotage", "journal.md")
# Priorité basse par défaut (mission 280) : une fin de session ne doit pas faire chauffer
# la machine. IMPERATRICE_NICE (0 à 19, 0 = comme avant) et IMPERATRICE_COEURS (un nombre,
# 0 = sans limite ; défaut : le quart des processeurs logiques disponibles). Un réglage invalide donne un
# avertissement et la valeur par défaut, jamais un blocage de l'agent.
NICE_DEFAUT = 15


def reglage_nice():
    brut = os.environ.get("IMPERATRICE_NICE")
    if brut is None or brut.strip() == "":
        return NICE_DEFAUT
    try:
        valeur = int(brut)
        if 0 <= valeur <= 19:
            return valeur
    except ValueError:
        pass
    print(f"IMPERATRICE_NICE={brut!r} invalide (entier de 0 à 19) : {NICE_DEFAUT} utilisé.",
          file=sys.stderr)
    return NICE_DEFAUT


def reglage_coeurs():
    """Liste des cœurs autorisés aux tests, ou None pour ne rien limiter."""
    if not hasattr(os, "sched_getaffinity") or not hasattr(os, "sched_setaffinity"):
        return None  # macOS : pas d'affinité, on ne limite rien et on n'échoue pas
    try:
        dispo = sorted(os.sched_getaffinity(0))
    except Exception:
        return None
    defaut = max(1, len(dispo) // 4)
    nombre = defaut
    brut = os.environ.get("IMPERATRICE_COEURS")
    if brut is not None and brut.strip() != "":
        try:
            nombre = int(brut)
            if nombre < 0:
                raise ValueError
        except ValueError:
            print(f"IMPERATRICE_COEURS={brut!r} invalide (entier, 0 = sans limite) : "
                  f"{defaut} cœur(s) utilisé(s).", file=sys.stderr)
            nombre = defaut
    if nombre == 0 or nombre >= len(dispo):
        return None
    return dispo[:nombre]


def preparer_priorite(nice, coeurs):
    """Fonction exécutée dans le processus des tests, avant la commande : sa descendance
    en hérite. Le hook lui-même n'est pas touché. Une erreur ne bloque jamais."""
    def appliquer():
        try:
            if nice:
                os.nice(nice)
        except Exception:
            pass
        try:
            if coeurs:
                os.sched_setaffinity(0, coeurs)
        except Exception:
            pass
    return appliquer


DELAI_SIGKILL = 5  # secondes entre SIGTERM et SIGKILL


def tuer_groupe(proc):
    """SIGTERM au groupe de processus des tests, puis SIGKILL s'il en reste. Ne lève jamais."""
    pgid = proc.pid  # start_new_session : le chef du groupe est le shell lancé
    try:
        os.killpg(pgid, signal.SIGTERM)
    except (ProcessLookupError, PermissionError):
        return
    fin = time.monotonic() + DELAI_SIGKILL
    while time.monotonic() < fin:
        try:
            proc.wait(timeout=0.1)  # récolte le chef, qui sinon resterait zombie
        except subprocess.TimeoutExpired:
            pass
        try:
            os.killpg(pgid, 0)
        except ProcessLookupError:
            return
    try:
        os.killpg(pgid, signal.SIGKILL)
    except (ProcessLookupError, PermissionError):
        pass


def lancer_tests(commande, cwd, priorite, delai):
    """Lance la commande dans sa propre session. Renvoie (code, sortie) ; lève
    subprocess.TimeoutExpired au délai. Dans tous les cas, plus aucun processus du groupe
    ne reste à la sortie."""
    proc = None
    recus = []  # signaux arrivés pendant Popen, avant que le groupe soit connu
    precedents = {}

    def abandon(signum, _cadre):
        if proc is None:
            recus.append(signum)  # noté : traité dès que Popen rend la main (mission 360)
            return
        tuer_groupe(proc)
        sys.exit(128 + signum)

    def armer():
        for sig in (signal.SIGTERM, signal.SIGINT, signal.SIGHUP):
            precedents[sig] = signal.signal(sig, abandon)

    def preparer():
        # Dans l'enfant, avant la commande : il retrouve les réglages reçus par le hook
        # (un SIGHUP ignoré, par nohup, le reste).
        for sig, ancien in precedents.items():
            if ancien is not None:
                signal.signal(sig, ancien)
        if priorite:
            priorite()

    posix = os.name == "posix"
    try:
        if posix:
            armer()  # avant Popen : aucun instant où la suite existe sans gestionnaire
        proc = subprocess.Popen(
            commande, shell=True, cwd=cwd, preexec_fn=preparer if posix else priorite,
            start_new_session=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
        )
        if not posix:
            armer()
        if recus:
            abandon(recus[0], None)
        sortie, erreur = proc.communicate(timeout=delai)
        return proc.returncode, (sortie or "") + "\n" + (erreur or "")
    finally:
        if proc is not None:
            tuer_groupe(proc)  # un petit-enfant resté après la fin du shell est tué aussi
        for sig, ancien in precedents.items():
            signal.signal(sig, ancien)
        if proc is None and recus:
            sys.exit(128 + recus[0])  # Popen a échoué : le signal reçu reste honoré


def inscrire_au_journal(racine, commande, motif):
    """Ajoute une ligne datée en fin de journal, s'il existe (on ne le crée pas)."""
    chemin = os.path.join(racine, JOURNAL)
    if not os.path.isfile(chemin):
        return
    with open(chemin, encoding="utf-8") as f:
        fin = f.read()[-1:]
    ligne = (f"{datetime.date.today().isoformat()} · hook tests_obligatoires · — · "
             f"arrêt accepté au second essai sans tests verts ({motif}, `{commande}`) : "
             "mission non vérifiée, à reprendre.\n")
    with open(chemin, "a", encoding="utf-8") as f:
        f.write(("\n" if fin not in ("", "\n") else "") + ligne)


def lire_commande(racine, nom):
    """Contenu de .claude/<nom> sans blancs autour ; chaîne vide si le fichier manque."""
    chemin = os.path.join(racine, ".claude", nom)
    if not os.path.isfile(chemin):
        return ""
    with open(chemin, encoding="utf-8") as f:
        return f.read().strip()


def main():
    try:
        entree = json.load(sys.stdin)
    except Exception:
        entree = {}
    # Si l'agent repart déjà à cause de ce hook, on le laissera finir (pas de boucle sans
    # fin), mais des tests encore rouges seront inscrits au journal.
    second_arret = bool(entree.get("stop_hook_active"))

    racine = os.environ.get("CLAUDE_PROJECT_DIR") or entree.get("cwd") or os.getcwd()
    cwd = entree.get("cwd") or racine
    # La commande complète définit seule les tests du projet : sans elle, rien, même si la
    # commande rapide existe (mission 358).
    commande = lire_commande(racine, "test-command")
    if not commande:
        sys.exit(0)
    rapide = lire_commande(racine, "test-command-hook")
    precision = ""  # ajoutée aux messages de blocage, seulement avec la commande rapide
    if rapide:
        commande = rapide
        precision = (f"\nCommande lancée : `{rapide}` (.claude/test-command-hook, rapide). Même "
                     "verte, elle ne remplace pas .claude/test-command, exigée avant « terminé » "
                     "et avant la fusion.")

    try:
        statut = subprocess.run(
            ["git", "status", "--porcelain"], cwd=cwd,
            capture_output=True, text=True, timeout=10,
        ).stdout.splitlines()
    except Exception:
        sys.exit(0)
    code_modifie = [
        l for l in statut
        if not l[3:].startswith(("docs/", "pilotage/", ".claude/", "README", "CLAUDE.md"))
    ]
    if not code_modifie:
        sys.exit(0)

    budget = BUDGET
    try:
        budget = min(BUDGET, max(1, int(os.environ.get("IMPERATRICE_BUDGET_TESTS", BUDGET))))
    except ValueError:
        pass
    debut = time.monotonic()

    # Deux lancements des tests dans le même dépôt se gênent (fichiers de build tronqués,
    # incident du 2026-10-16) : un verrou par dossier git fait attendre le second, dans
    # la limite du budget. POSIX seulement (fcntl) ; ailleurs, il est ignoré.
    verrou = None
    verrou_occupe = False
    try:
        dossier_git = subprocess.run(
            ["git", "rev-parse", "--absolute-git-dir"], cwd=cwd,
            capture_output=True, text=True, timeout=10,
        ).stdout.strip()
        if dossier_git:
            import fcntl
            verrou = open(os.path.join(dossier_git, "imperatrice-tests.lock"), "w")
            while True:
                try:
                    fcntl.flock(verrou, fcntl.LOCK_EX | fcntl.LOCK_NB)
                    break
                except BlockingIOError:
                    if time.monotonic() - debut >= budget:
                        verrou_occupe = True
                        break
                    time.sleep(1)
    except Exception:
        verrou = None

    attente = int(time.monotonic() - debut)
    if verrou_occupe:
        if second_arret:
            inscrire_au_journal(racine, commande,
                                f"verrou des tests occupé plus de {attente} s, tests non lancés")
            sys.exit(0)
        print(f"Un autre lancement des tests tient le verrou depuis plus de {attente} s : "
              "impossible de vérifier. Dis-le à l'orchestrateur, ne déclare pas la mission "
              "terminée.", file=sys.stderr)
        sys.exit(2)

    restant = max(1, budget - attente)
    priorite = None
    if os.name == "posix":
        priorite = preparer_priorite(reglage_nice(), reglage_coeurs())
    try:
        code, sortie = lancer_tests(commande, cwd, priorite, restant)
    except subprocess.TimeoutExpired:
        motif = f"délai de {restant} s dépassé"
        if attente:
            motif += f" après {attente} s d'attente du verrou"
        if second_arret:
            inscrire_au_journal(racine, commande, motif)
            sys.exit(0)
        print(f"Tests trop longs ({motif}) : impossible de vérifier. "
              "Dis-le à l'orchestrateur, ne déclare pas la mission terminée." + precision,
              file=sys.stderr)
        sys.exit(2)

    if code != 0:
        if second_arret:
            inscrire_au_journal(racine, commande, f"tests rouges, code {code}")
            sys.exit(0)
        sortie = sortie[-3000:]
        print(
            "Mission non terminée : les tests échouent (« un code qui a l'air juste "
            "n'est pas un code vérifié »). Corrige ou dis ce qui bloque." + precision
            + "\n\n" + sortie,
            file=sys.stderr,
        )
        sys.exit(2)
    sys.exit(0)


if __name__ == "__main__":
    main()
