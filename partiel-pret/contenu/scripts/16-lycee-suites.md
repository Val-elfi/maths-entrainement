# 16 — Lycée (1re spé) : suite arithmétique ou géométrique ? L'exemple de l'argent
Pilier A · public **lycéens + parents** · 45 s · tableau blanc + voix · ~25 min
Programme : suites arithmétiques et géométriques, spécialité de 1re (à recouper avec Éduscol / BO).
**Packs qui prolongent** : « Automatismes de Première » (gratuit, 120 questions) : fiche 1 « Évolutions et
pourcentages » (+5 % → ×1,05 ; taux fixe répété n fois → ×CMⁿ) ; u0-01 (u₀ = 4, r = 3 → u₃ = 13), u0-02 (v₀ = 5,
q = 2 → v₃ = 40). Puis « Bac spé maths Tle », fiche 1 « Suites » (su0-02 : 1,02ⁿ → +∞). Lien : [LIEN PACKS].

## Accroche (0-2 s)
- Visuel : deux colonnes « +5 € par an » et « +5 % par an », départ 100 €.
- Texte : **« +5 € ou +5 % par an ? Dans 10 ans, la différence. »**
- Voix : « Plus cinq euros par an, ou plus cinq pour cent par an ? Regarde dans dix ans. »
Variantes : « Arithmétique ou géométrique : une seule question à se poser. » · « La formule de u_n en 45 s. »

## Déroulé
| t | Visuel | Texte à l'écran | Voix |
|---|---|---|---|
| 0-2 s | deux colonnes | +5 € ou +5 % par an ? | (accroche) |
| 2-10 s | colonne 1 | Arithmétique : u(n+1) = u(n) + r · u(n) = u(0) + n·r | « On ajoute toujours le même nombre : suite arithmétique. u de n égale u zéro plus n fois r. » |
| 10-15 s | calcul | 100 + 10 × 5 = 150 € | « 100 € plus 5 € par an pendant 10 ans : 150 €. » |
| 15-23 s | colonne 2 | Géométrique : u(n+1) = q × u(n) · u(n) = u(0) × qⁿ | « On multiplie toujours par le même nombre : suite géométrique. u de n égale u zéro fois q puissance n. » |
| 23-30 s | calcul | +5 % → q = 1,05 · 100 × 1,05¹⁰ ≈ 162,89 € | « Plus 5 %, c'est multiplier par 1,05. Au bout de 10 ans : environ 162,89 €. » |
| 30-38 s | test | Différence constante → arithmétique · Quotient constant → géométrique | « Le test : si la différence entre deux termes est constante, arithmétique. Si c'est le quotient, géométrique. » |
| 38-45 s | encadré piège | +5 % ≠ ×0,05 → c'est ×1,05 | « Le piège : plus 5 %, c'est fois 1,05, pas fois 0,05. Pack Première gratuit, lien en bio. » |

Vérification (21/12/2026, Python) : 100 × 1,05¹⁰ = 162,889… ; 100 + 10 × 5 = 150.
Bonus en légende : somme 1 + q + … + qⁿ = (qⁿ⁺¹ − 1)/(q − 1) pour q ≠ 1.

## Légende
+5 € par an : suite arithmétique (150 € au bout de 10 ans). +5 % par an : géométrique (≈ 162,89 €).
Piège : +5 % = ×1,05. Pour s'entraîner : pack gratuit « Automatismes de Première » (fiche 1), lien en bio.

Hashtags : #bac #maths #lycee #suites #speMaths
CTA : vers la page des packs uniquement (public mineur : pas de « commente », pas de message privé).
