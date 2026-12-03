# Entraînement maths

Un générateur d'exercices de calcul mental et de maths, avec des decks de cartes à répétition espacée (compatibles Anki).

## Contenu

- `entrainement_maths/mathgen.py` : génère des exercices et vérifie les réponses (tables, carrés, cubes, fractions, décimaux, nombres premiers, logarithmes, estimation de type Fermi, calendrier).
- `decks/*.tsv` : sept decks prêts à importer dans Anki (Fichier → Importer, type de note « Basic »).
- `tests/` : vérifie que chaque exercice généré a la bonne réponse, calculée indépendamment.

## Lancer les tests

```
python -m unittest discover -s tests -t .
```

Aucune dépendance externe : Python 3.9 ou plus récent suffit.

## Principe

Le rappel actif espacé est l'une des méthodes les mieux étayées pour apprendre. Une carte = une question à réponse courte : tu te testes, tu ne relis pas.

## Licence

À définir par l'auteur.
