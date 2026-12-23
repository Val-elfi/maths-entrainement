# 05 — Le test du χ² d'indépendance
Pilier A · 55 s · écran (tableau qui se remplit) + voix · ~30 min
**Pack qui prolonge** : « Probas-stats pour l'info (L2-L3) » (gratuit, 120 questions) : fiche 9 « Tests d'hypothèses,
khi-deux » ; h2-03 (tableau 3 × 4 → 6 degrés de liberté), h3-01 et h3-02 (khi-deux d'adéquation : statistique 2,
non-rejet à 5 %). Lien : [LIEN PACKS].

## Accroche (0-2 s)
- Visuel : un tableau 2×2 avec un gros « ? » entre les deux variables.
- Texte : **« Ces deux variables sont-elles liées ? 1 calcul. »**
- Voix : « Ces deux variables sont-elles indépendantes ? Un seul calcul pour trancher. »
Variantes : « Le test du khi-deux, sans rien apprendre par cœur sauf une formule. » · « D'où sort l'effectif théorique ? »

## Déroulé
| t | Visuel | Texte à l'écran | Voix |
|---|---|---|---|
| 0-2 s | tableau 2×2 | Ces deux variables sont-elles liées ? | (accroche) |
| 2-10 s | tableau observé | Observé : [30, 20] / [10, 40] · N = 100 · (données inventées) | « Cent personnes, deux variables à deux modalités. Voilà les effectifs observés. » |
| 10-18 s | totaux en marge | Lignes : 50, 50 · Colonnes : 40, 60 | « On calcule les totaux de lignes et de colonnes. » |
| 18-27 s | formule + tableau théorique | E = (total ligne × total colonne) / N → [20, 30] / [20, 30] | « S'il y avait indépendance, on attendrait total ligne fois total colonne sur N : 20 et 30. » |
| 27-36 s | formule | χ² = Σ (O − E)² / E = 5 + 3,33 + 5 + 3,33 ≈ 16,7 | « Khi-deux : somme de observé moins théorique au carré, sur théorique. Ici, environ 16,7. » |
| 36-42 s | formule ddl | ddl = (2−1)(2−1) = 1 | « Degrés de liberté : lignes moins un fois colonnes moins un. Ici, 1. » |
| 42-49 s | comparaison | 16,7 > 3,84 (seuil 5 %) → on rejette H₀ | « Seuil à 5 % pour 1 degré de liberté : 3,84. 16,7 est au-dessus : on rejette l'indépendance. » |
| 49-53 s | encadré rouge | Conditions : E ≥ 5 partout · lien ≠ cause | « Condition : tous les effectifs théoriques au moins 5. Et un lien n'est pas une cause. » |
| 53-55 s | tableau | Sauvegarde | « Sauvegarde pour le partiel. » |

Vérification (21/12/2026, NumPy) : E = [[20, 30], [20, 30]] ; χ² = 16,67 ; p ≈ 4,5·10⁻⁵ ; quantile 0,95 de χ²(1) = 3,841.
Note : calcul sans correction de continuité de Yates (certains cours l'appliquent en 2×2 : le dire en légende).

## Légende
Test du χ² d'indépendance pas à pas : effectifs théoriques, statistique, ddl, décision.
Exemple : χ² ≈ 16,7 > 3,84 → on rejette H₀ au seuil 5 %. (Sans correction de Yates : vérifie la convention de ton cours.)
Pour t'entraîner : pack gratuit « Probas-stats pour l'info » (fiche 9), lien en bio.

Hashtags : #khideux #statistiques #testdhypothese #partiels #etudiant
