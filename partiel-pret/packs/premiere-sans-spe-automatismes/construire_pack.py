"""Construit pack.json pour « 1re sans spécialité maths : automatismes et modèles ».

Contenu 100 % original (aucun manuel, aucune annale, aucun sujet officiel, aucun site recopié).
Public : élèves de 1re générale qui ne suivent PAS la spécialité mathématiques (16 ans environ).
Périmètre : « Programme de mathématiques intégré à l'enseignement scientifique en classe de première générale »,
BO n° 14 du 02/04/2026, en application à la rentrée 2026 (annexe PDF officielle lue le 23/12/2026) :
partie « Automatismes » (à laquelle le programme ajoute les automatismes de 2nde, même BO), « Analyse de
l'information chiffrée », « Phénomènes aléatoires », « Phénomènes d'évolution » (variation linéaire,
modélisation quadratique, variation exponentielle). Pas de discriminant (exclu par le programme), pas de
dérivée, pas de fonction exp : seulement x ↦ a^x (a > 0, x ≥ 0).
Épreuve visée : épreuve anticipée de mathématiques, note de service du 11/09/2026 (BO spécial n° 4 du 17/09/2026,
lue) : 2 h, sans calculatrice ; 1re partie = « liste de questions à réponses courtes » sur 6 points. Le QCM de la
page est un ENTRAÎNEMENT aux automatismes, pas une simulation de l'épreuve.

Usage : python construire_pack.py   (écrit pack.json à côté)
La bonne réponse est écrite en premier, puis les options sont mélangées de façon reproductible.
"""
from __future__ import annotations

import json
import random
from collections import Counter
from pathlib import Path

ICI = Path(__file__).resolve().parent

BO = "BO n° 14 du 02/04/2026"
PES = f"{BO}, programme de mathématiques intégré à l'enseignement scientifique (1re générale)"
P2 = f"{BO}, programme de 2nde, automatismes à entretenir en 1re"
# Intitulés repris tels quels des rubriques des programmes officiels (annexes lues le 23/12/2026).
SRC = {
    "evo": f"{PES}, Automatismes : évolutions et variations",
    "pct2": f"{P2} : proportions et pourcentages ; évolutions et variations",
    "alg": f"{PES}, Automatismes : calcul numérique et algébrique",
    "num2": f"{P2} : calcul numérique et algébrique",
    "geo2": f"{P2} : géométrie",
    "fon": f"{PES}, Automatismes : fonctions et représentations",
    "fon2": f"{P2} : fonctions et représentations",
    "sta": f"{PES}, Automatismes : statistiques",
    "sta2": f"{P2} : statistiques",
    "biv": f"{PES}, Analyse de l'information chiffrée (deux caractères, ajustement affine, point moyen)",
    "pro": f"{PES}, Automatismes : probabilités",
    "pro2": f"{P2} : probabilités",
    "ale": f"{PES}, Phénomènes aléatoires (probabilité conditionnelle, indépendance, épreuves de Bernoulli)",
    "lin": f"{PES}, Phénomènes d'évolution : variation linéaire",
    "quad": f"{PES}, Phénomènes d'évolution : modélisation quadratique",
    "expo": f"{PES}, Phénomènes d'évolution : variation exponentielle",
}
# Thème de chaque question (préfixe de l'identifiant) : le partiel blanc tire dans chaque thème.
GROUPES = {
    "e": "Pourcentages et évolutions", "n": "Calcul et mesures", "a": "Calcul algébrique",
    "g": "Graphiques et droites", "s": "Statistiques", "p": "Probabilités",
    "l": "Modèles linéaires", "q": "Modèles quadratiques", "x": "Modèles exponentiels",
}

QUESTIONS: list[dict] = []
INSECABLE = "\u00a0"


def typo(texte: str) -> str:
    """Espaces insécables du français (« », %, ?, :, €) hors des formules $…$."""
    morceaux = texte.split("$")
    for i in range(0, len(morceaux), 2):
        m = morceaux[i]
        for a, b in ((" %", INSECABLE + "%"), ("« ", "«" + INSECABLE), (" »", INSECABLE + "»"),
                     (" ?", INSECABLE + "?"), (" :", INSECABLE + ":"), (" €", INSECABLE + "€"), (" °C", INSECABLE + "°C")):
            m = m.replace(a, b)
        morceaux[i] = m
    return "$".join(morceaux)


def Q(id_, niveau, src, enonce, bonnes, fausses, explication):
    """bonnes : texte (choix unique) ou liste de textes (trèfle ☘, plusieurs bonnes réponses)."""
    assert id_[1] == str(niveau), id_
    multi = isinstance(bonnes, list)
    bonnes = bonnes if multi else [bonnes]
    bonnes = [typo(b.replace(r"\frac", r"\dfrac")) for b in bonnes]
    fausses = [typo(f.replace(r"\frac", r"\dfrac")) for f in fausses]
    options = bonnes + fausses
    random.Random(id_).shuffle(options)
    QUESTIONS.append({
        "id": id_, "niveau": niveau, "multi": multi, "enonce": typo(enonce), "options": options,
        "reponses": bonnes, "explication": typo(explication), "source": SRC[src], "groupe": GROUPES[id_[0]],
    })


def tableau(entetes, lignes):
    """Tableau HTML simple (balises permises par le moteur, sans attribut)."""
    h = "<table><tr>" + "".join(f"<th>{c}</th>" for c in entetes) + "</tr>"
    for ligne in lignes:
        h += "<tr><th>" + ligne[0] + "</th>" + "".join(f"<td>{c}</td>" for c in ligne[1:]) + "</tr>"
    return h + "</table>"


TAB_TEST = tableau(["", "Test positif ($T$)", "Test négatif", "Total"],
                   [["Malade ($M$)", "45", "5", "50"], ["Non malade", "95", "855", "950"],
                    ["Total", "140", "860", "1 000"]])
TAB_SPORT = tableau(["", "Dort 8 h ou plus ($D$)", "Dort moins de 8 h", "Total"],
                    [["Sport en club ($S$)", "120", "80", "200"], ["Pas de sport en club", "60", "140", "200"],
                     ["Total", "180", "220", "400"]])
TAB_TRANSPORT = tableau(["", "Vélo", "Bus", "Total"],
                        [["Habite à moins de 5 km", "60", "40", "100"], ["Habite à 5 km ou plus", "20", "80", "100"],
                         ["Total", "80", "120", "200"]])
TAB_F = tableau(["$x$", "$-1$", "$0$", "$1$", "$2$", "$3$"], [["$f(x)$", "$4$", "$1$", "$0$", "$1$", "$4$"]])
TAB_TEMP = tableau(["Heure", "Température (°C)"],
                   [["6 h", "4"], ["9 h", "8"], ["12 h", "13"], ["15 h", "15"], ["18 h", "11"], ["21 h", "7"]])
TAB_SOMMEIL = tableau(["Durée (h)", "[6 ; 7[", "[7 ; 8[", "[8 ; 9["], [["Effectif", "4", "10", "6"]])

# ---------------------------------------------------------------------------
# NIVEAU 0 — Je reconnais (29)
# ---------------------------------------------------------------------------
Q("e0-01", 0, "pct2", "Augmenter un prix de 8 %, c'est le multiplier par :",
  "1,08", ["1,8", "0,08", "0,92"],
  r"Hausse de 8 % : on garde 100 % et on ajoute 8 %, soit $1 + \frac{8}{100} = 1{,}08$. « 1,8 » correspond à une hausse de 80 %. « 0,08 » donne seulement la hausse, pas le nouveau prix. « 0,92 » correspond à une baisse de 8 %.")
Q("e0-02", 0, "pct2", "Une facture d'électricité baisse de 15 %. Par quel nombre est-elle multipliée ?",
  "0,85", ["1,15", "0,15", "0,985"],
  r"Baisse de 15 % : il reste 85 %, soit $1 - \frac{15}{100} = 0{,}85$. « 1,15 » correspond à une hausse de 15 %. « 0,15 » est la part retirée, pas ce qui reste. « 0,985 » correspond à une baisse de 1,5 %.")
Q("e0-03", 0, "pct2", "Dans un lycée de 800 élèves, 25 % viennent à vélo. Combien d'élèves viennent à vélo ?",
  "200", ["25", "32", "775"],
  r"25 % = un quart : $800 \times \frac{25}{100} = 800 \div 4 = 200$. « 25 » recopie le pourcentage. « 32 » vient de $800 \div 25$ : on a divisé par 25 au lieu de prendre 25 %. « 775 » retire 25 élèves au lieu de 25 %.")
Q("e0-04", 0, "pct2", "Dans un club de basket de 40 joueurs, 6 sont gauchers. Quelle est la proportion de gauchers dans ce club ?",
  "15 %", ["6 %", "0,15 %", "34 %"],
  r"Proportion = partie ÷ total = $\frac{6}{40} = 0{,}15 = 15\,\%$. « 6 % » prend l'effectif pour un pourcentage. « 0,15 % » oublie de multiplier par 100 : 0,15 s'écrit 15 %. « 34 % » vient de $40 - 6 = 34$ : c'est le nombre de droitiers, pas une proportion.")
Q("e0-05", 0, "pct2", "Une quantité est multipliée par 0,7. Cela correspond à :",
  "une baisse de 30 %", ["une baisse de 70 %", "une hausse de 70 %", "une baisse de 7 %"],
  r"$0{,}7 = 1 - 0{,}3 = 1 - \frac{30}{100}$ : il reste 70 %, donc on a retiré 30 %. « Une baisse de 70 % » confond ce qui reste (70 %) et ce qui part (30 %). Un coefficient inférieur à 1 donne une baisse, jamais une hausse. « 7 % » lit mal le rang du chiffre 7.")

Q("n0-01", 0, "num2", r"$10^{3} \times 10^{-5}$ est égal à :",
  r"$10^{-2}$", [r"$10^{-15}$", r"$10^{8}$", r"$100^{-2}$"],
  r"Même base 10 : on <b>ajoute</b> les exposants, $3 + (-5) = -2$, donc $10^{-2} = 0{,}01$. « $10^{-15}$ » multiplie les exposants. « $10^{8}$ » calcule $3 - (-5)$ au lieu de $3 + (-5)$. « $100^{-2}$ » multiplie aussi les bases : la base reste 10.")
Q("n0-02", 0, "num2", "Quelle est l'écriture scientifique de 0,000 47 ?",
  r"$4{,}7 \times 10^{-4}$", [r"$4{,}7 \times 10^{-3}$", r"$4{,}7 \times 10^{-5}$", r"$4{,}7 \times 10^{4}$"],
  r"On place la virgule après le premier chiffre non nul : 4,7. Pour revenir à 0,000 47, il faut décaler la virgule de 4 rangs vers la gauche, d'où $10^{-4}$. « $10^{-3}$ » et « $10^{-5}$ » comptent mal les rangs. « $10^{4}$ » oublie le signe moins : $4{,}7 \times 10^{4} = 47\,000$, un grand nombre.")
Q("n0-03", 0, "num2", r"$\frac{2}{3} + \frac{1}{6}$ est égal à :",
  r"$\frac{5}{6}$", [r"$\frac{3}{9}$", r"$\frac{3}{6}$", r"$\frac{2}{18}$"],
  r"Même dénominateur d'abord : $\frac{2}{3} = \frac{4}{6}$, puis $\frac{4}{6} + \frac{1}{6} = \frac{5}{6}$. « $\frac{3}{9}$ » ajoute les numérateurs et les dénominateurs : c'est faux. « $\frac{3}{6}$ » ajoute 2 et 1 sans changer $\frac{2}{3}$ en sixièmes. « $\frac{2}{18}$ » multiplie les fractions au lieu de les additionner.")
Q("n0-04", 0, "geo2", "Une chambre rectangulaire mesure 4 m sur 2,5 m. Quelle est son aire ?",
  "10 m²", ["13 m²", "6,5 m²", "8 m²"],
  r"Aire du rectangle = longueur × largeur = $4 \times 2{,}5 = 10$ m². « 13 m² » est le périmètre, $2 \times (4 + 2{,}5) = 13$ m, avec une mauvaise unité. « 6,5 m² » additionne les deux côtés. « 8 m² » oublie le 0,5 : $4 \times 2$.")

Q("a0-01", 0, "alg", r"Développe $3(2x - 5)$.",
  r"$6x - 15$", [r"$6x - 5$", r"$6x + 15$", r"$2x - 15$"],
  r"Le 3 multiplie chaque terme : $3 \times 2x - 3 \times 5 = 6x - 15$. « $6x - 5$ » oublie de multiplier le 5. « $6x + 15$ » se trompe de signe. « $2x - 15$ » oublie de multiplier $2x$.")
Q("a0-02", 0, "alg", r"Quelles sont les solutions de l'équation $(x - 4)(2x + 6) = 0$ ?",
  r"$4$ et $-3$", [r"$-4$ et $3$", r"$4$ et $-6$", r"$4$ seulement"],
  r"Un produit est nul si l'un des facteurs est nul : $x - 4 = 0$ donne $x = 4$ ; $2x + 6 = 0$ donne $2x = -6$, soit $x = -3$. « $-4$ et $3$ » change les signes à tort. « $-6$ » oublie de diviser par 2. « 4 seulement » oublie le second facteur.")
