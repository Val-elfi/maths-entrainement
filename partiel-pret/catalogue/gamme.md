# Gamme — 10 packs prioritaires (contenu original, format « page de révision »)

Écrit le 21/12/2026. Chaque pack = **une page HTML autonome** au format du projet : fiche résumé + QCM corrigé,
4 niveaux, correction expliquée, mode « revoir mes erreurs », KaTeX, sauvegarde locale (voir
`moteur/reference/revision-maths-3.html`), plus une **version PDF imprimable** (à ajouter, à demander à l'agent moteur).
Périmètre de chaque pack = programme officiel listé dans `programmes.md`. Texte, questions et exemples écrits par nous.
On ne recopie ni manuel, ni annale, ni sujet zéro.

---

## 1. Méthode de classement

Score = **Demande × Facilité × Urgence**, chaque critère noté de 1 à 5. Les notes sont des **hypothèses** ; les
faits qui les appuient sont sourcés.
- **Demande** : taille du public (chiffres officiels quand ils existent) et envie de payer.
  DNB 2026 : 853 874 candidats ; épreuves anticipées 2026 : 529 876 candidats (dossier de presse « Examens 2026 »,
  ministère, lu le 21/12/2026). Supérieur : pas de chiffre par UE (hypothèse).
- **Facilité** : questions courtes, calculables, vérifiables par script = 5. Gros programme, figures = 3.
- **Urgence** (vu du 21/12/2026) : partiels de janvier (2-3 semaines) = 5 ; brevets blancs et bacs blancs, souvent
  de janvier à mars selon l'établissement (**hypothèse**, dates non publiées au niveau national) = 4 ;
  épreuves de juin 2027 seulement = 3 ; pas d'examen proche = 1-2.
  Dates officielles : spé maths 16 ou 17/06/2027 ; EAM 21/06/2027 ; brevet maths 28/06/2027 (`programmes.md`).

## 2. Classement

| Rang | Pack | D | F | U | Score |
|---|---|---|---|---|---|
| **1** | Brevet 2027 — Automatismes | 5 | 5 | 4 | **100** |
| 2 | Probas-stats pour l'info (L2-L3) — partiels | 3 | 4 | 5 | 60 |
| 3 | EAM 1re spé — le QCM des 6 points | 4 | 5 | 3 | 60 |
| 4 | Bac spé maths Tle — 100 questions avant le bac blanc | 4 | 3 | 4 | 48 |
| 5 | EAM 1re sans spé — automatismes et modèles | 3 | 5 | 3 | 45 |
| 6 | Algèbre linéaire L1-L2 info | 3 | 4 | 3 | 36 |
| 7 | Maths pour le ML (L3-M1) | 2 | 4 | 4 | 32 |
| 8 | Graphes, RO et logique (L3 info / MIAGE) | 2 | 4 | 4 | 32 |
| 9 | Seconde 2026 — automatismes et fonctions | 3 | 4 | 2 | 24 |
| 10 | 6e — fractions et décimaux | 3 | 5 | 1 | 15 |

En cas d'égalité, l'urgence passe devant (d'où le rang 2 avant le rang 3).

## 3. Fiches des packs

Prix = **hypothèses à tester**. Repères (relevés le 21/12/2026, détail dans `concurrence-scolaire.md`) :
ABC Brevet maths 3e ebook 6,49 € ; ABC du Bac 2027 maths spé 1re (385 QCM) 8,90 € papier / 7,99 € numérique ;
Annabac 1re spé nouvelle épreuve 7,60 € / 5,99 € PDF ; Prépabac maths Tle 12,90 € / 9,99 € ePub ;
Les Bons Profs « préparation aux examens » dès 16,99 € ; Kartable 14,99 €/mois (5 €/mois en promo Noël).
Supérieur : cours particulier ≈ 21 €/h (Superprof, `site/NOTES-prix.md`), Studocu ≈ 10 €/mois (**à vérifier**).

### 1. « Brevet 2027 — Automatismes : 120 questions sans calculatrice »
- **Niveau** : 3e (programme 2020 ; brevet 2027 porte sur le programme de 3e).
- **Chapitres** (= liste indicative d'automatismes DNB, oct. 2025) : fractions et décimaux ; pourcentages ;
  notation scientifique ; carrés, divisibilité ; calcul littéral et équations simples ; repérage ; angles ; unités ;
  périmètres, aires, volumes ; Pythagore, Thalès, cosinus ; transformations ; probas simples, moyenne, médiane,
  lecture de graphiques ; proportionnalité ; programmes de calcul.
- **Questions** : 120 (4 niveaux × 30) + mode « épreuve 20 min » (tirage de 12 à 15 questions, si le moteur le
  permet : **à demander à l'agent moteur**). Fiche résumé de 2 pages.
- **Prix** : **6 €** (hypothèse). Sous l'ebook Nathan (6,49 €), au-dessus du gratuit grâce au format.
- **Canal** : Payhip (voir § 4). **Acheteur** : le **parent** (élève de 14-15 ans) ; l'élève prescrit.

### 2. « Probabilités et statistiques pour l'info — 100 questions pour les partiels »
- **Niveau** : L2-L3 info, MIAGE, MIASHS (UE vues à Grenoble STA351/STA401, Nanterre S3-S4, Dauphine L3 S5, Nancy M1).
- **Chapitres** : dénombrement ; probas conditionnelles, Bayes ; variables aléatoires discrètes et continues ;
  lois usuelles (binomiale, Poisson, exponentielle, normale) ; espérance, variance ; estimation, intervalles de
  confiance ; tests (dont khi-deux) ; corrélation (Pearson), régression linéaire.
- **Questions** : 100 (4 × 25). **Prix** : **9 €** (hypothèse ; tester 9 € contre 12 €, cf. `business/modele.md`).
- **Canal** : Payhip ou Gumroad. **Acheteur** : l'**étudiant**, majeur, qui paie seul.
- Atout : colle aux vidéos déjà écrites (`contenu/scripts/01-pearson`, `05-khi-deux`).

### 3. « Épreuve anticipée de maths 1re spé — le QCM des 6 points : 120 questions »
- **Niveau** : 1re générale spé maths (programme 2026 ; EAM du 21/06/2027).
- **Chapitres** : automatismes de 1re (taux d'évolution ; produit nul, signe ; lectures graphiques, droites ;
  statistiques ; probas conditionnelles) + automatismes de 2nde + notions de 1re (suites, second degré, dérivée,
  exponentielle, trigonométrie, produit scalaire, variables aléatoires) au niveau QCM.
- **Questions** : 120, sans calculatrice. **Prix** : **7 €** (hypothèse ; sous ABC du Bac 7,99-8,90 €).
- **Canal** : Payhip. **Acheteur** : lycéen (16-17 ans) ou parent → paiement par un parent par défaut.

### 4. « Bac spé maths Tle 2027 — 100 questions avant le bac blanc »
- **Niveau** : Tle spé (programme **2019**, encore en vigueur pour le bac 2027).
- **Chapitres** : suites ; limites ; dérivation, convexité ; continuité ; logarithme ; sinus et cosinus ;
  primitives, équations différentielles ; intégrales ; dénombrement ; géométrie dans l'espace ; Bernoulli,
  binomiale ; sommes de variables aléatoires, loi des grands nombres.
- **Questions** : 100. **Prix** : **9 €** (hypothèse ; sous Prépabac 9,99-12,90 €).
- **Canal** : Payhip. **Acheteur** : lycéen ou parent.

### 5. « EAM 1re sans spécialité — 100 questions »
- **Niveau** : 1re générale sans spé (maths intégrées à l'enseignement scientifique, programme 2026).
- **Chapitres** : automatismes ; information chiffrée ; phénomènes aléatoires ; variation linéaire ;
  modélisation quadratique ; variation exponentielle.
- **Questions** : 100. **Prix** : **6 €** (hypothèse). **Canal** : Payhip. **Acheteur** : parent.
- Production rapide si le pack 3 existe (beaucoup d'automatismes communs).

### 6. « Algèbre linéaire L1-L2 info — 100 questions »
- **Chapitres** : systèmes, pivot ; matrices ; espaces vectoriels, bases, dimension ; applications linéaires ;
  déterminant ; valeurs propres, diagonalisation.
- **Questions** : 100. **Prix** : **9 €** (hypothèse). **Canal** : Payhip/Gumroad. **Acheteur** : étudiant.
- Urgence moyenne : souvent au S2 (Grenoble MAT201), donc partiels de mai.

### 7. « Maths pour le ML — régression, ACP, gradient »
- **Niveau** : L3-M1 info/MIAGE (Dauphine M1 « Machine learning and applications », Grenoble L3 option ML).
- **Chapitres** : régression linéaire et moindres carrés ; régression logistique, sigmoïde ; descente de gradient ;
  surapprentissage, ridge, lasso ; ACP (valeurs propres, variance expliquée) ; métriques d'évaluation.
- **Questions** : 100. **Prix** : **12 €** (hypothèse, public plus âgé, moins d'offre). **Acheteur** : étudiant.
- Atout : c'est la matière de l'utilisateur ; 4 scripts vidéo existent déjà.

### 8. « Graphes, recherche opérationnelle et logique — L3 info / MIAGE »
- **Chapitres** : graphes (parcours, plus courts chemins, arbres couvrants, flots) ; programmation linéaire ;
  logique propositionnelle et du 1er ordre.
- **Questions** : 100. **Prix** : **9 €** (hypothèse). **Acheteur** : étudiant.

### 9. « Seconde 2026 — automatismes et fonctions »
- **Chapitres** : automatismes ; nombres réels, arithmétique ; vecteurs, droites ; fonctions (variations,
  extrémums) ; information chiffrée, probabilités ; logique et ensembles.
- **Questions** : 100. **Prix** : **6 €** (hypothèse). **Acheteur** : parent.
- Nouveau programme 2026 : peu de ressources à jour (hypothèse), mais pas d'examen proche.

### 10. « 6e — fractions et décimaux »
- **Chapitres** (programme 2025) : entiers et décimaux ; fractions (quotient, fraction d'une quantité,
  pourcentages simples) ; premiers pas en algèbre.
- **Questions** : 80. **Prix** : **5 €** (hypothèse). **Acheteur** : parent.
- Très facile, demande diffuse, aucune urgence : à faire seulement si les packs 1 et 3 se vendent.

## 4. Canal de vente : ce qu'il reste par vente (avant cotisations)

Calcul fait le 21/12/2026, carte européenne standard. Frais : Payhip gratuit = 5 % + frais Stripe
(payhip.com/pricing, lu via WebFetch) ; Stripe = 1,5 % + 0,25 € (`recherche/RESUME.md`) ; Gumroad = 10 % + 0,50 $
≈ 0,47 € (`business/couts.md`).

| Prix | Payhip (gratuit) | Gumroad | Lien Stripe seul |
|---|---|---|---|
| 5 € | 4,42 € | 4,03 € | 4,67 € |
| 6 € | 5,36 € | 4,93 € | 5,66 € |
| 7 € | 6,29 € | 5,83 € | 6,64 € |
| 9 € | 8,16 € | 7,63 € | 8,62 € |
| 12 € | 10,97 € | 10,33 € | 11,57 € |

- **Payhip** (proposé pour les packs) : sans abonnement, livre le fichier, **collecte et reverse la TVA UE** sur
  le numérique (page lue). Moins cher que Gumroad à petit prix.
- **Gumroad** : plus connu, vendeur officiel (gère la TVA), plus cher sous 10 €.
- **Lien Stripe seul** : le moins cher, mais livraison et TVA à gérer soi-même : garder pour le service « ton cours ».
- Articulation avec la franchise de TVA : **à demander à un comptable** (déjà noté dans `business/modele.md`).
- Mineurs : le paiement passe par un **parent** ; aucune donnée de l'élève n'est demandée.

## 5. Recommandation : LE pack à produire cette semaine

**Pack 1 — « Brevet 2027 — Automatismes : 120 questions sans calculatrice », 6 €.**

Pourquoi lui :
1. **Le plus gros public** : 853 874 candidats au DNB 2026 (ministère, lu).
2. **Une partie nouvelle et stressante** : 6 points sur 20, 20 minutes, sans calculatrice, depuis la session 2026
   (académie Nancy-Metz, lu). Le parent cherche un outil prêt.
3. **Le plus simple à fabriquer juste** : le périmètre tient en 3 pages (liste officielle d'octobre 2025) ;
   chaque réponse est un calcul court qu'un script peut vérifier → moins de risque d'erreur (notre point faible).
4. **Longue fenêtre de vente** : brevets blancs (janvier-mars, hypothèse) puis brevet le 28/06/2027.
5. **Réutilisable** : le même gabarit donne les packs 3 et 5 (EAM) en quelques jours.

Limites honnêtes : MathALÉA est gratuit sur le même créneau ; l'ebook Nathan coûte 6,49 €. Notre seul avantage est
le **format** (explication de chaque erreur, mode erreurs, chrono 20 min, version imprimable). Si le pack ne se vend
pas à 6 €, la place payante au collège est sans doute trop étroite : on bascule l'effort sur le supérieur (packs 2, 7).

En parallèle, si l'utilisateur a du temps pendant les vacances : **pack 2 (probas-stats)**, pour les partiels de
janvier. Acheteur majeur, pas de question de mineurs, et c'est sa matière.

Plan court pour le pack 1 (hypothèse de durée) :
- J1 : découper la liste officielle en ~40 items → 3 questions par item, 4 niveaux.
- J2-J3 : rédiger 120 questions + explications ; vérification automatique des calculs (Python).
- J4 : relecture humaine complète (l'utilisateur) ; corriger.
- J5 : fiche résumé 2 pages + PDF imprimable ; captures pour la page de vente.
- J6 : mise en vente **seulement** si le cadre légal est prêt (SIRET, CGV : voir `business/` et `site/`) ;
  sinon, test gratuit auprès de 5 familles pour mesurer l'intérêt.
