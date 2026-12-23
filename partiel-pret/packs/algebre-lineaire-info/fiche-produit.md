# Fiche produit : « Algèbre linéaire pour l'info : 120 questions pour les partiels »

Pas de vente pour l'instant (décision de l'utilisateur, 21/12/2026) : cette fiche décrit seulement le contenu.
Ni prix, ni texte de vente. Le volet commercial sera écrit plus tard, si le projet est lancé.

## En une phrase
Une page web en un seul fichier (`algebre-lineaire-info.html`) pour réviser l'algèbre linéaire de L1-L2
informatique, MIAGE et MIASHS : 10 fiches méthode et 120 questions corrigées. Chaque mauvaise réponse est
expliquée, et les exemples viennent de l'informatique.

## Pour qui
- Étudiants de L1-L2 informatique, MIAGE ou MIASHS qui ont une UE d'algèbre linéaire (souvent au 2e semestre
  de L1, partiels de mai ; parfois en L2, S3 ou S4).
- Utile aussi en L3 ou M1 pour reprendre les bases avant une UE d'analyse de données ou de machine learning.
- Usage autonome : ni compte, ni Internet, ni information demandée. Aucun lien vers un réseau social.

## Le périmètre (ce qui est sourcé)
Le supérieur n'a pas de programme national. Le périmètre reprend les thèmes communs aux maquettes publiques
de 3 établissements, relevées le 21/12/2026 (détail et liens dans `catalogue/programmes.md`) :
- [S14] Université Grenoble Alpes, licence informatique (PDF relu le 23/12/2026) : L1 « introduction à
  l'algèbre linéaire » (MAT201), « langage mathématique, algèbre et géométrie élémentaires » (MAT101) ;
  L2 « algèbre et arithmétique » (MAT309, Grenoble), « diagonalisation, forme quadratique et séries de
  Fourier » (MAT454, parcours info-MIAGE de Valence) ;
- [S15] Paris Nanterre, MIASHS parcours MIAGE : L2 « algèbre S3 », « algèbre linéaire pour l'informatique »
  et « algèbre et optimisation » (S4) (maquette de 2022) ;
- [S16] Paris Dauphine-PSL, L3 MIAGE S5 : « analyse de données » (pour les moindres carrés).
Ces maquettes donnent des noms d'UE, pas le contenu des cours. Le découpage en chapitres est notre synthèse
(point 3 du « tronc commun L1-L2 » de `programmes.md`) ; chaque question cite les maquettes qui justifient
son thème. Les formes quadratiques ne sont pas traitées.

## Ce que contient la page
**Onglet Résumé : 10 fiches méthode**
1. Systèmes linéaires et pivot de Gauss (opérations permises, tableau « nombre de solutions », paramètre, cas de F2)
2. Calcul matriciel (notations du pack, produit, non-commutativité, transposée, inverse 2 × 2 et Gauss-Jordan, puissances, trace)
3. Déterminant (2 × 2, 3 × 3, tableau des opérations sur les lignes, propriétés, aire et volume)
4. Espaces vectoriels et sous-espaces (critère, contre-exemples, dimensions usuelles, somme et intersection)
5. Familles libres, génératrices, bases, dimension, rang (coordonnées dans une base, compléter en base)
6. Applications linéaires (noyau, image, théorème du rang, dérivation, projection orthogonale)
7. Matrice dans une base, changement de base (matrice de passage, X = PX', A' = P⁻¹AP, invariants)
8. Valeurs propres et diagonalisation (polynôme caractéristique, sous-espaces propres, critères, puissances)
9. Algèbre linéaire en informatique (graphismes 2D/3D et coordonnées homogènes ; Markov et PageRank ;
   codes correcteurs sur F2 ; moindres carrés)
10. À retenir (11 pièges classiques et leur bonne règle, réflexes de vérification, périmètre)

