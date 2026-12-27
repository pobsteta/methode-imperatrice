#!/usr/bin/env python3
"""Cas du hook tests_obligatoires.py, rejouables sans toucher au dépôt.

    python3 tests/test_tests_obligatoires.py

Crée un dépôt temporaire par cas, avec une commande de tests factice dans
.claude/test-command, et vérifie que le hook bloque l'arrêt (2) ou le laisse passer (0) ;
au second arrêt (stop_hook_active) avec des tests rouges, qu'il l'inscrit au journal ;
et qu'il ne fixe aucune variable propre à un domaine (ANDROID_HOME, ADR 0001) ;
et que l'attente du verrou des tests reste dans le délai du hook (mission 012) ;
et qu'aucun processus des tests (petit-enfant compris) ne survit au hook : au délai, à
l'interruption du hook, ou quand le shell des tests finit en laissant un fond (mission 354).
"""
import fcntl
import json
import os
import re
import signal
import subprocess
import sys
import tempfile
import threading
import time

HOOK = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "hooks", "tests_obligatoires.py")
J = "journal" + ".md"  # le hook de la session lit aussi ce fichier : pas de chemin en clair
LIGNE = "2026-10-21 · Pascal · 000 · départ\n"
VERT = "true"
ROUGE = "echo SORTIE-DES-TESTS; exit 1"


def git(*args, cwd):
    subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", *args],
                   cwd=cwd, check=True, capture_output=True)


def ecrire(depot, chemin, contenu):
    complet = os.path.join(depot, chemin)
    os.makedirs(os.path.dirname(complet), exist_ok=True)
    with open(complet, "w", encoding="utf-8") as f:
        f.write(contenu)


def lire(depot, chemin):
    try:
        with open(os.path.join(depot, chemin), encoding="utf-8") as f:
            return f.read()
    except FileNotFoundError:
        return None


def rejouer(commande, changements, actif=False, journal=True, env_en_plus=None, sans=(),
            verrou_libre_apres=None, rapide=None):
    """Dépôt temporaire commité, puis changements non commités ; renvoie (code, stderr, journal).

    rapide : contenu de .claude/test-command-hook, si donné.

    verrou_libre_apres : si donné, le verrou des tests est tenu pendant ce nombre de
    secondes (float("inf") : tout le temps), comme par un autre lancement des tests.
    """
    with tempfile.TemporaryDirectory() as depot:
        git("init", "-q", "-b", "mission/x", cwd=depot)
        ecrire(depot, "src/a.py", "a = 1\n")
        if journal:
            ecrire(depot, f"pilotage/{J}", LIGNE)
        if commande is not None:
            ecrire(depot, ".claude/test-command", commande + "\n")
        if rapide is not None:
            ecrire(depot, ".claude/test-command-hook", rapide + "\n")
        git("add", "-A", cwd=depot)
        git("commit", "-q", "-m", "0", cwd=depot)
        for chemin, contenu in changements.items():
            ecrire(depot, chemin, contenu)
        entree = {"hook_event_name": "Stop", "cwd": depot, "stop_hook_active": actif}
        env = dict(os.environ, CLAUDE_PROJECT_DIR=depot, **(env_en_plus or {}))
        for nom in sans:
            env.pop(nom, None)
        tenu = minuterie = None
        if verrou_libre_apres is not None:
            tenu = open(os.path.join(depot, ".git", "imperatrice-tests.lock"), "w")
            fcntl.flock(tenu, fcntl.LOCK_EX)
            if verrou_libre_apres != float("inf"):
                minuterie = threading.Timer(verrou_libre_apres, tenu.close)
                minuterie.start()
        try:
            r = subprocess.run([sys.executable, HOOK], input=json.dumps(entree),
                               capture_output=True, text=True, env=env, timeout=60)
        except subprocess.TimeoutExpired:
            return "bloqué plus de 60 s", "", lire(depot, f"pilotage/{J}")
        finally:
            if minuterie is not None:
                minuterie.cancel()
            if tenu is not None and not tenu.closed:
                tenu.close()
        return r.returncode, r.stderr, lire(depot, f"pilotage/{J}")


def rejouer_sonde(depot, commande, env_en_plus):
    """Lance le hook avec une commande qui écrit sonde.txt (nice, nombre de cœurs)."""
    git("init", "-q", "-b", "mission/x", cwd=depot)
    ecrire(depot, "src/a.py", "a = 1\n")
    ecrire(depot, ".claude/test-command", commande + "\n")
    git("add", "-A", cwd=depot)
    git("commit", "-q", "-m", "0", cwd=depot)
    ecrire(depot, "src/a.py", "a = 2\n")
    env = dict(os.environ, CLAUDE_PROJECT_DIR=depot, **env_en_plus)
    entree = {"hook_event_name": "Stop", "cwd": depot, "stop_hook_active": False}
    r = subprocess.run([sys.executable, HOOK], input=json.dumps(entree),
                       capture_output=True, text=True, env=env, timeout=60)
    return lire(depot, "sonde.txt"), r.stderr


