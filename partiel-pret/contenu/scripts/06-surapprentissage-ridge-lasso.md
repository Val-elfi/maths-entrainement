# 06 — Surapprentissage : Ridge ou Lasso ?
Pilier A · 55 s · écran + voix · ~30 min
**Pack qui prolonge** : aucun pack ne traite Ridge ni Lasso. Les moindres carrés (le cas λ = 0) sont dans « Algèbre
linéaire pour l'info (L1-L2) » (gratuit, 120 questions), fiche 9 (équations normales ; q1-01, q2-01), et dans la démo,
fiche 1 « Régression linéaire simple ». Lien : [LIEN PACKS].

## Accroche (0-2 s)
- Visuel : une courbe qui passe par TOUS les points en zigzaguant.
- Texte : **« 0 erreur à l'entraînement. Et c'est une mauvaise nouvelle. »**
- Voix : « Zéro erreur sur tes données d'entraînement ? C'est une mauvaise nouvelle. »
Variantes : « Ridge vs Lasso : la seule différence qui compte. » · « Pourquoi Lasso met des coefficients à zéro (et pas Ridge). »

## Déroulé
| t | Visuel | Texte à l'écran | Voix |
|---|---|---|---|
| 0-2 s | courbe zigzag | 0 erreur à l'entraînement. Mauvaise nouvelle. | (accroche) |
| 2-10 s | deux barres erreur train / test | Surapprentissage : erreur train ↓, erreur test ↑ | « Le modèle a appris le bruit par cœur : parfait à l'entraînement, mauvais sur de nouvelles données. » |
| 10-17 s | formule MCO | min Σ (yᵢ − xᵢᵀβ)² | « Les moindres carrés minimisent seulement l'erreur. Rien n'empêche des coefficients énormes. » |
| 17-27 s | formule Ridge | Ridge : + λ Σ βⱼ² (pénalité L2) | « Ridge ajoute lambda fois la somme des carrés des coefficients : ils rétrécissent vers zéro, sans jamais l'atteindre exactement. » |
| 27-37 s | formule Lasso | Lasso : + λ Σ \|βⱼ\| (pénalité L1) | « Lasso ajoute lambda fois la somme des valeurs absolues : certains coefficients tombent pile à zéro. Il sélectionne les variables. » |
| 37-44 s | losange vs cercle (contraintes L1 / L2) | L1 = losange (coins sur les axes) · L2 = cercle | « Pourquoi ? La contrainte L1 est un losange : ses coins sont sur les axes, l'optimum y tombe souvent. » |
| 44-50 s | curseur λ | λ = 0 → MCO · λ ↑ → modèle plus simple · λ par validation croisée | « Lambda égal zéro : on retrouve les moindres carrés. On choisit lambda par validation croisée. » |
| 50-53 s | encadré | Centrer-réduire les X avant ! | « Et on standardise les variables avant, sinon la pénalité est injuste. » |
| 53-55 s | courbe lisse | Sauvegarde pour ton partiel | « Sauvegarde pour ton partiel. » |

Exactitude : formulation « à une constante près » (scikit-learn écrit 1/(2n) devant l'erreur pour Lasso) ;
Ridge a une solution fermée β = (XᵀX + λI)⁻¹Xᵀy (à mettre en légende), Lasso non.

## Légende
Ridge (L2) rétrécit tous les coefficients ; Lasso (L1) en met certains exactement à 0. λ = 0 → moindres carrés.
Bonus partiel : Ridge a une solution fermée β̂ = (XᵀX + λI)⁻¹Xᵀy (variables centrées-réduites).

Hashtags : #machinelearning #regression #statistiques #partiels #etudiant