**Onglet QCM : 120 questions en 4 niveaux de 30**
| Niveau | Nom | Ce qu'on travaille |
|---|---|---|
| 1 | Je reconnais | solution d'un système, produit, transposée, inverse 2 × 2, déterminant, sous-espace, noyau, valeurs propres d'une triangulaire |
| 2 | Je comprends | pivot de Gauss, ensemble de solutions paramétré, règles de calcul, rang, opérations sur le déterminant, coordonnées, théorème du rang, loi stationnaire |
| 3 | J'applique | systèmes 3 × 3, systèmes à paramètre, Gauss-Jordan, changement de base, diagonalisation et puissances, PageRank, équations normales |
| 4 | Je calcule sans piège | pivot nul, système sur F2, rang de AᵀA, déterminant 4 × 4, matrices semblables, rotation sans valeur propre réelle, Hamming (7, 4) |

- 107 questions à choix unique, 13 questions à trèfle ☘ (plusieurs bonnes réponses), soit 11 %.
- Répartition par thème : calcul matriciel 15, déterminant 13, familles et bases 12, applications linéaires 12,
  diagonalisation 12, systèmes 11, rang 8, sous-espaces 8, changement de base 8, transformations 2D/3D 8,
  Markov et PageRank 5, codes sur F2 5, moindres carrés 3.
- Exemples d'informatique : rotations, symétries, changements d'échelle et cisaillement d'un logiciel de dessin,
  coordonnées homogènes (translation en infographie), rotation 3D, aire transformée ; chaîne de Markov d'un
  serveur, PageRank d'un mini-web avec et sans amortissement ; bit de parité, code de matrice de contrôle,
  correction d'une erreur par le syndrome de Hamming ; droite des moindres carrés, projection orthogonale ;
  suite de Fibonacci (valeurs propres et nombre d'or).
- Les mauvaises réponses proposées sont des erreurs fréquentes ; la correction dit pourquoi chacune est
  fausse (« lit la diagonale d'une matrice non triangulaire », « multiplie par P au lieu de P⁻¹ »,
  « compose dans le mauvais ordre », « calcule dans les entiers au lieu de F2 »).
- 57 questions avec une matrice dans l'énoncé ou dans les options (KaTeX), aucune image.

**Fonctions de la page** (moteur commun) : score, carte des 120 questions, mode « revoir mes erreurs »,
« À revoir aujourd'hui » (révision espacée), partiel blanc chronométré, impression / PDF (54 pages avec
corrigé), sauvegarde dans le navigateur, clavier, téléphone, formules KaTeX, fonctionne hors ligne.

## Qualité et limites (à dire honnêtement)
- Contenu 100 % original : aucun manuel, aucun sujet d'examen, aucun cours d'enseignant ni cours en ligne
  recopié. Seuls les intitulés d'UE des maquettes publiques sont repris (dans les références).
- 120 questions sur 120 vérifiées par un script (sympy, calcul exact : produits, inverses, rangs, déterminants,
  noyaux, valeurs propres ; énumération sur F2 ; identités testées sur des matrices symboliques ; contre-exemples) :
  la ou les bonnes réponses sont justes et aucun distracteur n'est juste. Test de mutation : 352 réponses
  faussées exprès, toutes détectées.
- Les 120 questions ont été affichées sur téléphone (390 px) et sur ordinateur : aucune matrice ne déborde.
- Les explications (texte) ne sont pas vérifiées par script : relecture humaine à faire.
- Pas encore relu par un enseignant ni testé par des étudiants.
- Les conventions varient d'un cours à l'autre (vecteurs en ligne ou en colonne pour Markov et l'infographie,
  sens de la matrice de passage, notation rg ou rang) : la fiche 2 donne les notations du pack (vecteurs en colonne) et
  chaque énoncé concerné rappelle sa convention (Markov en ligne, PageRank et coordonnées homogènes en colonne).
- Aucune promesse de note : c'est un outil d'entraînement.

## 5 visuels à faire (pour plus tard)
1. **« D'abord R, puis S » s'écrit SR** : la composition dans le bon ordre (base : `captures/12-g2-01-bureau.png`).
2. **Hamming (7, 4) sur téléphone** : le syndrome donne la position du bit faux (base : `captures/12-c3-01-mobile.png`).
3. **PageRank d'un mini-web** : 3 pages, avec et sans amortissement (base : `captures/12-k3-01-bureau.png`).
4. **Les 4 niveaux** : bandeau « Je reconnais → Je comprends → J'applique → Je calcule sans piège ».
5. **Tableau du déterminant** : effet de chaque opération sur les lignes (base : `captures/13-fiche-r-det.png`).
