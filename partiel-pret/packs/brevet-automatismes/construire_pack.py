"""Construit pack.json pour « Brevet 2027 — Automatismes : 120 questions sans calculatrice ».

Contenu 100 % original (aucun manuel, aucune annale, aucun site recopié).
Périmètre : programme de cycle 4 (BO n° 31 du 30/07/2020), en vigueur en 3e en 2026-2027 (le nouveau
programme de cycle 4, BO du 5 mars 2026, n'arrive en 3e qu'à la rentrée 2028), et liste indicative
d'automatismes du DNB (octobre 2025, écrite pour la session 2026). Épreuve visée : DNB session 2027,
1re partie « Automatismes et applications directes » (note de service, BO spécial n° 4 du 17/09/2026 :
questions à réponses courtes, pas de QCM, plus de liste d'automatismes). Voir packs/RELECTURE-ORIGINAUX.md.

Usage : python construire_pack.py   (écrit pack.json à côté)
Les questions s'écrivent ici en chaînes brutes (LaTeX lisible) ; la bonne réponse est écrite
en premier puis les options sont mélangées de façon reproductible.
"""
from __future__ import annotations

import json
import random
from pathlib import Path

ICI = Path(__file__).resolve().parent

BO = "BO n° 31 du 30/07/2020, cycle 4"
DNB = "liste d'automatismes DNB d'oct. 2025"
SRC = {
    "frac": f"{BO}, thème A, fractions ; {DNB}",
    "dec": f"{BO}, thème A, décimaux et relatifs ; {DNB}",
    "arith": f"{BO}, thème A, divisibilité et nombres premiers ; {DNB}",
    "prio": f"{BO}, thème A, priorités opératoires ; {DNB}",
    "pui": f"{BO}, thème A, puissances et notation scientifique ; {DNB}",
    "carre": f"{BO}, thème A, carrés ; {DNB}",
    "lit": f"{BO}, thème A, calcul littéral ; {DNB}",
    "equ": f"{BO}, thème A, équations ; {DNB}",
    "algo": f"{BO}, thème E, programmes de calcul ; {DNB}",
    "pro": f"{BO}, thème B, proportionnalité ; {DNB}",
    "pct": f"{BO}, thème B, pourcentages ; {DNB}",
    "fon": f"{BO}, thème B, fonctions ; {DNB}",
    "graph": f"{BO}, thème B, lecture graphique ; {DNB}",
    "sta": f"{BO}, thème B, statistiques ; {DNB}",
    "proba": f"{BO}, thème B, probabilités ; {DNB}",
    "unit": f"{BO}, thème C, grandeurs et conversions ; {DNB}",
    "aire": f"{BO}, thème C, périmètres, aires, volumes ; {DNB}",
    "angle": f"{BO}, thème D, angles et triangles ; {DNB}",
    "pyth": f"{BO}, thème D, théorème de Pythagore ; {DNB}",
    "thales": f"{BO}, thème D, théorème de Thalès ; {DNB}",
    "trigo": f"{BO}, thème D, cosinus ; {DNB}",
    "transf": f"{BO}, thème D, transformations ; {DNB}",
    "repere": f"{BO}, thème D, repérage ; {DNB}",
}

QUESTIONS: list[dict] = []


def Q(id_, niveau, src, enonce, bonnes, fausses, explication):
    """bonnes : texte (choix unique) ou liste de textes (trèfle ☘, plusieurs bonnes réponses)."""
    multi = isinstance(bonnes, list)
    bonnes = bonnes if multi else [bonnes]
    # Dans les options, les fractions s'affichent en grand (\dfrac) pour rester lisibles.
    bonnes = [b.replace(r"\frac", r"\dfrac") for b in bonnes]
    fausses = [f.replace(r"\frac", r"\dfrac") for f in fausses]
    options = bonnes + fausses
    rnd = random.Random(id_)
    rnd.shuffle(options)
    QUESTIONS.append({
        "id": id_, "niveau": niveau, "multi": multi, "enonce": enonce, "options": options,
        "reponses": bonnes, "explication": explication, "source": SRC[src],
    })


# ---------------------------------------------------------------------------
# NIVEAU 0 — Je reconnais (30)
# ---------------------------------------------------------------------------
Q("n0-01", 0, "frac", r"Quelle est l'écriture décimale de $\frac{3}{4}$ ?",
  "0,75", ["3,4", "0,34", "1,33"],
  r"$3 \div 4 = 0{,}75$. « 3,4 » vient de l'erreur qui colle le numérateur et le dénominateur ; 1,33 est le résultat de $4 \div 3$ (fraction lue à l'envers). « 0,34 » fait la même erreur : il écrit les deux chiffres après la virgule.")
Q("n0-02", 0, "frac", r"Quelle fraction est égale à $\frac{2}{3}$ ?",
  r"$\frac{8}{12}$", [r"$\frac{4}{5}$", r"$\frac{5}{6}$", r"$\frac{3}{2}$"],
  r"On multiplie le haut et le bas par 4 : $\frac{2 \times 4}{3 \times 4} = \frac{8}{12}$. Pour $\frac{4}{5}$ et $\frac{5}{6}$, tu as <b>ajouté</b> le même nombre en haut et en bas : ça ne donne pas une fraction égale. « $\frac{3}{2}$ » est la fraction renversée : elle vaut 1,5, plus que 1.")
Q("n0-03", 0, "arith", "Lequel de ces nombres est premier ?",
  "97", ["51", "57", "91"],
  r"97 n'a que deux diviseurs : 1 et 97. Les autres ont l'air premiers mais ne le sont pas : $51 = 3 \times 17$, $57 = 3 \times 19$, $91 = 7 \times 13$.")
Q("n0-04", 0, "arith", "Lequel de ces nombres est divisible par 9 ?",
  "5 274", ["1 249", "2 909", "5 273"],
  "La somme des chiffres de 5 274 vaut 5 + 2 + 7 + 4 = 18, un multiple de 9. Finir par 9 ne suffit pas : pour 1 249, la somme vaut 16. De même, 2 909 → 20 et 5 273 → 17 : pas des multiples de 9.")
Q("n0-05", 0, "dec", r"Que vaut $-3 + 8$ ?",
  r"$5$", [r"$-5$", r"$11$", r"$-11$"],
  r"On part de $-3$ et on avance de 8 sur la droite graduée : on arrive à 5. « $-5$ » vient de l'erreur qui garde le signe du premier nombre ; « 11 » oublie le signe moins. « $-11$ » fait comme si les deux nombres étaient négatifs.")

Q("p0-01", 0, "pui", r"Que vaut $10^{3}$ ?",
  "1 000", ["30", "100", "10 000"],
  r"$10^3 = 10 \times 10 \times 10 = 1\,000$ : un 1 suivi de 3 zéros. « 30 » vient de l'erreur qui calcule $10 \times 3$. « 100 » est $10^2$ et « 10 000 » est $10^4$ : compte les zéros.")
Q("p0-02", 0, "pui", "Quelle est l'écriture scientifique de 45 000 ?",
  r"$4{,}5 \times 10^{4}$", [r"$45 \times 10^{3}$", r"$4{,}5 \times 10^{3}$", r"$4{,}5 \times 10^{-4}$"],
  r"Écriture scientifique : un seul chiffre non nul avant la virgule. $45\,000 = 4{,}5 \times 10\,000 = 4{,}5 \times 10^4$. $45 \times 10^3$ a la bonne valeur, mais 45 n'est pas entre 1 et 10. « $4{,}5 \times 10^{3}$ » vaut 4 500 (un rang de moins) ; « $4{,}5 \times 10^{-4}$ » est un petit nombre, 0,000 45.")
Q("p0-03", 0, "carre", r"Combien vaut $7^2$ ?",
  "49", ["14", "9", "56"],
  r"$7^2 = 7 \times 7 = 49$. « 14 » est l'erreur classique : tu as calculé $7 \times 2$ au lieu de $7 \times 7$. « 9 » calcule $7 + 2$ ; « 56 » est $7 \times 8$.")

Q("l0-01", 0, "lit", r"Que signifie l'écriture $3x$ ?",
  r"$3 \times x$", [r"$3 + x$", r"$x \times x \times x$"],
  r"Entre un nombre et une lettre, le signe $\times$ est sous-entendu : $3x = 3 \times x$. Ne confonds pas avec $x^3 = x \times x \times x$. « $3 + x$ » : aucun signe + n'est sous-entendu.")
Q("l0-02", 0, "lit", r"Calcule $2x + 5$ pour $x = 4$.",
  "13", ["29", "11", "18"],
  r"$2 \times 4 + 5 = 8 + 5 = 13$. « 29 » vient de l'erreur qui remplace $2x$ par « 24 » au lieu de $2 \times 4$ ; « 11 » ajoute 2 au lieu de multiplier. « 18 » calcule $2 \times (4 + 5)$ : la multiplication passe avant l'addition.")
Q("l0-03", 0, "lit", r"Réduis $4x + 3x$.",
  r"$7x$", [r"$7x^2$", r"$12x$", r"$12x^2$"],
  r"4 « x » plus 3 « x » font 7 « x » : $7x$. $7x^2$ vient de l'erreur qui ajoute aussi les exposants ; $12x^2$ serait le résultat de $4x \times 3x$. « $12x$ » multiplie 4 et 3 au lieu de les ajouter.")