Q("a0-03", 0, "alg", r"Une forme factorisée de $5x^2 - 15x$ est :",
  r"$5x(x - 3)$", [r"$5x(x - 15)$", r"$x(5x - 3)$", r"$5x^2(1 - 3x)$"],
  r"Facteur commun : $5x$. $5x^2 - 15x = 5x \times x - 5x \times 3 = 5x(x - 3)$. Vérifie en redéveloppant. « $5x(x - 15)$ » donne $5x^2 - 75x$ : on a oublié de diviser 15 par 5. « $x(5x - 3)$ » donne $5x^2 - 3x$. « $5x^2(1 - 3x)$ » donne $5x^2 - 15x^3$ : le facteur commun est $5x$, pas $5x^2$.")

Q("g0-01", 0, "fon2", r"Quel est le coefficient directeur de la droite d'équation $y = 3x - 4$ ?",
  "3", ["−4", "4", r"$\frac{4}{3}$"],
  r"Dans $y = mx + p$, le coefficient directeur est $m$, le nombre devant $x$ : ici 3. « −4 » est l'ordonnée à l'origine $p$. « 4 » oublie en plus le signe. « $\frac{4}{3}$ » est l'abscisse du point où la droite coupe l'axe des abscisses ($3x - 4 = 0$).")
Q("g0-02", 0, "fon2", r"Lequel de ces points est sur la droite d'équation $y = -x + 5$ ?",
  "(3 ; 2)", ["(2 ; 7)", "(5 ; 1)", "(0 ; −5)"],
  r"On remplace $x$ par l'abscisse et on compare avec l'ordonnée. Pour $x = 3$ : $-3 + 5 = 2$, donc (3 ; 2) est sur la droite. Pour (2 ; 7) : $-2 + 5 = 3$, pas 7 (on a calculé $2 + 5$). Pour (5 ; 1) : $-5 + 5 = 0$, pas 1. Pour (0 ; −5) : $y = 5$, pas $-5$.")
Q("g0-03", 0, "fon2", "Une fonction $f$, définie seulement pour les valeurs de $x$ du tableau, est donnée par :" + TAB_F +
  "Quels sont les antécédents de 1 par $f$ ?",
  r"$0$ et $2$", [r"$0$ seulement", r"$-1$ et $3$", r"$1$"],
  r"Un antécédent de 1 est une valeur de $x$ telle que $f(x) = 1$. Dans la ligne du bas, 1 apparaît sous $x = 0$ et sous $x = 2$. « 0 seulement » s'arrête au premier trouvé. « $-1$ et $3$ » sont les antécédents de 4. « 1 » est le nombre cherché dans la ligne du bas, pas un antécédent : $f(1) = 0$.")

Q("s0-01", 0, "sta2", "Voici les notes d'un élève : 8 ; 11 ; 15 ; 9 ; 17. Quelle est la médiane ?",
  "11", ["15", "12", "9"],
  r"On range d'abord la série : 8 ; 9 ; 11 ; 15 ; 17. Avec 5 valeurs, la médiane est la 3e : 11. « 15 » prend la valeur du milieu sans ranger. « 12 » est la moyenne ($60 \div 5$). « 9 » est l'étendue ($17 - 8$).")
Q("s0-02", 0, "sta2", "Dans un diagramme circulaire sur les moyens de transport des élèves, le secteur « vélo » a un angle de 90°. Quel pourcentage des élèves viennent à vélo ?",
  "25 %", ["90 %", "9 %", "4 %"],
  r"Le disque entier (360°) représente 100 %. $\frac{90}{360} = \frac{1}{4} = 25\,\%$. « 90 % » lit l'angle comme un pourcentage. « 9 % » se trompe de rang. « 4 % » vient de $360 \div 90 = 4$ : c'est le nombre de secteurs de 90° dans le disque, pas un pourcentage.")

Q("p0-01", 0, "pro2", r"Un événement $A$ a pour probabilité $P(A) = 0{,}28$. Que vaut $P(\overline{A})$ ?",
  "0,72", ["0,82", "0,28"],
  r"Événement contraire : $P(\overline{A}) = 1 - P(A) = 1 - 0{,}28 = 0{,}72$. « 0,82 » est une erreur de retenue dans la soustraction. « 0,28 » recopie $P(A)$ : $A$ et son contraire n'ont la même probabilité que si elle vaut 0,5.")
Q("p0-02", 0, "pro2", "On lance un dé équilibré à 6 faces numérotées de 1 à 6. Quelle est la probabilité d'obtenir un multiple de 3 ?",
  r"$\frac{1}{3}$", [r"$\frac{1}{6}$", r"$\frac{2}{3}$", r"$\frac{1}{2}$"],
  r"Les multiples de 3 sont 3 et 6 : 2 issues sur 6 équiprobables, $\frac{2}{6} = \frac{1}{3}$. « $\frac{1}{6}$ » ne compte qu'une issue (3 ou 6). « $\frac{2}{3}$ » est la probabilité de l'événement contraire. « $\frac{1}{2}$ » est la probabilité d'un nombre pair (2, 4, 6).")
Q("p0-03", 0, "pro", "Un test de dépistage a été fait sur 1 000 personnes." + TAB_TEST +
  r"On choisit une de ces personnes au hasard. Que vaut $P(M \cap T)$, la probabilité qu'elle soit malade <b>et</b> testée positive ?",
  "0,045", ["0,9", "0,14", "0,05"],
  r"$P(M \cap T)$ : on divise par l'effectif <b>total</b>. $\frac{45}{1\,000} = 0{,}045$. « 0,9 » est $P_M(T) = \frac{45}{50}$ : on a divisé par le nombre de malades. « 0,14 » est $P(T) = \frac{140}{1\,000}$. « 0,05 » est $P(M) = \frac{50}{1\,000}$.")

Q("l0-01", 0, "lin", r"Une suite arithmétique $u$ vérifie $u(0) = 12$ et a pour raison 5. Que vaut $u(4)$ ?",
  "32", ["37", "60", "7 500"],
  r"Suite arithmétique : on <b>ajoute</b> la raison à chaque étape. $u(4) = u(0) + 4 \times 5 = 12 + 20 = 32$. « 37 » est $u(5)$ : une étape de trop. « 60 » calcule $12 \times 5$. « 7 500 » multiplie par 5 à chaque étape ($12 \times 5^4$) : c'est une suite géométrique.")
Q("l0-02", 0, "lin", "Laquelle de ces listes peut être le début d'une suite arithmétique ?",
  "3 ; 7 ; 11 ; 15", ["2 ; 4 ; 8 ; 16", "1 ; 4 ; 9 ; 16", "5 ; 7 ; 10 ; 14"],
  "Suite arithmétique : la <b>différence</b> entre deux termes qui se suivent est toujours la même. 3 ; 7 ; 11 ; 15 : on ajoute 4 à chaque fois. 2 ; 4 ; 8 ; 16 : on multiplie par 2 (suite géométrique). 1 ; 4 ; 9 ; 16 : ce sont des carrés, les écarts sont 3, 5, 7. 5 ; 7 ; 10 ; 14 : les écarts sont 2, 3, 4.")
Q("l0-03", 0, "lin", "Un abonnement à une salle d'escalade coûte 30 € de frais d'inscription, puis 9 € par mois. Quel est le coût total, en euros, au bout de $n$ mois ?",
  r"$30 + 9n$", [r"$9 + 30n$", r"$39n$", r"$9n$"],
  r"Les 30 € sont payés une seule fois ; les 9 € reviennent chaque mois : $30 + 9n$. C'est une variation linéaire (+9 € par mois). « $9 + 30n$ » inverse les deux montants. « $39n$ » fait payer l'inscription chaque mois. « $9n$ » oublie l'inscription.")

Q("q0-01", 0, "quad", r"Quelles sont les racines de la fonction $f(x) = 2(x - 1)(x + 3)$ ?",
  r"$1$ et $-3$", [r"$-1$ et $3$", r"$1$ et $3$"],
  r"Forme factorisée : $f(x) = 0$ quand $x - 1 = 0$ ou $x + 3 = 0$, donc pour $x = 1$ et $x = -3$. Le facteur 2 ne s'annule jamais. « $-1$ et $3$ » recopie les nombres des parenthèses en changeant leur signe à tort. « $1$ et $3$ » oublie le signe de $-3$ : $x + 3 = 0$ donne $x = -3$.")
Q("q0-02", 0, "quad", r"Comment est la parabole d'équation $y = -x^2 + 4$ ?",
  r"tournée vers le bas, sommet $(0 ; 4)$",
  [r"tournée vers le haut, sommet $(0 ; 4)$", r"tournée vers le bas, sommet $(4 ; 0)$",
   r"tournée vers le haut, sommet $(0 ; -4)$"],
  r"Forme $ax^2 + c$ avec $a = -1 < 0$ : la parabole est tournée vers le bas. Son sommet est sur l'axe des ordonnées, au point $(0 ; c) = (0 ; 4)$. « Vers le haut » oublie le signe de $a$. « $(4 ; 0)$ » inverse abscisse et ordonnée. « $(0 ; -4)$ » se trompe sur les deux.")

Q("x0-01", 0, "expo", r"Une suite géométrique $v$ vérifie $v(0) = 3$ et a pour raison 2. Que vaut $v(4)$ ?",
  "48", ["11", "24", "96"],
  r"Suite géométrique : on <b>multiplie</b> par la raison à chaque étape. $v(4) = 3 \times 2^4 = 3 \times 16 = 48$. « 11 » ajoute 2 à chaque étape ($3 + 4 \times 2$) : c'est une suite arithmétique. « 24 » est $v(3)$. « 96 » est $v(5)$.")
Q("x0-02", 0, "expo", "Laquelle de ces listes peut être le début d'une suite géométrique ?",
  "5 ; 10 ; 20 ; 40", ["5 ; 10 ; 15 ; 20", "1 ; 4 ; 9 ; 16", "2 ; 6 ; 12 ; 20"],
  "Suite géométrique : on passe d'un terme au suivant en multipliant toujours par le même nombre. 5 ; 10 ; 20 ; 40 : on multiplie par 2. 5 ; 10 ; 15 ; 20 : on ajoute 5 (suite arithmétique). 1 ; 4 ; 9 ; 16 : ce sont des carrés, les quotients (4 ; 2,25 ; environ 1,78) changent. 2 ; 6 ; 12 ; 20 : on multiplie par 3, puis par 2, puis par environ 1,67.")
Q("x0-03", 0, "expo", r"$3^{0{,}5} \times 3^{1{,}5}$ est égal à :",
  "9", [r"$3^{0{,}75}$", "81", "36"],
  r"Mêmes règles qu'avec les puissances entières : on <b>ajoute</b> les exposants. $3^{0{,}5 + 1{,}5} = 3^{2} = 9$. « $3^{0{,}75}$ » multiplie les exposants. « 81 » est $9^2$ : on a multiplié les bases ($3 \times 3$) et ajouté les exposants. « 36 » est $6^2$ : on a ajouté les bases.")
Q("x0-04", 0, "expo", r"Que vaut $8^{\frac{1}{3}}$, le nombre positif dont le cube est 8 ?",
  "2", [r"$\frac{8}{3}$", "512", "24"],
  r"$8^{\frac{1}{3}}$ est la racine cubique de 8 : le nombre positif $a$ tel que $a^3 = 8$. Comme $2^3 = 8$, c'est 2. « $\frac{8}{3}$ » divise par 3. « 512 » calcule $8^3$. « 24 » calcule $8 \times 3$.")

# ---------------------------------------------------------------------------
# NIVEAU 1 — Je comprends (30)
# ---------------------------------------------------------------------------
Q("e1-01", 1, "evo", "Un jean coûtait 50 € ; il coûte maintenant 60 €. Quel est le taux d'évolution de son prix ?",
  "+20 %", ["+10 %", "+1,2 %", "+120 %"],
  r"Taux = $\frac{\text{arrivée} - \text{départ}}{\text{départ}} = \frac{60 - 50}{50} = \frac{10}{50} = 0{,}2 = +20\,\%$. « +10 % » prend l'écart en euros (10 €) pour un pourcentage. « +1,2 % » et « +120 % » partent du coefficient $\frac{60}{50} = 1{,}2$, mais le taux est $1{,}2 - 1 = 0{,}2$.")
Q("e1-02", 1, "evo", "Le prix d'un abonnement de musique en ligne passe de 10 € à 12,50 € par mois. Quel est le coefficient multiplicateur ?",
  "1,25", ["2,5", "0,8", "1,025"],
  r"Coefficient multiplicateur = arrivée ÷ départ = $\frac{12{,}5}{10} = 1{,}25$ (hausse de 25 %). « 2,5 » est l'écart en euros. « 0,8 » calcule départ ÷ arrivée, $\frac{10}{12{,}5}$ : c'est le coefficient pour revenir en arrière. « 1,025 » correspondrait à une hausse de 2,5 %.")
Q("e1-03", 1, "pct2", "Une ville produit 4 000 tonnes de déchets par an. Elle veut les réduire de 5 %. Quelle quantité vise-t-elle ?",
  "3 800 t", ["3 995 t", "200 t", "4 200 t"],
  r"Baisse de 5 % : on multiplie par $0{,}95$. $4\,000 \times 0{,}95 = 3\,800$ t. Autre méthode : 5 % de 4 000 font 200, et $4\,000 - 200 = 3\,800$. « 3 995 t » retire 5 tonnes au lieu de 5 %. « 200 t » est la baisse, pas la quantité visée. « 4 200 t » applique une hausse.")
