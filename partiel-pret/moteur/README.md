# Partiel Prêt — le moteur

Un cours en PDF → une page de révision en **un seul fichier HTML** : résumé du cours + QCM corrigé
(4 niveaux, trèfle ☘ pour les choix multiples, « revoir mes erreurs », sauvegarde automatique).
La page marche **sans Internet** et n'envoie rien à personne.

Démo : ouvrir `exemples/demo.html` dans un navigateur.

## Installation (une fois)

Il faut Python 3.11 ou plus. Dans ce dossier :

```bash
pip install pypdf pytest
```

## Les 5 commandes

Toutes se lancent depuis ce dossier (`moteur`).

**1. Lire le cours** — sort le texte de chaque page du PDF :

```bash
python -m partiel_pret extraire cours.pdf -o texte.json
```

**2. Fabriquer le pack** — ouvrir `prompts/fabriquer-pack.md`, copier le prompt dans Claude avec
`texte.json`, enregistrer la réponse dans `pack.json`.

**3. Contrôler le pack** — dit en français ce qui est faux (réponse impossible, formule mal fermée,
page qui n'existe pas…) :

```bash
python -m partiel_pret valider pack.json --texte texte.json
```

Si « BLOQUÉ » : recoller le rapport à Claude (« corrige exactement ces points »), puis recommencer.

**4. Fabriquer la page** — avec le prénom de l'élève en bas de page :

```bash
python -m partiel_pret generer pack.json -o revision.html --pour Léa
```

Options : `--retour-url https://monsite.fr` ajoute un lien « ← Partiel Prêt » ; `--cdn` fait une page
plus légère qui a besoin d'Internet.

**5. Vérifier que tout marche** :

```bash
python -m pytest -q
```

Puis la **relecture humaine de 10 minutes** (fin de `prompts/fabriquer-pack.md`) avant toute livraison.

## Bon à savoir

- Les questions citent leur page : l'élève vérifie dans son cours.
- Chaque page dit « Vérifie toujours avec ton cours » : une erreur reste possible.
- Niveaux acceptés : 6e, 5e, 4e, 3e, 2nde, 1re, Tle, L1, L2, L3, M1, M2.
- Détails techniques : `CARTE.md`. Format du pack : `schema/pack.schema.json`.