Q("l0-04", 0, "lit", r"Développe $3(x + 2)$.",
  r"$3x + 6$", [r"$3x + 2$", r"$3x + 5$", r"$x + 6$"],
  r"Le 3 multiplie <b>chaque</b> terme : $3 \times x + 3 \times 2 = 3x + 6$. « $3x + 2$ » oublie de multiplier le 2. « $x + 6$ » oublie de multiplier le $x$ ; « $3x + 5$ » ajoute 3 au 2 au lieu de le multiplier.")

Q("r0-01", 0, "pro", "3 cahiers coûtent 6 €. Combien coûtent 5 cahiers ?",
  "10 €", ["8 €", "30 €", "11 €"],
  "Retour à l'unité : 1 cahier coûte 6 ÷ 3 = 2 €, donc 5 cahiers coûtent 10 €. « 8 € » vient de l'erreur qui ajoute 2 cahiers → 2 € au lieu de multiplier. « 30 € » multiplie 6 par 5 sans diviser par 3 ; « 11 € » ajoute 6 et 5.")
Q("r0-02", 0, "pct", "Combien font 10 % de 70 ?",
  "7", ["0,7", "60", "700"],
  "Prendre 10 %, c'est diviser par 10 : 70 ÷ 10 = 7. « 60 » vient de l'erreur qui retire 10 au lieu de prendre 10 %. « 700 » multiplie par 10 au lieu de diviser ; « 0,7 » divise par 100 : c'est 1 % de 70.")
Q("r0-03", 0, "pro", "Lequel de ces tableaux est un tableau de proportionnalité ?",
  "1 → 3 ; 2 → 6 ; 5 → 15", ["1 → 3 ; 2 → 5 ; 5 → 11", "1 → 4 ; 2 → 6 ; 5 → 12", "2 → 4 ; 3 → 5 ; 6 → 8"],
  "Dans le bon tableau, on multiplie toujours par 3. Dans les autres, on <b>ajoute</b> un nombre fixe ou le coefficient change : ce n'est pas de la proportionnalité.")
Q("r0-04", 0, "pct", "Quelle fraction est égale à 25 % ?",
  r"$\frac{1}{4}$", [r"$\frac{1}{25}$", r"$\frac{25}{10}$", r"$\frac{2}{5}$"],
  r"$25\,\% = \frac{25}{100} = \frac{1}{4}$. Un pourcentage se lit toujours « sur 100 », pas « sur 10 ». « $\frac{2}{5}$ » vaut 40 % ; « $\frac{1}{25}$ » vaut 4 % ; « $\frac{25}{10}$ » vaut 250 %.")

Q("e0-01", 0, "equ", r"Quelle est la solution de $x + 7 = 12$ ?",
  r"$x = 5$", [r"$x = 19$", r"$x = -5$", r"$x = \frac{12}{7}$"],
  r"On retire 7 des deux côtés : $x = 12 - 7 = 5$. « 19 » vient de l'erreur qui ajoute 7 au lieu de le retirer. « $x = -5$ » se trompe de signe ($-5 + 7 = 2$) ; « $\frac{12}{7}$ » divise par 7 au lieu de soustraire 7.")
Q("e0-02", 0, "equ", r"Quelle est la solution de $4x = 20$ ?",
  r"$x = 5$", [r"$x = 16$", r"$x = 80$", r"$x = 24$"],
  r"$4x$ veut dire $4 \times x$ : on divise par 4, $x = 20 \div 4 = 5$. « 16 » vient de l'erreur qui soustrait 4 au lieu de diviser. « 24 » ajoute 4 et « 80 » multiplie par 4 : il faut diviser.")
Q("e0-03", 0, "equ", r"Quel nombre est solution de $2x - 1 = 5$ ? (Teste chaque nombre.)",
  "3", ["2", "4", "6"],
  r"$2 \times 3 - 1 = 5$ : c'est vrai. Avec 2 on trouve 3, avec 4 on trouve 7. « 6 » vient de l'erreur qui fait $5 + 1$ en oubliant de diviser par 2.")

Q("g0-01", 0, "repere", "Le point A a pour abscisse −2 et pour ordonnée 3. On note :",
  "A(−2 ; 3)", ["A(3 ; −2)", "A(−2 ; −3)", "A(2 ; 3)"],
  "On écrit toujours l'abscisse (axe horizontal) en premier, puis l'ordonnée. « A(3 ; −2) » inverse les deux coordonnées. « A(2 ; 3) » perd le signe de l'abscisse ; « A(−2 ; −3) » ajoute un signe moins à l'ordonnée.")
Q("g0-02", 0, "pyth", "Dans un triangle rectangle, l'hypoténuse est :",
  "le côté opposé à l'angle droit", ["le plus court des trois côtés", "un des côtés de l'angle droit", "la hauteur issue de l'angle droit"],
  "L'hypoténuse est en face de l'angle droit ; c'est même le plus <b>long</b> des trois côtés. Les deux autres côtés forment l'angle droit.")
Q("g0-03", 0, "unit", "Convertis 2,5 m en cm.",
  "250 cm", ["25 cm", "2 500 cm", "0,025 cm"],
  "1 m = 100 cm, donc 2,5 m = 2,5 × 100 = 250 cm. « 25 cm » multiplie par 10 seulement ; « 0,025 cm » divise au lieu de multiplier. « 2 500 cm » multiplie par 1 000 : c'est la conversion en mm.")
Q("g0-04", 0, "aire", "Quelle est l'aire d'un rectangle de 6 cm sur 4 cm ?",
  "24 cm²", ["20 cm²", "10 cm²", "48 cm²"],
  "Aire du rectangle = longueur × largeur = 6 × 4 = 24 cm². « 20 » est le périmètre (2 × (6 + 4)) : ne confonds pas aire et périmètre. « 10 » additionne 6 et 4 ; « 48 » double l'aire sans raison.")
Q("g0-05", 0, "transf", "Une translation transforme une figure en une figure :",
  "glissée, sans tourner ni changer", ["agrandie, de la même forme", "retournée comme dans un miroir", "tournée autour d'un point fixe"],
  "Une translation fait glisser la figure : même forme, même taille, même orientation. Le miroir, c'est la symétrie axiale ; tourner, c'est la rotation ; agrandir, c'est l'homothétie.")

Q("s0-01", 0, "sta", "Quelle est la moyenne de 4, 8 et 12 ?",
  "8", ["24", "12", "6"],
  "Moyenne = somme ÷ nombre de valeurs = (4 + 8 + 12) ÷ 3 = 24 ÷ 3 = 8. « 24 » oublie de diviser ; « 6 » divise par 4 au lieu de 3. « 12 » est la plus grande valeur, pas la moyenne.")
Q("s0-02", 0, "proba", "On lance un dé équilibré à 6 faces. Quelle est la probabilité d'obtenir 5 ?",
  r"$\frac{1}{6}$", [r"$\frac{5}{6}$", r"$\frac{1}{5}$", r"$\frac{1}{2}$"],
  r"1 issue favorable (le 5) sur 6 issues possibles : $\frac{1}{6}$. « $\frac{1}{2}$ » vient de l'idée « soit ça tombe, soit non » : les deux cas n'ont pas la même chance. « $\frac{1}{5}$ » oublie une face ; « $\frac{5}{6}$ » est la probabilité de ne <b>pas</b> obtenir 5.")
Q("s0-03", 0, "sta", "Série : 3 ; 7 ; 9 ; 12 ; 15. Quelle est la médiane ?",
  "9", ["9,2", "12"],
  "Les 5 valeurs sont rangées ; la médiane est celle du milieu, la 3e : 9. « 9,2 » est la moyenne et « 12 » est l'étendue (15 − 3).")

Q("f0-01", 0, "fon", r"On a $f(x) = 2x + 1$. Que vaut $f(3)$ ?",
  "7", ["8", "24", "6"],
  r"$f(3) = 2 \times 3 + 1 = 7$. « 24 » remplace $2x$ par « 23 » ; « 8 » calcule $2 \times (3 + 1)$ ; « 6 » oublie le $+1$.")
Q("f0-02", 0, "fon", r"Pour une fonction $f$, on lit $f(2) = 5$. Cela veut dire :",
  "l'image de 2 est 5", ["l'image de 5 est 2", "f multiplie 2 par 5", "le point (5 ; 2) est sur la courbe"],
  r"$f(2) = 5$ : on part de 2, on arrive à 5. 5 est l'image de 2 (et 2 est un antécédent de 5). Le point de la courbe est (2 ; 5), abscisse d'abord. « f multiplie 2 par 5 » : $f(2)$ ne veut pas dire « $f$ fois 2 », c'est l'image de 2.")
Q("f0-03", 0, "fon", "Laquelle de ces fonctions est linéaire ?",
  r"$f(x) = 3x$", [r"$f(x) = 3x + 1$", r"$f(x) = x^2$", r"$f(x) = 3 + x$"],
  r"Une fonction linéaire s'écrit $f(x) = ax$, sans nombre ajouté. $3x + 1$ et $3 + x$ sont affines mais pas linéaires ; $x^2$ n'est ni l'un ni l'autre.")

# ---------------------------------------------------------------------------
# NIVEAU 1 — Je comprends (30)
# ---------------------------------------------------------------------------
Q("n1-01", 1, "frac", r"Quelle est la forme irréductible de $\frac{12}{18}$ ?",
  r"$\frac{2}{3}$", [r"$\frac{6}{9}$", r"$\frac{4}{6}$", r"$\frac{3}{2}$"],
  r"On divise le haut et le bas par 6 (le plus grand diviseur commun) : $\frac{2}{3}$. $\frac{6}{9}$ et $\frac{4}{6}$ sont égales mais on peut encore simplifier : elles ne sont pas irréductibles.")
