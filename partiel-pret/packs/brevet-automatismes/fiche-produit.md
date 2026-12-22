# Fiche produit — « Brevet 2027 — Automatismes : 120 questions sans calculatrice »

Pas de vente pour l'instant (décision de l'utilisateur, 22/12/2026) : cette fiche décrit seulement le contenu.
Ni prix, ni texte de vente. Le volet commercial sera écrit plus tard, si le projet est lancé.

## En une phrase
Une page web en un seul fichier (`brevet-automatismes.html`) pour s'entraîner à la 1re partie de l'épreuve
de maths du brevet 2027, « automatismes et applications directes » (6 points, 20 minutes, sans calculatrice) :
9 fiches méthode et 120 questions corrigées, chaque mauvaise réponse expliquée.

## L'épreuve visée (état au 22/12/2026)
- Session 2027 : note de service « Définition des épreuves du DNB à compter de la session 2027 »,
  BO spécial n° 4 du 17/09/2026. Le BO refuse les robots : contenu relu sur les sites des académies de
  Toulouse, Bordeaux et Nancy-Metz. Même structure qu'en 2026 (6 points + 14 points, 20 minutes sans
  calculatrice) ; 1re partie renommée « automatismes et applications directes », **questions à réponses
  courtes : pas de QCM le jour J** ; plus de liste d'automatismes, toute la matière du cycle 4 peut tomber.
- Le QCM de la page sert à l'entraînement (chaque piège est expliqué) ; la fiche « À retenir » dit à l'élève
  de chercher sa réponse avant de lire les options.
- Programme évalué : cycle 4 de 2020 (BO n° 31 du 30/07/2020). Le nouveau programme de cycle 4
  (BO du 5 mars 2026) n'entre en 3e qu'à la rentrée 2028.

## Pour qui
- Élèves de 3e qui passent le brevet en juin 2027 (programme de cycle 4, BO n° 31 du 30/07/2020).
- Utile aussi en fin de 4e pour revoir les bases (fractions, puissances, calcul littéral, Pythagore).
- Usage autonome : l'élève n'a besoin ni de compte, ni d'Internet, ni de donner une information.

## Ce que contient la page
**Onglet Résumé : 9 fiches courtes**
1. Calcul numérique et fractions (priorités, relatifs, fractions, divisibilité, tableau des fractions usuelles)
2. Puissances et écriture scientifique (carrés de 1 à 12, puissances de 10, règles)
3. Calcul littéral (réduire, développer, factoriser, programmes de calcul)
4. Proportionnalité et pourcentages (retour à l'unité, hausses et baisses, évolutions successives, vitesse, échelle)
5. Équations (premier degré, produit nul, x² = a)
6. Géométrie de base (repère, angles, Pythagore, Thalès, cosinus, aires et volumes, conversions, agrandissement, transformations)
7. Statistiques et probabilités (moyenne, médiane, étendue, fréquence, probabilité, deux épreuves)
8. Fonctions et lecture graphique (image, antécédent, linéaire, affine, tableau de valeurs)
9. À retenir le jour J (méthode des 20 minutes + tableau de 8 pièges classiques)

**Onglet QCM : 120 questions en 4 niveaux de 30**
| Niveau | Nom | Ce qu'on travaille |
|---|---|---|
| 1 | Je reconnais | vocabulaire, écritures simples, premiers calculs |
| 2 | Je comprends | propriétés, écritures égales, règles de signe |
| 3 | Je sais la règle | appliquer la bonne règle (fractions, puissances, développements, Pythagore, Thalès…) |
| 4 | Je calcule | calculs de tête avec les pièges classiques |

- 112 questions à choix unique, 8 questions à trèfle ☘ (plusieurs bonnes réponses).
- Les mauvaises réponses proposées sont des **erreurs réelles** d'élèves ; la correction nomme l'erreur
  (« tu as ajouté les dénominateurs », « tu as calculé 7 × 2 au lieu de 7 × 7 »…).
- Chaque question cite la partie du programme officiel concernée.
- Répartition par thème du programme : A nombres et calculs 58, B données/fonctions/proportionnalité 39,
  D géométrie 12, C grandeurs et mesures 9, E programmes de calcul 2.

**Fonctions de la page** : score, carte des 120 questions, mode « revoir mes erreurs », sauvegarde automatique
dans le navigateur, clavier, affichage téléphone, formules propres (KaTeX), fonctionne hors ligne.

## Qualité et limites (à dire honnêtement)
- Contenu 100 % original, aligné sur le programme officiel ; aucun manuel, aucune annale, aucun sujet recopié.
- 111 questions sur 120 vérifiées par un script Python (fractions exactes) : la bonne réponse est juste et
  aucun distracteur n'est juste. Les 9 autres (vocabulaire, définitions) ont une justification écrite à relire.
- Pas encore relu par un enseignant ni testé par des élèves.
- Pas de figure : les questions de « lecture graphique » donnent des points ou un tableau de valeurs en texte.
- Pas encore de mode « épreuve 20 minutes » chronométré ni de version PDF imprimable (à demander au moteur).
- Aucune promesse de note : c'est un outil d'entraînement.

## 5 visuels à faire (pour plus tard)
1. **Capture QCM + correction** : une question de fractions avec une mauvaise réponse cochée et l'explication
   « tu as ajouté le même nombre en haut et en bas » (base : `captures/1-qcm-correction.png`).
2. **Téléphone** : la page sur un écran de smartphone, titre et première question (base : `captures/5-mobile-qcm.png`).
3. **Les 4 niveaux** : bandeau « Je reconnais → Je comprends → Je sais la règle → Je calcule » avec 30 questions chacun.
4. **Fiche méthode** : extrait de la fiche Géométrie (tableau des aires et volumes) (base : `captures/4-resume-formules.png`).
5. **Tableau des pièges** : 4 erreurs classiques et leur bonne règle (ex. « 1 h 15 = 1,15 h » → « 1,25 h »),
   tiré de la fiche « À retenir ».
