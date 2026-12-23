# 03 — La descente de gradient (et le pas qui fait tout exploser)
Pilier A · 45 s · tableau blanc + voix · ~25 min
**Pack qui prolonge** : aucun pack ne traite encore le gradient (à noter pour la gamme). Les briques sont dans
« Automatismes de Première » (fiche 8 : dérivées, tangente) et « Bac spé maths Tle » (fiche 1 « Suites » ; su0-01 :
5 × 0,8ⁿ → 0, le même mécanisme que xₙ = 3 × 0,8ⁿ ici). Lien : [LIEN PACKS].

## Accroche (0-2 s)
- Visuel : une balle sur une parabole qui rebondit de plus en plus haut d'un bord à l'autre.
- Texte : **« Même formule. Un seul chiffre change. Ça explose. »**
- Voix : « Même algorithme, un seul chiffre change… et tout explose. »
Variantes : « L'algo derrière tout le machine learning, en 45 s. » · « Pourquoi ton taux d'apprentissage est trop grand. »

## Déroulé
| t | Visuel | Texte à l'écran | Voix |
|---|---|---|---|
| 0-2 s | balle qui diverge | Même formule. Un seul chiffre change. Ça explose. | (accroche) |
| 2-9 s | formule | θ ← θ − η ∇f(θ) | « Descente de gradient : on fait un pas dans le sens opposé au gradient, de taille êta. » |
| 9-14 s | parabole f(x) = x² | f(x) = x² · f'(x) = 2x | « Exemple : f de x égale x carré. La dérivée, c'est 2x. » |
| 14-24 s | 3 points qui descendent | x₀ = 3, η = 0,1 → 2,4 → 1,92 → 1,536 | « On part de 3, pas de 0,1 : 3 moins 0,1 fois 6, ça fait 2,4. Puis 1,92. On descend vers 0. » |
| 24-30 s | même chose, encadré | x ← (1 − 2η) x | « En fait chaque pas multiplie x par 1 moins 2 êta. » |
| 30-38 s | balle qui rebondit 3 → −3 → 3 | η = 1 : ×(−1), on oscille · η > 1 : \|1−2η\| > 1, on diverge | « Avec êta égal 1, on multiplie par moins 1 : on oscille à l'infini. Au-delà de 1, ça diverge. » |
| 38-42 s | récap | 0 < η < 1 ici : converge | « Sur cette fonction, il faut êta entre 0 et 1. » |
| 42-45 s | balle qui se pose en 0 | Sauvegarde avant ton partiel de ML | « Sauvegarde pour ton partiel. » |

Vérification (21/12/2026) : x₁ = 3 − 0,1·6 = 2,4 ; x₂ = 1,92 ; x₃ = 1,536 ; facteur 1 − 2η = 0,8.
Note honnête : la condition 0 < η < 1 est propre à f(x) = x² (en général : dépend de la courbure, η < 2/L).

## Légende
Descente de gradient sur f(x) = x² : pourquoi η = 0,1 converge, η = 1 oscille et η > 1 diverge.
Exercice classique des cours de machine learning. Sauvegarde 📌
Ici xₙ = 3 × 0,8ⁿ : une suite géométrique qui tend vers 0 (pack gratuit Bac spé maths Tle, lien en bio).

Hashtags : #machinelearning #maths #partiels #optimisation #etudiant