Q("n1-02", 1, "dec", "Range dans l'ordre croissant : 0,7 ; 0,65 ; 0,8.",
  r"$0{,}65 < 0{,}7 < 0{,}8$", [r"$0{,}7 < 0{,}8 < 0{,}65$", r"$0{,}8 < 0{,}7 < 0{,}65$", r"$0{,}7 < 0{,}65 < 0{,}8$"],
  r"Compare chiffre par chiffre : $0{,}65 = 0{,}650$ et $0{,}7 = 0{,}700$, donc $0{,}65 < 0{,}7 < 0{,}8$. « $0{,}7 < 0{,}8 < 0{,}65$ » compare les parties décimales comme des entiers (7 < 8 < 65) : c'est l'erreur classique ; « $0{,}7 < 0{,}65 < 0{,}8$ » fait la même erreur entre 0,65 et 0,7 seulement ; « $0{,}8 < 0{,}7 < 0{,}65$ » range dans l'ordre décroissant.")
Q("n1-03", 1, "frac", r"Quelles écritures sont égales à $\frac{1}{2}$ ?",
  ["0,5", r"$\frac{5}{10}$", "50 %"], ["1,2", "0,2"],
  r"$\frac{1}{2} = 0{,}5 = \frac{5}{10} = 50\,\%$. « 1,2 » colle le numérateur et le dénominateur ; « 0,2 » est $\frac{1}{5}$.")
Q("n1-04", 1, "dec", r"Que vaut $(-4) \times (-5)$ ?",
  r"$20$", [r"$-20$", r"$-9$", r"$9$"],
  r"Moins par moins donne plus : $(-4) \times (-5) = 20$. « $-9$ » vient de l'erreur qui additionne au lieu de multiplier. « $-20$ » oublie la règle des signes ; « 9 » additionne 4 et 5.")
Q("n1-05", 1, "arith", "Quels nombres sont divisibles par 3 ?",
  ["111", "252", "405"], ["124", "1 001"],
  "On ajoute les chiffres : 111 → 3, 252 → 9, 405 → 9 : multiples de 3. 124 → 7 et 1 001 → 2 : non. Le dernier chiffre ne compte pas pour 3.")

Q("p1-01", 1, "pui", r"$10^{-2}$ est égal à :",
  "0,01", [r"$-100$", r"$-20$", "0,001"],
  r"Un exposant négatif ne rend pas le nombre négatif : $10^{-2} = \frac{1}{10^2} = \frac{1}{100} = 0{,}01$. « $-20$ » vient de l'erreur qui calcule $10 \times (-2)$. « 0,001 » est $10^{-3}$ ; « $-100$ » croit, lui aussi, que l'exposant négatif rend le nombre négatif.")
Q("p1-02", 1, "pui", r"$10^{3} \times 10^{4}$ est égal à :",
  r"$10^{7}$", [r"$10^{12}$", r"$100^{7}$", r"$20^{7}$"],
  r"On <b>ajoute</b> les exposants : $10^{3+4} = 10^7$. « $10^{12}$ » multiplie les exposants ; « $100^7$ » multiplie aussi les 10 entre eux. « $20^{7}$ » additionne aussi les 10 entre eux.")
Q("p1-03", 1, "pui", "Quelle écriture est égale à 0,000 3 ?",
  r"$3 \times 10^{-4}$", [r"$3 \times 10^{-3}$", r"$3 \times 10^{4}$", r"$3 \times 10^{-5}$"],
  r"Le 3 est au 4e rang après la virgule : $0{,}0003 = 3 \times 10^{-4}$. « $10^{-3}$ » compte les zéros après la virgule (3) au lieu de la position du 3.")

Q("l1-01", 1, "lit", r"Quelles expressions sont égales à $2(x + 3)$ ?",
  [r"$2x + 6$", r"$(x + 3) \times 2$", r"$x + 3 + x + 3$"], [r"$2x + 3$", r"$2x + 5$"],
  r"$2(x + 3)$, c'est deux fois $x + 3$ : $2x + 6$, ou $(x + 3) \times 2$, ou $x + 3 + x + 3$. « $2x + 3$ » oublie de multiplier le 3.")
Q("l1-02", 1, "lit", r"Quelle est une forme factorisée de $5x + 15$ ?",
  r"$5(x + 3)$", [r"$5(x + 15)$", r"$3(x + 5)$", r"$5(3x + 1)$"],
  r"$15 = 5 \times 3$, donc $5x + 15 = 5 \times x + 5 \times 3 = 5(x + 3)$. « $5(x + 15)$ » oublie de diviser 15 par 5 ; vérifie toujours en redéveloppant. « $3(x + 5)$ » redonne $3x + 15$ ; « $5(3x + 1)$ » redonne $15x + 5$.")
Q("l1-03", 1, "lit", r"Pour $x = 5$, que valent $x^2$ et $2x$ ?",
  r"$x^2 = 25$ et $2x = 10$", [r"$x^2 = 10$ et $2x = 10$", r"$x^2 = 10$ et $2x = 25$", r"$x^2 = 25$ et $2x = 25$"],
  r"$x^2 = 5 \times 5 = 25$ et $2x = 2 \times 5 = 10$. Confondre $x^2$ (x fois x) et $2x$ (2 fois x) est l'erreur la plus fréquente du calcul littéral.")
Q("l1-04", 1, "algo", r"Programme : choisir un nombre, lui ajouter 3, puis multiplier le résultat par 2. Avec le nombre $x$, on obtient :",
  r"$2(x + 3)$", [r"$2x + 3$", r"$x + 3 \times 2$", r"$(x + 2) \times 3$"],
  r"On ajoute 3 d'abord, donc il faut des parenthèses : $(x + 3) \times 2 = 2(x + 3)$. « $2x + 3$ » et « $x + 3 \times 2$ » oublient les parenthèses et changent l'ordre des étapes. « $(x + 2) \times 3$ » échange le 2 et le 3 du programme.")

Q("r1-01", 1, "pct", "Augmenter un prix de 20 %, c'est le multiplier par :",
  "1,2", ["1,02", "0,2", "0,8"],
  r"Hausse de 20 % : $1 + \frac{20}{100} = 1{,}2$. « 1,02 » correspond à une hausse de 2 % ; « 0,8 » à une baisse de 20 %.")
Q("r1-02", 1, "pct", "Baisser un prix de 30 %, c'est le multiplier par :",
  "0,7", ["0,3", "1,3", "0,97"],
  r"Baisse de 30 % : $1 - \frac{30}{100} = 0{,}7$. « 0,3 » donne la réduction elle-même, pas le nouveau prix ; « 0,97 » correspond à une baisse de 3 %.")
Q("r1-03", 1, "pro", "Laquelle de ces situations est une situation de proportionnalité ?",
  "le prix de pommes à 2 € le kilo et leur masse", ["la taille d'un enfant et son âge en années", "un taxi à 4 € de départ + 1 € par km", "l'aire d'un carré et la longueur du côté"],
  "Le prix des pommes vaut toujours 2 × la masse. Le taxi a un prix de départ (situation affine) ; l'aire d'un carré ne double pas quand le côté double (elle est multipliée par 4). La taille d'un enfant n'est pas proportionnelle à son âge : à 2 ans, on ne mesure pas le double de sa taille à 1 an.")
Q("r1-04", 1, "pct", "Quels calculs donnent 20 % de 45 ?",
  [r"$45 \times 0{,}2$", r"$45 \div 5$", r"$\frac{45 \times 20}{100}$"], [r"$45 \times 20$", r"$45 - 20$"],
  r"20 % de 45 = $45 \times \frac{20}{100} = 45 \times 0{,}2 = 9$, et 20 %, c'est aussi un cinquième : $45 \div 5 = 9$. « $45 - 20$ » retire 20 au lieu de prendre 20 %.")

Q("e1-01", 1, "equ", r"Pour résoudre $x - 4 = 9$, on :",
  "ajoute 4 aux deux membres", ["retire 4 aux deux membres", "divise les deux membres par 4", "multiplie les deux membres par 4"],
  r"Pour « défaire » le $-4$, on ajoute 4 des deux côtés : $x = 9 + 4 = 13$. Retirer 4 donnerait $x - 8 = 5$ : on s'éloigne de $x$. Multiplier ou diviser par 4 ne défait pas une soustraction.")
Q("e1-02", 1, "equ", r"Quelles sont les solutions de $(x - 2)(x + 5) = 0$ ?",
  r"$2$ et $-5$", [r"$-2$ et $5$", r"$2$ et $5$", r"$-2$ et $-5$"],
  r"Un produit est nul si un des facteurs est nul : $x - 2 = 0$ donne $x = 2$, $x + 5 = 0$ donne $x = -5$. « $-2$ et $5$ » est l'erreur de signe classique : vérifie en remplaçant. « 2 et 5 » oublie de changer le signe pour le facteur $x + 5$ ; « $-2$ et $-5$ » le change aussi pour $x - 2$.")
