# Fiche produit : « Bac spé maths Tle : 120 questions avant le bac blanc »

Pas de vente pour l'instant (décision de l'utilisateur, 21/12/2026) : cette fiche décrit seulement le contenu.
Ni prix, ni texte de vente. Le volet commercial sera écrit plus tard, si le projet est lancé.

## En une phrase
Une page web en un seul fichier (`terminale-spe.html`) pour réviser la spécialité mathématiques de terminale
générale avant un bac blanc : 10 fiches méthode et 120 questions corrigées. Chaque mauvaise réponse proposée
est expliquée : la correction dit pourquoi elle est fausse.

## Pour qui
- Élèves de terminale générale qui suivent la spécialité mathématiques (bac 2027).
- Usage autonome : ni compte, ni Internet, ni information demandée. Aucun lien vers un réseau social,
  aucune collecte (la progression reste dans le navigateur de l'élève).
- Public mineur : la page ne demande rien et n'envoie rien.

## Le périmètre (ce qui est sourcé)
Programme de l'enseignement de spécialité de mathématiques de la classe terminale de la voie générale,
**BO spécial n° 8 du 25 juillet 2019** (arrêté du 19/07/2019), encore en vigueur pour le bac 2027 ; un nouveau
programme s'appliquera en terminale à la rentrée 2027 (détail et liens dans `catalogue/programmes.md`, [S5] [S6]).
Chaque question cite la rubrique du programme dont elle relève, avec son intitulé officiel
(ex. « Analyse : Suites », « Probabilités : Concentration, loi des grands nombres »).
La partie « Algorithmique et programmation » (listes en Python) n'est pas couverte.

## Ce que contient la page
**Onglet Résumé : 10 fiches méthode**
1. Suites : récurrence, limites, convergence monotone, suites $u_{n+1} = f(u_n)$, seuils
2. Limites de fonctions et continuité (formes indéterminées, croissances comparées, asymptotes, TVI)
3. Dérivation et convexité (tableau des dérivées de composées, point d'inflexion, inégalités de convexité)
4. Fonction logarithme (règles, domaine, changement d'inconnue), avec des repères sur sinus et cosinus
5. Primitives et équations différentielles (tableau des primitives, $y' = ay$, $y' = ay + b$, $y' = ay + f$)
6. Calcul intégral (Chasles, valeur moyenne, aire entre deux courbes, intégration par parties)
7. Combinatoire et dénombrement (tableau « ordre / répétition », Pascal, chemins, lettres répétées)
8. Bernoulli, loi binomiale, sommes de variables, Bienaymé-Tchebychev, loi des grands nombres
9. Géométrie dans l'espace (vecteurs, bases, droites, plans, produit scalaire, projeté orthogonal)
10. À retenir (11 pièges classiques et leur bonne règle, format de l'épreuve écrite 2027, réflexes, périmètre)

**Onglet QCM : 120 questions en 4 niveaux de 30**
| Niveau | Nom | Ce qu'on travaille |
|---|---|---|
| 1 | Je reconnais | limites de référence, dérivées et primitives simples, règles du logarithme, $E(X) = np$, coordonnées |
| 2 | Je comprends | récurrence, gendarmes, TVI, inéquations avec $\ln$, $y' = ay + b$, IPP, Pascal, concentration |
| 3 | J'applique | seuils, expression conjuguée, convexité, équations en $e^x$, refroidissement, taille d'échantillon, angles, plans |
| 4 | Je calcule sans piège | points fixes, croissances comparées, suites d'intégrales, surréservation, Tchebychev contre valeur exacte, projeté orthogonal |

- 108 questions à choix unique, 12 questions à trèfle ☘ (plusieurs bonnes réponses), soit 10 %.
- Répartition par rubrique du programme : suites 12, limites 9, continuité 6, dérivation et convexité 11,
  logarithme 11, sinus et cosinus 4, primitives et équations différentielles 10, calcul intégral 10,
  dénombrement 9, schéma de Bernoulli 10, sommes de variables 7, concentration et loi des grands nombres 6,
  géométrie dans l'espace 15 (vecteurs 5, orthogonalité 5, représentations paramétriques et équations 5).
- Les mauvaises réponses proposées sont des erreurs fréquentes ; la correction dit pourquoi chacune est
  fausse (« oublie le domaine de $\ln$ », « additionne les écarts-types », « confond $f' = 0$ et point
  d'inflexion », « prend un majorant pour la limite »).
- Énoncés autonomes : chaque question redonne ses données (aucun renvoi à une autre question).

**Fonctions de la page** (moteur commun) : score, carte des 120 questions, mode « revoir mes erreurs »,
onglet « À revoir aujourd'hui », partiel blanc chronométré, impression / PDF (41 pages avec corrigé),
sauvegarde dans le navigateur, clavier, téléphone, formules KaTeX, fonctionne hors ligne.

## Qualité et limites (à dire honnêtement)
- Contenu 100 % original : aucun manuel, aucun sujet de bac (ni annale, ni sujet zéro), aucun cours
  d'enseignant ni cours en ligne recopié. Seuls les intitulés de rubriques du programme officiel sont repris
  (dans les références).
- 120 questions sur 120 vérifiées par un script (sympy : limites, dérivées, primitives, intégrales,
  résolutions, sympy.stats ; fractions exactes ; énumérations) : la ou les bonnes réponses sont justes et
  aucun distracteur n'est juste. Les affirmations « toujours vraies » sont testées sur des familles
  d'exemples. Test de mutation : 349 réponses faussées exprès, toutes détectées.
- Les explications (texte) ne sont pas vérifiées par script : relecture humaine à faire.
- Pas encore relu par un enseignant ni testé par des élèves.
- Le format est un QCM : il entraîne aux réflexes et aux pièges, pas à la rédaction des exercices du bac.
  Or l'épreuve écrite 2027 (note de service du 11/09/2026, BO spécial n° 4 du 17/09/2026) compte 4 exercices
  rédigés, 2 points sur 20 de maîtrise de la langue, et le même BO demande de limiter les QCM : la fiche
  « À retenir » le dit et conseille d'écrire la justification de chaque réponse.
- Pas de figure (courbes, solides) : la géométrie et les lectures se font par le calcul.
- Aucune promesse de note : c'est un outil d'entraînement.

## 5 visuels à faire (pour plus tard)
1. **« Croissante et majorée par 5 » ne veut pas dire « tend vers 5 »** (question su1-03, piège classique).
2. **Bienaymé-Tchebychev contre la valeur exacte** : 0,25 contre 0,06 pour $\mathcal{B}(100 ; 0{,}5)$ (question lg3-02).
3. **La surréservation** : 52 billets, 50 places (base : `captures/12-bi3-04-bureau.png`).
4. **Les 4 niveaux** : bandeau « Je reconnais → Je comprends → J'applique → Je calcule sans piège ».
5. **Tableau des dérivées de composées** (base : `captures/13-fiche-r-derivation.png`).