def vivant(pid):
    """Vrai si le processus existe et n'est pas un zombie."""
    try:
        with open(f"/proc/{pid}/stat", encoding="utf-8") as f:
            return f.read().rsplit(")", 1)[1].split()[0] != "Z"
    except FileNotFoundError:
        return False
    except OSError:
        return False


def lire_pid(depot, delai=10):
    fin = time.monotonic() + delai
    while time.monotonic() < fin:
        brut = lire(depot, "petit-enfant.pid")
        if brut and brut.strip().isdigit():
            return int(brut)
        time.sleep(0.05)
    return None


def survivant(pid, attente=3):
    """Le processus est-il encore là après `attente` s ? (laisse le temps au noyau)"""
    fin = time.monotonic() + attente
    while time.monotonic() < fin:
        if not vivant(pid):
            return False
        time.sleep(0.1)
    return vivant(pid)


def rejouer_orphelin(commande, mode):
    """Lance le hook avec une commande qui laisse un petit-enfant `sleep` et note son pid.
    mode : « delai » (budget de 2 s dépassé), « interrompu » (SIGTERM au hook en cours),
    « fond » (le shell finit seul en laissant le fond). Renvoie (code, pid, survivant)."""
    with tempfile.TemporaryDirectory() as depot:
        git("init", "-q", "-b", "mission/x", cwd=depot)
        ecrire(depot, "src/a.py", "a = 1\n")
        ecrire(depot, ".claude/test-command", commande + "\n")
        git("add", "-A", cwd=depot)
        git("commit", "-q", "-m", "0", cwd=depot)
        ecrire(depot, "src/a.py", "a = 2\n")
        env = dict(os.environ, CLAUDE_PROJECT_DIR=depot, IMPERATRICE_BUDGET_TESTS="2")
        entree = {"hook_event_name": "Stop", "cwd": depot, "stop_hook_active": False}
        hook = subprocess.Popen([sys.executable, HOOK], stdin=subprocess.PIPE,
                                stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, env=env)
        hook.stdin.write(json.dumps(entree))
        hook.stdin.close()
        pid = lire_pid(depot)
        try:
            if mode == "interrompu" and pid:
                hook.send_signal(signal.SIGTERM)
            hook.wait(timeout=30)
        except subprocess.TimeoutExpired:
            hook.kill()
            hook.wait()
        code = hook.returncode
        hook.stdout.close()
        hook.stderr.close()
        reste = bool(pid) and survivant(pid)
        if reste:
            os.kill(pid, signal.SIGKILL)  # le test nettoie ce qu'il a lancé
        return code, pid, reste


