# Fiche produit : « Probas-stats pour l'info : 120 questions pour les partiels »

Pas de vente pour l'instant (décision de l'utilisateur, 21/12/2026) : cette fiche décrit seulement le contenu.
Ni prix, ni texte de vente. Le volet commercial sera écrit plus tard, si le projet est lancé.

## En une phrase
Une page web en un seul fichier (`probas-stats-info.html`) pour réviser les probabilités et la statistique
de L2-L3 informatique, MIAGE et MIASHS : 10 fiches méthode et 120 questions corrigées. Chaque mauvaise
réponse est expliquée, et les exemples viennent de l'informatique.

## Pour qui
- Étudiants de L2-L3 informatique, MIAGE ou MIASHS qui ont une UE de probabilités-statistique au semestre
  d'automne (partiels de janvier) ou de printemps.
- Utile aussi en M1 MIAGE pour reprendre les bases avant une UE de statistique ou d'analyse de données.
- Usage autonome : ni compte, ni Internet, ni information demandée. Aucun lien vers un réseau social.

## Le périmètre (ce qui est sourcé)
Le supérieur n'a pas de programme national. Le périmètre reprend les thèmes communs aux maquettes publiques
de 4 établissements, relevées le 21/12/2026 (détail et liens dans `catalogue/programmes.md`) :
- [S14] Université Grenoble Alpes, licence informatique : L1 « analyse élémentaire et intro stats-probas »,
  L2 « statistique et calcul des probabilités » et « méthodes statistiques », L3 MIAGE « validation
  d'algorithmes et modèles statistiques » ;
- [S15] Paris Nanterre, MIASHS parcours MIAGE : L2 « analyse et probabilités S3, S4 » (maquette de 2022) ;
- [S16] Paris Dauphine-PSL, L3 MIAGE S5 : « probabilités et statistiques », « analyse de données » ;
- [S17] Université de Lorraine, M1 MIAGE, UE701 : « statistiques ».
Ces maquettes donnent des noms d'UE, pas le contenu des cours. Le découpage en chapitres est notre synthèse ;
chaque question cite les maquettes qui justifient son thème.

## Ce que contient la page
**Onglet Résumé : 10 fiches méthode**
1. Dénombrement et probabilités discrètes (tableau « ordre / répétition », hachage et collisions)
2. Conditionnement, indépendance, Bayes (cas rares, tableau de fiabilité série / parallèle / k sur n)
3. Variables aléatoires, espérance, variance (linéarité, indicatrices, covariance)
4. Lois discrètes usuelles (tableau Bernoulli, binomiale, géométrique, Poisson, uniforme : situation, loi, E, V)
5. Lois continues et loi normale (uniforme, exponentielle sans mémoire, centrer-réduire, table de Φ)
6. Sommes, loi des grands nombres, TCL (Markov, Bienaymé-Tchebychev, facteur √n)
7. Statistique descriptive, corrélation, régression (quantiles et latence p90, robustesse, Simpson)
8. Estimation et intervalles de confiance (sans biais, n − 1, Student, proportion, taille d'échantillon)
9. Tests d'hypothèses (risques, p-valeur, seuils, test A/B de deux proportions, khi-deux)
10. À retenir (9 pièges classiques et leur bonne règle, réflexes de QCM, périmètre)

**Onglet QCM : 120 questions en 4 niveaux de 30**
| Niveau | Nom | Ce qu'on travaille |
|---|---|---|
| 1 | Je reconnais | formules de base : dénombrement, P(A∣B), E et V, paramètres des lois, médiane, p-valeur |
| 2 | Je comprends | Bayes, fiabilité, binomiale et Poisson, exponentielle sans mémoire, Tchebychev, IC simple |
| 3 | J'applique | collisions de hachage, détecteur d'intrusion, quantiles de la loi normale, TCL, test A/B, Student |
| 4 | Je calcule sans piège | anniversaires, double test, E(1/X), covariance nulle, N(μ ; σ²), Monte-Carlo, Simpson |

- 108 questions à choix unique, 12 questions à trèfle ☘ (plusieurs bonnes réponses), soit 10 %.
- Répartition par thème : lois continues 18, conditionnement 17, lois discrètes 17, variables aléatoires 16,
  dénombrement 13, statistique descriptive 11, tests 11, estimation 9, LGN et TCL 8.
- Exemples d'informatique : tables de hachage, mots de passe et clés, temps d'exécution et latences,
  files de requêtes (Poisson), pannes de serveurs (exponentielle), redondance et vote majoritaire,
  filtre anti-spam et détection d'intrusion, tests A/B, Monte-Carlo.
- Les mauvaises réponses proposées sont des erreurs fréquentes ; la correction dit pourquoi chacune est
  fausse (« divise par la variance au lieu de l'écart-type », « oublie le √n », « ne compte qu'une queue »).
- 2 questions avec un tableau dans l'énoncé (test A/B, paradoxe de Simpson ; HTML, pas d'image).

**Fonctions de la page** (moteur commun) : score, carte des 120 questions, mode « revoir mes erreurs »,
partiel blanc chronométré, impression / PDF (41 pages avec corrigé), sauvegarde dans le navigateur,
clavier, téléphone, formules KaTeX, fonctionne hors ligne.

## Qualité et limites (à dire honnêtement)
- Contenu 100 % original : aucun manuel, aucun sujet d'examen, aucun cours d'enseignant ni cours en ligne
  recopié. Seuls les intitulés d'UE des maquettes publiques sont repris (dans les références).
- 120 questions sur 120 vérifiées par un script (énumération, fractions exactes, sympy ; scipy pour les
  quantiles des lois normale, de Student et du khi-deux) : la ou les bonnes réponses sont justes et aucun
  distracteur n'est juste. Test de mutation : 348 réponses faussées exprès, toutes détectées.
- Les explications (texte) ne sont pas vérifiées par script : relecture humaine à faire.
- Pas encore relu par un enseignant ni testé par des étudiants.
- Les notations varient d'un cours à l'autre (loi géométrique sur {0, 1, …} ou {1, 2, …}, N(μ ; σ²) ou
  N(μ ; σ), définition des quartiles) : la page le signale et choisit une convention dans chaque énoncé.
- Aucune promesse de note : c'est un outil d'entraînement.

## 5 visuels à faire (pour plus tard)
1. **Détecteur d'intrusion** : « 99 % de détection, et pourtant 2 alertes sur 3 sont fausses » (question c2-01).
2. **Paradoxe de Simpson sur téléphone** : A gagne sur ordinateur et sur mobile, B gagne au total
   (base : `captures/12-s3-03-mobile.png`).
3. **Test A/B** : le tableau des clics et les trois probabilités à ne pas confondre (base : `captures/12-c3-03-bureau.png`).
4. **Les 4 niveaux** : bandeau « Je reconnais → Je comprends → J'applique → Je calcule sans piège ».
5. **Tableau des lois discrètes** : situation informatique, loi, espérance, variance (base : `captures/13-fiche-r-loid.png`).