Q("e1-04", 1, "evo", "Lesquelles de ces évolutions sont des hausses de 25 % ?",
  ["multiplier par 1,25", "passer de 80 à 100", "ajouter le quart de la valeur"],
  ["multiplier par 0,75", "passer de 125 à 100"],
  r"Hausse de 25 % : coefficient $1 + 0{,}25 = 1{,}25$. De 80 à 100 : $\frac{100}{80} = 1{,}25$. Ajouter le quart, c'est ajouter $\frac{1}{4} = 25\,\%$. « Multiplier par 0,75 » est une baisse de 25 %. « De 125 à 100 » est une baisse : $\frac{100}{125} = 0{,}8$, soit −20 %.")

Q("n1-01", 1, "num2", r"Quel est l'ordre de grandeur de $49 \times 2\,050$ ?",
  "100 000", ["10 000", "1 000 000", "1 000"],
  r"On arrondit chaque facteur : $49 \approx 50$ et $2\,050 \approx 2\,000$, donc $50 \times 2\,000 = 100\,000$. « 10 000 » et « 1 000 » oublient des zéros. « 1 000 000 » ajoute un zéro de trop : $50 \times 2\,000 = 100 \times 1\,000 = 100\,000$.")
Q("n1-02", 1, "num2", r"Comment se comparent $\frac{7}{8}$ et $\frac{9}{10}$ ?",
  r"$\frac{7}{8} < \frac{9}{10}$", [r"$\frac{7}{8} > \frac{9}{10}$", r"$\frac{7}{8} = \frac{9}{10}$"],
  r"On calcule la différence avec le dénominateur commun 40 : $\frac{9}{10} - \frac{7}{8} = \frac{36}{40} - \frac{35}{40} = \frac{1}{40} > 0$. Donc $\frac{7}{8} < \frac{9}{10}$ (0,875 contre 0,9). « $>$ » vient souvent de l'idée fausse « plus le dénominateur est grand, plus la fraction est petite », qui ne vaut qu'à numérateur égal. « $=$ » est faux : la différence n'est pas nulle.")
Q("n1-03", 1, "num2", "Un téléphone a 128 Go de mémoire libre. Une photo occupe 4 Mo. Combien de photos peut-on y stocker au maximum ? (On prend 1 Go = 1 000 Mo.)",
  "32 000", ["32", "512", "3 200"],
  r"On met tout dans la même unité : 128 Go = 128 000 Mo. Puis $128\,000 \div 4 = 32\,000$ photos. « 32 » oublie la conversion des Go en Mo. « 512 » multiplie au lieu de diviser ($128 \times 4$). « 3 200 » perd un zéro dans la conversion.")
Q("n1-04", 1, "geo2", r"Dans un triangle $ABC$ rectangle en $A$, l'hypoténuse $BC$ mesure 10 cm et l'angle $\widehat{ABC}$ mesure 60°. Combien mesure $AB$ ? (On donne $\cos 60° = 0{,}5$.)",
  "5 cm", ["20 cm", "0,5 cm", r"$5\sqrt{3}$ cm"],
  r"$AB$ est le côté adjacent à l'angle $\widehat{ABC}$ : $\cos \widehat{ABC} = \frac{AB}{BC}$, donc $AB = 10 \times 0{,}5 = 5$ cm. « 20 cm » divise par le cosinus au lieu de multiplier ; or un côté de l'angle droit est plus court que l'hypoténuse. « 0,5 cm » oublie de multiplier par 10. « $5\sqrt{3}$ cm » est $AC$, le côté opposé (calculé avec le sinus).")

Q("a1-01", 1, "num2", r"$-(3 - x)$ est égal à :",
  r"$x - 3$", [r"$-3 - x$", r"$3 + x$", r"$-3x$"],
  r"Un signe moins devant une parenthèse change le signe de chaque terme : $-(3 - x) = -3 + x = x - 3$. « $-3 - x$ » ne change que le premier signe. « $3 + x$ » ne change que le second. « $-3x$ » multiplie 3 par $x$ : il n'y a pas de produit ici.")
Q("a1-02", 1, "num2", r"Développe $(x + 4)^2$.",
  r"$x^2 + 8x + 16$", [r"$x^2 + 16$", r"$x^2 + 4x + 16$", r"$2x + 8$"],
  r"Identité $(a + b)^2 = a^2 + 2ab + b^2$ : $x^2 + 2 \times x \times 4 + 16 = x^2 + 8x + 16$. « $x^2 + 16$ » oublie le double produit $2ab$ : l'erreur la plus fréquente. « $x^2 + 4x + 16$ » oublie le 2 du double produit. « $2x + 8$ » calcule $2 \times (x + 4)$ : le carré n'est pas un double.")
Q("a1-03", 1, "num2", r"Quelles sont les solutions de l'équation $x^2 = 49$ ?",
  r"$7$ et $-7$", [r"$7$ seulement", r"$24{,}5$ seulement", "aucune solution"],
  r"$7^2 = 49$ et $(-7)^2 = 49$ : deux solutions, 7 et $-7$. « 7 seulement » oublie la solution négative. « 24,5 » divise 49 par 2 : le carré n'est pas un double. « Aucune solution » serait vrai pour $x^2 = -49$, pas ici.")
Q("a1-04", 1, "num2", r"Avec la formule $d = v \times t$, quelle distance parcourt un car qui roule 2,5 h à la vitesse moyenne de 80 km/h ?",
  "200 km", ["32 km", "82,5 km", "160 km"],
  r"$d = 80 \times 2{,}5 = 200$ km (80 km en 1 h, 160 km en 2 h, 40 km en une demi-heure). « 32 km » divise 80 par 2,5. « 82,5 km » ajoute au lieu de multiplier. « 160 km » oublie la demi-heure.")

Q("g1-01", 1, "fon", r"Une fonction $f$ est définie sur $[0 ; 10]$. Elle est croissante de $f(0) = 2$ jusqu'à $f(4) = 9$, puis décroissante jusqu'à $f(10) = -1$. Quel est le maximum de $f$ sur $[0 ; 10]$ ?",
  "9", ["4", "10", "2"],
  "La fonction monte jusqu'en $x = 4$, puis redescend : sa plus grande valeur est $f(4) = 9$. Le maximum est une <b>valeur de $f(x)$</b>. « 4 » est la valeur de $x$ où il est atteint. « 10 » est la borne droite de l'intervalle. « 2 » est la valeur de départ $f(0)$.")
Q("g1-02", 1, "fon", r"Quel est le coefficient directeur de la droite qui passe par $A(1 ; 3)$ et $B(4 ; 9)$ ?",
  "2", [r"$\frac{1}{2}$", "6", "3"],
  r"$m = \frac{y_B - y_A}{x_B - x_A} = \frac{9 - 3}{4 - 1} = \frac{6}{3} = 2$. « $\frac{1}{2}$ » renverse la fraction ($\frac{3}{6}$). « 6 » ne garde que l'écart des ordonnées. « 3 » ne garde que l'écart des abscisses.")
Q("g1-03", 1, "fon", "Relevés de température dans une ville, un jour d'avril :" + TAB_TEMP +
  "À quels relevés la température est-elle supérieure ou égale à 11 °C ?",
  "12 h, 15 h et 18 h", ["12 h et 15 h", "15 h seulement", "9 h, 12 h et 15 h"],
  "On cherche les températures 11 ou plus : 13 (12 h), 15 (15 h) et 11 (18 h). « 12 h et 15 h » oublie que « supérieure ou égale » inclut 11. « 15 h seulement » ne garde que le maximum. « 9 h, 12 h et 15 h » décale d'une ligne : à 9 h, il fait 8 °C.")
Q("g1-04", 1, "fon", r"Quelle est l'équation réduite de la droite de coefficient directeur $-3$ qui coupe l'axe des ordonnées au point $(0 ; 2)$ ?",
  r"$y = -3x + 2$", [r"$y = 2x - 3$", r"$y = -3x - 2$", r"$y = 3x + 2$"],
  r"$y = mx + p$ avec $m = -3$ (coefficient directeur) et $p = 2$ (ordonnée à l'origine, la valeur de $y$ pour $x = 0$). « $y = 2x - 3$ » échange $m$ et $p$. « $y = -3x - 2$ » change le signe de $p$. « $y = 3x + 2$ » perd le signe de $m$.")
Q("g1-05", 1, "fon", r"Une fonction $f$ est définie sur $[-4 ; 4]$. Sa courbe coupe l'axe des abscisses seulement en $x = -1$ et en $x = 3$. Elle est au-dessus de l'axe entre ces deux valeurs, et en dessous ailleurs. Pour quels $x$ a-t-on $f(x) > 0$ ?",
  r"$]-1 ; 3[$", [r"$[-4 ; -1[ \cup ]3 ; 4]$", r"$[-1 ; 3]$", r"$[-4 ; 4]$"],
  r"$f(x) > 0$ quand la courbe est strictement <b>au-dessus</b> de l'axe des abscisses : entre $-1$ et $3$, bornes exclues car $f(-1) = f(3) = 0$. « $[-4 ; -1[ \cup ]3 ; 4]$ » donne $f(x) < 0$ (en dessous). « $[-1 ; 3]$ » inclut les bornes, où $f(x) = 0$, ce qui n'est pas « $> 0$ ». « $[-4 ; 4]$ » est l'ensemble de définition entier.")

Q("s1-01", 1, "sta2", "Le diagramme en boîte des temps de trajet des élèves d'une classe indique : premier quartile Q1 = 12 min, médiane = 15 min, troisième quartile Q3 = 20 min. Quel est l'écart interquartile ?",
  "8 min", ["5 min", "3 min", "32 min"],
  r"Écart interquartile = Q3 − Q1 = $20 - 12 = 8$ min : la largeur de la boîte, où se trouve environ la moitié centrale des élèves. « 5 min » calcule Q3 − médiane. « 3 min » calcule médiane − Q1. « 32 min » additionne Q1 et Q3.")
Q("s1-02", 1, "biv", "Enquête auprès de 200 lycéens sur leur moyen de transport et la distance de leur domicile :" + TAB_TRANSPORT +
  "Parmi les lycéens qui viennent en bus, quelle est la proportion de ceux qui habitent à moins de 5 km ?",
  r"$\frac{1}{3}$", [r"$\frac{2}{5}$", r"$\frac{1}{5}$", r"$\frac{3}{5}$"],
  r"« Parmi les lycéens qui viennent en bus » : on divise par l'effectif de la colonne Bus, 120. $\frac{40}{120} = \frac{1}{3}$. « $\frac{2}{5}$ » = $\frac{40}{100}$ divise par ceux qui habitent à moins de 5 km : c'est l'autre fréquence conditionnelle. « $\frac{1}{5}$ » = $\frac{40}{200}$ divise par le total. « $\frac{3}{5}$ » = $\frac{120}{200}$ est la part des lycéens qui viennent en bus.")
Q("s1-03", 1, "biv", "Un nuage de points comporte 4 points : (1 ; 2), (2 ; 5), (4 ; 6) et (5 ; 11). Quelles sont les coordonnées du point moyen $G$ ?",
  "(3 ; 6)", ["(6 ; 3)", "(12 ; 24)", "(3 ; 5,5)"],
  r"Point moyen : moyenne des abscisses et moyenne des ordonnées. $\bar{x} = \frac{1 + 2 + 4 + 5}{4} = 3$ et $\bar{y} = \frac{2 + 5 + 6 + 11}{4} = \frac{24}{4} = 6$. « (6 ; 3) » inverse abscisse et ordonnée. « (12 ; 24) » oublie de diviser par 4. « (3 ; 5,5) » prend la médiane des ordonnées au lieu de leur moyenne.")
Q("s1-04", 1, "sta2", "Le diagramme en boîte des temps de trajet (en minutes) des élèves d'un lycée donne : minimum 2, Q1 = 5, médiane 8, Q3 = 12, maximum 20. Quelles affirmations sont vraies ?",
  ["au moins la moitié des élèves mettent 8 min ou moins", "l'écart interquartile vaut 7 min", "l'étendue vaut 18 min"],
  ["au moins 75 % des élèves mettent 5 min ou moins", "l'étendue vaut 20 min"],
  r"La médiane 8 partage les élèves en deux : au moins 50 % mettent 8 min ou moins. Écart interquartile : $12 - 5 = 7$. Étendue : max − min $= 20 - 2 = 18$. « 75 % en 5 min ou moins » est faux : Q1 = 5 dit seulement qu'au moins <b>25 %</b> mettent 5 min ou moins ; c'est Q3 = 12 qui concerne 75 %. « L'étendue vaut 20 » lit le maximum sans retirer le minimum.")