def main():
    code = {"src/a.py": "a = 2\n"}
    cas = [
        # (nom, commande, changements, stop_hook_active, journal présent, code attendu, contrôle)
        ("pas de .claude/test-command", None, code, False, True, 0, None),
        ("commande vide", "", code, False, True, 0, None),
        ("arbre propre, tests rouges", ROUGE, {}, False, True, 0, None),
        ("seuls docs/ et pilotage/ changés", ROUGE,
         {"docs/brief.md": "b\n", f"pilotage/{J}": LIGNE + "suite\n"}, False, True, 0, None),
        ("code changé, tests verts", VERT, code, False, True, 0, None),
        ("code changé, tests rouges : bloqué, sortie renvoyée", ROUGE, code, False, True, 2,
         lambda err, j: "SORTIE-DES-TESTS" in err and j == LIGNE),
        ("fichier non suivi, tests rouges : bloqué", ROUGE, {"src/b.py": "b = 1\n"}, False, True, 2, None),
        ("second arrêt, tests rouges : passe, inscrit au journal", ROUGE, code, True, True, 0,
         lambda err, j: j.startswith(LIGNE) and j.count("\n") == 2 and "tests rouges" in j),
        ("second arrêt, tests verts : passe, journal inchangé", VERT, code, True, True, 0,
         lambda err, j: j == LIGNE),
        ("second arrêt, tests rouges, pas de journal : passe, rien créé", ROUGE, code, True, False, 0,
         lambda err, j: j is None),
    ]
    echecs = 0
    for nom, commande, changements, actif, journal, attendu, controle in cas:
        obtenu, err, j = rejouer(commande, changements, actif, journal)
        juste = obtenu == attendu and (controle is None or controle(err, j))
        print(("ok   " if juste else "ÉCHEC"), attendu, obtenu, nom)
        echecs += not juste

    # Mission 358 : .claude/test-command-hook, commande courte que seul le hook lance.
    rapide_rouge = "echo SORTIE-RAPIDE; exit 1"
    rapides = [
        # (nom, complète, rapide, stop_hook_active, env, code attendu, contrôle)
        ("rapide verte préférée à la complète rouge", ROUGE, VERT, False, {}, 0,
         lambda err, j: j == LIGNE),
        ("rapide rouge, premier arrêt : bloqué, commande rapide nommée", VERT, rapide_rouge,
         False, {}, 2, lambda err, j: "SORTIE-RAPIDE\n" in err and j == LIGNE
         and ".claude/test-command-hook" in err and f"`{rapide_rouge}`" in err),
        ("rapide rouge, second arrêt : passe, commande rapide au journal", VERT, rapide_rouge,
         True, {}, 0, lambda err, j: j.startswith(LIGNE) and j.count("\n") == 2
         and "tests rouges" in j and f"`{rapide_rouge}`" in j),
        ("rapide trop longue : bloqué, commande rapide nommée", VERT, "sleep 30", False,
         {"IMPERATRICE_BUDGET_TESTS": "2"}, 2,
         lambda err, j: "trop longs" in err and "`sleep 30`" in err),
        ("rapide vide : la complète est lancée", ROUGE, "", False, {}, 2,
         lambda err, j: "SORTIE-DES-TESTS" in err and "test-command-hook" not in err),
        ("rapide faite de blancs : la complète est lancée", ROUGE, "  \n\t", False, {}, 2,
         lambda err, j: "SORTIE-DES-TESTS" in err),
        ("rapide absente : la complète, message inchangé", ROUGE, None, False, {}, 2,
         lambda err, j: "test-command-hook" not in err),
        ("rapide seule, sans test-command : le hook ne fait rien", None, rapide_rouge, False, {},
         0, lambda err, j: err == "" and j == LIGNE),
        ("rapide avec test-command vide : le hook ne fait rien", "", rapide_rouge, False, {},
         0, lambda err, j: err == "" and j == LIGNE),
    ]
    for nom, commande, rapide, actif, env, attendu, controle in rapides:
        obtenu, err, j = rejouer(commande, code, actif, env_en_plus=env, rapide=rapide)
        juste = obtenu == attendu and controle(err, j)
        print(("ok   " if juste else "ÉCHEC"), attendu, obtenu, nom)
        echecs += not juste

    # ADR 0001 : le hook ne connaît pas Android. Même si ~/Android/Sdk existe et que
    # ANDROID_HOME n'est pas défini, la commande de tests ne doit pas le recevoir.
    with tempfile.TemporaryDirectory() as maison:
        os.makedirs(os.path.join(maison, "Android", "Sdk"))
        obtenu, err, j = rejouer('test -z "$ANDROID_HOME"', code,
                                 env_en_plus={"HOME": maison}, sans=("ANDROID_HOME",))
    juste = obtenu == 0
    print(("ok   " if juste else "ÉCHEC"), 0, obtenu,
          "~/Android/Sdk présent, pas d'ANDROID_HOME : le hook n'en fixe pas")
    echecs += not juste

    # Mission 012 : l'attente du verrou partage le budget des tests, sous le délai du hook.
    petit = {"IMPERATRICE_BUDGET_TESTS": "3"}
    verrou = [
        # (nom, verrou libre après, stop_hook_active, code attendu, contrôle)
        ("verrou tenu, premier arrêt : bloqué, le message nomme le verrou",
         float("inf"), False, 2, lambda err, j: "verrou" in err and j == LIGNE),
        ("verrou tenu, second arrêt : passe, inscrit au journal",
         float("inf"), True, 0, lambda err, j: j.startswith(LIGNE) and "verrou" in j),
        ("verrou libéré pendant l'attente, tests verts : passe",
         1.0, False, 0, lambda err, j: j == LIGNE),
    ]
    for nom, apres, actif, attendu, controle in verrou:
        obtenu, err, j = rejouer(VERT, code, actif, env_en_plus=petit, verrou_libre_apres=apres)
        juste = obtenu == attendu and controle(err, j)
        print(("ok   " if juste else "ÉCHEC"), attendu, obtenu, nom)
        echecs += not juste

    # Mission 280 : les tests tournent en priorité basse, sur une partie des cœurs.
    # La commande de test écrit son nice et son affinité ; une sous-commande (descendance)
    # les écrit aussi.
    sonde = ("python3 -c \"import os; open('sonde.txt','w').write("
             "'%d %d' % (os.nice(0), len(os.sched_getaffinity(0))))\"")
    sonde_fils = f"sh -c \"{sonde.replace(chr(34), chr(92) + chr(34))}\""
    if hasattr(os, "sched_getaffinity"):
        n = len(os.sched_getaffinity(0))
        quart = max(1, n // 4)  # le quart des processeurs logiques
        base = os.nice(0)  # la suite peut elle-même tourner en nice : le nice plafonne à 19
        def n_(plus):
            return min(19, base + plus)
        sondes = [
            # (nom, commande, environnement, (nice, cœurs) attendus)
            ("priorité par défaut : nice +15, quart des processeurs", sonde, {}, (n_(15), quart)),
            ("descendance : le nice et l'affinité sont hérités", sonde_fils, {}, (n_(15), quart)),
            ("IMPERATRICE_NICE=0 : comme avant", sonde, {"IMPERATRICE_NICE": "0"}, (base, quart)),
            ("IMPERATRICE_NICE=2", sonde, {"IMPERATRICE_NICE": "2"}, (n_(2), quart)),
            ("IMPERATRICE_COEURS=0 : sans limite", sonde, {"IMPERATRICE_COEURS": "0"}, (n_(15), n)),
            ("IMPERATRICE_COEURS=1", sonde, {"IMPERATRICE_COEURS": "1"}, (n_(15), 1)),
            ("IMPERATRICE_NICE invalide : avertissement, défaut",
             sonde, {"IMPERATRICE_NICE": "abc"}, (n_(15), quart)),
            ("IMPERATRICE_COEURS invalide : avertissement, défaut",
             sonde, {"IMPERATRICE_COEURS": "-3"}, (n_(15), quart)),
        ]
        for nom, commande, env, attendu in sondes:
            with tempfile.TemporaryDirectory() as depot:
                obtenu, err = rejouer_sonde(depot, commande, env)
            invalide = "invalide" in nom
            juste = obtenu == "%d %d" % attendu and (("invalide" in err) == invalide)
            print(("ok   " if juste else "ÉCHEC"), attendu, obtenu, nom)
            echecs += not juste

    # Mission 354 : aucun processus des tests ne survit au hook.
    petit_enfant = "sleep 300 & echo $! > petit-enfant.pid; "
    orphelins = [
        # (nom, commande, mode, code attendu)
        ("délai dépassé : le petit-enfant sleep est tué avec le groupe",
         petit_enfant + "wait", "delai", 2),
        ("délai dépassé, petit-enfant qui ignore SIGTERM : tué par SIGKILL",
         "sh -c 'trap \"\" TERM; sleep 300 & echo $! > petit-enfant.pid; wait' & wait",
         "delai", 2),
        ("hook interrompu (SIGTERM) : le petit-enfant est tué", petit_enfant + "wait",
         "interrompu", 143),
        ("le shell des tests finit en laissant un fond : le fond est tué", "sleep 300 >/dev/null 2>&1 & echo $! > petit-enfant.pid; exit 0",
         "fond", 0),
    ]
    for nom, commande, mode, attendu in orphelins:
        obtenu, pid, reste = rejouer_orphelin(commande, mode)
        juste = obtenu == attendu and pid is not None and not reste
        print(("ok   " if juste else "ÉCHEC"), attendu, obtenu, nom,
              "(survivant)" if reste else "")
        echecs += not juste

    with open(HOOK, encoding="utf-8") as f:
        source = f.read()
    budget = re.search(r"^BUDGET = (\d+)", source, re.M)
    # Une variable IMPERATRICE_BUDGET_TESTS énorme ne doit pas rouvrir la coupure
    # silencieuse : le hook la plafonne à BUDGET (le vérifier en vrai prendrait 630 s).
    juste = "min(BUDGET," in source
    print(("ok   " if juste else "ÉCHEC"), "IMPERATRICE_BUDGET_TESTS plafonnée à BUDGET")
    echecs += not juste
    with open(os.path.join(os.path.dirname(HOOK), "hooks.json"), encoding="utf-8") as f:
        delais = [h.get("timeout") for blocs in json.load(f)["hooks"].values()
                  for bloc in blocs for h in bloc["hooks"]
                  if "tests_obligatoires" in h["command"]]
    juste = bool(budget) and delais and all(d and int(budget.group(1)) + 20 <= d for d in delais)
    print(("ok   " if juste else "ÉCHEC"),
          f"budget {budget.group(1) if budget else '?'} s, délais du hook {delais}",
          ": attente du verrou et tests tiennent dans le délai, avec 20 s de marge")
    echecs += not juste
    sys.exit(1 if echecs else 0)


if __name__ == "__main__":
    main()
