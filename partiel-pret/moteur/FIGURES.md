# Figures — guide pour les auteurs de packs (moteur 1.6)

Le pack **décrit** la figure (des nombres, des noms courts, un texte alternatif) ; le moteur la **dessine**
en SVG au moment de la génération. Aucun SVG, aucune image, aucune balise dans le pack : tout ce qui n'est pas
prévu ci-dessous est refusé par `valider`. Schéma complet : `schema/pack.schema.json` (`$defs/figure`).

## Où mettre une figure

- **Question** : champ `"figure": {…}` (une seule), affichée sous l'énoncé (QCM, partiel blanc, impression).
  Écrire « la figure ci-dessous » dans l'énoncé. Ajouter une figure ne remet pas la progression à zéro.
- **Section du résumé** : champ `"figures": [{…}, {…}]` (12 au plus) et, dans `contenu`, un repère **seul sur
  sa ligne** (Markdown) ou seul dans son paragraphe (HTML) : `[[figure:1]]` (numéro dans la liste) ou
  `[[figure:mon-id]]` (si la figure a `"id": "mon-id"`). Une figure jamais appelée est placée à la fin de la section.

## Règles communes (contrôlées)

- `"type"` : `droite_graduee`, `repere`, `triangle`, `polygone`, `barres`, `histogramme`, `boite_moustaches`.
- `"alt"` **obligatoire** (400 caractères au plus) : ce que montre la figure, pour qui ne la voit pas (lecteur
  d'écran). Donner les **données utiles pour répondre**, jamais la réponse : « Droite graduée de 0 à 2, une
  graduation tous les 1/3 ; le point A est sur la 2e graduation après 0. »
- `"legende"` facultative : texte visible sous la figure, HTML léger, formules `$…$` permises.
- Nombres : `3`, `-2.5`, `"0,25"`, `"1/3"` (fraction exacte), finis, entre −1 000 000 et 1 000 000.
- Textes dans la figure (noms, étiquettes, titres d'axe) : texte simple, **sans `$`** (écrire `x²`, `√2`, `π`,
  `𝒞f`), noms de points ≤ 6 caractères, étiquettes ≤ 24.
- Jamais la couleur seule : les courbes ont des traits différents (plein, tirets, pointillés, mixte) **et un
  nom** quand il y en a plusieurs ; les points sont nommés ; les valeurs des barres sont écrites.

## Un exemple par type

**Droite graduée** — `pas` jusqu'à 60 graduations ; `etiquettes` : `"auto"` (défaut : les entiers si le pas est
fractionnaire, sinon toutes, espacées pour rester lisibles), `"aucune"`, ou une liste (`"2/3"` s'écrit en fraction
empilée ; `{"x": 1, "texte": "I"}` nomme une graduation) ; `points` (20 au plus) marqués par une lettre.
```json
{"type": "droite_graduee", "alt": "Droite graduée de 0 à 2, une graduation tous les 1/3 ; A est sur la 2e graduation, B sur la 5e.",
 "min": 0, "max": 2, "pas": "1/3", "points": [{"x": "2/3", "nom": "A"}, {"x": "5/3", "nom": "B"}]}
```