Q("e1-03", 1, "equ", r"Quelles sont les solutions de $x^2 = 16$ ?",
  r"$4$ et $-4$", [r"$4$ seulement", r"$8$ et $-8$", r"$8$ seulement"],
  r"$4^2 = 16$ et $(-4)^2 = 16$ : deux solutions. « 4 seulement » oublie la solution négative ; « 8 » vient de l'erreur $16 \div 2$.")

Q("g1-01", 1, "pyth", "Avec ces longueurs de côtés (en cm), quels triangles sont rectangles ?",
  ["3 ; 4 ; 5", "6 ; 8 ; 10", "5 ; 12 ; 13"], ["4 ; 5 ; 6", "2 ; 3 ; 4"],
  r"Réciproque de Pythagore : le carré du plus grand côté doit égaler la somme des deux autres carrés. $9 + 16 = 25$, $36 + 64 = 100$, $25 + 144 = 169$ : oui. $16 + 25 = 41 \ne 36$ et $4 + 9 = 13 \ne 16$ : non.")
Q("g1-02", 1, "angle", "Deux droites parallèles sont coupées par une sécante. Deux angles alternes-internes sont :",
  "de même mesure", ["de somme égale à 90°", "de somme égale à 180°", "de mesures sans lien"],
  "Avec des droites parallèles, les angles alternes-internes ont la même mesure. « Somme 180° » est vrai pour d'autres paires d'angles (angles adjacents sur une droite), pas pour celles-ci.")
Q("g1-03", 1, "trigo", r"Dans le triangle ABC rectangle en A, que vaut $\cos \widehat{ABC}$ ?",
  r"$\frac{AB}{BC}$", [r"$\frac{AC}{BC}$", r"$\frac{BC}{AB}$", r"$\frac{AB}{AC}$"],
  r"Cosinus = côté adjacent ÷ hypoténuse. Pour l'angle en B, le côté adjacent est [AB] et l'hypoténuse est [BC]. $\frac{AC}{BC}$ prend le côté opposé ; $\frac{BC}{AB}$ est à l'envers. « $\frac{AB}{AC}$ » n'utilise pas l'hypoténuse : ce n'est pas un cosinus.")
Q("g1-04", 1, "aire", "On double la longueur du côté d'un carré. Son aire est :",
  "multipliée par 4", ["multipliée par 2", "multipliée par 8", "augmentée de 2"],
  r"Côté 1 → aire 1 ; côté 2 → aire 4. Quand les longueurs sont multipliées par $k$, les aires sont multipliées par $k^2$. « Par 8 », c'est pour les volumes ($k^3$). « Augmentée de 2 » ajoute au lieu de multiplier.")
Q("g1-05", 1, "transf", "Quelle transformation fait tourner une figure autour d'un point ?",
  "la rotation", ["la translation", "la symétrie axiale", "l'homothétie"],
  "La rotation fait tourner autour d'un centre, d'un angle donné. La translation fait glisser, la symétrie axiale retourne, l'homothétie agrandit ou réduit.")

Q("s1-01", 1, "proba", "Une urne contient 3 boules rouges et 5 boules bleues. Quelle est la probabilité de tirer une boule rouge ?",
  r"$\frac{3}{8}$", [r"$\frac{3}{5}$", r"$\frac{5}{8}$", r"$\frac{1}{2}$"],
  r"3 boules rouges sur 8 boules en tout : $\frac{3}{8}$. « $\frac{3}{5}$ » divise par le nombre de bleues au lieu du <b>total</b>.")
Q("s1-02", 1, "proba", "Une probabilité est toujours :",
  "un nombre entre 0 et 1", ["un nombre entre −1 et 1", "un nombre entre 1 et 100", "un nombre entier"],
  "Une probabilité va de 0 (impossible) à 1 (certain). Elle n'est jamais négative. On peut l'écrire en %, mais alors entre 0 % et 100 %.")
Q("s1-03", 1, "sta", "Sur 50 lancers, une pièce est tombée 22 fois sur Pile. Quelle est la fréquence de Pile ?",
  "0,44", ["0,22", "22", "0,5"],
  "Fréquence = effectif ÷ total = 22 ÷ 50 = 0,44. « 22 » est l'effectif ; « 0,5 » est la probabilité théorique, pas la fréquence observée. « 0,22 » divise par 100 au lieu de 50.")

Q("f1-01", 1, "fon", r"Pour $f(x) = -2x + 5$, quelle est l'ordonnée à l'origine ?",
  r"$5$", [r"$-2$", r"$2{,}5$", r"$-5$"],
  r"L'ordonnée à l'origine est $f(0) = -2 \times 0 + 5 = 5$. « $-2$ » est le coefficient directeur ; « 2,5 » est le nombre qui a pour image 0. « $-5$ » change le signe de $b$.")
Q("f1-02", 1, "graph", "La représentation graphique d'une fonction linéaire est :",
  "une droite passant par l'origine", ["une droite ne passant pas par l'origine", "une demi-droite partant de l'origine", "une droite parallèle à l'axe horizontal"],
  r"$f(x) = ax$ donne $f(0) = 0$ : c'est une droite qui passe par le point (0 ; 0). Une droite qui ne passe pas par l'origine représente une fonction affine non linéaire. Ce n'est pas une demi-droite : $x$ peut aussi être négatif, la droite se prolonge de l'autre côté de l'origine. Une droite parallèle à l'axe horizontal représente une fonction constante.")
Q("f1-03", 1, "fon", r"Une fonction affine $f$ vérifie $f(0) = 1$ et $f(1) = 4$. Alors :",
  r"$f(x) = 3x + 1$", [r"$f(x) = x + 4$", r"$f(x) = 4x + 1$", r"$f(x) = 3x + 4$"],
  r"$f(0) = 1$ donne $b = 1$ ; de 0 à 1, $f$ augmente de 3, donc $a = 3$. Vérifie : $f(1) = 3 + 1 = 4$. « $4x + 1$ » prend $f(1)$ pour le coefficient. « $3x + 4$ » et « $x + 4$ » prennent $f(1)$ pour l'ordonnée à l'origine, alors que $b = f(0) = 1$.")

# ---------------------------------------------------------------------------
# NIVEAU 2 — Je sais la règle (30)
# ---------------------------------------------------------------------------
Q("n2-01", 2, "frac", r"Calcule $\frac{1}{3} + \frac{1}{4}$.",
  r"$\frac{7}{12}$", [r"$\frac{2}{7}$", r"$\frac{1}{7}$", r"$\frac{2}{12}$"],
  r"Même dénominateur d'abord : $\frac{4}{12} + \frac{3}{12} = \frac{7}{12}$. « $\frac{2}{7}$ » : tu as ajouté les numérateurs <b>et</b> les dénominateurs, ce qui est interdit.")
Q("n2-02", 2, "frac", r"Calcule $\frac{2}{3} \times \frac{5}{7}$.",
  r"$\frac{10}{21}$", [r"$\frac{14}{15}$", r"$\frac{7}{10}$"],
  r"On multiplie les numérateurs entre eux et les dénominateurs entre eux : $\frac{2 \times 5}{3 \times 7} = \frac{10}{21}$. « $\frac{14}{15}$ » vient d'un produit en croix, qui sert pour l'égalité de deux fractions, pas pour un produit.")
Q("n2-03", 2, "frac", r"Diviser par $\frac{2}{5}$, c'est multiplier par :",
  r"$\frac{5}{2}$", [r"$\frac{2}{5}$", r"$-\frac{2}{5}$", r"$-\frac{5}{2}$"],
  r"Diviser par une fraction, c'est multiplier par son <b>inverse</b> : $\frac{5}{2}$. « $-\frac{2}{5}$ » est l'opposé, pas l'inverse.")
Q("n2-04", 2, "frac", r"Combien valent les $\frac{3}{4}$ de 20 ?",
  "15", ["5", "60", "80"],
  r"$20 \div 4 \times 3 = 5 \times 3 = 15$. « 5 » s'arrête au quart sans multiplier par 3 ; « 60 » multiplie par 3 sans diviser par 4.")
Q("n2-05", 2, "prio", r"Calcule $5 - 3 \times 2$.",
  r"$-1$", [r"$4$", r"$1$", r"$-4$"],
  r"La multiplication passe avant la soustraction : $5 - 6 = -1$. « 4 » vient de l'erreur qui calcule $5 - 3$ d'abord.")

Q("p2-01", 2, "pui", r"Calcule $\frac{10^{5}}{10^{2}}$.",
  r"$10^{3}$", [r"$10^{7}$", r"$10^{10}$", r"$1^{3}$"],
  r"Pour un quotient, on <b>soustrait</b> les exposants : $10^{5-2} = 10^3$. « $10^7$ » les ajoute ; « $1^3$ » divise aussi les 10 entre eux.")
Q("p2-02", 2, "pui", r"Calcule $(10^{2})^{3}$.",
  r"$10^{6}$", [r"$10^{5}$", r"$10^{8}$", r"$10^{9}$"],
  r"$(10^2)^3 = 10^2 \times 10^2 \times 10^2 = 10^6$ : on multiplie les exposants. « $10^5$ » les ajoute ; « $10^8$ » calcule $2^3$.")
Q("p2-03", 2, "pui", "Quelles écritures sont égales à 3 000 ?",
  [r"$3 \times 10^{3}$", r"$30 \times 10^{2}$", r"$0{,}3 \times 10^{4}$"], [r"$3 \times 10^{4}$", r"$300 \times 10^{-1}$"],
  r"$3 \times 1\,000$, $30 \times 100$ et $0{,}3 \times 10\,000$ valent 3 000. $3 \times 10^4 = 30\,000$ (un zéro de trop) et $300 \times 10^{-1} = 30$.")

