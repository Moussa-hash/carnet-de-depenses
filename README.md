# Carnet de dépenses

Projet final - Initiation Python, Master 1.

## 1. Comment lancer le programme

Il faut avoir installé Python et Jupyter (ou VS Code avec l'extension "Jupyter").
Aucune autre bibliothèque n'est nécessaire.

```bash
pip install notebook
jupyter notebook main.ipynb
```

Dans le notebook, cliquer sur "Run All" (tout exécuter). La dernière cellule lance le menu :
taper un numéro puis Entrée, et 0 pour quitter. Le dossier `donnees/` est créé automatiquement.

## 2. Ce que fait le programme

1. Ajouter une dépense (libellé, catégorie, montant, date JJ/MM/AAAA).
2. Afficher les dépenses, numérotées.
3. Calculer le total et la moyenne.
4. Afficher la répartition par catégorie.
5. Supprimer une dépense par son numéro.
6. Sauvegarder automatiquement en JSON et recharger au lancement suivant.
7. Exporter en CSV (séparateur `;`, ouvrable dans Excel).
8. Un menu qui tourne jusqu'à ce qu'on tape 0.

En plus : filtrer par catégorie (avec le total de la catégorie) et un test automatique,
`verifier_persistance()`, qui vérifie que sauvegarder puis recharger donne le même carnet.

## 3. Deux choix que j'ai faits

**Le carnet est une liste de dictionnaires.** Chaque dépense est un dictionnaire avec 4 clés
(libellé, catégorie, montant, date), et toutes les dépenses sont dans la liste `depenses`.
C'est la même structure que celle que le JSON sait sauvegarder directement.

**JSON pour sauvegarder, CSV pour exporter.** Le JSON garde les types : un montant 45.2
est relu comme un nombre. Dans un CSV, tout est du texte. Mais Excel ouvre le CSV et pas le JSON.
Au chargement, le programme ne plante jamais : fichier absent, fichier illisible ou dépenses
abîmées, il démarre avec un carnet vide ou ignore les lignes fausses.
