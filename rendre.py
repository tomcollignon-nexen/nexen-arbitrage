#!/usr/bin/env python3
"""Rend ton travail à l'examinateur à la fin de l'entretien.

Usage, depuis ce dossier :  python rendre.py

1. Crée toujours une archive ``rendu_<date>.zip`` de ton travail.
2. Si ce dossier est un clone git de TON fork, fait un commit et un push.
3. Affiche ce qu'il faut envoyer dans le chat : le lien de ton fork si le
   push a réussi, sinon le fichier zip.
"""
from __future__ import annotations

import os
import subprocess
import sys
import zipfile
from datetime import datetime
from pathlib import Path

ICI = Path(__file__).resolve().parent
EXCLUS_DOSSIERS = {".git", ".venv", "venv", "env", "__pycache__", ".pytest_cache", ".hypothesis",
                   ".idea", ".vscode", ".mypy_cache", ".ruff_cache", "node_modules"}
TAILLE_MAX_FICHIER = 2 * 1024 * 1024  # on ignore les gros fichiers (données, binaires)


def creer_zip() -> Path:
    archive = ICI / f"rendu_{datetime.now():%Y-%m-%d_%H%M}.zip"
    with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED) as z:
        for racine, dossiers, fichiers in os.walk(ICI):
            dossiers[:] = sorted(d for d in dossiers if d not in EXCLUS_DOSSIERS)
            for nom in sorted(fichiers):
                chemin = Path(racine) / nom
                if nom.startswith("rendu_") and nom.endswith(".zip"):
                    continue
                if nom.endswith(".pyc") or chemin.stat().st_size > TAILLE_MAX_FICHIER:
                    continue
                z.write(chemin, chemin.relative_to(ICI).as_posix())
    return archive


def git(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *args], cwd=ICI, capture_output=True, text=True,
                          encoding="utf-8", errors="replace", timeout=60)


def pousser_git() -> str | None:
    """Commit + push. Renvoie l'URL du dépôt si le push a réussi, sinon None."""
    if not (ICI / ".git").exists():
        return None
    try:
        if git("--version").returncode != 0:
            return None
        git("add", "-A", "--", ".", ":(exclude)rendu_*.zip")
        identite = []
        if not git("config", "user.email").stdout.strip():
            identite = ["-c", "user.name=Candidat", "-c", "user.email=candidat@entretien.invalid"]
        if git("diff", "--cached", "--quiet").returncode != 0:
            commit = subprocess.run(["git", *identite, "commit", "-q", "-m", "Rendu de l'entretien"],
                                    cwd=ICI, capture_output=True, text=True, timeout=60)
            if commit.returncode != 0:
                print("  commit git impossible :", commit.stderr.strip()[:300])
                return None
        push = git("push", "-q", "origin", "HEAD")
        if push.returncode != 0:
            print("  push git impossible (normal si tu as cloné le dépôt de l'examinateur sans fork).")
            return None
        url = git("remote", "get-url", "origin").stdout.strip()
        if url.startswith("git@github.com:"):
            url = "https://github.com/" + url[len("git@github.com:"):]
        return url[:-4] if url.endswith(".git") else url
    except (OSError, subprocess.SubprocessError):
        return None


def main() -> int:
    archive = creer_zip()
    print(f"Archive créée : {archive}")
    url = pousser_git()
    print()
    if url:
        print("Push réussi. Envoie ce lien dans le chat :")
        print(f"    {url}")
        print(f"(Si l'examinateur préfère, envoie aussi le fichier {archive.name}.)")
    else:
        print("Envoie ce fichier dans le chat de la visio :")
        print(f"    {archive}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