Q("l2-01", 2, "lit", r"Développe $(x + 3)(x + 2)$.",
  r"$x^2 + 5x + 6$", [r"$x^2 + 6$", r"$x^2 + 6x + 5$", r"$x^2 + 5x + 5$"],
  r"Double distributivité : $x^2 + 2x + 3x + 6 = x^2 + 5x + 6$. « $x^2 + 6$ » oublie les deux termes du milieu ; « $x^2 + 6x + 5$ » échange la somme et le produit.")
Q("l2-02", 2, "lit", r"Développe $(x - 4)^2$.",
  r"$x^2 - 8x + 16$", [r"$x^2 - 16$", r"$x^2 + 16$", r"$x^2 - 8x - 16$"],
  r"$(x - 4)^2 = (x - 4)(x - 4) = x^2 - 4x - 4x + 16 = x^2 - 8x + 16$. « $x^2 - 16$ » élève chaque terme au carré : c'est faux, il manque le terme $-8x$.")
Q("l2-03", 2, "lit", r"Factorise $x^2 - 9$.",
  r"$(x - 3)(x + 3)$", [r"$(x - 3)^2$", r"$(x - 9)(x + 9)$", r"$(x + 3)^2$"],
  r"$x^2 - 9 = x^2 - 3^2 = (x - 3)(x + 3)$. « $(x - 9)(x + 9)$ » oublie que $9 = 3^2$ ; « $(x - 3)^2$ » redonne $x^2 - 6x + 9$. « $(x + 3)^2$ » redonne $x^2 + 6x + 9$.")
Q("l2-04", 2, "lit", r"Simplifie $5x - (2x - 3)$.",
  r"$3x + 3$", [r"$3x - 3$", r"$7x - 3$", r"$7x + 3$"],
  r"Un moins devant une parenthèse change <b>tous</b> les signes : $5x - 2x + 3 = 3x + 3$. « $3x - 3$ » oublie de changer le signe du 3.")

Q("r2-01", 2, "pct", "Un article à 40 € est soldé à −25 %. Quel est son nouveau prix ?",
  "30 €", ["15 €", "10 €", "50 €"],
  "25 % de 40 = 10 €, donc 40 − 10 = 30 €. « 15 € » retire 25 € au lieu de 25 % ; « 10 € » est la réduction, pas le nouveau prix.")
Q("r2-02", 2, "pct", "Un prix passe de 50 € à 60 €. Quel est le pourcentage d'augmentation ?",
  "20 %", ["10 %", "16,7 %", "120 %"],
  "Hausse = 10 € sur un prix de départ de 50 € : 10 ÷ 50 = 0,2 = 20 %. « 10 % » confond 10 € et 10 % ; « 16,7 % » divise par le prix d'arrivée au lieu du prix de départ.")
Q("r2-03", 2, "pro", "Une voiture parcourt 150 km en 2 h. Quelle est sa vitesse moyenne ?",
  "75 km/h", ["300 km/h", "150 km/h", "37,5 km/h"],
  "Vitesse = distance ÷ durée = 150 ÷ 2 = 75 km/h. « 300 km/h » multiplie au lieu de diviser ; « 150 km/h » oublie la durée.")
Q("r2-04", 2, "pro", r"Sur un plan à l'échelle $\frac{1}{1\,000}$, 3 cm représentent en réalité :",
  "30 m", ["3 m", "300 m", "3 km"],
  r"Réel = $3 \times 1\,000 = 3\,000$ cm = 30 m. « 3 m » et « 300 m » viennent d'une conversion ratée (1 m = 100 cm). « 3 km » = 300 000 cm : 100 fois trop.")

Q("e2-01", 2, "equ", r"Résous $3x + 5 = 20$.",
  r"$x = 5$", [r"$x = \frac{25}{3}$", r"$x = 15$", r"$x = 12$"],
  r"On retire 5 : $3x = 15$, puis on divise par 3 : $x = 5$. « $\frac{25}{3}$ » ajoute 5 au lieu de le retirer ; « 15 » oublie de diviser par 3 ; « 12 » soustrait 3 au lieu de diviser.")
Q("e2-02", 2, "equ", r"Résous $7 - 2x = 1$.",
  r"$x = 3$", [r"$x = -3$", r"$x = 4$", r"$x = 6$"],
  r"$-2x = 1 - 7 = -6$, donc $x = \frac{-6}{-2} = 3$. « $-3$ » perd le signe moins de $-2x$ ; « 6 » oublie de diviser.")
Q("e2-03", 2, "equ", r"Résous $5x - 2 = 3x + 6$.",
  r"$x = 4$", [r"$x = 1$", r"$x = 2$", r"$x = -4$"],
  r"On regroupe : $5x - 3x = 6 + 2$, donc $2x = 8$ et $x = 4$. « 1 » vient de l'erreur $5x + 3x$ : en passant de l'autre côté, $3x$ devient $-3x$.")

Q("g2-01", 2, "pyth", "Le triangle ABC est rectangle en A, avec AB = 6 et AC = 8. Combien mesure BC ?",
  "10", ["14", "100", r"$\sqrt{28}$"],
  r"$BC^2 = 6^2 + 8^2 = 36 + 64 = 100$, donc $BC = 10$. « 14 » additionne les côtés sans les carrés ; « 100 » oublie la racine carrée.")
Q("g2-02", 2, "pyth", "Un triangle rectangle a une hypoténuse de 13 et un côté de 5. Combien mesure le troisième côté ?",
  "12", ["8", "18", r"$\sqrt{194}$"],
  r"On soustrait car on cherche un côté de l'angle droit : $13^2 - 5^2 = 169 - 25 = 144$, et $\sqrt{144} = 12$. « $\sqrt{194}$ » additionne les carrés alors que 13 est l'hypoténuse.")
Q("g2-03", 2, "thales", "M est sur [AB], N sur [AC], et (MN) est parallèle à (BC). AM = 2, AB = 6, AC = 9. Combien mesure AN ?",
  "3", ["5", "27", "6"],
  r"Thalès : $\frac{AN}{AC} = \frac{AM}{AB} = \frac{2}{6} = \frac{1}{3}$, donc $AN = \frac{9}{3} = 3$. « 5 » retire 4 (la différence 6 − 2) : Thalès marche avec des quotients, pas des différences. « 27 » multiplie 9 par 3 au lieu de diviser ; « 6 » recopie AB.")
Q("g2-04", 2, "aire", "Quel est le volume d'un pavé droit de 2 cm × 3 cm × 5 cm ?",
  "30 cm³", ["10 cm³", "62 cm³", "15 cm³"],
  "Volume = longueur × largeur × hauteur = 2 × 3 × 5 = 30 cm³. « 62 » est l'aire totale des 6 faces ; « 10 » additionne les dimensions.")
Q("g2-05", 2, "unit", "Convertis 3 m² en cm².",
  "30 000 cm²", ["300 cm²", "3 000 cm²", "300 000 cm²"],
  r"1 m = 100 cm, donc 1 m² = $100 \times 100$ = 10 000 cm². 3 m² = 30 000 cm². « 300 cm² » convertit comme une longueur (× 100 au lieu de × 10 000).")

Q("s2-01", 2, "sta", "Série : 3 ; 5 ; 5 ; 8 ; 9. Quelles affirmations sont vraies ?",
  ["la moyenne est 6", "la médiane est 5", "l'étendue est 6"], ["la médiane est 6", "l'étendue est 9"],
  "Moyenne : 30 ÷ 5 = 6. Médiane : la 3e valeur rangée, 5. Étendue : 9 − 3 = 6. « La médiane est 6 » confond médiane et moyenne ; « l'étendue est 9 » oublie de retirer la plus petite valeur.")
Q("s2-02", 2, "sta", "Série : 2 ; 5 ; 7 ; 14. Quelle est la médiane ?",
  "6", ["7", "5", "12"],
  "4 valeurs : la médiane est entre la 2e et la 3e, (5 + 7) ÷ 2 = 6. « 7 » est la moyenne (28 ÷ 4) ; « 12 » est l'étendue.")
Q("s2-03", 2, "proba", "On lance deux fois une pièce équilibrée. Quelle est la probabilité d'obtenir deux fois Pile ?",
  r"$\frac{1}{4}$", [r"$\frac{1}{2}$", r"$\frac{1}{3}$"],
  r"4 issues également probables : PP, PF, FP, FF. Une seule est favorable : $\frac{1}{4}$. « $\frac{1}{3}$ » compte PF et FP comme une seule issue.")

Q("f2-01", 2, "fon", r"$f$ est affine avec $f(1) = 5$ et $f(3) = 9$. Que vaut son coefficient $a$ ?",
  "2", ["4", "3", "0,5"],
  r"$a = \frac{f(3) - f(1)}{3 - 1} = \frac{4}{2} = 2$. « 4 » oublie de diviser par l'écart des $x$ ; « 0,5 » divise dans le mauvais sens.")
Q("f2-02", 2, "graph", "La courbe d'une fonction g passe par les points (−1 ; 4), (0 ; 2), (3 ; 2) et (5 ; 0). Quels nombres sont des antécédents de 2 ?",
  ["0", "3"], ["4", "2", "−1"],
  r"Un antécédent de 2 est une abscisse dont l'ordonnée vaut 2 : les points (0 ; 2) et (3 ; 2) donnent 0 et 3. « 4 » est l'image de $-1$ : ne confonds pas image et antécédent.")
