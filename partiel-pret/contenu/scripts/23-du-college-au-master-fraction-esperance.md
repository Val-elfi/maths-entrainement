# 23 — Du collège au master : fraction (6e) → probabilité (3e) → espérance (licence)
Pilier A (« Du collège au supérieur ») · public **tous** (élèves, étudiants, parents curieux) · 58 s · écran + voix · ~30 min
Fait le lien entre un pack collège et un pack du supérieur. Aucun jeu d'argent dans les exemples.
**Packs qui prolongent** (tous gratuits, lien : [LIEN PACKS]) :
- « 6e — Fractions et nombres décimaux » (96 questions) : question f0-01 (3 parts sur 8 → 3/8).
- « Brevet 2027 — Automatismes » (120 questions) : fiche 7 « Statistiques et probabilités » ; s1-01 (3 rouges, 5 bleues → 3/8),
  s0-02 (dé : P(5) = 1/6).
- « Probas-stats pour l'info (L2-L3) » (120 questions) : fiche 3 « Variables aléatoires, espérance, variance » ; v0-01
  (valeurs 0, 1, 2 ; probabilités 0,5 ; 0,3 ; 0,2 → E(X) = 0,7) ; fiche 6 et t0-02 (loi des grands nombres).

## Accroche (0-3 s)
- Visuel : un dé qui roule, puis « 3,5 » en grand.
- Texte à l'écran : **« En moyenne, un dé donne 3,5. Aucune face ne porte 3,5. »**
- Voix : « En moyenne, un dé donne 3,5. Pourtant, aucune face ne porte 3,5. »
Variantes : « Une fraction de 6e qui te suit jusqu'au master. » · « L'espérance, expliquée avec une pizza. »

## Déroulé
| t | Visuel | Texte à l'écran | Voix |
|---|---|---|---|
| 0-3 s | dé → 3,5 | En moyenne : 3,5 | (accroche) |
| 3-11 s | pizza en 8 parts, 3 colorées | 6e : 3/8 = 3 parts sur 8 parts égales | « En sixième, une fraction : 3 parts sur 8 parts égales. Trois huitièmes. » |
| 11-20 s | urne : 3 rouges, 5 bleues | 3e : P(rouge) = 3/8 = favorables ÷ possibles | « Au brevet, la même fraction devient une probabilité : 3 boules rouges sur 8 boules en tout. Trois huitièmes. » |
| 20-27 s | dé | Dé équilibré : chaque face → 1/6 | « Pour un dé équilibré, chaque face a une chance sur six. » |
| 27-38 s | formule + calcul | Licence : E(X) = Σ xᵢ pᵢ · dé : (1 + 2 + … + 6) × 1/6 = 21/6 = 3,5 | « En licence, on multiplie chaque valeur par sa probabilité, et on additionne : c'est l'espérance. Pour le dé : 21 sur 6, 3,5. » |
| 38-47 s | trois barres 0,5 / 0,3 / 0,2 | Valeurs 0, 1, 2 · probas 0,5 ; 0,3 ; 0,2 → E = 0 + 0,3 + 0,4 = 0,7 (pas 1) | « Autre exemple : 0, 1 ou 2, avec les probabilités 0,5, 0,3 et 0,2. Espérance : 0,7. Pas 1, qui est la moyenne sans les poids. » |
| 47-54 s | courbe de la moyenne des lancers qui se stabilise | Beaucoup de lancers : la moyenne → 3,5 (loi des grands nombres) | « Et si on lance le dé des milliers de fois, la moyenne se rapproche de 3,5. C'est la loi des grands nombres. » |
| 54-58 s | les 3 images | Fraction → probabilité → espérance · Packs gratuits → lien en bio | « Une fraction de sixième, jusqu'au master. Les packs sont gratuits : lien en bio. » |

Vérification : `../verifier_calculs.py` (bloc 23), en fractions exactes : 3/8 ; 21/6 = 7/2 = 3,5 ; 0×0,5 + 1×0,3 + 2×0,2 = 0,7 ;
moyenne simple de 0, 1, 2 = 1 ; simulation de 10 000 lancers (graine fixe) → moyenne proche de 3,5 (la courbe à l'écran
doit venir de cette simulation, pas être dessinée à la main) ; questions f0-01, s1-01, s0-02, v0-01, t0-02 relues.
Exactitude : la loi des grands nombres dit que la moyenne **se rapproche** de 3,5 quand le nombre de lancers grandit
(en probabilité) ; elle ne dit pas qu'on tombe pile sur 3,5.

## Légende
3/8 de pizza (6e) → 3 chances sur 8 (3e) → espérance E(X) = Σ xᵢ pᵢ (licence). Le dé : 3,5 en moyenne, même si aucune face ne porte 3,5.
Packs gratuits de la 6e à la licence (lien en bio). Tu l'as vue à quel niveau, toi ?

Hashtags : #maths #probabilites #college #licence #fractions
CTA : vers la page des packs (public mixte, peut contenir des mineurs : pas de « commente », pas de message privé).
