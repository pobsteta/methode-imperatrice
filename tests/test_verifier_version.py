#!/usr/bin/env python3
"""Décision de version, sur des dépôts jetables. python3 tests/test_verifier_version.py"""
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "verifier_version.py"
# (nom, VERSION, manifeste, tags, tête du journal, code attendu, texte attendu)
CAS = [
    ("9000 : rien à publier", "1.7.0.9000", "1.7.0", ["1.7.0"], "Non publié", 0, "publier=false"),
    ("9000 : manifeste au dernier publié", "1.7.0.9000", "1.7.0.9000", ["1.7.0"], "x", 1, "manifeste"),
    ("9000 : base jamais publiée", "1.8.0.9000", "1.8.0", ["1.7.0"], "x", 1, "jamais"),
    ("9000 : base dépassée", "2026.12.1.9000", "2026.12.1", ["2026.12.1", "2026.12.2"], "x", 1, "dernier"),
    ("9001 refusé", "1.7.0.9001", "1.7.0", ["1.7.0"], "x", 1, "AAAA.M.N"),
    ("mois avec zéro", "2027.01.1", "2027.01.1", [], "2027.01.1", 1, "AAAA.M.N"),
    ("stable : première", "2026.12.1", "2026.12.1", ["1.7.0"], "2026.12.1", 0, "publier=true"),
    ("stable : suite du mois", "2026.12.2", "2026.12.2", ["2026.12.1"], "2026.12.2", 0, "publier=true"),
    ("stable : nouveau mois", "2027.1.1", "2027.1.1", ["2026.12.3"], "2027.1.1", 0, "publier=true"),
    ("numéro sauté", "2026.12.3", "2026.12.3", ["2026.12.1"], "2026.12.3", 1, "attendu 2026.12.2"),
    ("numéro antérieur", "2026.11.1", "2026.11.1", ["2026.12.1"], "2026.11.1", 1, "antérieur"),
    ("journal en retard", "2026.12.1", "2026.12.1", [], "Non publié", 1, "CHANGELOG"),
    ("manifeste en retard", "2026.12.1", "1.7.0", [], "2026.12.1", 1, "manifeste"),
    ("tag existant, plugin inchangé", "2026.12.1", "2026.12.1", ["2026.12.1"], "2026.12.1", 0, "publier=true"),
]


def git(d, *a):
    subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", *a], cwd=d, check=True,
                   capture_output=True)


def lancer(version, manifeste, tags, tete, modifier=False):
    with tempfile.TemporaryDirectory() as d:
        d = Path(d)
        (d / ".claude-plugin").mkdir()
        (d / "VERSION").write_text(version + "\n")
        (d / "CHANGELOG.md").write_text(f"# Journal\n\n## {tete}\n\n- x\n")
        (d / ".claude-plugin/plugin.json").write_text(json.dumps({"version": manifeste}))
        (d / ".claude-plugin/marketplace.json").write_text('{"plugins": []}')
        git(d, "init", "-q")
        git(d, "add", "-A")
        git(d, "commit", "-qm", "a")
        for t in tags:
            git(d, "tag", f"v{t}")
        if modifier:
            (d / "agent.md").write_text("x")
            git(d, "add", "-A")
        env = {k: v for k, v in os.environ.items() if k != "GITHUB_OUTPUT"}
        r = subprocess.run([sys.executable, str(SCRIPT)], cwd=d, env=env, capture_output=True, text=True)
        return r.returncode, r.stdout + r.stderr


def main():
    echecs = 0
    cas = [(c[0], lancer(*c[1:5]), c[5], c[6]) for c in CAS]
    cas.append(("stable publiée puis plugin changé",
                lancer("2026.12.1", "2026.12.1", ["2026.12.1"], "2026.12.1", True), 1, "9000"))
    for nom, (code, sortie), attendu, texte in cas:
        ok = code == attendu and texte in sortie
        echecs += not ok
        print(f"{'ok ' if ok else 'ÉCHEC'} {nom}" + ("" if ok else f" : {code} {sortie[-200:]}"))
    print(f"{len(cas) - echecs}/{len(cas)}")
    sys.exit(1 if echecs else 0)


if __name__ == "__main__":
    main()