Q("f2-03", 2, "fon", r"Quel est l'antécédent de 11 par $f(x) = 2x + 3$ ?",
  "4", ["25", "7", "5,5"],
  r"On résout $2x + 3 = 11$ : $2x = 8$, $x = 4$. « 25 » calcule l'image de 11 ($2 \times 11 + 3$) au lieu de l'antécédent ; « 7 » ajoute 3 au lieu de le retirer.")

# ---------------------------------------------------------------------------
# NIVEAU 3 — Je calcule (30)
# ---------------------------------------------------------------------------
Q("n3-01", 3, "frac", r"Calcule $\frac{5}{6} - \frac{1}{3}$.",
  r"$\frac{1}{2}$", [r"$\frac{4}{3}$", r"$\frac{4}{6}$"],
  r"$\frac{1}{3} = \frac{2}{6}$, donc $\frac{5}{6} - \frac{2}{6} = \frac{3}{6} = \frac{1}{2}$. « $\frac{4}{3}$ » soustrait les dénominateurs ; « $\frac{4}{6}$ » oublie de mettre $\frac{1}{3}$ en sixièmes.")
Q("n3-02", 3, "frac", r"Calcule $\frac{3}{4} \div \frac{1}{2}$.",
  r"$\frac{3}{2}$", [r"$\frac{3}{8}$", r"$\frac{2}{3}$", r"$\frac{1}{4}$"],
  r"$\frac{3}{4} \times \frac{2}{1} = \frac{6}{4} = \frac{3}{2}$. « $\frac{3}{8}$ » multiplie par $\frac{1}{2}$ au lieu de diviser ; « $\frac{2}{3}$ » inverse la mauvaise fraction.")
Q("n3-03", 3, "dec", r"Calcule $-7 - (-3)$.",
  r"$-4$", [r"$-10$", r"$4$", r"$10$"],
  r"Soustraire $-3$, c'est ajouter 3 : $-7 + 3 = -4$. « $-10$ » oublie que « moins moins » devient « plus ».")
Q("n3-04", 3, "frac", r"Calcule $1 + \frac{2}{5}$.",
  r"$\frac{7}{5}$", [r"$\frac{3}{5}$", r"$\frac{3}{6}$"],
  r"$1 = \frac{5}{5}$, donc $\frac{5}{5} + \frac{2}{5} = \frac{7}{5}$. « $\frac{3}{5}$ » ajoute 1 au numérateur seulement ; « $\frac{3}{6}$ » ajoute 1 en haut et en bas.")
Q("n3-05", 3, "dec", r"Calcule $0{,}2 \times 0{,}3$.",
  "0,06", ["0,6", "0,5", "6"],
  r"$2 \times 3 = 6$, et il faut 2 chiffres après la virgule (1 + 1) : 0,06. « 0,6 » n'en met qu'un ; « 0,5 » additionne au lieu de multiplier.")

Q("p3-01", 3, "carre", r"Que vaut $-5^2$ ?",
  r"$-25$", [r"$25$", r"$-10$", r"$10$"],
  r"Le carré passe avant le signe moins : $-5^2 = -(5 \times 5) = -25$. « 25 » serait $(-5)^2$, avec des parenthèses ; « $-10$ » calcule $-5 \times 2$.")
Q("p3-02", 3, "pui", r"Calcule $3 \times 10^{4} \times 2 \times 10^{-1}$.",
  r"$6 \times 10^{3}$", [r"$6 \times 10^{-4}$", r"$5 \times 10^{3}$", r"$6 \times 10^{5}$"],
  r"$3 \times 2 = 6$ et $10^4 \times 10^{-1} = 10^{4 + (-1)} = 10^3$. « $10^{-4}$ » multiplie les exposants ; « $10^5$ » fait $4 - (-1)$ ; « 5 » additionne 3 et 2.")
Q("p3-03", 3, "pui", "Quelle est l'écriture scientifique de 0,052 ?",
  r"$5{,}2 \times 10^{-2}$", [r"$5{,}2 \times 10^{2}$", r"$52 \times 10^{-3}$", r"$5{,}2 \times 10^{-3}$"],
  r"On déplace la virgule de 2 rangs vers la droite : $0{,}052 = 5{,}2 \times 10^{-2}$. « $52 \times 10^{-3}$ » a la bonne valeur, mais 52 n'est pas entre 1 et 10 ; « $10^{2}$ » donnerait 520.")

Q("l3-01", 3, "lit", r"Développe et réduis $(2x - 1)(x + 3)$.",
  r"$2x^2 + 5x - 3$", [r"$2x^2 - 3$", r"$2x^2 + 7x - 3$", r"$2x^2 + 5x + 3$"],
  r"$2x \times x + 2x \times 3 - 1 \times x - 1 \times 3 = 2x^2 + 6x - x - 3 = 2x^2 + 5x - 3$. « $7x$ » ajoute $x$ au lieu de le retirer ; « $+3$ » se trompe sur $(-1) \times 3$.")
Q("l3-02", 3, "lit", r"Factorise $x^2 + 6x$.",
  r"$x(x + 6)$", [r"$x(x + 6x)$", r"$6x(x + 1)$", r"$x^2(1 + 6)$"],
  r"Le facteur commun est $x$ : $x \times x + x \times 6 = x(x + 6)$. « $x(x + 6x)$ » garde le $x$ dans la parenthèse : en redéveloppant on trouve $x^2 + 6x^2$.")
Q("l3-03", 3, "lit", r"Calcule $3x^2$ pour $x = -2$.",
  "12", [r"$-12$", "36"],
  r"Le carré d'abord : $(-2)^2 = 4$, puis $3 \times 4 = 12$. « 36 » calcule $(3 \times (-2))^2$ ; « $-12$ » croit que $(-2)^2 = -4$.")
Q("l3-04", 3, "algo", "Programme : choisir un nombre ; le multiplier par 4 ; soustraire 6 ; diviser le résultat par 2. On choisit −3. Quel est le résultat ?",
  r"$-9$", [r"$-3$", r"$9$", r"$-15$"],
  r"$-3 \times 4 = -12$ ; $-12 - 6 = -18$ ; $-18 \div 2 = -9$. « $-3$ » fait $-12 + 6$ ; « $-15$ » ne divise que le 6 par 2.")

Q("r3-01", 3, "pct", "Un prix augmente de 10 %, puis baisse de 10 %. Au total, le prix :",
  "baisse de 1 %", ["ne change pas", "augmente de 1 %", "baisse de 10 %"],
  r"On multiplie les coefficients : $1{,}1 \times 0{,}9 = 0{,}99$, soit une baisse de 1 %. « Ne change pas » croit que les pourcentages s'annulent : la baisse porte sur un prix plus grand.")
Q("r3-02", 3, "pct", "Combien font 15 % de 60 ?",
  "9", ["4", "45", "90"],
  "10 % de 60 = 6 et 5 % de 60 = 3, donc 15 % = 9. « 4 » divise 60 par 15 ; « 45 » retire 15 ; « 90 » oublie de diviser par 10.")
Q("r3-03", 3, "pct", "Après une hausse de 20 %, un prix vaut 60 €. Quel était le prix de départ ?",
  "50 €", ["48 €", "40 €", "72 €"],
  r"Prix de départ × 1,2 = 60, donc prix de départ = $60 \div 1{,}2 = 50$ €. « 48 € » retire 20 % de 60 : mais les 20 % portaient sur le prix de départ, pas sur 60.")
Q("r3-04", 3, "unit", "Combien d'heures font 1 h 15 min ?",
  "1,25 h", ["1,15 h", "1,5 h", "1,75 h"],
  r"15 min = $\frac{15}{60}$ h = $\frac{1}{4}$ h = 0,25 h, donc 1,25 h. « 1,15 h » écrit les minutes comme des centièmes d'heure : une heure compte 60 minutes, pas 100.")

Q("e3-01", 3, "equ", r"Résous $\frac{x}{3} = 4$.",
  r"$x = 12$", [r"$x = \frac{4}{3}$", r"$x = 1$", r"$x = 7$"],
  r"On multiplie les deux membres par 3 : $x = 4 \times 3 = 12$. « $\frac{4}{3}$ » divise au lieu de multiplier ; « 7 » ajoute 3.")
Q("e3-02", 3, "equ", r"Résous $2(x - 3) = 10$.",
  r"$x = 8$", [r"$x = 6{,}5$", r"$x = 2$"],
  r"On divise par 2 : $x - 3 = 5$, puis $x = 8$. « 6,5 » oublie de multiplier le 3 par 2 en développant ($2x - 3 = 10$) ; « 2 » retire 3 au lieu de l'ajouter.")
Q("e3-03", 3, "equ", r"Quelles sont les solutions de $(2x - 6)(x + 1) = 0$ ?",
  r"$3$ et $-1$", [r"$6$ et $-1$", r"$-3$ et $1$", r"$3$ et $1$"],
  r"$2x - 6 = 0$ donne $x = 3$ ; $x + 1 = 0$ donne $x = -1$. « 6 » oublie de diviser par 2 ; « $-3$ et $1$ » se trompe de signe.")