Q("p1-01", 1, "pro", "On reprend le test de dépistage fait sur 1 000 personnes." + TAB_TEST +
  r"Que vaut $P_M(T)$, la probabilité que le test soit positif <b>sachant que</b> la personne est malade ?",
  "0,9", ["0,045", r"$\frac{9}{28}$", "0,14"],
  r"« Sachant que la personne est malade » : on se limite à la ligne des 50 malades. $P_M(T) = \frac{45}{50} = 0{,}9$. « 0,045 » est $P(M \cap T)$ : on a divisé par le total 1 000. « $\frac{9}{28}$ » $= \frac{45}{140}$ est $P_T(M)$ : on a divisé par le nombre de tests positifs. « 0,14 » est $P(T)$.")
Q("p1-02", 1, "ale", r"$A$ et $B$ sont deux événements indépendants, avec $P(A) = 0{,}3$ et $P(B) = 0{,}5$. Que vaut $P(A \cap B)$ ?",
  "0,15", ["0,8", "0,2", "0,6"],
  r"Indépendance : $P(A \cap B) = P(A) \times P(B) = 0{,}3 \times 0{,}5 = 0{,}15$. « 0,8 » additionne les probabilités. « 0,2 » fait la différence $0{,}5 - 0{,}3$. « 0,6 » calcule le quotient $0{,}3 \div 0{,}5$.")
Q("p1-03", 1, "ale", "On lance deux fois une pièce équilibrée ; les lancers sont indépendants. Quelle est la probabilité d'obtenir pile les deux fois ?",
  r"$\frac{1}{4}$", [r"$\frac{1}{2}$", r"$\frac{1}{3}$", r"$\frac{1}{8}$"],
  r"Arbre à 2 niveaux : 4 issues équiprobables (PP, PF, FP, FF), dont une seule convient : $\frac{1}{2} \times \frac{1}{2} = \frac{1}{4}$. « $\frac{1}{2}$ » ne tient compte que d'un lancer. « $\frac{1}{3}$ » compte 3 résultats (0, 1 ou 2 piles) comme s'ils avaient la même chance : c'était l'erreur de d'Alembert au XVIIIe siècle. « $\frac{1}{8}$ » correspond à trois lancers.")

Q("l1-01", 1, "lin", r"Un magasin a 50 gourdes en stock et en vend 4 par jour. On note $u(n)$ le stock après $n$ jours : $u(0) = 50$ et $u(n + 1) = u(n) - 4$. Que vaut $u(10)$ ?",
  "10", ["90", "14", "6"],
  r"On retire 4 chaque jour : $u(10) = 50 - 10 \times 4 = 10$. « 90 » ajoute 4 au lieu de le retirer. « 14 » est $u(9)$ : un jour de moins. « 6 » est $u(11)$ : un jour de trop.")
Q("l1-02", 1, "lin", r"La formule $F = 1{,}8C + 32$ convertit une température $C$ en degrés Celsius en degrés Fahrenheit $F$. Quand $C$ augmente de 10, de combien augmente $F$ ?",
  "18", ["10", "50", "1,8"],
  r"Fonction affine : l'augmentation de $F$ est le coefficient directeur multiplié par l'augmentation de $C$. $1{,}8 \times 10 = 18$. Le 32 ne compte pas : il s'ajoute dans les deux cas. « 10 » croit que $F$ et $C$ augmentent autant. « 50 » ajoute 32 à 18. « 1,8 » est l'augmentation pour 1 degré Celsius seulement.")
Q("l1-03", 1, "lin", "Une tirelire contient 120 €. On y ajoute 15 € chaque semaine. Au bout de combien de semaines la somme dépasse-t-elle strictement 300 € pour la première fois ?",
  "13", ["12", "20", "8"],
  r"Après $n$ semaines : $120 + 15n$. On veut $120 + 15n > 300$, soit $15n > 180$, donc $n > 12$ : la réponse est 13. « 12 » donne exactement 300 €, qui ne dépasse pas <b>strictement</b> 300 €. « 20 » calcule $300 \div 15$ et oublie les 120 € de départ. « 8 » calcule $120 \div 15$.")

Q("q1-01", 1, "quad", r"On considère $f(x) = x^2 - 6x + 5$. En résolvant $f(x) = 5$, on trouve l'axe de symétrie de la parabole. Quelle est son équation ?",
  r"$x = 3$", [r"$x = 6$", r"$x = 5$", r"$x = -3$"],
  r"$f(x) = 5 \iff x^2 - 6x = 0 \iff x(x - 6) = 0$ : $x = 0$ ou $x = 6$. Ces deux points de même hauteur sont symétriques, donc l'axe passe au milieu : $x = \frac{0 + 6}{2} = 3$. « $x = 6$ » prend une des deux solutions, pas le milieu. « $x = 5$ » confond avec la valeur 5 de $f$. « $x = -3$ » se trompe de signe.")

Q("x1-01", 1, "expo", "Une colonie de bactéries double toutes les heures. Au départ, elle compte 500 bactéries. Combien en compte-t-elle au bout de 4 heures ?",
  "8 000", ["2 500", "4 000", "16 000"],
  r"Doubler = multiplier par 2 à chaque heure : $500 \times 2^4 = 500 \times 16 = 8\,000$. « 2 500 » ajoute 500 par heure ($500 + 4 \times 500$) : modèle linéaire, faux ici. « 4 000 » calcule $500 \times 2 \times 4$. « 16 000 » compte 5 doublements au lieu de 4.")
Q("x1-02", 1, "expo", "Dans le sang, la quantité d'un médicament diminue de 20 % chaque heure. Au départ, il y en a 50 mg. Quelle quantité reste-t-il au bout de 2 heures ?",
  "32 mg", ["30 mg", "40 mg", "18 mg"],
  r"Baisse de 20 % : on multiplie par 0,8 chaque heure. $50 \times 0{,}8 = 40$, puis $40 \times 0{,}8 = 32$ mg. « 30 mg » retire 40 % d'un coup : les baisses ne s'additionnent pas, car la 2e porte sur 40 mg et non sur 50 mg. « 40 mg » s'arrête après 1 heure. « 18 mg » est la quantité éliminée ($50 - 32$), pas celle qui reste.")

# ---------------------------------------------------------------------------
# NIVEAU 2 — J'applique (28)
# ---------------------------------------------------------------------------
Q("e2-01", 2, "evo", "Après une remise de 20 %, un vélo électrique coûte 1 200 €. Quel était son prix avant la remise ?",
  "1 500 €", ["1 440 €", "960 €", "1 220 €"],
  r"Prix avant × 0,8 = 1 200, donc prix avant = $1\,200 \div 0{,}8 = 1\,500$ €. Contrôle : 20 % de 1 500 font 300, et $1\,500 - 300 = 1\,200$. « 1 440 € » ajoute 20 % à 1 200 : mais la remise portait sur l'ancien prix, pas sur 1 200. « 960 € » applique une deuxième remise. « 1 220 € » ajoute 20 € au lieu de 20 %.")
Q("e2-02", 2, "evo", "Un loyer augmente de 10 % une année, puis encore de 10 % l'année suivante. Quelle est l'évolution globale sur les deux ans ?",
  "+21 %", ["+20 %", "+1 %", "+121 %"],
  r"Évolutions successives : on <b>multiplie</b> les coefficients. $1{,}1 \times 1{,}1 = 1{,}21$, soit $+21\,\%$. La 2e hausse s'applique à un loyer déjà augmenté. « +20 % » additionne les taux. « +1 % » multiplie les taux ($0{,}1 \times 0{,}1$). « +121 % » prend le coefficient 1,21 pour le taux.")
Q("e2-03", 2, "evo", "Le cours d'une action baisse de 50 %. De quel pourcentage doit-il ensuite augmenter pour revenir à sa valeur de départ ?",
  "+100 %", ["+50 %", "+200 %", "+2 %"],
  r"Après −50 %, le coefficient est 0,5. Pour revenir au départ, il faut multiplier par $\frac{1}{0{,}5} = 2$ : doubler, c'est $+100\,\%$. « +50 % » croit que hausse et baisse se compensent : $0{,}5 \times 1{,}5 = 0{,}75$, on n'est pas revenu au départ. « +200 % » correspond à $\times 3$. « +2 % » prend le coefficient 2 pour un taux.")
Q("e2-04", 2, "evo", "Le nombre d'abonnés d'une salle de sport baisse de 20 %, puis augmente de 20 %. Au total, le nombre d'abonnés :",
  "baisse de 4 %", ["ne change pas", "augmente de 4 %", "baisse de 0,04 %"],
  r"$0{,}8 \times 1{,}2 = 0{,}96 = 1 - 0{,}04$ : une baisse de 4 %. Les +20 % portent sur un nombre plus petit que les −20 %. « Ne change pas » croit que les deux évolutions se compensent. « Augmente de 4 % » se trompe de sens : 0,96 est inférieur à 1. « Baisse de 0,04 % » oublie de multiplier 0,04 par 100.")
Q("e2-05", 2, "pct2", "Dans une classe de 30 élèves, 40 % font du sport en club ; parmi eux, la moitié pratique la natation. Quel pourcentage de la classe pratique la natation en club ?",
  "20 %", ["50 %", "90 %", "6 %"],
  r"La moitié de 40 % : $0{,}5 \times 40\,\% = 20\,\%$ de la classe (soit 6 élèves sur 30). Une proportion d'une proportion se calcule par un produit. « 50 % » est la part des nageurs parmi les sportifs, pas dans la classe. « 90 % » additionne 40 % et 50 %. « 6 % » prend le nombre d'élèves (6) pour un pourcentage.")

Q("n2-01", 2, "num2", r"$\frac{3 \times 10^{8}}{6 \times 10^{2}}$ est égal à :",
  r"$5 \times 10^{5}$", [r"$2 \times 10^{6}$", r"$0{,}5 \times 10^{4}$", r"$5 \times 10^{6}$"],
  r"On sépare : $\frac{3}{6} = 0{,}5$ et $\frac{10^8}{10^2} = 10^{8 - 2} = 10^6$. Donc $0{,}5 \times 10^6 = 5 \times 10^5$. « $2 \times 10^{6}$ » fait $6 \div 3$ au lieu de $3 \div 6$. « $0{,}5 \times 10^{4}$ » divise les exposants ($8 \div 2$) au lieu de les soustraire. « $5 \times 10^{6}$ » écrit 0,5 comme 5 sans baisser l'exposant de 1.")
Q("n2-02", 2, "geo2", "Une échelle de 5 m est posée contre un mur vertical, sur un sol horizontal. Son pied est à 3 m du mur. À quelle hauteur le haut de l'échelle touche-t-il le mur ?",
  "4 m", ["2 m", "8 m", r"$\sqrt{34}$ m"],
  r"Le mur, le sol et l'échelle forment un triangle rectangle d'hypoténuse 5 m (l'échelle). Pythagore : $h^2 + 3^2 = 5^2$, donc $h^2 = 25 - 9 = 16$ et $h = 4$ m. « 2 m » soustrait les longueurs sans les élever au carré. « 8 m » les additionne. « $\sqrt{34}$ m » ajoute les carrés comme si l'échelle était un côté de l'angle droit.")
Q("n2-03", 2, "num2", "Quels nombres sont égaux à 0,25 ?",
  [r"$\frac{1}{4}$", "25 %", r"$2{,}5 \times 10^{-1}$"], [r"$\frac{2}{5}$", r"$25 \times 10^{-1}$"],
  r"$\frac{1}{4} = 0{,}25$ ; $25\,\% = \frac{25}{100} = 0{,}25$ ; $2{,}5 \times 10^{-1} = 2{,}5 \div 10 = 0{,}25$. « $\frac{2}{5}$ » vaut 0,4 : on a lu les chiffres 2 et 5 dans 0,25. « $25 \times 10^{-1}$ » vaut 2,5 : il faudrait $10^{-2}$.")

Q("a2-01", 2, "num2", r"Quelle est la solution de l'équation $3x - 2 = x + 8$ ?",
  r"$x = 5$", [r"$x = \frac{5}{2}$", r"$x = 3$", r"$x = 10$"],
  r"On regroupe : $3x - x = 8 + 2$, soit $2x = 10$, donc $x = 5$. Contrôle : $3 \times 5 - 2 = 13$ et $5 + 8 = 13$. « $\frac{5}{2}$ » ajoute $x$ au lieu de le retirer ($4x = 10$). « 3 » retire 2 au lieu de l'ajouter ($2x = 6$). « 10 » oublie de diviser par 2.")
Q("a2-02", 2, "alg", r"Pour quelles valeurs de $x$ l'expression $-2x + 6$ est-elle strictement positive ?",
  r"$x < 3$", [r"$x > 3$", r"$x > -3$", r"$x < -3$"],
  r"$-2x + 6 > 0 \iff -2x > -6 \iff x < 3$ : en divisant par $-2$, <b>négatif</b>, le sens s'inverse. Contrôle avec $x = 0$ : $6 > 0$, et 0 est bien inférieur à 3. « $x > 3$ » oublie d'inverser le sens. « $-3$ » vient d'une erreur de signe sur la racine : $-2x + 6 = 0$ donne $x = 3$.")
Q("a2-03", 2, "num2", r"Résous l'inéquation $-4x + 1 \geq 9$.",
  r"$x \leq -2$", [r"$x \geq -2$", r"$x \leq 2$", r"$x \geq 2$"],
  r"$-4x \geq 8$, puis on divise par $-4$, négatif : le sens s'inverse, $x \leq -2$. Contrôle avec $x = -3$ : $12 + 1 = 13 \geq 9$. « $x \geq -2$ » oublie d'inverser le sens. « $2$ » perd le signe de $-4$ dans la division. « $x \geq 2$ » cumule les deux erreurs.")
