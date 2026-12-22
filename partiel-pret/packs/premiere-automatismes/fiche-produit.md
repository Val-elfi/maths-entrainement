# Fiche produit — « Automatismes de Première : 120 questions sans calculatrice »

Pas de vente pour l'instant (décision de l'utilisateur, 21/12/2026) : cette fiche décrit seulement le contenu.
Ni prix, ni texte de vente. Le volet commercial sera écrit plus tard, si le projet est lancé.

## En une phrase
Une page web en un seul fichier (`premiere-automatismes.html`) pour s'entraîner à la partie « automatismes »
de l'épreuve anticipée de mathématiques de fin de 1re (spécialité maths) : 9 fiches méthode et 120 questions
corrigées sans calculatrice, chaque mauvaise réponse expliquée.

## Pour qui
- Élèves de 1re générale avec la spécialité maths, qui passent l'épreuve anticipée en juin 2027
  (programme de 1re spécialité, BO n° 14 du 02/04/2026, en vigueur à la rentrée 2026).
- Utile aussi aux élèves de 1re sans spécialité pour les automatismes communs (pourcentages, calcul,
  lectures graphiques, statistiques, probabilités), mais leur programme est différent : pas fait pour eux.
- Usage autonome : ni compte, ni Internet, ni information demandée à l'élève. Aucun lien vers un réseau social.

## L'épreuve visée (ce qui est sourcé)
- Session de juin 2026 (première session) : épreuve de 2 h, sans calculatrice ; partie 1 : « un questionnaire
  à choix multiples de calcul pour évaluer les automatismes, noté sur 6 points » (dossier de presse
  « Examens 2026 », ministère, lu le 22/12/2026).
- **Juin 2027 (élèves de 1re en 2026-2027)** : note de service du 11/09/2026, BO spécial n° 4 du 17/09/2026
  (MENE2622640N). Le BO refuse les robots ; relu via le site de maths de l'académie de Toulouse (22/12/2026) :
  la 1re partie « évalue la maîtrise des automatismes mathématiques à l'aide d'une liste de questions à
  réponses courtes » ; **le format QCM est écarté** ; ce sont les listes d'automatismes des nouveaux
  programmes de 2nde et de 1re qui sont évaluées. Épreuve écrite le lundi 21 juin 2027, 8 h-10 h (académie
  de Bordeaux). Barème (6 points ?) et calculatrice : **non confirmés** sur un texte officiel pour 2027.
- Le QCM de la page sert à l'entraînement ; la fiche « À retenir » dit à l'élève de chercher sa réponse
  avant de lire les options. Les 32 « réflexes sur les notions de 1re » dépassent la liste d'automatismes
  (utiles pour la 2e partie de l'épreuve).

## Ce que contient la page
**Onglet Résumé : 9 fiches courtes**
1. Évolutions et pourcentages (coefficient multiplicateur, taux, valeur initiale, successives, réciproque)
2. Calcul numérique (fractions, comparaisons, puissances, écriture scientifique, ordres de grandeur, conversions)
3. Calcul littéral, équations, signes (identités, factorisation, inéquations, produit nul, isoler une variable)
4. Fonctions, droites et lectures graphiques (image, antécédent, coefficient directeur, équation réduite)
5. Statistiques (moyenne pondérée, médiane, quartiles, écart interquartile, diagramme circulaire)
6. Probabilités conditionnelles (tableau : P(A ∩ B), P_A(B), P_B(A) ; arbre ; probabilités totales ; indépendance)
7. Géométrie, rappels de 2nde (Pythagore, trigonométrie du triangle rectangle, aires et volumes)
8. Réflexes sur les notions de 1re (suites, second degré, dérivées, tangente, exponentielle, cercle
   trigonométrique, produit scalaire, espérance et variance)
9. À retenir (format 2027, 4 réflexes + tableau de 7 pièges classiques)

**Onglet QCM : 120 questions en 4 niveaux de 30**
| Niveau | Nom | Ce qu'on travaille |
|---|---|---|
| 1 | Je reconnais | coefficients, écritures, premières formules |
| 2 | Je comprends | taux, identités, coefficient directeur, médiane, tableau croisé |
| 3 | Je sais la règle | évolutions successives et réciproques, inéquations, probabilités totales, discriminant |
| 4 | Je calcule | calculs avec pièges : sens d'une inéquation, P_B(A) depuis un arbre, signe de −x², TVA |

- 110 questions à choix unique, 10 questions à trèfle ☘ (plusieurs bonnes réponses), soit 8 %.
- Les mauvaises réponses proposées sont des erreurs fréquentes ; la correction nomme l'erreur
  (« tu as ajouté les taux », « c'est P_A(B), pas P(A ∩ B) », « le sens de l'inégalité s'inverse »…).
- Chaque question cite la rubrique du programme officiel concernée.
- Répartition : automatismes de 1re 42 ; automatismes de 2nde à entretenir 46 ; réflexes sur les notions
  nouvelles de 1re 32 (le programme prévoit que « les nouvelles notions du programme peuvent donner lieu
  également à un travail d'automatisation »).
- 4 questions avec un tableau dans l'énoncé (tableaux croisés, données par classes ; HTML, pas d'image).

**Fonctions de la page** (moteur commun) : score, carte des 120 questions, mode « revoir mes erreurs »,
partiel blanc chronométré, impression / PDF, sauvegarde dans le navigateur, clavier, téléphone, formules
KaTeX, fonctionne hors ligne.

## Qualité et limites (à dire honnêtement)
- Contenu 100 % original : aucun manuel, aucune annale, aucun sujet zéro recopié. Seuls les intitulés des
  rubriques du programme officiel sont repris (dans les références).
- 120 questions sur 120 vérifiées par un script (sympy, calcul exact) : la ou les bonnes réponses sont justes
  et aucun distracteur n'est juste. Test de mutation : 349 réponses faussées exprès, toutes détectées.
- Les explications (texte) ne sont pas vérifiées par script : relecture humaine à faire.
- Pas encore relu par un enseignant ni testé par des élèves.
- Pas de figure : lectures graphiques données en texte (points, tableau de variations décrit, tableaux).
- Aucune promesse de note : c'est un outil d'entraînement.

## 5 visuels à faire (pour plus tard)
1. **Tableau croisé** : la question « fille demi-pensionnaire » et sa correction P(F ∩ D) / P_F(D) / P_D(F)
   (base : `captures/12-p1-01-desk.png`).
2. **Trèfle sur téléphone** : les trois probabilités du club (base : `captures/12-p3-04-mobile.png`).
3. **Les 4 niveaux** : bandeau « Je reconnais → Je comprends → Je sais la règle → Je calcule », 30 questions chacun.
4. **Fiche méthode** : extrait de la fiche Évolutions (base : `captures/3-resume.png`).
5. **Tableau des pièges** : 4 erreurs et leur règle (ex. « −20 % puis +20 % = 0 % » → « −4 % »),
   tiré de la fiche « À retenir » (base : `captures/4-resume-formules.png`).