Q("g3-01", 3, "trigo", r"Le triangle ABC est rectangle en A, avec BC = 10 et $\cos \widehat{ABC} = 0{,}6$. Combien mesure AB ?",
  "6", ["8", r"$\frac{50}{3}$"],
  r"$\cos \widehat{ABC} = \frac{AB}{BC}$, donc $AB = 10 \times 0{,}6 = 6$. « 8 » est AC, le côté opposé ; « $\frac{50}{3}$ » divise 10 par 0,6 au lieu de multiplier.")
Q("g3-02", 3, "angle", "Un triangle isocèle a un angle au sommet de 40°. Combien mesure chaque angle à la base ?",
  "70°", ["140°", "40°", "50°"],
  "Les deux angles à la base sont égaux et la somme vaut 180° : (180 − 40) ÷ 2 = 70°. « 140° » oublie de partager entre les deux angles.")
Q("g3-03", 3, "unit", "Convertis 1,2 L en cm³.",
  "1 200 cm³", ["120 cm³", "12 cm³", "12 000 cm³"],
  r"1 L = 1 dm³ = 1 000 cm³, donc 1,2 L = 1 200 cm³. « 120 cm³ » multiplie par 100 comme pour une aire.")
Q("g3-04", 3, "aire", "Quelle est l'aire d'un disque de rayon 3 cm ?",
  r"$9\pi$ cm²", [r"$6\pi$ cm²", r"$36\pi$ cm²", r"$3\pi$ cm²"],
  r"Aire = $\pi \times r^2 = \pi \times 3^2 = 9\pi$ cm². « $6\pi$ » est le périmètre ($2\pi r$) ; « $36\pi$ » met le diamètre au carré au lieu du rayon.")
Q("g3-05", 3, "aire", r"On réduit un solide avec le rapport $\frac{1}{2}$. Son volume est multiplié par :",
  r"$\frac{1}{8}$", [r"$\frac{1}{2}$", r"$\frac{1}{4}$"],
  r"Longueurs × $k$, aires × $k^2$, volumes × $k^3$ : $\left(\frac{1}{2}\right)^3 = \frac{1}{8}$. « $\frac{1}{4}$ » est le rapport des aires. « $\frac{1}{2}$ » est le rapport des longueurs.")

Q("s3-01", 3, "sta", "Dans une classe de 25 élèves, 10 sont externes. Quel est le pourcentage d'externes ?",
  "40 %", ["10 %", "15 %", "25 %"],
  "10 ÷ 25 = 0,4 = 40 %. « 10 % » prend l'effectif pour un pourcentage ; « 15 % » calcule 25 − 10.")
Q("s3-02", 3, "sta", "Moyenne de 10 (coefficient 1) et de 16 (coefficient 2) ?",
  "14", ["13", "21"],
  r"$\frac{10 \times 1 + 16 \times 2}{1 + 2} = \frac{42}{3} = 14$. « 13 » oublie les coefficients ; « 21 » divise par 2 au lieu de la somme des coefficients (3).")
Q("s3-03", 3, "proba", "Un sac contient 4 boules rouges et 6 vertes. On tire une boule. Probabilité qu'elle ne soit pas rouge ?",
  r"$\frac{3}{5}$", [r"$\frac{2}{5}$", r"$\frac{2}{3}$", r"$\frac{1}{2}$"],
  r"Pas rouge = verte : 6 sur 10, soit $\frac{3}{5}$ (ou $1 - \frac{2}{5}$). « $\frac{2}{5}$ » est la probabilité de tirer une rouge ; « $\frac{2}{3}$ » divise 4 rouges par 6 vertes au lieu du total.")

Q("f3-01", 3, "fon", r"On a $f(x) = x^2 - 3$. Que vaut $f(-2)$ ?",
  r"$1$", [r"$-7$", r"$7$"],
  r"$(-2)^2 = 4$, puis $4 - 3 = 1$. « $-7$ » croit que $(-2)^2 = -4$ ; « 7 » ajoute 3 au lieu de le retirer.")
Q("f3-02", 3, "fon", r"Une fonction linéaire $f$ vérifie $f(4) = 10$. Que vaut $f(6)$ ?",
  "15", ["12", "60"],
  r"$f(x) = ax$ avec $a = 10 \div 4 = 2{,}5$, donc $f(6) = 2{,}5 \times 6 = 15$. « 12 » ajoute 2 (l'écart des $x$) au résultat : une fonction linéaire multiplie, elle n'ajoute pas. « 60 » multiplie 10 par 6.")
Q("f3-03", 3, "graph", "Tableau de valeurs de f : pour x = 0 ; 1 ; 2, on a f(x) = 3 ; 5 ; 7. Quelle formule convient ?",
  r"$f(x) = 2x + 3$", [r"$f(x) = 3x + 2$", r"$f(x) = x + 3$", r"$f(x) = 5x$"],
  r"$f(0) = 3$ donne $b = 3$ ; $f$ augmente de 2 quand $x$ augmente de 1 : $a = 2$. Vérifie : $2 \times 2 + 3 = 7$. « $3x + 2$ » échange $a$ et $b$.")


