# 24 — Du collège au master : pourcentage (3e-2nde) → coefficient multiplicateur (1re) → matrice de transition (L1-L2)
Pilier A (« Du collège au supérieur ») · public **tous** · 60 s · écran + voix · ~30 min
Fait le lien entre un pack lycée et un pack du supérieur. Exemple de matrice repris tel quel du pack Algèbre linéaire.
**Packs qui prolongent** (tous gratuits, lien : [LIEN PACKS]) :
- « Seconde — automatismes et fonctions » (124 questions) : fiche 4 « Proportions et évolutions » (piège « +20 % puis −20 % = 0 % » :
  1,2 × 0,8 = 0,96, soit −4 %).
- « Automatismes de Première » (120 questions) : fiche 1 « Évolutions et pourcentages » (coefficient multiplicateur ; taux fixe
  répété n fois : × CMⁿ, suite géométrique).
- « Algèbre linéaire pour l'info (L1-L2) » (120 questions) : fiche 9 « Algèbre linéaire en informatique » (chaînes de Markov) ;
  k0-01 (π₀ = (0,5 ; 0,5) → π₁ = (0,7 ; 0,3)), k1-01 (loi stationnaire (5/6 ; 1/6)), k2-01 (0,14 après 2 étapes).

## Accroche (0-3 s)
- Visuel : 100 → 120 → 96, avec « +20 % » puis « −20 % » sur les flèches.
- Texte à l'écran : **« +20 % puis −20 % = 0 % ? Non : −4 %. »**
- Voix : « Plus 20 %, puis moins 20 %… tu reviens au départ ? Non. »
Variantes : « Le pourcentage que tu apprends au collège finit en matrice. » · « Évoluer, c'est multiplier. »

## Déroulé
| t | Visuel | Texte à l'écran | Voix |
|---|---|---|---|
| 0-3 s | 100 → 120 → 96 | +20 % puis −20 % | (accroche) |
| 3-12 s | 100 → ×1,2 → 120 → ×0,8 → 96 | Collège : 20 % de 100 = 20 · 2nde : +20 % → ×1,2 ; −20 % → ×0,8 | « Au collège, 20 % de 100, c'est 20. En seconde, on voit qu'une évolution est une multiplication : plus 20 %, fois 1,2. Moins 20 %, fois 0,8. » |
| 12-20 s | 1,2 × 0,8 | On multiplie les coefficients : 0,96 → −4 % | « Deux évolutions à la suite : on multiplie. 1,2 fois 0,8 : 0,96. Moins 4 %. » |
| 20-28 s | ×1,05 répété 10 fois | 1re : même taux n fois → × CMⁿ · 1,05¹⁰ ≈ 1,63 | « En première, le même taux répété n fois : coefficient puissance n. Plus 5 % pendant 10 ans : fois 1,63 environ. Une suite géométrique. » |
| 28-40 s | deux cases « disponible » / « surchargé », flèches 0,9 ; 0,1 ; 0,5 ; 0,5 | L1-L2 : 2 états → 4 coefficients → P = (0,9 0,1 ; 0,5 0,5) | « En licence : un serveur est disponible ou surchargé. Disponible, il le reste avec probabilité 0,9. Surchargé, il le reste avec 0,5. Quatre coefficients : une matrice de transition. » |
| 40-48 s | (0,5 ; 0,5) × P | π₁ = π₀ P = (0,7 ; 0,3) | « On part de 50-50. Une multiplication par la matrice : 70 % disponible, 30 % surchargé. » |
| 48-55 s | barres qui se stabilisent | À long terme : π = (5/6 ; 1/6) ≈ (83 % ; 17 %), car π P = π | « Et en multipliant encore et encore, ça se stabilise : cinq sixièmes, un sixième. » |
| 55-60 s | les 3 images | Évoluer = multiplier : un nombre, puis une matrice · Packs gratuits → lien en bio | « Évoluer, c'est multiplier : par un nombre au lycée, par une matrice en licence. Packs gratuits : lien en bio. » |

Vérification : `../verifier_calculs.py` (bloc 24), en fractions exactes : 100 × 1,2 × 0,8 = 96 ; 1,2 × 0,8 = 0,96 ;
1,05¹⁰ = 1,6289 ≈ 1,63 ; (0,5 ; 0,5) P = (0,7 ; 0,3) ; (5/6 ; 1/6) P = (5/6 ; 1/6) ; 50 multiplications depuis (0,5 ; 0,5)
→ écart à (5/6 ; 1/6) < 10⁻¹⁵ ; (P²)₁₂ = 0,14 ; questions k0-01, k1-01, k2-01 relues dans le pack.
Convention (la même que le pack) : lignes de P de somme 1, lois écrites en ligne, π_{n+1} = π_n P.

## Légende
+20 % puis −20 % = ×1,2 × 0,8 = ×0,96 : −4 %. Le même taux n fois : ×CMⁿ. Deux états qui s'échangent : une matrice de
transition, et on multiplie toujours. Packs gratuits de la Seconde à la licence (lien en bio).

Hashtags : #maths #pourcentage #lycee #licence #matrices
CTA : vers la page des packs (public mixte : pas de « commente », pas de message privé).
