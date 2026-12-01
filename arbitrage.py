from __future__ import annotations


def best_arbitrage(
    prices: list[float],
    k: int,
    power_kw: float,
    efficiency: float,
) -> tuple[int, int, float] | None:
    """Meilleur cycle charge puis décharge sur les prix de demain.

    Renvoie (pas de début de la charge, pas de début de la décharge, gain en euros),
    ou None s'il n'y a rien à gagner.
    """
    raise NotImplementedError