# ---------------------------------------------------------------------------
# RÉSUMÉ : une fiche méthode par thème
# ---------------------------------------------------------------------------
SECTIONS = [
    ("r-num", "1. Nombres et fractions", "1. Calcul numérique et fractions", r"""
> Sans calculatrice, on gagne du temps en connaissant quelques écritures par cœur.

- **Priorités** : parenthèses, puis $\times$ et $\div$, puis $+$ et $-$. Exemple : $5 - 3 \times 2 = 5 - 6 = -1$.
- **Relatifs** : soustraire, c'est ajouter l'opposé : $-7 - (-3) = -7 + 3 = -4$. Produit : signes pareils → résultat positif ; signes différents → négatif.
- **Fractions égales** : on multiplie (ou divise) le haut **et** le bas par le même nombre. Jamais d'addition.
- **Addition** : même dénominateur d'abord. $\frac{1}{3} + \frac{1}{4} = \frac{4}{12} + \frac{3}{12} = \frac{7}{12}$.
- **Produit** : haut × haut, bas × bas. **Quotient** : on multiplie par l'inverse ($\div \frac{2}{5}$ devient $\times \frac{5}{2}$).
- **Fraction d'un nombre** : $\frac{3}{4}$ de 20 = $20 \div 4 \times 3 = 15$.
- **Divisibilité** : par 2 (pair), par 5 (finit par 0 ou 5), par 3 ou 9 (somme des chiffres). Premiers jusqu'à 30 : 2, 3, 5, 7, 11, 13, 17, 19, 23, 29.

| $\frac{1}{2}$ | $\frac{1}{4}$ | $\frac{3}{4}$ | $\frac{1}{5}$ | $\frac{1}{10}$ |
|---|---|---|---|---|
| 0,5 | 0,25 | 0,75 | 0,2 | 0,1 |

**Pièges** : ajouter les dénominateurs ; $0{,}65 > 0{,}7$ (faux : compare 0,65 et 0,70) ; $0{,}2 \times 0{,}3 = 0{,}6$ (faux : 0,06).
"""),
    ("r-pui", "2. Puissances", "2. Puissances et écriture scientifique", r"""
- $a^n$ = $a$ multiplié $n$ fois par lui-même. $7^2 = 7 \times 7 = 49$ (et pas 14).
- **Carrés à connaître** : 1, 4, 9, 16, 25, 36, 49, 64, 81, 100, 121, 144.
- $10^n$ = 1 suivi de $n$ zéros. $10^{-n}$ = $\frac{1}{10^n}$ : $10^{-2} = 0{,}01$. Un exposant négatif ne rend pas le nombre négatif.
- **Règles (puissances de 10)** : $10^a \times 10^b = 10^{a+b}$ ; $\frac{10^a}{10^b} = 10^{a-b}$ ; $(10^a)^b = 10^{a \times b}$.
- **Écriture scientifique** : $a \times 10^n$ avec $1 \le a < 10$. $45\,000 = 4{,}5 \times 10^4$ ; $0{,}052 = 5{,}2 \times 10^{-2}$.

> Piège : $-5^2 = -25$ (le carré d'abord), mais $(-5)^2 = 25$.
"""),
    ("r-lit", "3. Calcul littéral", "3. Calcul littéral", r"""
- $3x = 3 \times x$ et $x^2 = x \times x$. Ne pas confondre $2x$ et $x^2$.
- **Réduire** : $4x + 3x = 7x$ (on compte les $x$) ; mais $4x \times 3x = 12x^2$.
- **Développer** : $k(a + b) = ka + kb$. Double distributivité : $(a + b)(c + d) = ac + ad + bc + bd$.
- **Moins devant une parenthèse** : tous les signes changent. $5x - (2x - 3) = 5x - 2x + 3 = 3x + 3$.
- **Factoriser** : sortir le facteur commun. $5x + 15 = 5(x + 3)$ ; $x^2 + 6x = x(x + 6)$. Et $a^2 - b^2 = (a - b)(a + b)$.
- **Remplacer** $x$ par un nombre : mettre des parenthèses. $3x^2$ pour $x = -2$ : $3 \times (-2)^2 = 3 \times 4 = 12$.
- **Programme de calcul** : écrire chaque étape ; « ajouter 3 puis multiplier par 2 » donne $(x + 3) \times 2$.

> Vérifie une factorisation en la redéveloppant.
"""),
    ("r-pro", "4. Proportionnalité, %", "4. Proportionnalité et pourcentages", r"""
- **Proportionnalité** : on passe d'une grandeur à l'autre en multipliant toujours par le même nombre. Graphiquement : une droite qui passe par l'origine.
- **Retour à l'unité** : 3 cahiers = 6 €, donc 1 cahier = 2 €, donc 5 cahiers = 10 €.
- **Pourcentage d'un nombre** : $p\,\%$ de $N$ = $N \times \frac{p}{100}$. Raccourcis : 10 % → $\div 10$ ; 25 % → $\div 4$ ; 50 % → $\div 2$ ; 20 % → $\div 5$.
- **Hausse** de $p\,\%$ : $\times \left(1 + \frac{p}{100}\right)$ ; **baisse** : $\times \left(1 - \frac{p}{100}\right)$. +20 % → $\times 1{,}2$ ; −30 % → $\times 0{,}7$.
- **Taux d'évolution** = (arrivée − départ) ÷ **départ**. De 50 à 60 : $10 \div 50 = 20\,\%$.
- **Évolutions successives** : on multiplie les coefficients. +10 % puis −10 % : $1{,}1 \times 0{,}9 = 0{,}99$, soit −1 %.
- **Retrouver le départ** : on divise par le coefficient. $60 \div 1{,}2 = 50$.
- **Vitesse** = distance ÷ durée. Durées : 15 min = 0,25 h ; 30 min = 0,5 h ; 1 h 15 min = 1,25 h.
- **Échelle** $\frac{1}{1\,000}$ : 1 cm sur le plan = 1 000 cm = 10 m en vrai.
"""),
    ("r-equ", "5. Équations", "5. Équations", r"""
- Une **solution** rend l'égalité vraie. Pour vérifier : remplacer $x$ et calculer les deux membres.
- On fait **la même opération des deux côtés** :
  - $x + 7 = 12$ → on retire 7 → $x = 5$ ;
  - $4x = 20$ → on divise par 4 → $x = 5$ ;
  - $3x + 5 = 20$ → $3x = 15$ → $x = 5$.
- **Inconnue des deux côtés** : $5x - 2 = 3x + 6$ → $5x - 3x = 6 + 2$ → $2x = 8$ → $x = 4$.
- **Produit nul** : $(x - 2)(x + 5) = 0$ ⇔ $x - 2 = 0$ ou $x + 5 = 0$, donc $x = 2$ ou $x = -5$.
- $x^2 = 16$ a **deux** solutions : $4$ et $-4$.

> Piège : un terme qui change de côté change de signe ($+3x$ devient $-3x$).
"""),
    ("r-geo", "6. Géométrie", "6. Géométrie de base", r"""
- **Repère** : A(abscisse ; ordonnée), l'axe horizontal d'abord.
- **Angles** : somme des angles d'un triangle = 180°. Triangle isocèle : angles à la base égaux. Droites parallèles : angles alternes-internes égaux.
- **Pythagore** : ABC rectangle en A ⇔ $BC^2 = AB^2 + AC^2$ ([BC] = hypoténuse, en face de l'angle droit, le plus long côté).
- **Thalès** : $(MN) \parallel (BC)$, M sur (AB), N sur (AC) : $\frac{AM}{AB} = \frac{AN}{AC} = \frac{MN}{BC}$.
- **Cosinus** (triangle rectangle) : $\cos \widehat{B} = \frac{\text{côté adjacent}}{\text{hypoténuse}}$.

| Figure | Formule |
|---|---|
| rectangle | aire $= L \times \ell$ ; périmètre $= 2(L + \ell)$ |
| triangle | aire $= \frac{b \times h}{2}$ |
| disque | aire $= \pi r^2$ ; périmètre $= 2\pi r$ |
| pavé droit | volume $= L \times \ell \times h$ |

- **Conversions** : longueurs × 10 par unité, aires × 100, volumes × 1 000. 1 L = 1 dm³ = 1 000 cm³.
- **Agrandir ou réduire** (rapport $k$) : longueurs × $k$, aires × $k^2$, volumes × $k^3$.
- **Transformations** : symétrie axiale (miroir), symétrie centrale (demi-tour), translation (glisser), rotation (tourner), homothétie (agrandir ou réduire).
"""),
    ("r-sta", "7. Stats et probas", "7. Statistiques et probabilités", r"""
- **Moyenne** = somme des valeurs ÷ nombre de valeurs. **Pondérée** : $\frac{10 \times 1 + 16 \times 2}{1 + 2} = 14$.
- **Médiane** : ranger les valeurs. Nombre impair : la valeur du milieu. Nombre pair : la moyenne des deux valeurs du milieu.
- **Étendue** = plus grande valeur − plus petite.
- **Fréquence** = effectif ÷ effectif total (entre 0 et 1, ou en %).
- **Probabilité** (issues équiprobables) = nombre d'issues favorables ÷ nombre d'issues possibles. Toujours entre 0 et 1.
- **Événement contraire** : $p(\text{non } A) = 1 - p(A)$.
- **Deux épreuves** : lister toutes les issues (arbre). Deux lancers de pièce : PP, PF, FP, FF.

> Piège : diviser par une partie (les bleues) au lieu du **total**.
"""),
    ("r-fon", "8. Fonctions", "8. Fonctions et lecture graphique", r"""
- $f(3) = 7$ se lit : l'**image** de 3 est 7 ; 3 est **un antécédent** de 7 ; le point (3 ; 7) est sur la courbe.
- **Image** : on calcule (ou on part de l'axe horizontal). **Antécédent** : on résout (ou on part de l'axe vertical) ; il peut y en avoir plusieurs.
- **Fonction linéaire** $f(x) = ax$ : proportionnalité, droite qui passe par l'origine.
- **Fonction affine** $f(x) = ax + b$ : droite ; $b = f(0)$ (ordonnée à l'origine) ; $a = \frac{f(x_2) - f(x_1)}{x_2 - x_1}$.
- **Tableau de valeurs** : si $f$ augmente toujours du même nombre quand $x$ augmente de 1, $f$ est affine et ce nombre est $a$.

> Lecture graphique : abscisse sur l'axe horizontal, ordonnée sur l'axe vertical, dans cet ordre.
"""),
    ("r-jourj", "À retenir", "À retenir : le jour J (20 minutes)", r"""
> Le jour J, la 1re partie (« automatismes et applications directes ») n'est **pas** un QCM : tu écris toi-même chaque réponse. Ici, les options servent à repérer tes erreurs : cherche la réponse **avant** de les lire.

1. Lis toutes les questions et commence par celles que tu sais faire.
2. Pas de calculatrice : pose les calculs au brouillon, avec des nombres simples.
3. Vérifie l'**ordre de grandeur**, l'**unité** et le **signe** de chaque résultat.
4. Une équation ? Remplace $x$ par ta solution pour vérifier.
5. Un pourcentage ? Demande-toi « pourcentage de quoi ? » (le prix de départ, le total…).

| Piège classique | Bonne règle |
|---|---|
| $\frac{1}{3} + \frac{1}{4} = \frac{2}{7}$ | même dénominateur d'abord |
| $7^2 = 14$ | $7^2 = 7 \times 7$ |
| $10^{-2}$ est négatif | $10^{-2} = 0{,}01$ |
| $(x - 4)^2 = x^2 - 16$ | il manque $-8x$ |
| +10 % puis −10 % = 0 % | on multiplie : −1 % |
| $x^2 = 16$ donne seulement 4 | $4$ et $-4$ |
| 1 h 15 = 1,15 h | 1 h 15 = 1,25 h |
| 3 m² = 300 cm² | 3 m² = 30 000 cm² |
"""),
]


def construire() -> dict:
    sections = [{"id": i, "nav": n, "titre": t, "format": "markdown", "contenu": c.strip()} for i, n, t, c in SECTIONS]
    return {
        "format": "partiel-pret/pack@1",
        "titre": "Brevet 2027 — Automatismes : 120 questions sans calculatrice",
        "sous_titre": "La 1re partie du brevet de maths, « automatismes et applications directes » (6 points, 20 minutes, sans calculatrice) : "
                      "9 fiches méthode et 120 questions corrigées, chaque erreur expliquée.",
        "matiere": "Maths",
        "niveau_etudes": "3e — brevet 2027",
        "niveau_scolaire": "3e",
        "etiquette": "Brevet 2027 · Maths 3e",
        "type_source": "programme",
        "resume": {"sections": sections},
        "niveaux": ["Je reconnais", "Je comprends", "Je sais la règle", "Je calcule"],
        "questions": QUESTIONS,
        "meta": {
            "client": "",
            "date": "2026-12-21",
            "version": "1",
            "document_source": "programme de mathématiques du cycle 4 (BO n° 31 du 30/07/2020), en vigueur en 3e "
                               "en 2026-2027 ; liste indicative d'automatismes du DNB (octobre 2025, session 2026) ; "
                               "définition des épreuves du DNB à compter de la session 2027 (BO spécial n° 4 du 17/09/2026)",
            "licence": "Usage personnel et familial. Reproduction et revente interdites.",
        },
    }


if __name__ == "__main__":
    pack = construire()
    ids = [q["id"] for q in QUESTIONS]
    assert len(ids) == len(set(ids)), "identifiants en double"
    (ICI / "pack.json").write_text(json.dumps(pack, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    from collections import Counter
    print(f"pack.json : {len(QUESTIONS)} questions, par niveau {dict(sorted(Counter(q['niveau'] for q in QUESTIONS).items()))}, "
          f"trèfles {sum(q['multi'] for q in QUESTIONS)}")
