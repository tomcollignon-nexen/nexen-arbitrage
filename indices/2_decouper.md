# Indice 2 : découper le problème

Le problème se décompose en morceaux plus petits, chacun facile à vérifier seul :

- le coût d'une fenêtre de `k` pas qui commence au pas `i` ;
- la fenêtre la moins chère parmi celles qui finissent avant un instant donné ;
- le gain d'un cycle, une fois les deux fenêtres choisies.

Une fonction par morceau, c'est aussi une fonction par morceau à tester.
