# 04 — Sigmoïde et régression logistique
Pilier A · 50 s · écran + voix · ~25 min
**Pack qui prolonge** : aucun pack ne traite la régression logistique ni le maximum de vraisemblance. Briques :
« Automatismes de Première », fiche 8 (exponentielle : eᵃ eᵇ = eᵃ⁺ᵇ) ; « Bac spé maths Tle », fiche 4 (logarithme,
pour le logit) ; « Probas-stats pour l'info », fiche 3 (variables aléatoires). Lien : [LIEN PACKS].

## Accroche (0-2 s)
- Visuel : la courbe en S qui se dessine.
- Texte : **« Comment une droite devient une probabilité. »**
- Voix : « Comment transformer une droite en probabilité ? Avec ce S. »
Variantes : « La régression logistique n'est pas une régression comme les autres. » · « σ(0) = ? (réponse en 2 s) »

## Déroulé
| t | Visuel | Texte à l'écran | Voix |
|---|---|---|---|
| 0-2 s | courbe en S | Comment une droite devient une probabilité. | (accroche) |
| 2-9 s | formule | σ(z) = 1 / (1 + e^(−z)) | « La sigmoïde : 1 sur 1 plus exponentielle de moins z. » |
| 9-15 s | trois points sur la courbe | σ(0) = 0,5 · z → +∞ : 1 · z → −∞ : 0 | « En zéro elle vaut un demi. Elle tend vers 1 et vers 0 : toujours entre les deux, comme une probabilité. » |
| 15-23 s | formule du modèle | P(Y=1 \| x) = σ(β₀ + β₁x) | « Régression logistique : on passe une droite, bêta zéro plus bêta un x, dans la sigmoïde. » |
| 23-33 s | exemple | β₀ = −4, β₁ = 2 · x = 2 → z = 0 → p = 0,5 · x = 3 → z = 2 → p ≈ 0,88 | « Exemple : bêta zéro moins 4, bêta un égal 2. À x = 2, z = 0, p = 0,5. À x = 3, p ≈ 0,88. » |
| 33-42 s | formule logit | ln(p / (1−p)) = β₀ + β₁x · e^β₁ = rapport de cotes | « Le vrai sens : le log de la cote est linéaire en x. Et exponentielle de bêta un, c'est le rapport de cotes pour +1 sur x. » |
| 42-47 s | barre « pas de formule fermée » | Estimation : maximum de vraisemblance (log-loss) | « On l'estime par maximum de vraisemblance, pas par moindres carrés. » |
| 47-50 s | S | Sauvegarde pour ton partiel | « Sauvegarde pour ton partiel. » |

Vérification (21/12/2026) : σ(2) = 0,8808 ; σ(0) = 0,5 ; σ'(z) = σ(z)(1 − σ(z)), maximum 0,25 en z = 0 (à dire en légende).
Piège : e^β₁ est un rapport de **cotes** (odds), pas un rapport de probabilités.

## Légende
Sigmoïde, logit, rapport de cotes : la régression logistique en 50 s, avec un exemple calculé.
Piège : e^β₁ multiplie la COTE, pas la probabilité. Bonus : σ'(z) = σ(z)(1 − σ(z)).

Hashtags : #regressionlogistique #machinelearning #statistiques #partiels #etudiant
