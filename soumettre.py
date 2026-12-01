#!/usr/bin/env python3
"""Soumet best_arbitrage à des cas cachés, à la manière de LeetCode.

Usage, depuis ce dossier :  python soumettre.py
"""
from __future__ import annotations

import importlib.util
import json
import math
import random
import os
import sys
import threading
import time
import traceback
from datetime import datetime
from pathlib import Path

ICI = Path(__file__).resolve().parent
DONNEES = ICI / ".soumission" / "cas.json"
HISTORIQUE = ICI / ".soumission" / "historique.jsonl"
TOLERANCE = dict(rel_tol=1e-6, abs_tol=1e-6)
LIMITE_PAR_DEFAUT_S = 1.0

COULEURS = {"vert": "\033[32m", "rouge": "\033[31m", "jaune": "\033[33m", "gris": "\033[90m",
            "gras": "\033[1m"}


def peindre(texte: str, couleur: str) -> str:
    if not sys.stdout.isatty():
        return texte
    return f"{COULEURS[couleur]}{texte}\033[0m"


class TempsDepasse(Exception):
    pass


def appeler_avec_limite(fonction, args: tuple, limite: float):
    """Appelle ``fonction(*args)`` dans un fil séparé, limité à ``limite`` secondes.

    Fonctionne sous Windows, macOS et Linux (pas de signal.SIGALRM). En cas de
    dépassement, lève TempsDepasse ; le fil continue en tâche de fond et le
    script se termine avec os._exit (voir main).
    """
    resultat: dict = {}

    def cible():
        try:
            resultat["sortie"] = fonction(*args)
        except BaseException as exc:  # noqa: BLE001
            resultat["exc"] = exc

    fil = threading.Thread(target=cible, daemon=True)
    fil.start()
    fil.join(limite)
    if fil.is_alive():
        raise TempsDepasse
    if "exc" in resultat:
        raise resultat["exc"]
    return resultat["sortie"]