Q("a2-04", 2, "num2", r"L'aire d'un triangle est $A = \frac{b \times h}{2}$ (base $b$, hauteur $h$). Exprime $h$ en fonction de $A$ et de $b$.",
  r"$h = \frac{2A}{b}$", [r"$h = \frac{A}{2b}$", r"$h = 2Ab$", r"$h = \frac{Ab}{2}$"],
  r"On défait les opérations dans l'ordre inverse : on multiplie par 2 ($2A = b \times h$), puis on divise par $b$ : $h = \frac{2A}{b}$. Contrôle : $b = 4$, $h = 3$ donnent $A = 6$, et $\frac{2 \times 6}{4} = 3$. « $\frac{A}{2b}$ » divise par 2 au lieu de multiplier. « $2Ab$ » multiplie par $b$ au lieu de diviser. « $\frac{Ab}{2}$ » refait les opérations au lieu de les défaire.")
Q("a2-05", 2, "alg", r"Sur quel ensemble l'expression $(x - 2)(x + 5)$ est-elle strictement négative ?",
  r"$]-5 ; 2[$", [r"$]-\infty ; -5[ \cup ]2 ; +\infty[$", r"$]-2 ; 5[$", r"$]2 ; +\infty[$"],
  r"Racines : 2 et $-5$. Tableau de signes : les deux facteurs sont de signes contraires <b>entre</b> les racines, donc le produit y est négatif. Contrôle avec $x = 0$ : $(-2) \times 5 = -10 < 0$. « $]-\infty ; -5[ \cup ]2 ; +\infty[$ » est l'ensemble où le produit est positif. « $]-2 ; 5[$ » change les signes des racines. « $]2 ; +\infty[$ » ne regarde que le facteur $x - 2$.")

Q("g2-01", 2, "fon", "Une droite passe par les points (0 ; −1) et (2 ; 3). Quelle est son équation réduite ?",
  r"$y = 2x - 1$", [r"$y = \frac{1}{2}x - 1$", r"$y = 2x + 3$", r"$y = 3x - 1$"],
  r"Ordonnée à l'origine : la droite passe par (0 ; −1), donc $p = -1$. Coefficient directeur : $m = \frac{3 - (-1)}{2 - 0} = \frac{4}{2} = 2$. Contrôle : $2 \times 2 - 1 = 3$. « $\frac{1}{2}x - 1$ » renverse la fraction. « $2x + 3$ » prend l'ordonnée de l'autre point pour $p$. « $3x - 1$ » prend l'ordonnée 3 pour la pente.")

Q("s2-01", 2, "sta2", "Dans un club, 10 joueurs mesurent 1,80 m et 30 joueurs mesurent 1,70 m. Quelle est la taille moyenne des joueurs du club ?",
  "1,725 m", ["1,75 m", "1,775 m", "69 m"],
  r"Moyenne pondérée par les effectifs : $\frac{10 \times 1{,}80 + 30 \times 1{,}70}{40} = \frac{18 + 51}{40} = \frac{69}{40} = 1{,}725$ m. « 1,75 m » fait la moyenne de 1,80 et 1,70 sans tenir compte des effectifs. « 1,775 m » échange les effectifs (30 joueurs à 1,80 m). « 69 m » oublie de diviser par les 40 joueurs.")
Q("s2-02", 2, "biv", r"Pour un objet, on modélise les ventes $y$ (en centaines) en fonction du prix $x$ (en euros) par l'ajustement affine $y = -0{,}5x + 40$. Pour quel prix le modèle prévoit-il 30 centaines de ventes ?",
  "20 €", ["5 €", "−20 €", "140 €"],
  r"On résout $-0{,}5x + 40 = 30$ : $-0{,}5x = -10$, donc $x = \frac{-10}{-0{,}5} = 20$ €. Contrôle : $-10 + 40 = 30$. « 5 € » multiplie 10 par 0,5 au lieu de diviser. « −20 € » perd un signe moins (un prix négatif doit alerter). « 140 € » ajoute 40 au lieu de le retirer : $0{,}5x = 70$.")

Q("p2-01", 2, "ale", "On reprend le test de dépistage fait sur 1 000 personnes." + TAB_TEST +
  "Le test d'une personne est positif. Quelle est la probabilité qu'elle soit malade ?",
  r"$\frac{9}{28}$", ["0,9", "0,045", "0,05"],
  r"On cherche $P_T(M)$ : on se limite à la colonne des 140 tests positifs, dont 45 malades. $\frac{45}{140} = \frac{9}{28}$, environ 0,32. Beaucoup de positifs sont des <b>faux positifs</b> (95 sur 140). « 0,9 » est $P_M(T)$ : le conditionnement est dans l'autre sens. « 0,045 » est $P(M \cap T)$. « 0,05 » est $P(M)$, la proportion de malades.")
Q("p2-02", 2, "ale", "Une joueuse de tennis réussit son premier service avec une probabilité de 0,6. Si elle le réussit, elle gagne le point avec une probabilité de 0,7 ; sinon, avec une probabilité de 0,4. Quelle est la probabilité qu'elle gagne le point ?",
  "0,58", ["0,42", "1,1", "0,55"],
  r"Arbre pondéré : on additionne les deux chemins qui mènent à « point gagné ». $0{,}6 \times 0{,}7 + 0{,}4 \times 0{,}4 = 0{,}42 + 0{,}16 = 0{,}58$. « 0,42 » oublie le chemin « premier service raté ». « 1,1 » additionne 0,7 et 0,4, qui sont des probabilités conditionnelles. « 0,55 » fait la moyenne de 0,7 et 0,4 sans les pondérer par 0,6 et 0,4.")
Q("p2-03", 2, "ale", "Un joueur de basket réussit un lancer franc avec une probabilité de 0,8. Ses lancers sont indépendants. Il tire 3 lancers francs. Quelle est la probabilité qu'il les réussisse tous les trois ?",
  "0,512", ["0,64", "0,8", "0,008"],
  r"Lancers indépendants : on multiplie le long de la branche « réussi, réussi, réussi ». $0{,}8^3 = 0{,}64 \times 0{,}8 = 0{,}512$. « 0,64 » $= 0{,}8^2$ ne compte que deux lancers. « 0,8 » oublie les deux autres lancers. « 0,008 » est $0{,}2^3$, la probabilité de les rater tous.")
Q("p2-04", 2, "pro", "Enquête auprès de 400 lycéens sur le sport en club et le sommeil :" + TAB_SPORT +
  "On choisit un de ces lycéens au hasard. Quelles égalités sont vraies ?",
  [r"$P_S(D) = 0{,}6$", r"$P(S \cap D) = 0{,}3$", r"$P_D(S) = \frac{2}{3}$"],
  [r"$P(D) = 0{,}6$", r"$P_D(S) = 0{,}6$"],
  r"Même numérateur 120, trois dénominateurs : $P_S(D) = \frac{120}{200} = 0{,}6$ (parmi les sportifs) ; $P(S \cap D) = \frac{120}{400} = 0{,}3$ (parmi tous) ; $P_D(S) = \frac{120}{180} = \frac{2}{3}$ (parmi ceux qui dorment 8 h ou plus). « $P(D) = 0{,}6$ » confond avec $P_S(D)$ : $P(D) = \frac{180}{400} = 0{,}45$. « $P_D(S) = 0{,}6$ » inverse le conditionnement.")

Q("l2-01", 2, "lin", r"Une suite arithmétique $u$ vérifie $u(2) = 11$ et $u(6) = 23$. Quelle est sa raison ?",
  "3", ["12", "4", r"$\frac{23}{11}$"],
  r"De $u(2)$ à $u(6)$, il y a $6 - 2 = 4$ étapes, et on a ajouté $23 - 11 = 12$. Raison : $\frac{12}{4} = 3$. Contrôle : 11, 14, 17, 20, 23. « 12 » est l'augmentation totale, sur 4 étapes. « 4 » est le nombre d'étapes. « $\frac{23}{11}$ » est un quotient : il servirait pour une suite géométrique (et encore, d'une seule étape).")
Q("l2-02", 2, "lin", "Lesquelles de ces situations relèvent d'un modèle linéaire (la même quantité ajoutée à chaque étape) ?",
  ["un salaire qui augmente de 50 € chaque année", "1 000 € placés à intérêts simples de 3 % par an",
   "un motif en croix qui gagne 4 carreaux à chaque étape"],
  ["une population qui augmente de 2 % par an", "un capital placé à intérêts composés de 3 % par an"],
  r"Modèle linéaire = on ajoute toujours la même quantité. Salaire : +50 € par an. Intérêts simples : 3 % de 1 000 €, soit +30 € chaque année (calculés toujours sur 1 000 €). Motif : +4 carreaux par étape. « +2 % par an » : on multiplie par 1,02, et 2 % d'une population plus grande font plus de personnes ; c'est un modèle exponentiel. « Intérêts composés » : les intérêts produisent eux-mêmes des intérêts ($\times 1{,}03$ par an), modèle exponentiel aussi.")

Q("q2-01", 2, "quad", r"Pour quelles valeurs de $x$ a-t-on $-(x - 2)(x - 6) > 0$ ?",
  r"$]2 ; 6[$", [r"$]-\infty ; 2[ \cup ]6 ; +\infty[$", r"$]-6 ; -2[$", r"$]6 ; +\infty[$"],
  r"Racines : 2 et 6. Le produit $(x - 2)(x - 6)$ est négatif entre les racines ; avec le signe moins devant, l'expression est <b>positive entre</b> les racines. Contrôle avec $x = 4$ : $-(2 \times (-2)) = 4 > 0$. « $]-\infty ; 2[ \cup ]6 ; +\infty[$ » oublie le signe moins (coefficient $a = -1$, parabole tournée vers le bas). « $]-6 ; -2[$ » change les signes des racines. « $]6 ; +\infty[$ » ne regarde qu'un facteur.")
Q("q2-02", 2, "quad", r"Une parabole a une équation de la forme $y = ax^2 + c$. Elle passe par les points $(0 ; 3)$ et $(1 ; 5)$. Quelle est son équation ?",
  r"$y = 2x^2 + 3$", [r"$y = 3x^2 + 2$", r"$y = 5x^2 + 3$", r"$y = 2x^2 + 5$"],
  r"Pour $x = 0$ : $y = c = 3$. Pour $x = 1$ : $a + c = 5$, donc $a = 2$. Contrôle : $2 \times 1 + 3 = 5$. « $3x^2 + 2$ » échange $a$ et $c$ : il passe par $(0 ; 2)$. « $5x^2 + 3$ » prend l'ordonnée 5 pour $a$ : pour $x = 1$, on obtient 8. « $2x^2 + 5$ » passe par $(0 ; 5)$, pas par $(0 ; 3)$.")
Q("q2-03", 2, "quad", r"On considère $f(x) = (x - 1)(x - 5)$. Quelles affirmations sont vraies ?",
  [r"les racines de $f$ sont 1 et 5", r"l'axe de symétrie a pour équation $x = 3$", r"le minimum de $f$ est $-4$"],
  [r"$f(0) = -5$", r"$f(x) > 0$ pour tout $x$ entre 1 et 5"],
  r"Racines : 1 et 5 (forme factorisée). L'axe passe au milieu des racines : $x = \frac{1 + 5}{2} = 3$. Le sommet est sur l'axe : $f(3) = 2 \times (-2) = -4$, et la parabole est tournée vers le haut (coefficient de $x^2$ égal à 1), donc $-4$ est le minimum. « $f(0) = -5$ » se trompe de signe : $(-1) \times (-5) = 5$. « $f(x) > 0$ entre 1 et 5 » est faux : entre les racines, les deux facteurs ont des signes contraires et $f(x) < 0$ (par exemple $f(3) = -4$).")

Q("x2-01", 2, "expo", "Le prix d'un objet a été multiplié par 1,21 en 2 ans. Quel est le taux d'évolution annuel moyen ?",
  "+10 %", ["+10,5 %", "+21 %", "+1,1 %"],
  r"On cherche le coefficient annuel $c$ tel que $c^2 = 1{,}21$ : $c = 1{,}21^{\frac{1}{2}} = 1{,}1$, soit $+10\,\%$ par an. Contrôle : $1{,}1 \times 1{,}1 = 1{,}21$. « +10,5 % » divise 21 % par 2 : les taux ne s'ajoutent pas ($1{,}105^2 \approx 1{,}221$). « +21 % » est l'évolution sur les 2 ans. « +1,1 % » prend le coefficient 1,1 pour le taux.")
Q("x2-02", 2, "expo", r"Un message circule : le jour 1, 2 personnes le reçoivent, puis chaque jour deux fois plus de personnes que la veille. Le jour $n$, $2^n$ personnes le reçoivent. Quel est l'ordre de grandeur du nombre de personnes qui le reçoivent le 20e jour ? (On donne $2^{10} = 1\,024$.)",
  "1 000 000", ["40", "400", "1 000"],
  r"$2^{20} = 2^{10} \times 2^{10} = 1\,024 \times 1\,024 \approx 1\,000 \times 1\,000 = 1\,000\,000$. « 40 » calcule $2 \times 20$ : modèle linéaire. « 400 » calcule $20^2$. « 1 000 » est seulement $2^{10}$, le 10e jour. C'est tout l'effet d'une croissance exponentielle : elle finit par dépasser toute croissance linéaire.")
