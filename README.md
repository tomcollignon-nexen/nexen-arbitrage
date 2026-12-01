# Entretien technique Nexen : arbitrage d'une batterie

Il te faut **Python 3.10 ou plus récent** et un IDE. Aucune autre installation n'est nécessaire pour démarrer.

## Avant l'entretien (5 min, la veille si possible)

Vérifie que tout marche en suivant les étapes ci-dessous jusqu'à `python soumettre.py`.
Il doit afficher **« Pas encore implémenté »** : c'est normal, ça prouve que ton installation est prête.

## 1. Récupérer le dépôt

**Avec un compte GitHub (recommandé)**

1. Clique sur **Fork** en haut de cette page pour créer ta copie du dépôt.
2. Clone ton fork et ouvre le dossier dans ton IDE :
   ```bash
   git clone https://github.com/<ton-identifiant>/nexen-arbitrage.git
   cd nexen-arbitrage
   ```

**Sans compte GitHub ou sans git**

Clique sur **Code > Download ZIP**, décompresse l'archive et ouvre le dossier dans ton IDE.

## 2. Vérifier

```bash
python soumettre.py        # ou python3 soumettre.py, ou py soumettre.py sous Windows
```

Pour écrire des tests, tu peux installer les outils (facultatif) :

```bash
python -m pip install pytest hypothesis numpy
```

## 3. Pendant l'entretien

Lis `ENONCE.md`. N'ouvre le dossier `indices/` que si l'examinateur te le propose.

## 4. À la fin : rendre ton travail

```bash
python rendre.py
```

Le script crée une archive `rendu_….zip`. Si tu as cloné ton fork, il fait aussi un commit et un push.
Il t'indique ensuite quoi envoyer dans le chat : le **lien de ton fork**, ou le **fichier zip**.