def charger_best_arbitrage():
    sys.path.insert(0, str(ICI))
    spec = importlib.util.spec_from_file_location("arbitrage", ICI / "arbitrage.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.best_arbitrage


def entree(cas: dict) -> tuple[list[float], int, float, float]:
    if "generateur" in cas:
        g = cas["generateur"]
        rng = random.Random(g["graine"])
        prices = [rng.uniform(g["bas"], g["haut"]) for _ in range(g["n"])]
    else:
        prices = cas["prices"]
    return prices, cas["k"], cas["power_kw"], cas["efficiency"]


def juger(sortie, attendu) -> bool:
    if attendu is None:
        return sortie is None or (
            isinstance(sortie, (tuple, list)) and len(sortie) == 3
            and isinstance(sortie[2], (int, float)) and sortie[2] <= 1e-9)
    if not (isinstance(sortie, (tuple, list)) and len(sortie) == 3):
        return False
    i, j, gain = sortie
    try:
        gain = float(gain)
        cycle = [int(i), int(j)]
    except (TypeError, ValueError):
        return False
    if cycle != [i, j]:
        return False
    return math.isclose(gain, attendu["gain"], **TOLERANCE) and cycle in attendu["cycles_optimaux"]


def montrer_prix(cas: dict, prices: list[float]) -> str:
    if "generateur" in cas:
        g = cas["generateur"]
        return f"{g['n']:,} prix aléatoires entre {g['bas']:g} et {g['haut']:g}".replace(",", " ")
    if len(prices) <= 24:
        return "[" + ", ".join(f"{p:g}" for p in prices) + "]"
    debut = ", ".join(f"{p:g}" for p in prices[:10])
    fin = ", ".join(f"{p:g}" for p in prices[-4:])
    return f"[{debut}, …, {fin}]  ({len(prices)} prix)"


def montrer_attendu(attendu) -> str:
    if attendu is None:
        return "None"
    i, j = attendu["cycles_optimaux"][0]
    texte = f"({i}, {j}, {attendu['gain']:.6g})"
    if len(attendu["cycles_optimaux"]) > 1:
        texte += "  ou un autre cycle de même gain"
    return texte


def montrer_sortie(sortie) -> str:
    texte = repr(sortie)
    return texte if len(texte) <= 200 else texte[:197] + "..."


def ligne_du_candidat(exc: BaseException) -> str:
    for frame in reversed(traceback.extract_tb(exc.__traceback__)):
        if Path(frame.filename).resolve().parent == ICI and Path(frame.filename).name != "soumettre.py":
            return f"{Path(frame.filename).name}, ligne {frame.lineno} : {frame.line}"
    return ""


def enregistrer(verdict: str, reussis: int, total: int, duree_grand_cas: float | None) -> int:
    HISTORIQUE.parent.mkdir(exist_ok=True)
    anciennes = HISTORIQUE.read_text(encoding="utf-8").splitlines() if HISTORIQUE.exists() else []
    with HISTORIQUE.open("a", encoding="utf-8") as f:
        f.write(json.dumps({"horodatage": datetime.now().isoformat(timespec="seconds"),
                            "verdict": verdict, "reussis": reussis, "total": total,
                            "duree_grand_cas_s": duree_grand_cas}, ensure_ascii=False) + "\n")
    return len(anciennes) + 1


def main() -> int:
    tous = json.loads(DONNEES.read_text(encoding="utf-8"))["cas"]
    total = len(tous)
    try:
        best_arbitrage = charger_best_arbitrage()
    except Exception as exc:  # noqa: BLE001
        numero = enregistrer("Compile Error", 0, total, None)
        print(peindre(f"\nSoumission n°{numero}", "gris"))
        print(peindre("Compile Error", "rouge"))
        print(f"  {type(exc).__name__} : {exc}")
        return 1

    duree_grand_cas = None
    verdict, detail = "Accepted", None
    reussis = 0
    for numero_cas, cas in enumerate(tous, start=1):
        prices, k, power_kw, efficiency = entree(cas)
        limite = cas.get("limite_s", LIMITE_PAR_DEFAUT_S)
        debut = time.perf_counter()
        try:
            sortie = appeler_avec_limite(best_arbitrage, (list(prices), k, power_kw, efficiency), limite)
        except TempsDepasse:
            verdict, detail = "Time Limit Exceeded", {"limite": limite}
        except NotImplementedError:
            verdict, detail = "Pas encore implémenté", None
        except Exception as exc:  # noqa: BLE001
            verdict, detail = "Runtime Error", {"exc": exc}
        else:
            if not juger(sortie, cas["attendu"]):
                verdict, detail = "Wrong Answer", {"sortie": sortie}
        duree = time.perf_counter() - debut
        if "generateur" in cas and verdict == "Accepted":
            duree_grand_cas = duree
        if verdict != "Accepted":
            break
        reussis += 1

    numero = enregistrer(verdict, reussis, total, duree_grand_cas)
    couleur = {"Accepted": "vert", "Pas encore implémenté": "gris"}.get(verdict, "rouge")
    print(peindre(f"\nSoumission n°{numero} · {datetime.now():%H:%M:%S}", "gris"))
    print(peindre(verdict, couleur) + peindre(f"    {reussis} / {total} cas réussis", "gras"))
    if verdict == "Accepted":
        if duree_grand_cas is not None:
            print(peindre(f"Temps sur le plus grand cas : {duree_grand_cas:.2f} s", "gris"))
        return 0
    if verdict == "Pas encore implémenté":
        return 1

    print(f"\nCas {numero_cas}")
    print(f"  prices     = {montrer_prix(cas, prices)}")
    print(f"  k          = {k}")
    print(f"  power_kw   = {power_kw:g}")
    print(f"  efficiency = {efficiency:g}")
    if verdict == "Wrong Answer":
        print(f"\n  Ta sortie  : {montrer_sortie(detail['sortie'])}")
        print(f"  Attendu    : {montrer_attendu(cas['attendu'])}")
    elif verdict == "Runtime Error":
        exc = detail["exc"]
        print(f"\n  {type(exc).__name__} : {exc}")
        ligne = ligne_du_candidat(exc)
        if ligne:
            print(peindre(f"  {ligne}", "gris"))
    elif verdict == "Time Limit Exceeded":
        print(f"\n  Limite de {detail['limite']:g} s dépassée.")
    return 1


def preparer_console() -> None:
    """Accents et couleurs lisibles partout, y compris dans une console Windows."""
    for flux in (sys.stdout, sys.stderr):
        try:
            flux.reconfigure(errors="replace")
        except (AttributeError, ValueError):
            pass
    if os.name == "nt":
        os.system("")  # active les codes couleur ANSI dans la console Windows


if __name__ == "__main__":
    if sys.version_info < (3, 8):
        sys.exit(f"Python 3.8 ou plus récent requis (version actuelle : {sys.version.split()[0]}).")
    preparer_console()
    # Fils plus profonds : une solution récursive ne doit pas casser à cause du fil de soumission.
    threading.stack_size(64 * 1024 * 1024)
    code = main()
    sys.stdout.flush()
    sys.stderr.flush()
    # os._exit : ne pas attendre un fil resté bloqué après un Time Limit Exceeded.
    os._exit(code)