Q("x2-03", 2, "expo", "La demi-vie d'un élément radioactif est de 30 ans : tous les 30 ans, le nombre de noyaux de cet élément est divisé par 2. Quelle part des noyaux du départ reste-t-il au bout de 90 ans ?",
  "12,5 %", ["25 %", "0 %", "6,25 %"],
  r"90 ans = 3 demi-vies : on divise 3 fois par 2, $\left(\frac{1}{2}\right)^3 = \frac{1}{8} = 12{,}5\,\%$. « 25 % » ne compte que 2 demi-vies (60 ans). « 0 % » raisonne de façon linéaire (« la moitié en 30 ans, donc tout en 60 ans ») : avec un modèle exponentiel, il en reste toujours une part. « 6,25 % » compte 4 demi-vies (120 ans).")

# ---------------------------------------------------------------------------
# NIVEAU 3 — Je modélise (29) : problèmes en contexte
# ---------------------------------------------------------------------------
Q("e3-01", 3, "evo", "Un forfait téléphonique coûte 20 € par mois. Son prix augmente de 5 % en janvier, puis l'opérateur accorde en juillet une remise de 5 % sur le nouveau prix. Combien coûte le forfait en juillet ?",
  "19,95 €", ["20 €", "21 €", "19 €"],
  r"$20 \times 1{,}05 = 21$ €, puis $21 \times 0{,}95 = 19{,}95$ €. La remise porte sur 21 €, plus que la hausse qui portait sur 20 €. « 20 € » croit que +5 % et −5 % se compensent : $1{,}05 \times 0{,}95 = 0{,}9975$. « 21 € » oublie la remise. « 19 € » applique la remise à 20 € et oublie la hausse.")
Q("e3-02", 3, "evo", "Une région compte 2 000 hectares de forêt. La surface baisse de 10 % la 1re année, puis augmente de 10 % la 2e année. Quelles affirmations sont vraies ?",
  ["après 1 an : 1 800 ha", "après 2 ans : 1 980 ha", "sur les 2 ans : baisse de 1 %"],
  ["après 2 ans : 2 000 ha", "après 1 an : 1 990 ha"],
  r"Après 1 an : $2\,000 \times 0{,}9 = 1\,800$ ha. Après 2 ans : $1\,800 \times 1{,}1 = 1\,980$ ha. Sur les 2 ans : $0{,}9 \times 1{,}1 = 0{,}99$, soit −1 % ($\frac{1\,980}{2\,000} = 0{,}99$). « 2 000 ha » croit que −10 % puis +10 % se compensent ; mais les +10 % portent sur 1 800 ha seulement. « 1 990 ha » retire 10 hectares au lieu de 10 %.")
Q("e3-03", 3, "evo", "À cause d'une pénurie, le prix d'une console a augmenté de 60 %. De quel pourcentage doit-il baisser pour revenir au prix initial ?",
  "−37,5 %", ["−60 %", "−62,5 %", "+37,5 %"],
  r"Évolution réciproque : coefficient $\frac{1}{1{,}6} = \frac{10}{16} = \frac{5}{8} = 0{,}625$, soit $1 - 0{,}625 = 0{,}375$ : une baisse de 37,5 %. Contrôle avec 100 € : 160 €, puis $160 \times 0{,}625 = 100$ €. « −60 % » croit que la baisse compense la hausse : $1{,}6 \times 0{,}4 = 0{,}64$. « −62,5 % » prend le coefficient 0,625 pour le taux. « +37,5 % » a le bon nombre mais le mauvais sens : le prix doit baisser.")

Q("n3-01", 3, "num2", r"La lumière parcourt environ $3 \times 10^{5}$ km par seconde. Le Soleil est à environ $1{,}5 \times 10^{8}$ km de la Terre. En combien de temps environ la lumière du Soleil nous parvient-elle ?",
  "500 s", ["0,002 s", r"$4{,}5 \times 10^{13}$ s", "5 000 s"],
  r"Durée = distance ÷ vitesse $= \frac{1{,}5 \times 10^8}{3 \times 10^5} = 0{,}5 \times 10^{3} = 500$ s, un peu plus de 8 minutes. « 0,002 s » fait vitesse ÷ distance. « $4{,}5 \times 10^{13}$ s » multiplie au lieu de diviser. « 5 000 s » lit 1,5 comme 15 dans le quotient $\frac{15}{3} = 5$.")
Q("n3-02", 3, "geo2", "Une piscine rectangulaire mesure 10 m sur 4 m. Elle est remplie d'eau sur 1,5 m de profondeur partout. Quel volume d'eau contient-elle ? (1 m³ = 1 000 L)",
  "60 000 L", ["60 L", "6 000 L", "600 L"],
  r"Volume du pavé : $10 \times 4 \times 1{,}5 = 60$ m³, et $60 \times 1\,000 = 60\,000$ L. « 60 L » oublie la conversion : 60 est en m³. « 6 000 L » utilise 1 m³ = 100 L. « 600 L » utilise 1 m³ = 10 L.")
Q("n3-03", 3, "num2", "Au repos, un cœur bat environ 70 fois par minute. Quel est l'ordre de grandeur du nombre de battements en une journée ?",
  "100 000", ["1 000", "10 000", "1 000 000"],
  r"$70 \times 60 \times 24$ : environ $70 \times 60 = 4\,200$ par heure, puis $4\,200 \times 24 \approx 4\,000 \times 25 = 100\,000$. « 1 000 » et « 10 000 » oublient une étape (par exemple les 24 heures : 4 200 par heure). « 1 000 000 » ajoute un zéro : il faudrait environ 10 jours.")
Q("n3-04", 3, "num2", "Une voiture consomme 6 litres de carburant aux 100 km. Le litre coûte 1,80 €. Combien coûte le carburant pour un trajet de 250 km ?",
  "27 €", ["15 €", "10,80 €", "270 €"],
  r"Litres : $6 \times \frac{250}{100} = 6 \times 2{,}5 = 15$ L. Coût : $15 \times 1{,}80 = 27$ €. « 15 € » s'arrête au nombre de litres et le prend pour un prix. « 10,80 € » est le coût pour 100 km seulement ($6 \times 1{,}80$). « 270 € » se trompe d'un facteur 10.")

Q("a3-01", 3, "num2", "Un club de sport demande 20 € d'inscription, puis 8 € par séance. Avec 100 €, combien de séances peut-on payer au maximum ?",
  "10", ["12", "15"],
  r"On veut $20 + 8n \leq 100$, soit $8n \leq 80$, donc $n \leq 10$ : au plus 10 séances (exactement 100 €). « 12 » oublie l'inscription : $100 \div 8 = 12{,}5$. « 15 » ajoute l'inscription au lieu de la retirer : $120 \div 8 = 15$.")
Q("a3-02", 3, "num2", "Léa a trois fois l'âge de son frère Tom. Dans 5 ans, la somme de leurs deux âges sera 38 ans. Quel âge a Tom aujourd'hui ?",
  "7 ans", ["9,5 ans", "8,25 ans", "21 ans"],
  r"Âge de Tom : $x$ ; Léa : $3x$. Dans 5 ans : $(x + 5) + (3x + 5) = 38$, soit $4x + 10 = 38$, donc $x = 7$. Contrôle : 12 et 26 dans 5 ans, $12 + 26 = 38$. « 9,5 » oublie les 5 ans ($4x = 38$). « 8,25 » n'ajoute 5 ans qu'à un seul des deux ($4x + 5 = 38$). « 21 » est l'âge de Léa.")

Q("g3-01", 3, "fon", r"Les droites d'équations $y = 2x - 1$ et $y = -x + 8$ se coupent en un point. Lequel ?",
  "(3 ; 5)", ["(5 ; 3)", "(7 ; 13)", "(9 ; 17)"],
  r"On résout $2x - 1 = -x + 8$ : $3x = 9$, donc $x = 3$, puis $y = 2 \times 3 - 1 = 5$. Contrôle sur l'autre droite : $-3 + 8 = 5$. « (5 ; 3) » inverse les coordonnées. « (7 ; 13) » fait $2x - x$ au lieu de $2x + x$ ($x = 7$). « (9 ; 17) » oublie de diviser par 3.")
Q("g3-02", 3, "fon", r"Une fonction $f$ est définie sur $[0 ; 8]$ et sa courbe se trace sans lever le crayon. Elle est croissante de $f(0) = 5$ jusqu'à $f(3) = 9$, puis décroissante jusqu'à $f(8) = 1$. Quelles affirmations sont vraies ?",
  [r"le maximum de $f$ est 9", r"l'équation $f(x) = 7$ a deux solutions", r"$f(x) > 0$ pour tout $x$ de $[0 ; 8]$"],
  [r"l'équation $f(x) = 3$ a deux solutions", r"le minimum de $f$ est 5"],
  r"Le maximum est $f(3) = 9$. Pour $f(x) = 7$ : 7 est atteint une fois en montant (de 5 à 9) et une fois en descendant (de 9 à 1), donc deux solutions. Les valeurs de $f$ vont de 1 à 9 : toutes sont positives. « $f(x) = 3$ a deux solutions » est faux : en montant, $f$ va de 5 à 9 et ne passe pas par 3 ; une seule solution, en descendant. « Le minimum est 5 » oublie la fin : $f(8) = 1$ est plus petit.")

Q("s3-01", 3, "biv", "Le nombre d'adhérents d'un club de football est modélisé par l'ajustement affine $y = 15x + 200$, où $x$ est le rang de l'année ($x = 0$ en 2020). Quel nombre d'adhérents ce modèle prévoit-il pour 2028 ?",
  "320", ["335", "215", "30 620"],
  r"2028 correspond au rang $x = 2028 - 2020 = 8$. $y = 15 \times 8 + 200 = 320$. C'est une extrapolation : une prévision hors des données, à prendre avec prudence. « 335 » prend $x = 9$ (2020 compté comme rang 1). « 215 » prend $x = 1$. « 30 620 » remplace $x$ par l'année 2028 au lieu de son rang.")
Q("s3-02", 3, "sta2", "Durées de sommeil d'un groupe de 20 lycéens, regroupées par classes :" + TAB_SOMMEIL +
  "En prenant le centre de chaque classe, quelle est la durée moyenne de sommeil ?",
  "7,6 h", ["7,5 h", "7,1 h", "8,1 h"],
  r"Centres : 6,5 ; 7,5 ; 8,5. Moyenne $= \frac{4 \times 6{,}5 + 10 \times 7{,}5 + 6 \times 8{,}5}{20} = \frac{26 + 75 + 51}{20} = \frac{152}{20} = 7{,}6$ h. « 7,5 h » fait la moyenne des trois centres sans tenir compte des effectifs. « 7,1 h » prend la borne de gauche de chaque classe (6, 7, 8). « 8,1 h » prend la borne de droite (7, 8, 9).")
Q("s3-03", 3, "sta2", "Une basketteuse a marqué en moyenne 15 points sur ses 4 premiers matchs. Après le 5e match, sa moyenne passe à 16 points. Combien de points a-t-elle marqués au 5e match ?",
  "20", ["16", "31", "1"],
  r"Total après 4 matchs : $4 \times 15 = 60$. Total après 5 matchs : $5 \times 16 = 80$. Au 5e match : $80 - 60 = 20$ points. « 16 » prend la nouvelle moyenne pour le score du match. « 31 » additionne les deux moyennes. « 1 » est l'écart entre les moyennes.")
Q("s3-04", 3, "biv", "Le point moyen d'un nuage de points est $G(4 ; 50)$. Une droite d'ajustement passe par $G$ et a pour coefficient directeur 6. Quelle est son équation ?",
  r"$y = 6x + 26$", [r"$y = 6x + 50$", r"$y = 6x + 46$", r"$y = 6x + 74$"],
  r"$y = 6x + p$ et $G$ est sur la droite : $50 = 6 \times 4 + p$, donc $p = 50 - 24 = 26$. « $6x + 50$ » prend l'ordonnée de $G$ pour l'ordonnée à l'origine. « $6x + 46$ » retire 4 au lieu de $6 \times 4$. « $6x + 74$ » ajoute 24 au lieu de le retirer.")

Q("p3-01", 3, "ale", "On lance trois fois une pièce équilibrée ; les lancers sont indépendants. Quelle est la probabilité d'obtenir pile au moins une fois ?",
  r"$\frac{7}{8}$", [r"$\frac{1}{8}$", r"$\frac{3}{8}$", r"$\frac{3}{4}$"],
  r"Événement contraire : « aucun pile » = FFF, de probabilité $\left(\frac{1}{2}\right)^3 = \frac{1}{8}$. Donc $1 - \frac{1}{8} = \frac{7}{8}$. « $\frac{1}{8}$ » est la probabilité de l'événement contraire. « $\frac{3}{8}$ » est la probabilité d'avoir <b>exactement</b> un pile. « $\frac{3}{4}$ » compte 4 résultats (0, 1, 2 ou 3 piles) comme s'ils avaient la même chance, ce qui est faux.")
