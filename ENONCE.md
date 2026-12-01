# Exercice : arbitrage d'une batterie

Nexen pilote des batteries installées chez ses clients. Chaque jour, vers midi, on reçoit les **prix spot de demain** : 96 prix au pas de 15 minutes, en €/MWh.

Une batterie de puissance `power_kw` met `k` pas à pleine puissance pour se charger entièrement, et `k` pas pour se décharger entièrement. Sur l'énergie qu'elle achète, elle n'en revend qu'une fraction `efficiency` : c'est son rendement aller-retour.

Demain, elle peut faire **un cycle** : se charger d'une traite, puis se décharger d'une traite.

## Objectif

Complète `best_arbitrage` dans `arbitrage.py` : quand charger, quand décharger, et combien ça rapporte.

Ce code partira en production et tournera chaque jour sur plusieurs milliers de sites. Organise ton travail comme tu le ferais au travail : c'est ça qu'on regarde, plus que la vitesse.

## En pratique

- 20 minutes de code, puis on en discute ensemble.
- L'IA et internet sont autorisés.
- Pense à voix haute. Si quelque chose te paraît ambigu, pose la question ou écris l'hypothèse que tu prends.
- Tu peux utiliser `pytest`, `hypothesis` et `numpy` (`python -m pip install pytest hypothesis numpy` s'ils ne sont pas installés).
- Quand tu veux, `python soumettre.py` évalue ta fonction sur des cas cachés, comme sur LeetCode. Tu peux soumettre autant de fois que tu le souhaites.
- Le dossier `indices/` contient des coups de pouce. N'y va que si on te le propose.