**Repère** — fenêtre `x` et `y` ; `pas_x`, `pas_y` (défaut : pas « rond »), `quadrillage` (défaut `true`),
`nom_x`, `nom_y` ; `courbes` (4 au plus) par `expression` (fonction de x : nombres, `x`, `pi`, `e`, `+ - * / ^`,
parenthèses, `2x`, `sqrt racine abs exp ln log sin cos tan` ; **pas d'eval**) avec `de`/`a` facultatifs, ou par
`points` (ligne brisée, 200 points au plus) ; `points` nommés ; `segments` (`"pointille": true`). Repère
orthonormé quand la fenêtre le permet ; une courbe est coupée hors de la fenêtre et à une asymptote.
```json
{"type": "repere", "alt": "Parabole de sommet (0 ; −1) coupant l'axe des abscisses en −1 et 1, et droite passant par (0 ; 1) et (1 ; 3).",
 "x": [-3, 3], "y": [-2, 5], "nom_x": "x", "nom_y": "y",
 "courbes": [{"expression": "x^2 - 1", "nom": "𝒞f"}, {"expression": "2x + 1", "nom": "𝒞g"}],
 "points": [{"x": 1, "y": 0, "nom": "A"}], "segments": [{"de": [1, 0], "a": [1, 3], "pointille": true}]}
```

**Triangle** — 3 sommets `{nom, x, y}`, ou 3 noms + `cotes` (longueurs AB, BC, CA : le moteur construit le
triangle) ; `longueurs` affichées (`{"cote": "AB", "texte": "5 cm"}`), `angles_droits` (petit carré),
`angles` (arc + texte facultatif, ex. `"?"`), `egaux` (codage des côtés de même longueur).
```json
{"type": "triangle", "alt": "Triangle ABC rectangle en C ; AB = 5 cm, BC = 4 cm, CA = 3 cm ; l'angle en A est marqué d'un point d'interrogation.",
 "sommets": ["A", "B", "C"], "cotes": [5, 4, 3], "angles_droits": ["C"], "angles": [{"sommet": "A", "texte": "?"}],
 "longueurs": [{"cote": "AB", "texte": "5 cm"}, {"cote": "BC", "texte": "4 cm"}, {"cote": "CA", "texte": "3 cm"}]}
```

**Polygone** — 3 à 8 sommets `{nom, x, y}` dans l'ordre du tour ; mêmes options que le triangle (sauf `cotes`).
```json
{"type": "polygone", "alt": "Losange ABCD : quatre côtés de même longueur.",
 "sommets": [{"nom": "A", "x": 0, "y": 2}, {"nom": "B", "x": 3, "y": 0}, {"nom": "C", "x": 0, "y": -2}, {"nom": "D", "x": -3, "y": 0}],
 "egaux": [["AB", "BC", "CD", "DA"]]}
```

**Barres** — `categories` (16 au plus, valeurs ≥ 0, écrites au-dessus) ; `titre_x`, `titre_y`. Barres
horizontales automatiquement au-delà de 8 catégories ou si les noms sont longs.
```json
{"type": "barres", "alt": "Nombre d'élèves par moyen de transport : bus 12, vélo 7, à pied 5.", "titre_y": "Effectif",
 "categories": [{"nom": "Bus", "valeur": 12}, {"nom": "Vélo", "valeur": 7}, {"nom": "À pied", "valeur": 5}]}
```

**Histogramme** — `classes` `[de ; a[` contiguës et dans l'ordre (15 au plus). Amplitudes égales : hauteur =
effectif, axe gradué ; inégales : **aire** proportionnelle à l'effectif (l'effectif est écrit sur chaque barre).
```json
{"type": "histogramme", "alt": "Temps de trajet : [0 ; 10[ 4 élèves, [10 ; 20[ 9 élèves, [20 ; 30[ 6 élèves.",
 "titre_x": "Temps (min)", "titre_y": "Effectif",
 "classes": [{"de": 0, "a": 10, "effectif": 4}, {"de": 10, "a": 20, "effectif": 9}, {"de": 20, "a": 30, "effectif": 6}]}
```

**Boîte à moustaches** — `min`, `q1`, `mediane`, `q3`, `max` (dans l'ordre croissant), ou `boites` (3 au plus,
chacune avec `nom`) pour comparer ; `axe` et `pas` facultatifs.
```json
{"type": "boite_moustaches", "alt": "Deux boîtes : 2nde A min 2, Q1 5, Me 7, Q3 9, max 14 ; 2nde B min 4, Q1 6, Me 8, Q3 11, max 18.",
 "boites": [{"nom": "2nde A", "min": 2, "q1": 5, "mediane": 7, "q3": 9, "max": 14},
            {"nom": "2nde B", "min": 4, "q1": 6, "mediane": 8, "q3": 11, "max": 18}]}
```

**Dans un résumé** (Markdown) :
```json
{"titre": "Lire un graphique", "format": "markdown",
 "contenu": "La courbe coupe l'axe des abscisses en $-1$ et $1$.\n\n[[figure:parabole]]\n\nOn lit…",
 "figures": [{"id": "parabole", "type": "repere", "alt": "…", "x": [-3, 3], "y": [-2, 5], "courbes": [{"expression": "x^2 - 1"}]}]}
```

## Vérifier

`python -m partiel_pret valider pack.json --strict` (codes `FIGURE_*` : `ALT`, `STRUCTURE`, `NOMBRE`, `BORNES`,
`TAILLE`, `TEXTE`, `EXPRESSION`, `GEOMETRIE`, `RENVOI` ; attention `FIGURE_COURBE_SANS_NOM`), puis
`node outils/verifier_page.mjs page.html captures hors-ligne` (figures présentes et nommées, dans l'écran à
390 px avec un texte ≥ 13 px, contrastes en clair et en sombre, imprimées) et regarder les captures 15 à 17.