Q("p3-02", 3, "ale", "On reprend l'enquête sur 400 lycéens (sport en club et sommeil)." + TAB_SPORT +
  "On garde tous les totaux (200 sportifs, 180 lycéens qui dorment 8 h ou plus). Combien de sportifs devraient dormir 8 h ou plus pour que les événements $S$ et $D$ soient indépendants ?",
  "90", ["120", "100", "180"],
  r"Indépendance : $P(S \cap D) = P(S) \times P(D) = \frac{200}{400} \times \frac{180}{400} = 0{,}5 \times 0{,}45 = 0{,}225$. Effectif : $0{,}225 \times 400 = 90$. Autrement dit, 45 % des sportifs comme 45 % de tous. « 120 » est l'effectif réel : justement, $S$ et $D$ ne sont pas indépendants. « 100 » prend la moitié des sportifs, en utilisant $P(S) = 0{,}5$ au lieu de $P(D) = 0{,}45$. « 180 » est le nombre total de lycéens qui dorment 8 h ou plus.")
Q("p3-03", 3, "ale", "Une maladie touche 2 % d'une population. Un test est positif chez 90 % des malades et chez 5 % des personnes non malades. Quelle est la probabilité qu'une personne prise au hasard ait un test positif ?",
  "0,067", ["0,95", "0,018", "0,049"],
  r"Arbre : malade et positif, $0{,}02 \times 0{,}9 = 0{,}018$ ; non malade et positif, $0{,}98 \times 0{,}05 = 0{,}049$. On additionne : $0{,}018 + 0{,}049 = 0{,}067$. « 0,95 » additionne 0,9 et 0,05, qui sont des probabilités conditionnelles. « 0,018 » oublie les faux positifs. « 0,049 » ne garde que les faux positifs.")
Q("p3-04", 3, "ale", "Même situation : la maladie touche 2 % de la population ; le test est positif chez 90 % des malades et chez 5 % des non-malades (donc 6,7 % de tests positifs). Le test d'une personne est positif. Quelle est la probabilité qu'elle soit malade ?",
  r"$\frac{18}{67}$", ["0,9", "0,018", r"$\frac{49}{67}$"],
  r"$P_T(M) = \frac{P(M \cap T)}{P(T)} = \frac{0{,}018}{0{,}067} = \frac{18}{67}$, environ 0,27 seulement : la maladie est rare, donc beaucoup de tests positifs sont des faux positifs. « 0,9 » est $P_M(T)$ : le conditionnement est dans l'autre sens. « 0,018 » est $P(M \cap T)$, sans diviser par $P(T)$. « $\frac{49}{67}$ » est la probabilité de ne <b>pas</b> être malade sachant que le test est positif.")

Q("l3-01", 3, "lin", "Deux applications de VTC. Application A : 4 € de prise en charge, puis 1,50 € par km. Application B : 1 € de prise en charge, puis 2 € par km. À partir de combien de kilomètres entiers le trajet est-il strictement moins cher avec A ?",
  "7 km", ["6 km", "2 km", "jamais"],
  r"A coûte $4 + 1{,}5x$, B coûte $1 + 2x$. A est moins chère si $4 + 1{,}5x < 1 + 2x$, soit $3 < 0{,}5x$, donc $x > 6$ : à partir de 7 km. « 6 km » donne l'égalité (13 € pour les deux) : pas « strictement moins cher ». « 2 km » calcule $3 \div 1{,}5$ avec le mauvais coefficient ; il faut diviser l'écart de départ (3 €) par l'écart de prix par km (0,50 €). « Jamais » oublie que A, plus chère au départ, augmente moins vite.")
Q("l3-02", 3, "lin", "Pendant une sécheresse, le niveau d'un lac baisse de 1,5 cm par jour. Le jour 0, il est à 3,2 m au-dessus d'un repère. À combien est-il le jour 20 (même modèle linéaire) ?",
  "2,9 m", ["3,17 m", "−26,8 m", "3,5 m"],
  r"En 20 jours : $20 \times 1{,}5 = 30$ cm $= 0{,}3$ m. Niveau : $3{,}2 - 0{,}3 = 2{,}9$ m. « 3,17 m » convertit 30 cm en 0,03 m (1 m = 100 cm). « −26,8 m » retire 30 m au lieu de 30 cm. « 3,5 m » ajoute au lieu de retirer : le niveau baisse.")

Q("q3-01", 3, "quad", r"On lance une balle vers le haut. Sa hauteur (en m) au bout de $t$ secondes est $h(t) = -5t^2 + 20t$, pour $t$ entre 0 et 4. Quelle est la hauteur maximale de la balle ?",
  "20 m", ["2 m", "40 m", "15 m"],
  r"$h(t) = -5t(t - 4)$ s'annule en $t = 0$ et $t = 4$. Le sommet est au milieu, en $t = 2$ : $h(2) = -20 + 40 = 20$ m. « 2 m » donne l'instant du maximum (2 s), pas la hauteur. « 40 m » oublie le terme $-5t^2$ ($20 \times 2$). « 15 m » est $h(1)$, la hauteur au bout d'une seconde, avant le sommet.")
Q("q3-02", 3, "quad", r"Un club vend des maillots au prix unitaire $p$ (en euros). Son chiffre d'affaires est modélisé par $R(p) = p(40 - p)$, pour $p$ entre 0 et 40. Pour quel prix ce chiffre d'affaires est-il maximal ?",
  "20 €", ["40 €", "400 €"],
  r"$R(p) = 0$ pour $p = 0$ et $p = 40$. La parabole est tournée vers le bas (coefficient de $p^2$ égal à $-1$) : le maximum est au milieu des racines, $p = 20$ €. « 40 € » est une racine : à ce prix, le chiffre d'affaires est nul. « 400 € » est la valeur du maximum, $R(20) = 20 \times 20$, pas le prix.")
Q("q3-03", 3, "quad", r"L'arche d'un pont est modélisée par $h(x) = -\frac{1}{8}x(x - 16)$, où $x$ (en m) va de 0 à 16 et $h(x)$ est la hauteur (en m). Quelle est la hauteur maximale de l'arche ?",
  "8 m", ["16 m", "64 m", "6 m"],
  r"Racines : 0 et 16, donc sommet au milieu, $x = 8$. $h(8) = -\frac{1}{8} \times 8 \times (8 - 16) = -1 \times (-8) = 8$ m. « 16 m » est la largeur de l'arche, pas sa hauteur. « 64 m » oublie le facteur $\frac{1}{8}$. « 6 m » est $h(4)$, à 4 m du pied de l'arche, avant le sommet.")

Q("x3-01", 3, "expo", "Une chaîne vidéo a 500 abonnés et ce nombre double chaque mois. Au bout de combien de mois aura-t-elle, pour la première fois, strictement plus de 10 000 abonnés ?",
  "5", ["4", "20"],
  r"Après $n$ mois : $500 \times 2^n$. On veut $500 \times 2^n > 10\,000$, soit $2^n > 20$. Or $2^4 = 16$ et $2^5 = 32$ : il faut 5 mois (16 000 abonnés). « 4 » donne $500 \times 16 = 8\,000$, pas assez. « 20 » vient d'un raisonnement linéaire (+500 par mois) : $500 \times 20 = 10\,000$.")
Q("x3-02", 3, "expo", r"La demi-vie d'un élément est de 30 ans : en 30 ans, la quantité est multipliée par $\frac{1}{2}$. Avec un modèle exponentiel, quelle part de la quantité de départ reste-t-il au bout de 15 ans, arrondie à 1 % ? (On donne $\left(\frac{1}{2}\right)^{0{,}5} = \sqrt{0{,}5} \approx 0{,}71$.)",
  "71 %", ["75 %", "25 %", "50 %"],
  r"15 ans = une demi-demi-vie : on multiplie par $\left(\frac{1}{2}\right)^{0{,}5} \approx 0{,}71$, soit environ 71 %. Contrôle : en appliquant deux fois 0,71, on retrouve $0{,}71^2 \approx 0{,}5$ au bout de 30 ans. « 75 % » raisonne de façon linéaire (la moitié de la perte de 50 %) : faux en modèle exponentiel. « 25 % » correspond à 60 ans. « 50 % » correspond à 30 ans.")
Q("x3-03", 3, "expo", "On place 1 000 € à intérêts composés au taux de 5 % par an : chaque année, le capital est multiplié par 1,05. Quel est le capital au bout de 2 ans ?",
  "1 102,50 €", ["1 100 €", "1 050 €"],
  r"$1\,000 \times 1{,}05 = 1\,050$ €, puis $1\,050 \times 1{,}05 = 1\,050 + 52{,}50 = 1\,102{,}50$ €. La 2e année, les intérêts sont calculés sur 1 050 €. « 1 100 € » applique des intérêts simples (50 € chaque année). « 1 050 € » s'arrête après 1 an.")
Q("x3-04", 3, "expo", r"Le nombre d'abeilles d'une colonie est modélisé par $u(n) = 200 \times 1{,}5^n$, où $n$ est le nombre de semaines. Quelles affirmations sont vraies ?",
  [r"$u(2) = 450$", r"la suite $u$ est croissante", "le nombre d'abeilles augmente de 50 % chaque semaine"],
  [r"$u(2) = 600$", "le nombre d'abeilles augmente de 100 chaque semaine"],
  r"$u(2) = 200 \times 1{,}5^2 = 200 \times 2{,}25 = 450$. Raison $1{,}5 > 1$ et premier terme positif : la suite est croissante, et multiplier par 1,5 revient à augmenter de 50 % chaque semaine. « $u(2) = 600$ » calcule $200 \times 1{,}5 \times 2$. « +100 par semaine » est vrai seulement la 1re semaine (de 200 à 300) ; ensuite on gagne 150, puis 225 : l'augmentation n'est pas constante.")
Q("x3-05", 3, "expo", "La population d'un village a été multipliée par 0,81 en 2 ans. Quel est le taux d'évolution annuel moyen ?",
  "−10 %", ["−9,5 %", "−19 %", "−90 %"],
  r"On cherche $c$ tel que $c^2 = 0{,}81$ : $c = 0{,}81^{\frac{1}{2}} = 0{,}9$, soit −10 % par an. Contrôle : $0{,}9 \times 0{,}9 = 0{,}81$. « −9,5 % » partage la baisse totale de 19 % en deux : les taux ne s'ajoutent pas. « −19 % » est l'évolution sur les 2 ans. « −90 % » prend le coefficient 0,9 pour le taux.")


