# 01 — Le coefficient de Pearson en 45 s
Pilier A · 45 s · tableau blanc ou écran + voix · ~25 min (tournage + montage + publication)
Zones sûres : formule et chiffres entre y = 270 et y = 1240, x = 120 à 900 (voir `../strategie.md`).
**Pack qui prolonge** : la démo « Régression linéaire et ACP — bases » (gratuite, 40 questions, 4 fiches) reprend ces
données telles quelles : x = (1, …, 5), y = (2, 4, 5, 4, 5) (pente 0,6 ; R² = 0,6 ; r ≈ 0,77) et x = (−2, …, 2), y = x²
(r = 0). Puis « Probas-stats pour l'info (L2-L3) » (120 questions) : fiche 7 « Statistique descriptive, corrélation,
régression » ; s1-03 (trois points alignés → r = −1). Lien : [LIEN PACKS].

## Accroche (0-2 s) — en couches
- Visuel : un nuage en forme de U (parabole) parfaite.
- Texte à l'écran : **« r = 0. Pourtant Y dépend de X. »**
- Voix : « Ce nuage a une corrélation de zéro. Et pourtant, Y dépend complètement de X. »
Variantes à tester : « r = 0 ne veut PAS dire "aucun lien". » · « Le piège de Pearson à connaître avant ton partiel. »

## Déroulé
| t | Visuel | Texte à l'écran | Voix |
|---|---|---|---|
| 0-2 s | parabole, points x = -2…2, y = x² | r = 0. Pourtant Y dépend de X. | (accroche) |
| 2-9 s | formule écrite | r = cov(X,Y) / (σ_X σ_Y) | « Pearson, c'est la covariance divisée par le produit des écarts-types. » |
| 9-15 s | règle graduée -1 … 0 … 1 | -1 ≤ r ≤ 1 | « Ça donne toujours un nombre entre moins un et un. » |
| 15-25 s | mini-tableau x = 1,2,3,4,5 ; y = 2,4,5,4,5 | Σ(x−x̄)(y−ȳ) = 6 · Σ(x−x̄)² = 10 · Σ(y−ȳ)² = 6 | « Exemple : moyennes 3 et 4. Somme des produits des écarts : 6. Sommes des carrés : 10 et 6. » |
| 25-31 s | résultat encadré | r = 6 / √60 ≈ 0,77 | « r égale 6 sur racine de 60 : environ 0,77. Lien linéaire positif, assez fort. » |
| 31-40 s | retour à la parabole | r mesure un lien **LINÉAIRE** | « Mais r ne voit que les droites. Sur ce U, y = x², r vaut 0. Zéro corrélation ne veut pas dire indépendance. » |
| 40-43 s | une croix rouge sur « corrélation = cause » | ≠ causalité · sensible aux valeurs extrêmes | « Et un r fort ne prouve aucune cause. » |
| 43-45 s | logo texte simple | Sauvegarde pour ton partiel | « Sauvegarde pour ton partiel. » (boucle vers le U du début) |

Vérification (faite le 21/12/2026, Python) : r(x, x²) sur x = -2…2 vaut 0 ; r = 6/√60 = 0,7746.

## Légende
r = 0 ne veut pas dire « pas de lien ». Le piège de Pearson en 45 s (formule + exemple calculé à la main).
Tu révises les stats pour janvier ? Sauvegarde 📌
Le même exemple est corrigé dans la démo gratuite (40 questions) : lien en bio.

Hashtags : #statistiques #partiels #etudiant #maths #revision