# ---------------------------------------------------------------------------
# RÉSUMÉ : 9 fiches méthode
# ---------------------------------------------------------------------------
SECTIONS = [
    ("r-evo", "1. Pourcentages", "1. Proportions, pourcentages, évolutions", r"""
> Tout passe par le **coefficient multiplicateur** $CM$ : hausse de $t$ → $CM = 1 + t$ ; baisse de $t$ → $CM = 1 - t$.

- **Proportion** = partie ÷ total. 6 gauchers sur 40 joueurs : $\frac{6}{40} = 0{,}15 = 15\,\%$.
- **Prendre un pourcentage** : 25 % de 800 = $800 \times 0{,}25 = 200$.
- **Appliquer** : $+8\,\%$ → $\times 1{,}08$ ; $-15\,\%$ → $\times 0{,}85$ ; $\times 0{,}7$ → $-30\,\%$.
- **Taux d'évolution** = $\frac{\text{arrivée} - \text{départ}}{\text{départ}}$. De 50 € à 60 € : $\frac{10}{50} = +20\,\%$.
- **Valeur de départ** : on **divise** par le coefficient. Après $-20\,\%$, 1 200 € : $1\,200 \div 0{,}8 = 1\,500$ €.
- **Évolutions successives** : on **multiplie** les coefficients. $+10\,\%$ deux fois : $1{,}1^2 = 1{,}21$, soit $+21\,\%$.
- **Évolution réciproque** (pour revenir au départ) : coefficient $\frac{1}{CM}$. Après $+60\,\%$ : $\frac{1}{1{,}6} = 0{,}625$, soit $-37{,}5\,\%$.

| Piège | Correct |
|---|---|
| $-20\,\%$ puis $+20\,\%$ = 0 % | $0{,}8 \times 1{,}2 = 0{,}96$ : $-4\,\%$ |
| $-50\,\%$ se rattrape par $+50\,\%$ | il faut $\times 2$ : $+100\,\%$ |
| 40 % puis la moitié = 90 % | $0{,}4 \times 0{,}5 = 20\,\%$ |
"""),
    ("r-num", "2. Calcul, mesures", "2. Calcul numérique et mesures", r"""
- **Fractions** : même dénominateur pour additionner ($\frac{2}{3} + \frac{1}{6} = \frac{4}{6} + \frac{1}{6}$) ; comparer : signe de la différence.
- **Écritures d'un même nombre** : $0{,}25 = \frac{1}{4} = 25\,\% = 2{,}5 \times 10^{-1}$.
- **Puissances de 10** : $10^m \times 10^n = 10^{m+n}$ ; $\frac{10^m}{10^n} = 10^{m-n}$ ; $10^{-2} = 0{,}01$.
- **Écriture scientifique** : $a \times 10^n$ avec $1 \leq a < 10$. $0{,}000\,47 = 4{,}7 \times 10^{-4}$.
- **Ordre de grandeur** : on arrondit chaque nombre à un chiffre significatif. $49 \times 2\,050 \approx 50 \times 2\,000 = 100\,000$.
- **Conversions** : 1 h = 60 min ; 1 m³ = 1 000 L ; 1 Go = 1 000 Mo (convention de l'énoncé) ; 1 m = 100 cm.
- **Rappels de 2nde** : aire du rectangle $L \times \ell$ ; volume du pavé $L \times \ell \times h$ ; Pythagore $a^2 + b^2 = c^2$ ($c$ = hypoténuse) ; $\cos = \frac{\text{adjacent}}{\text{hypoténuse}}$.
- **Vraisemblance** : un côté de l'angle droit est plus court que l'hypoténuse ; une durée, un prix ou une hauteur ne sont pas négatifs.
"""),
    ("r-alg", "3. Calcul algébrique", "3. Calcul algébrique, équations, signes", r"""
- **Signe moins devant une parenthèse** : $-(a + b) = -a - b$ ; $-(3 - x) = x - 3$.
- **Développer** : $k(a + b) = ka + kb$ ; $(a + b)^2 = a^2 + 2ab + b^2$ ; $(a - b)(a + b) = a^2 - b^2$.
- **Factoriser** : chercher le facteur commun. $5x^2 - 15x = 5x(x - 3)$. On vérifie en redéveloppant.
- **Équation** $ax + b = cx + d$ : on regroupe les $x$ d'un côté. Puis **on teste** la solution trouvée.
- $x^2 = 49$ : deux solutions, $7$ et $-7$. $x^2 = -4$ : aucune solution.
- **Produit nul** : $AB = 0 \iff A = 0$ ou $B = 0$.
- **Inéquation** : diviser ou multiplier par un **négatif** inverse le sens. $-2x > -6 \iff x < 3$.
- **Signe d'un produit** $(x - x_1)(x - x_2)$ : négatif **entre** les racines, positif à l'extérieur. Avec un signe moins devant, c'est l'inverse.
- **Isoler une variable** : on défait les opérations dans l'ordre inverse. $A = \frac{bh}{2} \iff h = \frac{2A}{b}$.
"""),
    ("r-fon", "4. Graphiques", "4. Graphiques, fonctions et droites", r"""
- $f(a) = b$ : $b$ est **l'image** de $a$ ; $a$ est **un antécédent** de $b$. Dans un tableau : antécédents dans la ligne $x$, images dans la ligne $f(x)$.
- **Tableau de variations** : le maximum est une **valeur de $f(x)$** (ex. 9), atteinte en une valeur de $x$ (ex. 4).
- **Lecture graphique** : $f(x) = k$ → abscisses des points d'ordonnée $k$ ; $f(x) > 0$ → $x$ où la courbe est **strictement au-dessus** de l'axe des abscisses.
- **Droite** $y = mx + p$ : $m$ = coefficient directeur (pente) ; $p$ = ordonnée à l'origine (valeur de $y$ pour $x = 0$).
- **Coefficient directeur** par deux points : $m = \frac{y_B - y_A}{x_B - x_A}$ (différence des $y$ **sur** différence des $x$).
- **Point sur une droite** : on remplace $x$ dans l'équation et on compare avec $y$.
- **Intersection** de deux droites : on résout $m_1 x + p_1 = m_2 x + p_2$, puis on calcule $y$ et on contrôle avec l'autre équation.
- Avant de lire un graphique : repérer l'origine, les unités et l'échelle de chaque axe.
"""),
    ("r-sta", "5. Statistiques", "5. Statistiques : une et deux variables", r"""
- **Moyenne** = somme ÷ effectif. **Pondérée** : $\frac{\sum n_i x_i}{\sum n_i}$. Par classes : on prend le **centre** de chaque classe.
- Une valeur ajoutée : on retrouve les **sommes** (moyenne × effectif) avant et après.
- **Médiane** : série **rangée** ; valeur du milieu (ou moyenne des deux valeurs du milieu).
- **Quartiles** : au moins 25 % des valeurs sont $\leq Q_1$, au moins 75 % sont $\leq Q_3$. **Écart interquartile** $Q_3 - Q_1$ ; **étendue** max − min.
- **Diagramme circulaire** : 360° = 100 % ; 90° = 25 %.
- **Tableau croisé** : « parmi les… » indique le dénominateur (une ligne, une colonne ou le total).
- **Nuage de points** : point moyen $G(\bar{x} ; \bar{y})$, moyenne des abscisses et moyenne des ordonnées.
- **Ajustement affine** $y = mx + p$ : on remplace $x$ pour **interpoler** (dans les données) ou **extrapoler** (hors des données, avec prudence). Une droite qui passe par $G$ : $p = \bar{y} - m\bar{x}$.
"""),
    ("r-pro", "6. Probabilités", "6. Probabilités conditionnelles", r"""
- $0 \leq P(A) \leq 1$ ; $P(\overline{A}) = 1 - P(A)$ ; issues équiprobables : $P(A) = \frac{\text{issues favorables}}{\text{issues possibles}}$.
- **Trois probabilités à ne pas confondre** (tableau croisé) : même numérateur, dénominateurs différents.

| Notation | Se lit | On divise par |
|---|---|---|
| $P(A \cap B)$ | $A$ et $B$ | l'effectif **total** |
| $P_A(B)$ | $B$ sachant $A$ | l'effectif de $A$ |
| $P_B(A)$ | $A$ sachant $B$ | l'effectif de $B$ |

- **Arbre** : on multiplie le long d'une branche, $P(A \cap B) = P(A) \times P_A(B)$ ; on additionne les chemins qui mènent au même résultat.
- **Indépendance** : $P_A(B) = P(B)$, ce qui revient à $P(A \cap B) = P(A) \times P(B)$.
- **Épreuves répétées indépendantes** (pile ou face, lancers) : arbre à $n \leq 4$ niveaux ; « au moins une fois » = $1 - P(\text{jamais})$.
- **Faux positifs** : si la maladie est rare, $P_T(M)$ peut être petit même quand $P_M(T)$ est grand.
"""),
    ("r-lin", "7. Linéaire, quadratique", "7. Modèles linéaires et quadratiques", r"""
> **Linéaire** : on **ajoute** toujours la même quantité. **Exponentiel** (fiche 8) : on **multiplie** toujours par le même nombre.

- **Suite arithmétique** de raison $r$ : $u(n + 1) = u(n) + r$ ; $u(n) = u(0) + n \times r$. Croissante si $r > 0$, décroissante si $r < 0$.
- Raison à partir de deux termes : $r = \frac{u(6) - u(2)}{6 - 2}$ (augmentation ÷ nombre d'étapes).
- **Fonction affine** $f(x) = mx + p$ : quand $x$ augmente de 1, $f(x)$ augmente de $m$ (taux d'accroissement constant).
- **Problème de seuil** : on résout une inéquation, puis on prend le **premier entier** qui convient (attention à « strictement »).
- **Parabole** $y = ax^2 + bx + c$ : tournée vers le haut si $a > 0$, vers le bas si $a < 0$.
- **Forme factorisée** $a(x - x_1)(x - x_2)$ : racines $x_1$ et $x_2$ ; axe de symétrie $x = \frac{x_1 + x_2}{2}$ ; sommet sur l'axe.
- **Sans formule** : l'axe de symétrie s'obtient aussi en résolvant $f(x) = c$ (deux points à la même hauteur).
- **Signe** de $a(x - x_1)(x - x_2)$ : signe de $a$ à l'extérieur des racines, signe contraire entre elles.
"""),
    ("r-exp", "8. Exponentiel", "8. Modèles exponentiels", r"""
- **Suite géométrique** de raison $q > 0$ : $v(n + 1) = q \times v(n)$ ; $v(n) = v(0) \times q^n$. Croissante si $q > 1$, décroissante si $0 < q < 1$ (premier terme positif).
- Taux constant de $t$ : raison $q = 1 + t$. $-20\,\%$ par heure : $\times 0{,}8$ chaque heure.
- **Fonction** $x \mapsto a^x$ ($a > 0$, $x \geq 0$) : mêmes règles que les puissances, $a^x \times a^y = a^{x + y}$.
- $a^{\frac{1}{n}}$ : le nombre positif dont la puissance $n$-ième vaut $a$. $8^{\frac{1}{3}} = 2$ ; $1{,}21^{\frac{1}{2}} = 1{,}1$.
- **Taux moyen** sur $n$ périodes : coefficient global $C$ → coefficient moyen $C^{\frac{1}{n}}$. $\times 1{,}21$ en 2 ans → $\times 1{,}1$ par an, soit $+10\,\%$.
- **Demi-vie** : divisé par 2 à chaque demi-vie ; 3 demi-vies → $\frac{1}{8}$ ; une demi-demi-vie → $\times \left(\frac{1}{2}\right)^{0{,}5} \approx 0{,}71$.
- **Ordres de grandeur** : $2^{10} = 1\,024 \approx 10^3$, donc $2^{20} \approx 10^6$.
- **Seuil** : on calcule les termes jusqu'à dépasser la valeur ($2^4 = 16 < 20 < 32 = 2^5$).
"""),
    ("r-jourj", "À retenir", "À retenir : la partie automatismes", r"""
> **L'épreuve n'est pas un QCM.** Pour l'épreuve anticipée de mathématiques préparée en 2026-2027, la 1re partie est une liste de **questions à réponses courtes** : il n'y a pas de propositions, tu écris toi-même le résultat. Elle est notée sur 6 points et la calculatrice est interdite pendant toute l'épreuve (note de service du 11/09/2026). Ici, les options servent à repérer tes erreurs : **cherche ta réponse avant de les lire**.

1. Sans calculatrice : cherche les **valeurs simples** (fractions usuelles, carrés, puissances de 2 et de 10).
2. Contrôle la **vraisemblance** : une probabilité hors de [0 ; 1], un prix négatif, un côté plus long que l'hypoténuse trahissent une erreur.
3. **Teste** ta réponse : remplace $x$ dans l'équation, redéveloppe une factorisation, recalcule un prix.
4. Un pourcentage ? Demande-toi « de quoi ? » : du prix de départ, du total, d'un sous-groupe.
5. Un modèle ? Demande-toi « ajoute-t-on ou multiplie-t-on à chaque étape ? ».

| Piège classique | Bonne règle |
|---|---|
| $+10\,\%$ deux fois = $+20\,\%$ | $1{,}1^2 = 1{,}21$ : $+21\,\%$ |
| $(x + 4)^2 = x^2 + 16$ | $x^2 + 8x + 16$ |
| $-2x > -6 \iff x > 3$ | on inverse le sens : $x < 3$ |
| $P(A \cap B) = P_A(B)$ | diviser par le **total** |
| $P_T(M) = P_M(T)$ | le conditionnement change le dénominateur |
| après une demi-demi-vie, il reste 75 % | modèle exponentiel : environ 71 % |
| « 12 semaines » pour dépasser 300 € | « strictement » : vérifier le seuil exact |
"""),
]


def construire() -> dict:
    sections = [{"id": i, "nav": n, "titre": t, "format": "markdown", "contenu": c.strip()} for i, n, t, c in SECTIONS]
    questions = sorted(QUESTIONS, key=lambda q: q["niveau"])  # tri stable : ordre d'écriture dans chaque niveau
    return {
        "format": "partiel-pret/pack@1",
        "titre": "1re sans spécialité maths : automatismes et modèles",
        "sous_titre": "Pour s'entraîner aux automatismes et aux modèles du programme de maths intégré à l'enseignement "
                      "scientifique : 9 fiches méthode et 116 questions corrigées sans calculatrice, chaque erreur expliquée. "
                      "Un entraînement, pas une copie de l'épreuve (qui demande des réponses courtes, sans propositions).",
        "matiere": "Maths",
        "niveau_etudes": "1re générale sans spécialité maths — épreuve anticipée",
        "niveau_scolaire": "1re",
        "etiquette": "1re sans spé · Automatismes",
        "type_source": "programme",
        "resume": {"sections": sections},
        "niveaux": ["Je reconnais", "Je comprends", "J'applique", "Je modélise"],
        "questions": questions,
        "meta": {
            "client": "",
            "date": "2026-12-23",
            "version": "1",
            "document_source": "programme de mathématiques intégré à l'enseignement scientifique en classe de première "
                               "générale (arrêté du 26/02/2026, BO n° 14 du 02/04/2026, appliqué à la rentrée 2026) "
                               "et automatismes du programme de 2nde (même BO) ; épreuve anticipée : note de service "
                               "du 11/09/2026 (BO spécial n° 4 du 17/09/2026)",
            "licence": "Usage personnel et familial. Reproduction et revente interdites.",
        },
    }


if __name__ == "__main__":
    pack = construire()
    ids = [q["id"] for q in QUESTIONS]
    assert len(ids) == len(set(ids)), "identifiants en double"
    (ICI / "pack.json").write_text(json.dumps(pack, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"pack.json : {len(QUESTIONS)} questions, par niveau {dict(sorted(Counter(q['niveau'] for q in QUESTIONS).items()))}, "
          f"trèfles {sum(q['multi'] for q in QUESTIONS)}, thèmes {dict(Counter(q['groupe'] for q in QUESTIONS))}")
