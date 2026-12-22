"""Construit pack.json pour « Automatismes de Première — 120 questions sans calculatrice ».

Contenu 100 % original (aucun manuel, aucune annale, aucun sujet zéro, aucun site recopié).
Périmètre : partie « Automatismes » du programme de spécialité mathématiques de 1re générale
(BO n° 14 du 02/04/2026, en vigueur à la rentrée 2026), à laquelle le programme ajoute les automatismes
de 2nde (même BO), plus quelques réflexes sur les notions nouvelles de 1re (le programme précise que
« les nouvelles notions du programme peuvent donner lieu également à un travail d'automatisation »).
Référence lue dans l'annexe PDF officielle (education.gouv.fr) le 22/12/2026 ; voir RESUME.md.
Épreuve visée : épreuve anticipée de juin 2027 (note de service du 11/09/2026, BO spécial n° 4 du 17/09/2026) :
1re partie = questions à réponses courtes, plus de QCM (relu via l'académie de Toulouse le 22/12/2026,
le BO lui-même refuse les robots). Les 32 « notions de 1re à automatiser » dépassent la liste d'automatismes.

Usage : python construire_pack.py   (écrit pack.json à côté)
La bonne réponse est écrite en premier, puis les options sont mélangées de façon reproductible.
"""
from __future__ import annotations

import json
import random
from pathlib import Path

ICI = Path(__file__).resolve().parent

BO = "BO n° 14 du 02/04/2026"
P1 = f"{BO}, programme de 1re spécialité"
P2 = f"{BO}, programme de 2nde (à entretenir en 1re)"
NOUV = "notion de 1re à automatiser"
# Intitulés repris tels quels des rubriques des programmes officiels (annexes lues le 22/12/2026).
SRC = {
    "evo": f"{P1}, Automatismes : évolutions et variations",
    "evo2": f"{P2}, Automatismes : proportions et pourcentages ; évolutions et variations",
    "num": f"{P2}, Automatismes : calcul numérique et algébrique",
    "lit": f"{P1}, Automatismes : calcul numérique et algébrique",
    "lit2": f"{P2}, Automatismes : calcul numérique et algébrique (équations, inéquations, isoler une variable)",
    "fon": f"{P1}, Automatismes : fonctions et représentations",
    "fon2": f"{P2}, Automatismes : fonctions et représentations",
    "sta": f"{P1}, Automatismes : statistiques",
    "sta2": f"{P2}, Automatismes : statistiques",
    "pro": f"{P1}, Automatismes : probabilités",
    "pro2": f"{P2}, Automatismes : probabilités",
    "geo": f"{P2}, Automatismes : géométrie",
    "suite": f"{P1}, Algèbre : suites numériques, modèles discrets ({NOUV})",
    "deg2": f"{P1}, Algèbre : équations, fonctions polynômes du second degré ({NOUV})",
    "der": f"{P1}, Analyse : dérivation ({NOUV})",
    "exp": f"{P1}, Analyse : fonction exponentielle ({NOUV})",
    "trig": f"{P1}, Analyse : trigonométrie ({NOUV})",
    "ps": f"{P1}, Géométrie : calcul vectoriel et produit scalaire ({NOUV})",
    "indep": f"{P1}, Probabilités et statistiques : probabilités conditionnelles et indépendance ({NOUV})",
    "va": f"{P1}, Probabilités et statistiques : variables aléatoires réelles ({NOUV})",
}

QUESTIONS: list[dict] = []
INSECABLE = "\u00a0"


def typo(texte: str) -> str:
    """Espaces insécables du français (« », %, ?, :, ;) hors des formules $…$ : pas de « % » seul en début de ligne."""
    morceaux = texte.split("$")
    for i in range(0, len(morceaux), 2):
        m = morceaux[i]
        for a, b in ((" %", INSECABLE + "%"), ("« ", "«" + INSECABLE), (" »", INSECABLE + "»"),
                     (" ?", INSECABLE + "?"), (" :", INSECABLE + ":"), (" €", INSECABLE + "€")):
            m = m.replace(a, b)
        morceaux[i] = m
    return "$".join(morceaux)


def Q(id_, niveau, src, enonce, bonnes, fausses, explication):
    """bonnes : texte (choix unique) ou liste de textes (trèfle ☘, plusieurs bonnes réponses)."""
    multi = isinstance(bonnes, list)
    bonnes = bonnes if multi else [bonnes]
    # Dans les options, les fractions s'affichent en grand (\dfrac) pour rester lisibles.
    bonnes = [b.replace(r"\frac", r"\dfrac") for b in bonnes]
    fausses = [f.replace(r"\frac", r"\dfrac") for f in fausses]
    bonnes = [typo(b) for b in bonnes]
    fausses = [typo(f) for f in fausses]
    enonce, explication = typo(enonce), typo(explication)
    options = bonnes + fausses
    rnd = random.Random(id_)
    rnd.shuffle(options)
    QUESTIONS.append({
        "id": id_, "niveau": niveau, "multi": multi, "enonce": enonce, "options": options,
        "reponses": bonnes, "explication": explication, "source": SRC[src],
    })


# Tableaux croisés réutilisés (HTML léger permis par le moteur).
TAB_ELEVES = ("<table><tr><th></th><th>Demi-pensionnaire (D)</th><th>Externe</th><th>Total</th></tr>"
              "<tr><th>Fille (F)</th><td>60</td><td>40</td><td>100</td></tr>"
              "<tr><th>Garçon</th><td>75</td><td>25</td><td>100</td></tr>"
              "<tr><th>Total</th><td>135</td><td>65</td><td>200</td></tr></table>")
TAB_CLUB = ("<table><tr><th></th><th>Compétition (C)</th><th>Loisir</th><th>Total</th></tr>"
            "<tr><th>Fille (F)</th><td>20</td><td>60</td><td>80</td></tr>"
            "<tr><th>Garçon</th><td>30</td><td>90</td><td>120</td></tr>"
            "<tr><th>Total</th><td>50</td><td>150</td><td>200</td></tr></table>")
TAB_CLASSES = ("<table><tr><th>Temps (min)</th><td>[0 ; 10[</td><td>[10 ; 20[</td></tr>"
               "<tr><th>Effectif</th><td>4</td><td>6</td></tr></table>")

# ---------------------------------------------------------------------------
# NIVEAU 0 — Je reconnais (30)
# ---------------------------------------------------------------------------
Q("v0-01", 0, "evo2", "Augmenter une quantité de 5 %, c'est la multiplier par :",
  "1,05", ["0,05", "1,5", "5"],
  r"Hausse de 5 % : on garde 100 % et on ajoute 5 %, soit $1 + \frac{5}{100} = 1{,}05$. « 0,05 » donne seulement la hausse ; « 1,5 » correspond à +50 %. « 5 » prend le pourcentage pour le coefficient.")
Q("v0-02", 0, "evo2", "Diminuer une quantité de 20 %, c'est la multiplier par :",
  "0,8", ["1,2", "0,2", "0,98"],
  r"Baisse de 20 % : il reste 80 %, soit $1 - \frac{20}{100} = 0{,}8$. « 0,2 » est la part retirée ; « 0,98 » correspond à −2 %. « 1,2 » correspond à une hausse de 20 %.")
Q("v0-03", 0, "evo2", "Une quantité est multipliée par 1,3. Elle :",
  "augmente de 30 %", ["augmente de 13 %", "augmente de 3 %", "baisse de 30 %"],
  r"$1{,}3 = 1 + 0{,}3 = 1 + \frac{30}{100}$ : c'est une hausse de 30 %. Lire « 13 % » dans 1,3 est l'erreur classique ; +3 % s'écrirait $\times 1{,}03$.")
Q("v0-04", 0, "evo2", "Combien font 15 % de 200 ?",
  "30", ["15", "20", "185"],
  r"$200 \times \frac{15}{100} = 2 \times 15 = 30$. Astuce : 10 % de 200 = 20 et 5 % = 10. « 185 » retire 15 au lieu de prendre 15 %. « 15 » recopie le pourcentage ; « 20 » n'est que 10 %.")

Q("n0-01", 0, "num", r"Quelle est l'écriture décimale de $\frac{3}{8}$ ?",
  "0,375", ["0,38", "3,8", "2,67"],
  r"$\frac{1}{8} = 0{,}125$, donc $\frac{3}{8} = 3 \times 0{,}125 = 0{,}375$. « 3,8 » colle le numérateur et le dénominateur ; « 2,67 » vient de $8 \div 3$.")
Q("n0-02", 0, "num", r"$2^{3} \times 2^{4}$ est égal à :",
  r"$2^{7}$", [r"$2^{12}$", r"$4^{7}$", r"$4^{12}$"],
  r"Même base : on <b>ajoute</b> les exposants, $2^{3+4} = 2^7 = 128$. « $2^{12}$ » multiplie les exposants ; « $4^{7}$ » multiplie aussi les bases, ce qui est faux. « $4^{12}$ » multiplie les bases et les exposants.")
Q("n0-03", 0, "num", "Quelle fraction est égale à 0,4 ?",
  r"$\frac{2}{5}$", [r"$\frac{1}{4}$", r"$\frac{4}{100}$", r"$\frac{5}{2}$"],
  r"$0{,}4 = \frac{4}{10} = \frac{2}{5}$. « $\frac{4}{100}$ » vaut 0,04 (mauvais rang) ; « $\frac{1}{4}$ » vaut 0,25 ; « $\frac{5}{2}$ » est l'inverse.")
Q("n0-04", 0, "num", "Convertis 1,5 h en minutes.",
  "90 min", ["150 min", "110 min", "65 min"],
  r"1 h = 60 min, donc $1{,}5 \times 60 = 90$ min. « 150 » fait comme si 1 h valait 100 min ; « 110 » lit 1,5 h comme 1 h 50 ; « 65 » lit 1 h 5 min.")

Q("l0-01", 0, "lit", r"Développe $2(x - 3)$.",
  r"$2x - 6$", [r"$2x - 3$", r"$2x + 6$", r"$x - 6$"],
  r"Le 2 multiplie chaque terme : $2 \times x - 2 \times 3 = 2x - 6$. « $2x - 3$ » oublie de multiplier le 3 ; « $2x + 6$ » se trompe de signe.")
Q("l0-02", 0, "lit", r"Une forme factorisée de $x^2 + 5x$ est :",
  r"$x(x + 5)$", [r"$5x(x + 1)$", r"$x(1 + 5x)$", r"$(x + 5)^2$"],
  r"Le facteur commun est $x$ : $x^2 + 5x = x \times x + x \times 5 = x(x + 5)$. Vérifie toujours en redéveloppant : $5x(x + 1) = 5x^2 + 5x$, ce n'est pas la même expression.")
Q("l0-03", 0, "lit", r"Quelles sont les solutions de $(x - 2)(x + 7) = 0$ ?",
  r"$2$ et $-7$", [r"$-2$ et $7$", r"$2$ seulement", r"$-2$ et $-7$"],
  r"Produit nul : $x - 2 = 0$ ou $x + 7 = 0$, donc $x = 2$ ou $x = -7$. « $-2$ et $7$ » recopie les nombres des parenthèses sans changer leur signe.")
Q("l0-04", 0, "lit2", r"Quelle est la solution de $5x - 3 = 12$ ?",
  r"$x = 3$", [r"$x = \frac{9}{5}$", r"$x = 15$", r"$x = \frac{12}{5}$"],
  r"$5x = 12 + 3 = 15$, puis $x = 15 \div 5 = 3$. « $\frac{9}{5}$ » retire 3 au lieu de l'ajouter ; « 15 » oublie de diviser par 5.")

Q("f0-01", 0, "fon2", r"On a $f(x) = x^2 - 4x$. Que vaut $f(3)$ ?",
  r"$-3$", [r"$21$", r"$-6$", r"$3$"],
  r"$f(3) = 3^2 - 4 \times 3 = 9 - 12 = -3$. « 21 » ajoute 12 au lieu de le retirer ; « $-6$ » calcule $3^2$ comme $3 \times 2$. « 3 » se trompe de signe : $9 - 12$ est négatif.")
Q("f0-02", 0, "fon", r"Quel est le coefficient directeur de la droite d'équation $y = -2x + 5$ ?",
  r"$-2$", [r"$5$", r"$2$", r"$\frac{5}{2}$"],
  r"Dans $y = mx + p$, le coefficient directeur est $m$, le nombre devant $x$ : ici $-2$. « 5 » est l'ordonnée à l'origine $p$. « 2 » perd le signe moins ; « $\frac{5}{2}$ » est l'abscisse du point où la droite coupe l'axe des abscisses.")
Q("f0-03", 0, "fon2", r"Lequel de ces points est sur la droite d'équation $y = 3x - 1$ ?",
  "(2 ; 5)", ["(5 ; 2)", "(0 ; 1)", "(1 ; 3)"],
  r"Pour $x = 2$ : $3 \times 2 - 1 = 5$, donc (2 ; 5) convient. (5 ; 2) inverse abscisse et ordonnée ; pour (0 ; 1), on aurait $y = -1$. Pour (1 ; 3), on aurait $y = 2$.")
Q("f0-04", 0, "fon", r"Quelle est l'ordonnée à l'origine de la droite $y = 4x - 7$ ?",
  r"$-7$", [r"$4$", r"$7$", r"$\frac{7}{4}$"],
  r"C'est la valeur de $y$ pour $x = 0$ : $4 \times 0 - 7 = -7$. « 4 » est le coefficient directeur ; « $\frac{7}{4}$ » est l'abscisse du point où la droite coupe l'axe des abscisses.")

Q("s0-01", 0, "sta2", "Quelle est la moyenne de 12 ; 15 ; 9 ; 14 ?",
  "12,5", ["13", "50", "12"],
  r"$\frac{12 + 15 + 9 + 14}{4} = \frac{50}{4} = 12{,}5$. « 50 » oublie de diviser ; « 13 » est la médiane (moyenne de 12 et 14, une fois la série rangée).")
Q("s0-02", 0, "sta2", "Quelle est la médiane de la série 7 ; 2 ; 9 ; 4 ; 5 ?",
  "5", ["9", "5,4", "7"],
  "On range d'abord : 2 ; 4 ; 5 ; 7 ; 9. La médiane est la valeur du milieu : 5. « 9 » prend le milieu sans ranger ; « 5,4 » est la moyenne ; « 7 » est l'étendue (9 − 2).")
Q("s0-03", 0, "evo2", "Dans une classe de 30 élèves, 12 font du sport en club. Quelle proportion cela représente-t-il ?",
  "40 %", ["12 %", "18 %", "2,5 %"],
  r"Proportion = partie ÷ tout = $\frac{12}{30} = \frac{2}{5} = 0{,}4 = 40\,\%$. « 12 % » prend l'effectif pour un pourcentage ; « 2,5 % » vient de $30 \div 12$.")

Q("p0-01", 0, "pro2", r"Un événement $A$ a pour probabilité $P(A) = 0{,}35$. Que vaut $P(\overline{A})$ ?",
  "0,65", ["0,35", "−0,35", "1,35"],
  r"Événement contraire : $P(\overline{A}) = 1 - P(A) = 1 - 0{,}35 = 0{,}65$. Une probabilité est toujours entre 0 et 1, ce qui élimine −0,35 et 1,35.")
Q("p0-02", 0, "pro2", "Une urne contient 3 boules rouges, 5 bleues et 2 vertes. On tire une boule au hasard. Probabilité qu'elle soit bleue ?",
  r"$\frac{1}{2}$", [r"$\frac{1}{3}$", r"$\frac{3}{10}$", r"$\frac{1}{5}$"],
  r"5 boules bleues sur 10 : $\frac{5}{10} = \frac{1}{2}$. « $\frac{1}{3}$ » compte les couleurs, pas les boules (elles ne sont pas équiprobables) ; $\frac{3}{10}$ et $\frac{1}{5}$ sont les probabilités de rouge et de vert.")
Q("p0-03", 0, "pro2", "Lesquels de ces nombres peuvent être une probabilité ?",
  ["0", "0,999", "1"], ["1,2", "−0,1", "120 %"],
  "Une probabilité est un nombre entre 0 et 1, bornes comprises : 0 (événement impossible), 1 (événement certain) et 0,999 conviennent. 1,2 = 120 % est trop grand ; −0,1 est négatif.")

Q("g0-01", 0, "geo", "Un triangle rectangle a des côtés de l'angle droit de 5 cm et 12 cm. Son hypoténuse mesure :",
  "13 cm", ["17 cm", "7 cm", "169 cm"],
  r"Pythagore : $5^2 + 12^2 = 25 + 144 = 169 = 13^2$. « 17 » ajoute les longueurs ; « 169 » oublie la racine carrée.")

Q("u0-01", 0, "suite", r"Une suite arithmétique a pour premier terme $u_0 = 4$ et pour raison 3. Que vaut $u_3$ ?",
  "13", ["12", "108", "16"],
  r"On ajoute 3 à chaque rang : $u_3 = u_0 + 3 \times 3 = 4 + 9 = 13$. « 108 » multiplie par 3 (suite géométrique) ; « 16 » est $u_4$. « 12 » multiplie $u_0$ par la raison au lieu d'ajouter 3 fois la raison.")
Q("u0-02", 0, "suite", r"Une suite géométrique a pour premier terme $v_0 = 5$ et pour raison 2. Que vaut $v_3$ ?",
  "40", ["11", "30", "80"],
  r"On multiplie par 2 à chaque rang : $v_3 = 5 \times 2^3 = 5 \times 8 = 40$. « 11 » ajoute 2 (suite arithmétique) ; « 30 » calcule $5 \times 2 \times 3$ ; « 80 » est $v_4$.")
Q("d0-01", 0, "deg2", r"Que vaut le discriminant $\Delta$ de $x^2 + 3x - 4$ ?",
  "25", ["−7", "13", "5"],
  r"$\Delta = b^2 - 4ac = 3^2 - 4 \times 1 \times (-4) = 9 + 16 = 25$. « −7 » oublie le signe moins de $c$ ; « 13 » oublie le facteur 4 ; « 5 » est $\sqrt{\Delta}$.")
Q("r0-01", 0, "der", r"Quelle est la dérivée de $f(x) = x^3$ ?",
  r"$3x^2$", [r"$x^2$", r"$3x$", r"$3x^3$"],
  r"$(x^n)' = n x^{n-1}$ : $(x^3)' = 3x^2$. On descend l'exposant devant <b>et</b> on le diminue de 1.")
Q("r0-02", 0, "der", r"Quelle est la dérivée de $f(x) = 5x - 2$ ?",
  r"$5$", [r"$5x$", r"$-2$", r"$3$"],
  r"$(5x)' = 5$ et la dérivée d'une constante est 0 : $f'(x) = 5$. Une fonction affine a pour dérivée son coefficient directeur. « $5x$ » recopie le terme sans le dériver ; « $-2$ » garde la constante, dont la dérivée est 0 ; « 3 » calcule $5 - 2$.")
Q("x0-01", 0, "exp", r"$e^{3} \times e^{4}$ est égal à :",
  r"$e^{7}$", [r"$e^{12}$", r"$2e^{7}$", r"$e^{-1}$"],
  r"$e^{a} \times e^{b} = e^{a + b}$, donc $e^{3} \times e^{4} = e^{7}$. Même règle que pour les puissances : on ajoute les exposants, on ne les multiplie pas. « $2e^{7}$ » ajoute un facteur 2 sans raison ; « $e^{-1}$ » soustrait les exposants.")
Q("t0-01", 0, "trig", r"Que vaut $\cos(\pi)$ ?",
  r"$-1$", [r"$1$", r"$0$", r"$\frac{1}{2}$"],
  r"Le réel $\pi$ correspond au point $(-1 ; 0)$ du cercle trigonométrique (demi-tour). Son abscisse est $\cos(\pi) = -1$ et son ordonnée $\sin(\pi) = 0$. « 1 » est $\cos 0$ ; « 0 » est $\sin \pi$ ; « $\frac{1}{2}$ » est $\cos\frac{\pi}{3}$.")

# ---------------------------------------------------------------------------
# NIVEAU 1 — Je comprends (30)
# ---------------------------------------------------------------------------
Q("v1-01", 1, "evo", "Un prix passe de 80 € à 92 €. Quel est le taux d'évolution ?",
  "+15 %", ["+12 %", "+1,15 %", "−15 %"],
  r"Taux = $\frac{\text{arrivée} - \text{départ}}{\text{départ}} = \frac{92 - 80}{80} = \frac{12}{80} = 0{,}15$, soit +15 %. « +12 % » donne l'écart en euros, pas en pourcentage ; « +1,15 % » confond le coefficient 1,15 avec le taux.")
Q("v1-02", 1, "evo", "Après une hausse de 25 %, un article coûte 50 €. Quel était son prix avant la hausse ?",
  "40 €", ["37,5 €", "62,5 €", "25 €"],
  r"Prix initial $\times 1{,}25 = 50$, donc prix initial $= 50 \div 1{,}25 = 40$ €. « 37,5 € » applique une baisse de 25 % à 50 € : un pourcentage se calcule sur la valeur de départ, pas sur celle d'arrivée.")
Q("v1-03", 1, "evo2", "Quelles opérations traduisent « baisser de 4 % » ?",
  ["multiplier par 0,96", r"multiplier par $1 - \frac{4}{100}$", r"multiplier par $\frac{96}{100}$"],
  ["multiplier par 0,04", "multiplier par 0,6"],
  r"Il reste 96 % : coefficient $1 - \frac{4}{100} = \frac{96}{100} = 0{,}96$. « 0,04 » ne garde que la baisse ; « 0,6 » correspond à −40 %.")
Q("v1-04", 1, "evo", "Une population augmente de 10 %, puis encore de 10 %. Au total, elle a augmenté de :",
  "21 %", ["20 %", "11 %", "100 %"],
  r"On multiplie les coefficients : $1{,}1 \times 1{,}1 = 1{,}21$, soit +21 %. La 2e hausse s'applique à une quantité déjà augmentée : les taux ne s'ajoutent pas.")

Q("n1-01", 1, "num", r"Quelle comparaison est vraie ?",
  r"$\frac{5}{7} > \frac{7}{10}$", [r"$\frac{5}{7} < \frac{7}{10}$", r"$\frac{5}{7} = \frac{7}{10}$"],
  r"Même dénominateur 70 : $\frac{5}{7} = \frac{50}{70}$ et $\frac{7}{10} = \frac{49}{70}$, donc $\frac{5}{7} > \frac{7}{10}$. Comparer seulement les numérateurs (5 < 7) est faux quand les dénominateurs diffèrent.")
Q("n1-02", 1, "num", r"Que vaut $\frac{2}{3} + \frac{1}{6}$ ?",
  r"$\frac{5}{6}$", [r"$\frac{3}{9}$", r"$\frac{2}{18}$", r"$\frac{3}{6}$"],
  r"Dénominateur commun 6 : $\frac{4}{6} + \frac{1}{6} = \frac{5}{6}$. « $\frac{3}{9}$ » ajoute les numérateurs et les dénominateurs ; « $\frac{2}{18}$ » multiplie les fractions.")
Q("n1-03", 1, "num", r"$\frac{10^{5} \times 10^{-2}}{10^{4}}$ est égal à :",
  r"$10^{-1}$", [r"$10^{7}$", r"$10^{-14}$", r"$10^{1}$"],
  r"Numérateur : $10^{5 + (-2)} = 10^{3}$ ; puis $\frac{10^3}{10^4} = 10^{3 - 4} = 10^{-1}$. « $10^{-14}$ » multiplie les exposants au lieu de les ajouter.")
Q("n1-04", 1, "num", "Quelles écritures sont égales à 0,125 ?",
  [r"$\frac{1}{8}$", "12,5 %", r"$125 \times 10^{-3}$"], [r"$\frac{1}{125}$", "125 %"],
  r"$0{,}125 = \frac{125}{1000} = \frac{1}{8} = 12{,}5\,\% = 125 \times 10^{-3}$. « $\frac{1}{125}$ » vaut 0,008 ; « 125 % » vaut 1,25.")

Q("l1-01", 1, "num", r"Quelles expressions sont égales à $(x - 2)^2$ ?",
  [r"$x^2 - 4x + 4$", r"$(2 - x)^2$", r"$(x - 2)(x - 2)$"], [r"$x^2 - 4$", r"$x^2 + 4$"],
  r"$(a - b)^2 = a^2 - 2ab + b^2$ : $(x - 2)^2 = x^2 - 4x + 4$. Et $(2 - x)^2 = (x - 2)^2$ car un nombre et son opposé ont le même carré. « $x^2 - 4$ » oublie le double produit $-4x$.")
Q("l1-02", 1, "num", r"Une forme factorisée de $x^2 - 25$ est :",
  r"$(x - 5)(x + 5)$", [r"$(x - 5)^2$", r"$(x - 25)(x + 25)$", r"$(x + 5)^2$"],
  r"Identité $a^2 - b^2 = (a - b)(a + b)$ avec $b = 5$ (car $25 = 5^2$). « $(x - 5)^2$ » redonne $x^2 - 10x + 25$ ; « $(x - 25)(x + 25)$ » oublie que 25 est déjà un carré.")
Q("l1-03", 1, "lit2", r"Quelles sont les solutions de $x^2 = 49$ ?",
  r"$-7$ et $7$", [r"$7$ seulement", r"$24{,}5$", r"$-7$ seulement"],
  r"$7^2 = 49$ et $(-7)^2 = 49$ : deux solutions. Oublier $-7$ est l'erreur la plus fréquente ; « 24,5 » divise 49 par 2 au lieu de prendre la racine.")
Q("l1-04", 1, "lit", r"Pour quelles valeurs de $x$ a-t-on $3x - 6 \geq 0$ ?",
  r"$x \geq 2$", [r"$x \leq 2$", r"$x \geq -2$", r"$x \geq 6$"],
  r"$3x - 6 \geq 0 \iff 3x \geq 6 \iff x \geq 2$ (on divise par 3, positif : le sens ne change pas). Une fonction affine de coefficient positif est négative avant sa racine, positive après. « $x \geq -2$ » se trompe de signe en passant le 6 ; « $x \geq 6$ » oublie de diviser par 3 ; « $x \leq 2$ » inverse le sens sans raison.")
Q("l1-05", 1, "lit2", r"Le volume d'un cylindre est $V = \pi r^2 h$. On isole $h$ :",
  r"$h = \frac{V}{\pi r^2}$", [r"$h = V \pi r^2$", r"$h = V - \pi r^2$", r"$h = \frac{\pi r^2}{V}$"],
  r"$h$ est multiplié par $\pi r^2$ ; pour l'isoler, on divise les deux membres par $\pi r^2$. « $V - \pi r^2$ » soustrait au lieu de diviser ; « $\frac{\pi r^2}{V}$ » renverse la fraction.")

Q("f1-01", 1, "fon", "Quel est le coefficient directeur de la droite qui passe par A(1 ; 3) et B(4 ; 12) ?",
  "3", [r"$\frac{1}{3}$", "9", "5"],
  r"$m = \frac{y_B - y_A}{x_B - x_A} = \frac{12 - 3}{4 - 1} = \frac{9}{3} = 3$. « $\frac{1}{3}$ » divise les écarts dans le mauvais ordre ($x$ en haut) ; « 9 » oublie de diviser par l'écart des abscisses.")
Q("f1-02", 1, "fon", r"Quelle est l'équation réduite de la droite de coefficient directeur 2 qui passe par le point (0 ; −1) ?",
  r"$y = 2x - 1$", [r"$y = -x + 2$", r"$y = 2x + 1$", r"$y = x - 2$"],
  r"$y = mx + p$ avec $m = 2$, et $p = -1$ car la droite passe par (0 ; −1). « $y = -x + 2$ » échange $m$ et $p$. « $y = 2x + 1$ » se trompe de signe pour $p$ ; « $y = x - 2$ » place le 2 en ordonnée à l'origine.")
Q("f1-03", 1, "fon",
  r"$f$ est définie sur $[-3 ; 5]$, croissante sur $[-3 ; 1]$ puis décroissante sur $[1 ; 5]$, avec $f(-3) = -2$, $f(1) = 4$ et $f(5) = 0$. Le maximum de $f$ est :",
  r"$4$, atteint en $x = 1$", [r"$1$, atteint en $x = 4$", r"$0$, atteint en $x = 5$", r"$-2$, atteint en $x = -3$"],
  r"$f$ monte jusqu'à $x = 1$ puis descend : son maximum est $f(1) = 4$. « 1, atteint en 4 » inverse la valeur et l'abscisse ; $-2$ est le minimum.")
Q("f1-04", 1, "fon", r"On a $f(x) = x^2$. Quelles sont les solutions de $f(x) < 4$ ?",
  r"$]-2 ; 2[$", [r"$]-\infty ; 2[$", r"$]2 ; +\infty[$", r"$]-4 ; 4[$"],
  r"Sur la parabole $y = x^2$, les points sous la droite $y = 4$ ont une abscisse entre $-2$ et $2$ (bornes exclues car l'inégalité est stricte). « $]-\infty ; 2[$ » oublie que $(-3)^2 = 9 > 4$.")

Q("s1-01", 1, "sta", "Série rangée : 2 ; 4 ; 4 ; 5 ; 7 ; 8 ; 10 ; 12. Quelle est la médiane ?",
  "6", ["5", "7", "6,5"],
  r"8 valeurs (nombre pair) : la médiane est la moyenne des 4e et 5e valeurs, $\frac{5 + 7}{2} = 6$. « 5 » et « 7 » ne prennent qu'une des deux valeurs du milieu ; « 6,5 » est la moyenne ($52 \div 8$).")
Q("s1-02", 1, "sta2", "Série rangée de 10 valeurs : 2 ; 3 ; 5 ; 6 ; 8 ; 9 ; 11 ; 12 ; 15 ; 20. Quel est le premier quartile Q1 ?",
  "5", ["2,5", "3", "8,5"],
  r"Q1 est la plus petite valeur de la série telle qu'au moins 25 % des valeurs lui soient inférieures ou égales. 25 % de 10 = 2,5, donc on prend la 3e valeur : 5. « 2,5 » est le rang, pas la valeur ; « 8,5 » est la médiane.")

Q("p1-01", 1, "pro", "Le tableau donne la répartition des 200 élèves d'un niveau." + TAB_ELEVES +
  "On choisit un élève au hasard. Quelle est la probabilité que ce soit une fille demi-pensionnaire ?",
  r"$\frac{3}{10}$", [r"$\frac{3}{5}$", r"$\frac{4}{9}$", r"$\frac{1}{2}$"],
  r"C'est $P(F \cap D)$ : 60 filles demi-pensionnaires sur <b>200</b> élèves, $\frac{60}{200} = \frac{3}{10}$. « $\frac{3}{5}$ » divise par 100 filles : c'est $P_F(D)$ ; « $\frac{4}{9}$ » divise par 135 : c'est $P_D(F)$.")
Q("p1-02", 1, "pro", r"On sait que $P(A) = 0{,}4$ et $P_A(B) = 0{,}5$. Que vaut $P(A \cap B)$ ?",
  "0,2", ["0,9", "0,1", "0,8"],
  r"$P(A \cap B) = P(A) \times P_A(B) = 0{,}4 \times 0{,}5 = 0{,}2$ (on multiplie le long d'une branche de l'arbre). « 0,9 » additionne ; « 0,8 » divise $0{,}4$ par $0{,}5$. « 0,1 » soustrait.")

Q("g1-01", 1, "geo", r"ABC est rectangle en A avec AB = 4 et BC = 8. Que vaut $\cos \widehat{ABC}$ ?",
  r"$\frac{1}{2}$", [r"$2$", r"$\frac{\sqrt{3}}{2}$", r"$\frac{\sqrt{3}}{3}$"],
  r"$\cos \widehat{B} = \frac{\text{côté adjacent}}{\text{hypoténuse}} = \frac{AB}{BC} = \frac{4}{8} = \frac{1}{2}$. « 2 » renverse le quotient (un cosinus ne dépasse jamais 1) ; « $\frac{\sqrt{3}}{2}$ » est le sinus de $\widehat{B}$ ($AC = \sqrt{48} = 4\sqrt{3}$). « $\frac{\sqrt{3}}{3}$ » est $\frac{AB}{AC}$ : un quotient de deux côtés de l'angle droit, pas un cosinus.")

Q("u1-01", 1, "suite", r"La suite définie par $u_n = 7 - 2n$ est arithmétique. Quelle est sa raison ?",
  r"$-2$", [r"$7$", r"$2$", r"$5$"],
  r"$u_{n+1} - u_n = (7 - 2(n + 1)) - (7 - 2n) = -2$. La raison est le coefficient de $n$, avec son signe. « 7 » est le premier terme $u_0$ ; « 5 » est $u_1$.")
Q("u1-02", 1, "suite", r"On a $u_0 = 2$ et $u_{n+1} = 3u_n - 1$. Que vaut $u_2$ ?",
  "14", ["5", "15", "12"],
  r"$u_1 = 3 \times 2 - 1 = 5$, puis $u_2 = 3 \times 5 - 1 = 14$. « 5 » s'arrête à $u_1$ ; « 15 » oublie le $-1$ ; « 12 » calcule $3 \times (5 - 1)$.")
Q("d1-01", 1, "deg2", r"Une forme factorisée de $x^2 - 5x + 6$ est :",
  r"$(x - 2)(x - 3)$", [r"$(x + 2)(x + 3)$", r"$(x - 1)(x - 6)$", r"$(x + 1)(x - 6)$"],
  r"On cherche deux racines de somme 5 et de produit 6 : 2 et 3. Donc $(x - 2)(x - 3)$. « $(x + 2)(x + 3)$ » donne $+5x$ ; « $(x - 1)(x - 6)$ » a bien le produit 6 mais la somme 7. « $(x + 1)(x - 6)$ » a pour produit $-6$.")
Q("d1-02", 1, "lit", r"Pour quelles valeurs de $x$ a-t-on $(x - 1)(x - 5) < 0$ ?",
  r"$1 < x < 5$", [r"$x < 1$ ou $x > 5$", r"$x < 5$", r"$x > 1$"],
  r"Un produit est négatif quand ses facteurs ont des signes contraires : $x - 1 > 0$ et $x - 5 < 0$, soit entre les racines. Un polynôme du second degré avec $a > 0$ est négatif <b>entre</b> ses racines. « $x > 1$ » et « $x < 5$ » ne regardent qu'un des deux facteurs ; « $x < 1$ ou $x > 5$ » est la zone où le produit est positif.")
Q("r1-01", 1, "der", r"Quelle est la dérivée de $f(x) = \frac{1}{x}$ (pour $x \neq 0$) ?",
  r"$-\frac{1}{x^2}$", [r"$\frac{1}{x^2}$", r"$-\frac{1}{x}$", r"$\frac{1}{2x}$"],
  r"Formule à connaître : $\left(\frac{1}{x}\right)' = -\frac{1}{x^2}$. Le signe moins est logique : la fonction inverse est décroissante sur $]0 ; +\infty[$. « $\frac{1}{x^2}$ » oublie le signe moins ; « $-\frac{1}{x}$ » change seulement le signe ; « $\frac{1}{2x}$ » confond avec la dérivée de $\sqrt{x}$, qui est $\frac{1}{2\sqrt{x}}$.")
Q("r1-02", 1, "der", r"Quelles fonctions ont pour dérivée $2x$ ?",
  [r"$x^2$", r"$x^2 + 5$", r"$x^2 - 3$"], [r"$2x^2$", r"$x^2 + 2x$"],
  r"$(x^2)' = 2x$ et une constante ajoutée a une dérivée nulle : $x^2 + 5$ et $x^2 - 3$ conviennent aussi. $(2x^2)' = 4x$ ; $(x^2 + 2x)' = 2x + 2$.")
Q("k1-01", 1, "ps", r"Dans un repère orthonormé, $\vec{u}(2 ; 3)$ et $\vec{v}(4 ; -1)$. Que vaut $\vec{u} \cdot \vec{v}$ ?",
  "5", ["11", "2", "−2"],
  r"$\vec{u} \cdot \vec{v} = xx' + yy' = 2 \times 4 + 3 \times (-1) = 8 - 3 = 5$. « 11 » oublie le signe de $-1$ ; « 2 » calcule $2 \times 3 + 4 \times (-1)$, en mélangeant les coordonnées. « −2 » ne garde que le produit $x \times y' = 2 \times (-1)$.")
Q("a1-01", 1, "va", "Une variable aléatoire X prend les valeurs −1 ; 2 ; 5 avec les probabilités 0,5 ; 0,3 ; 0,2. Que vaut E(X) ?",
  "1,1", ["2", "6", "2,1"],
  r"$E(X) = -1 \times 0{,}5 + 2 \times 0{,}3 + 5 \times 0{,}2 = -0{,}5 + 0{,}6 + 1 = 1{,}1$. « 2 » est la moyenne des trois valeurs sans tenir compte des probabilités ; « 2,1 » oublie le signe de −1. « 6 » additionne les valeurs sans les probabilités.")

# ---------------------------------------------------------------------------
# NIVEAU 2 — Je sais la règle (30)
# ---------------------------------------------------------------------------
Q("v2-01", 2, "evo", "Un prix baisse de 20 %, puis augmente de 20 %. Au total, il :",
  "baisse de 4 %", ["ne change pas", "augmente de 4 %", "baisse de 40 %"],
  r"$0{,}8 \times 1{,}2 = 0{,}96$ : le prix final vaut 96 % du prix de départ, soit −4 %. La hausse de 20 % porte sur un prix déjà baissé, plus petit : elle ne compense pas la baisse.")
Q("v2-02", 2, "evo", "Quel est le taux d'évolution réciproque d'une hausse de 25 % ?",
  "−20 %", ["−25 %", "−75 %", "+20 %"],
  r"On cherche $t$ tel que $1{,}25 \times (1 + t) = 1$ : $1 + t = \frac{1}{1{,}25} = 0{,}8$, donc $t = -20\,\%$. « −25 % » ne revient pas au départ : $1{,}25 \times 0{,}75 = 0{,}9375$.")
Q("v2-03", 2, "evo", "Un capital augmente de 2 % par an pendant 3 ans. Il est multiplié par :",
  r"$1{,}02^{3}$", [r"$1{,}06$", r"$3 \times 1{,}02$", r"$1{,}2^{3}$"],
  r"Chaque année on multiplie par 1,02 : trois fois de suite, $1{,}02 \times 1{,}02 \times 1{,}02 = 1{,}02^3$ (une suite géométrique de raison 1,02). « 1,06 » additionne les taux ; « $1{,}2^3$ » confond 2 % et 20 %.")

Q("n2-01", 2, "num", r"Que vaut $\frac{2}{3} \div \frac{4}{9}$ ?",
  r"$\frac{3}{2}$", [r"$\frac{8}{27}$", r"$\frac{27}{8}$", r"$\frac{2}{3}$"],
  r"Diviser, c'est multiplier par l'inverse : $\frac{2}{3} \times \frac{9}{4} = \frac{18}{12} = \frac{3}{2}$. « $\frac{8}{27}$ » multiplie au lieu de diviser.")
Q("n2-02", 2, "num", r"Quelle est l'écriture scientifique de $(3 \times 10^{4}) \times (5 \times 10^{-7})$ ?",
  r"$1{,}5 \times 10^{-2}$", [r"$15 \times 10^{-3}$", r"$1{,}5 \times 10^{-3}$", r"$1{,}5 \times 10^{-28}$"],
  r"$3 \times 5 = 15$ et $10^{4} \times 10^{-7} = 10^{-3}$ : $15 \times 10^{-3} = 1{,}5 \times 10^{-2}$. « $15 \times 10^{-3}$ » a la bonne valeur mais 15 n'est pas entre 1 et 10 ; « $10^{-28}$ » multiplie les exposants.")
Q("n2-03", 2, "num", r"Quel est l'ordre de grandeur de $0{,}0198 \times 5\,020$ ?",
  "100", ["10", "1 000", "1"],
  r"$0{,}0198 \approx 0{,}02$ et $5\,020 \approx 5\,000$ : $0{,}02 \times 5\,000 = 100$. Une erreur d'un rang dans la virgule donne 10 ou 1 000 : vérifie toujours l'ordre de grandeur.")
Q("n2-04", 2, "num", "Convertis 72 km/h en m/s.",
  "20 m/s", ["259,2 m/s", "7,2 m/s", "72 000 m/s"],
  r"72 km/h = 72 000 m en 3 600 s, soit $72\,000 \div 3\,600 = 20$ m/s. Raccourci : on divise par 3,6. « 259,2 » multiplie par 3,6 au lieu de diviser.")

Q("l2-01", 2, "lit", r"Développe et réduis $(2x - 1)(x + 4)$.",
  r"$2x^2 + 7x - 4$", [r"$2x^2 - 4$", r"$2x^2 + 9x - 4$", r"$2x^2 + 7x + 4$"],
  r"$2x \times x + 2x \times 4 - 1 \times x - 1 \times 4 = 2x^2 + 8x - x - 4 = 2x^2 + 7x - 4$. « $2x^2 - 4$ » oublie les produits croisés ; « $+ 9x$ » ajoute $x$ au lieu de le retirer.")
Q("l2-02", 2, "lit", r"Une forme factorisée de $9x^2 - 12x + 4$ est :",
  r"$(3x - 2)^2$", [r"$(3x + 2)^2$", r"$(9x - 2)^2$", r"$(3x - 2)(3x + 2)$"],
  r"$9x^2 = (3x)^2$, $4 = 2^2$ et $12x = 2 \times 3x \times 2$ : c'est $a^2 - 2ab + b^2 = (a - b)^2$ avec $a = 3x$, $b = 2$. « $(3x - 2)(3x + 2)$ » donne $9x^2 - 4$.")
Q("l2-04", 2, "num", r"Réduis $-(3 - x) - (2x + 1)$.",
  r"$-x - 4$", [r"$-x - 2$", r"$-3x - 4$"],
  r"Un signe moins devant une parenthèse change tous les signes : $-3 + x - 2x - 1 = -x - 4$. « $-x - 2$ » ne change pas le signe du $+1$ ; « $-3x - 4$ » écrit $-(3 - x) = -3 - x$.")
Q("l2-05", 2, "lit2", r"Quelle est la solution de $\frac{6}{x} = 3$ ?",
  r"$x = 2$", [r"$x = 18$", r"$x = \frac{1}{2}$", r"$x = 3$"],
  r"$\frac{6}{x} = 3 \iff 6 = 3x$ (avec $x \neq 0$) $\iff x = 2$. Vérification : $\frac{6}{2} = 3$. « 18 » multiplie 6 par 3 ; « $\frac{1}{2}$ » calcule $\frac{3}{6}$. « 3 » recopie le second membre.")

Q("f2-01", 2, "fon", "Quelle est l'équation réduite de la droite passant par A(−1 ; 4) et B(3 ; −4) ?",
  r"$y = -2x + 2$", [r"$y = -2x + 6$", r"$y = 2x + 6$", r"$y = -\frac{1}{2}x + \frac{7}{2}$"],
  r"$m = \frac{-4 - 4}{3 - (-1)} = \frac{-8}{4} = -2$. Avec A : $4 = -2 \times (-1) + p$, donc $p = 2$. Contrôle avec B : $-2 \times 3 + 2 = -4$. « $p = 6$ » vient de $4 + 2 \times 1$, une erreur de signe.")
Q("f2-02", 2, "fon2", r"Lesquels de ces points sont sur la courbe de $f(x) = x^2 - 2x$ ?",
  ["(0 ; 0)", "(3 ; 3)", "(−1 ; 3)"], ["(2 ; 4)", "(1 ; 1)"],
  r"On calcule $f(x)$ et on compare à l'ordonnée : $f(0) = 0$, $f(3) = 9 - 6 = 3$, $f(-1) = 1 + 2 = 3$. Mais $f(2) = 0 \neq 4$ et $f(1) = -1 \neq 1$.")
Q("f2-03", 2, "fon",
  r"$f$ est une fonction affine croissante sur $[0 ; 3]$ avec $f(0) = -8$, $f(2) = 0$ et $f(3) = 4$. Sur $[0 ; 3]$, on a $f(x) \geq 0$ pour :",
  r"$x \in [2 ; 3]$", [r"$x \in [0 ; 2]$", r"$x \in [0 ; 3]$", r"$x \in [-8 ; 4]$"],
  r"$f$ croît et s'annule en 2 : elle est négative avant 2, positive après, donc $f(x) \geq 0$ sur $[2 ; 3]$. « $[-8 ; 4]$ » donne les valeurs prises par $f(x)$, pas les valeurs de $x$.")
Q("f2-04", 2, "fon2", r"On a $f(x) = 2x^2 - 3$. Quels sont les antécédents de 5 par $f$ ?",
  r"$-2$ et $2$", [r"$2$ seulement", r"$-1$ et $1$", r"$47$"],
  r"On résout $2x^2 - 3 = 5$ : $x^2 = 4$, donc $x = 2$ ou $x = -2$. « 47 » est l'<b>image</b> de 5 ($2 \times 25 - 3$), pas un antécédent.")

Q("s2-01", 2, "sta", "Notes de Léo : 8 (coefficient 1), 14 (coefficient 3), 11 (coefficient 2). Quelle est sa moyenne ?",
  "12", ["11", "24", "13"],
  r"$\frac{8 \times 1 + 14 \times 3 + 11 \times 2}{1 + 3 + 2} = \frac{8 + 42 + 22}{6} = \frac{72}{6} = 12$. « 11 » ignore les coefficients ; « 24 » divise par 3 notes au lieu de la somme des coefficients (6).")
Q("s2-02", 2, "sta2", "Une série a pour minimum 5, Q1 = 12, médiane 15, Q3 = 21 et maximum 30. Quel est l'écart interquartile ?",
  "9", ["25", "6", "3"],
  r"Écart interquartile = Q3 − Q1 = 21 − 12 = 9 : c'est la longueur de la « boîte » du diagramme en boîte. « 25 » est l'étendue (30 − 5) ; « 6 » est Q3 − médiane.")
Q("s2-03", 2, "sta", "Dans un diagramme circulaire, un secteur a un angle de 72°. Quelle part du total représente-t-il ?",
  "20 %", ["72 %", "7,2 %", "0,2 %"],
  r"Le disque entier (360°) représente 100 % : $\frac{72}{360} = \frac{1}{5} = 20\,\%$. « 72 % » lit l'angle comme un pourcentage ; « 0,2 % » trouve bien $\frac{72}{360} = 0{,}2$ mais oublie de multiplier par 100 ; « 7,2 % » divise l'angle par 10 au lieu de le rapporter aux 360° du disque.")

Q("p2-01", 2, "pro", "Le tableau donne la répartition des 200 élèves d'un niveau." + TAB_ELEVES +
  "On choisit une fille au hasard. Quelle est la probabilité qu'elle soit demi-pensionnaire ?",
  r"$\frac{3}{5}$", [r"$\frac{3}{10}$", r"$\frac{4}{9}$", r"$\frac{27}{40}$"],
  r"On se limite aux 100 filles : $P_F(D) = \frac{60}{100} = \frac{3}{5}$. « $\frac{3}{10}$ » divise par les 200 élèves : c'est $P(F \cap D)$ ; « $\frac{4}{9}$ » est $P_D(F)$ ; « $\frac{27}{40}$ » est $P(D)$.")
Q("p2-02", 2, "pro", r"Arbre pondéré : $P(A) = 0{,}3$, $P_A(B) = 0{,}6$ et $P_{\overline{A}}(B) = 0{,}2$. Que vaut $P(B)$ ?",
  "0,32", ["0,8", "0,18", "0,4"],
  r"Probabilités totales : $P(B) = 0{,}3 \times 0{,}6 + 0{,}7 \times 0{,}2 = 0{,}18 + 0{,}14 = 0{,}32$. « 0,8 » ajoute les probabilités conditionnelles ; « 0,18 » oublie la branche $\overline{A}$.")
Q("p2-03", 2, "pro", r"On sait que $P(A \cap B) = 0{,}12$ et $P(A) = 0{,}4$. Que vaut $P_A(B)$ ?",
  "0,3", ["0,048", "0,52", "0,28"],
  r"$P_A(B) = \frac{P(A \cap B)}{P(A)} = \frac{0{,}12}{0{,}4} = 0{,}3$. « 0,048 » multiplie au lieu de diviser ; « 0,28 » soustrait.")

Q("g2-01", 2, "geo", r"Quel est le volume d'un cône de rayon 3 cm et de hauteur 4 cm ? (Rappel : $V = \frac{1}{3} \pi r^2 h$.)",
  r"$12\pi$ cm³", [r"$36\pi$ cm³", r"$4\pi$ cm³", r"$6\pi$ cm³"],
  r"$V = \frac{1}{3} \times \pi \times 3^2 \times 4 = \frac{36\pi}{3} = 12\pi$ cm³. « $36\pi$ » oublie le $\frac{1}{3}$ (c'est le volume du cylindre) ; « $4\pi$ » calcule $\frac{1}{3} \times \pi \times 3 \times 4$, sans mettre le rayon au carré.")
Q("d2-01", 2, "deg2", r"Combien l'équation $2x^2 - 3x + 5 = 0$ a-t-elle de solutions réelles ?",
  r"aucune, car $\Delta = -31$", [r"deux, car $\Delta = 49$", r"une, car $\Delta = 0$", r"deux, car $\Delta = 31$"],
  r"$\Delta = (-3)^2 - 4 \times 2 \times 5 = 9 - 40 = -31 < 0$ : pas de solution réelle. « 49 » calcule $9 + 40$ (erreur de signe) ; « 31 » oublie que $9 - 40$ est négatif.")
Q("d2-02", 2, "deg2", r"Lesquels de ces nombres sont solutions de $x^2 - 7x + 10 = 0$ ?",
  ["2", "5"], ["−2", "−5", "7"],
  r"Somme des racines 7, produit 10 : ce sont 2 et 5 ($x^2 - 7x + 10 = (x - 2)(x - 5)$). Vérification : $4 - 14 + 10 = 0$ et $25 - 35 + 10 = 0$. Les opposés −2 et −5 donnent une somme de −7.")
Q("d2-03", 2, "deg2", r"Quelle est la forme canonique de $x^2 + 6x + 1$ ?",
  r"$(x + 3)^2 - 8$", [r"$(x + 3)^2 + 1$", r"$(x + 6)^2 - 35$", r"$(x - 3)^2 - 8$"],
  r"$x^2 + 6x = (x + 3)^2 - 9$ (complétion du carré), donc $x^2 + 6x + 1 = (x + 3)^2 - 9 + 1 = (x + 3)^2 - 8$. « $(x + 3)^2 + 1$ » oublie de retirer le 9 ajouté par le carré. « $(x - 3)^2 - 8$ » se trompe de signe ($(x - 3)^2$ donne $-6x$) ; « $(x + 6)^2 - 35$ » oublie de prendre la moitié de 6.")
Q("r2-01", 2, "der", r"Quelle est la dérivée de $f(x) = 3x^2 - 5x + 2$ ?",
  r"$6x - 5$", [r"$6x - 3$", r"$3x - 5$", r"$6x^2 - 5x$"],
  r"On dérive terme à terme : $(3x^2)' = 6x$, $(-5x)' = -5$, $(2)' = 0$. « $6x - 3$ » garde la constante ($-5 + 2$) ; « $3x - 5$ » oublie de multiplier par l'exposant.")
Q("r2-02", 2, "der", r"Quelle est l'équation de la tangente à la courbe de $f(x) = x^2$ au point d'abscisse 1 ?",
  r"$y = 2x - 1$", [r"$y = 2x + 1$", r"$y = 2x$", r"$y = x + 1$"],
  r"$y = f'(1)(x - 1) + f(1)$ avec $f(1) = 1$ et $f'(1) = 2$ : $y = 2(x - 1) + 1 = 2x - 1$. « $y = 2x$ » ne passe pas par le point (1 ; 1). « $y = 2x + 1$ » oublie le $-1$ de $2(x - 1)$ ; « $y = x + 1$ » prend $f(1) = 1$ pour le coefficient directeur.")
Q("x2-01", 2, "exp", r"Pour tout réel $x$, $e^{2x} \times e^{-x}$ est égal à :",
  r"$e^{x}$", [r"$e^{-2x^2}$", r"$e^{3x}$", r"$e^{-2x}$"],
  r"$e^{a} \times e^{b} = e^{a + b}$ : $e^{2x + (-x)} = e^{x}$. « $e^{-2x^2}$ » multiplie les exposants ; « $e^{3x}$ » oublie le signe moins.")
Q("u2-01", 2, "suite", r"Que vaut la somme $1 + 2 + 3 + \dots + 20$ ?",
  "210", ["400", "200", "420"],
  r"$1 + 2 + \dots + n = \frac{n(n + 1)}{2}$, donc $\frac{20 \times 21}{2} = 210$. « 420 » oublie de diviser par 2 ; « 200 » prend $\frac{20 \times 20}{2}$.")
Q("a2-01", 2, "va", "Un jeu coûte 2 €. On gagne 10 € avec la probabilité 0,1, sinon rien. Quelle est l'espérance du gain net (gain moins mise) ?",
  "−1 €", ["1 €", "8 €", "−2 €"],
  r"Gain net : 8 € avec $p = 0{,}1$, $-2$ € avec $p = 0{,}9$. $E = 8 \times 0{,}1 - 2 \times 0{,}9 = 0{,}8 - 1{,}8 = -1$ €. « 1 € » oublie la mise ; « 8 € » est le gain dans le meilleur cas.")

# ---------------------------------------------------------------------------
# NIVEAU 3 — Je calcule (30)
# ---------------------------------------------------------------------------
Q("v3-01", 3, "evo", "Quel taux de hausse compense exactement une baisse de 20 % ?",
  "+25 %", ["+20 %", "+80 %", "+2,5 %"],
  r"On veut $0{,}8 \times (1 + t) = 1$, donc $1 + t = \frac{1}{0{,}8} = 1{,}25$ : +25 %. « +20 % » ne suffit pas, car $0{,}8 \times 1{,}2 = 0{,}96$.")
Q("v3-02", 3, "evo", "Un prix TTC de 60 € comprend une TVA de 20 %. Quel est le prix hors taxes ?",
  "50 €", ["48 €", "72 €", "40 €"],
  r"Prix TTC = prix HT $\times 1{,}2$, donc HT $= 60 \div 1{,}2 = 50$ €. « 48 € » retire 20 % de 60 € : c'est la même erreur que de calculer le pourcentage sur la valeur d'arrivée.")
Q("v3-03", 3, "evo", "Un article passe de 40 € à 50 €. Quelles affirmations sont vraies ?",
  ["le prix a augmenté de 25 %", "le prix a été multiplié par 1,25", "pour revenir à 40 €, il faut une baisse de 20 %"],
  ["le prix a augmenté de 10 %", "pour revenir à 40 €, il faut une baisse de 25 %"],
  r"$\frac{50}{40} = 1{,}25$ : hausse de 25 %. Pour revenir : $\frac{40}{50} = 0{,}8$, soit une baisse de 20 %. « 10 % » confond l'écart en euros et le taux.")

Q("n3-01", 3, "num", r"Que vaut $\frac{1}{1 + \frac{1}{2}}$ ?",
  r"$\frac{2}{3}$", [r"$\frac{3}{2}$", r"$\frac{1}{3}$", r"$2$"],
  r"$1 + \frac{1}{2} = \frac{3}{2}$, et diviser 1 par $\frac{3}{2}$ donne son inverse, $\frac{2}{3}$. « $\frac{3}{2}$ » oublie de prendre l'inverse ; « $\frac{1}{3}$ » ajoute les dénominateurs.")
Q("n3-02", 3, "num", r"Que vaut $2^{10} \times 4^{-3}$ ?",
  "16", ["128", r"$\frac{1}{8}$", "2"],
  r"$4^{-3} = (2^2)^{-3} = 2^{-6}$, donc $2^{10} \times 2^{-6} = 2^{4} = 16$. « 128 » remplace $4^{-3}$ par $2^{-3}$ : il faut doubler l'exposant quand on écrit 4 comme $2^2$.")
Q("n3-03", 3, "num", r"Quelle comparaison est vraie ?",
  r"$\sqrt{10} < 3{,}2$", [r"$\sqrt{10} > 3{,}2$", r"$\sqrt{10} = 3{,}2$"],
  r"Les deux nombres sont positifs : on compare leurs carrés. $(\sqrt{10})^2 = 10$ et $3{,}2^2 = 10{,}24$, donc $\sqrt{10} < 3{,}2$. Ne pas confondre $\sqrt{10}$ et $10 \div 3$.")

Q("l3-01", 3, "lit", r"Une forme factorisée de $(x + 1)(2x - 3) - (x + 1)(x + 5)$ est :",
  r"$(x + 1)(x - 8)$", [r"$(x + 1)(x + 2)$", r"$(x + 1)(3x + 2)$", r"$(x + 1)(x - 2)$"],
  r"Facteur commun $(x + 1)$ : $(x + 1)[(2x - 3) - (x + 5)] = (x + 1)(2x - 3 - x - 5) = (x + 1)(x - 8)$. « $(x + 1)(x + 2)$ » oublie que le moins change les signes de $x + 5$ ; « $3x + 2$ » additionne les deux crochets.")
Q("l3-02", 3, "lit", r"Développe et réduis $(x - 3)^2 - (x + 3)^2$.",
  r"$-12x$", [r"$0$", r"$-18$", r"$2x^2 + 18$"],
  r"$(x^2 - 6x + 9) - (x^2 + 6x + 9) = -12x$. « 0 » vient de l'erreur $(x - 3)^2 = x^2 + 9$ ; « $2x^2 + 18$ » oublie de distribuer le moins.")
Q("l3-03", 3, "lit2", r"On a $y = \frac{2x + 1}{3}$. On isole $x$ :",
  r"$x = \frac{3y - 1}{2}$", [r"$x = \frac{3y + 1}{2}$", r"$x = \frac{y - 1}{6}$", r"$x = \frac{3y}{2} + 1$"],
  r"$3y = 2x + 1$, puis $2x = 3y - 1$, puis $x = \frac{3y - 1}{2}$. Vérifie avec $x = 1$ : $y = 1$ et $\frac{3 - 1}{2} = 1$. « $\frac{3y + 1}{2}$ » oublie que le $+1$ change de signe en changeant de membre.")
Q("l3-04", 3, "lit", r"Quel est l'ensemble des solutions de $(2 - x)(x + 3) \geq 0$ ?",
  r"$[-3 ; 2]$", [r"$]-\infty ; -3] \cup [2 ; +\infty[$", r"$[-2 ; 3]$", r"$[2 ; +\infty[$"],
  r"Racines : 2 et $-3$. Le coefficient de $x^2$ est $-1$ (car $(2 - x)(x + 3) = -x^2 - x + 6$) : l'expression est positive <b>entre</b> les racines. Le piège : appliquer la règle de $a > 0$ alors que $a < 0$.")
Q("l3-05", 3, "lit2", r"Quelles sont les solutions réelles de $x^2 = -9$ ?",
  "aucune solution", [r"$-3$ et $3$", r"$-3$ seulement", r"$3$ seulement"],
  r"Un carré est toujours positif ou nul : il n'est jamais égal à $-9$. Et $(-3)^2 = 9$, pas $-9$.")

Q("l3-06", 3, "lit2", r"Résous l'inéquation $2x - 5 < 7x + 10$.",
  r"$x > -3$", [r"$x < -3$", r"$x > 3$", r"$x < 3$"],
  r"$2x - 7x < 10 + 5$, soit $-5x < 15$. On divise par $-5$, <b>négatif</b> : le sens s'inverse, $x > -3$. « $x < -3$ » oublie d'inverser le sens.")
Q("f3-01", 3, "fon", "Une droite de coefficient directeur −3 passe par le point (2 ; 5). Quelle est son ordonnée à l'origine ?",
  "11", ["−1", "5", "2"],
  r"$y = -3x + p$ et $5 = -3 \times 2 + p$, donc $p = 5 + 6 = 11$. « −1 » vient de $5 - 6$ : une erreur de signe en passant $-6$ dans l'autre membre.")
Q("f3-02", 3, "fon", r"Les droites $y = 2x + 1$ et $y = -x + 7$ se coupent au point :",
  "(2 ; 5)", ["(5 ; 2)", "(6 ; 13)", "(2 ; 3)"],
  r"$2x + 1 = -x + 7 \iff 3x = 6 \iff x = 2$, puis $y = 2 \times 2 + 1 = 5$. Contrôle : $-2 + 7 = 5$. « (6 ; 13) » vient de $2x - x = 7 - 1$ (erreur de signe sur $-x$), soit $x = 6$.")
Q("f3-03", 3, "fon2", r"On a $f(x) = -x^2 + 4$. Quelles affirmations sont vraies ?",
  [r"$f(-3) = -5$", "l'image de 0 est 4", "2 est un antécédent de 0"],
  [r"$f(-3) = 13$", "4 a deux antécédents"],
  r"$f(-3) = -(-3)^2 + 4 = -9 + 4 = -5$ (le carré d'abord, puis le signe moins). $f(0) = 4$ et $f(2) = 0$. 4 n'a qu'un antécédent, 0, car $-x^2 + 4 = 4 \iff x = 0$. « 13 » traite $-x^2$ comme $(-x)^2$ : $9 + 4$.")

Q("s3-01", 3, "sta", "La moyenne de 5 notes vaut 12. On ajoute une 6e note : 18. Quelle est la nouvelle moyenne ?",
  "13", ["15", "5", "15,6"],
  r"Somme des 5 notes : $5 \times 12 = 60$. Nouvelle somme : $60 + 18 = 78$, et $78 \div 6 = 13$. « 15 » fait la moyenne de 12 et 18 comme si 12 était une seule note ; « 15,6 » $= 78 \div 5$ divise par l'ancien nombre de notes ; « 5 » $= (12 + 18) \div 6$ prend la moyenne 12 pour la somme des 5 notes.")
Q("s3-02", 3, "sta", "Durées d'attente regroupées par classes :" + TAB_CLASSES +
  "En prenant le centre de chaque classe, quelle est la durée moyenne ?",
  "11 min", ["10 min", "15 min", "7,5 min"],
  r"Centres : 5 et 15. Moyenne $= \frac{5 \times 4 + 15 \times 6}{10} = \frac{20 + 90}{10} = 11$ min. « 10 » fait la moyenne des centres sans les effectifs ; « 15 » prend la classe la plus fréquente.")

Q("p3-01", 3, "pro", "Dans un lycée, 30 % des élèves sont en 1re et, parmi eux, 40 % suivent la spécialité maths. On choisit un élève au hasard. Probabilité qu'il soit en 1re et suive la spécialité maths ?",
  "0,12", ["0,4", "0,7", "0,3"],
  r"$P(R \cap M) = P(R) \times P_R(M) = 0{,}3 \times 0{,}4 = 0{,}12$. « 0,4 » est $P_R(M)$ : la proportion <b>parmi les élèves de 1re</b>, pas parmi tous les élèves.")
Q("p3-02", 3, "indep", r"$A$ et $B$ sont indépendants, avec $P(A) = 0{,}5$ et $P(B) = 0{,}4$. Que vaut $P(A \cap B)$ ?",
  "0,2", ["0,9", "0,1", "0,45"],
  r"Indépendance : $P(A \cap B) = P(A) \times P(B) = 0{,}5 \times 0{,}4 = 0{,}2$. « 0,9 » additionne : ce serait au mieux $P(A \cup B)$ pour des événements incompatibles.")
Q("p3-03", 3, "pro",
  r"Arbre pondéré : $P(A) = 0{,}3$, $P_A(B) = 0{,}6$ et $P_{\overline{A}}(B) = 0{,}2$ (donc $P(B) = 0{,}32$). Que vaut $P_B(A)$ ?",
  r"$\frac{9}{16}$", ["0,6", "0,18", r"$\frac{7}{16}$"],
  r"$P_B(A) = \frac{P(A \cap B)}{P(B)} = \frac{0{,}18}{0{,}32} = \frac{18}{32} = \frac{9}{16}$. « 0,6 » est $P_A(B)$ : l'arbre donne le conditionnement dans l'autre sens. « $\frac{7}{16}$ » est $P_B(\overline{A})$.")
Q("p3-04", 3, "pro", "Le tableau donne les 200 membres d'un club." + TAB_CLUB +
  "On choisit un membre au hasard. Quelles égalités sont vraies ?",
  [r"$P_F(C) = \frac{1}{4}$", r"$P(F \cap C) = \frac{1}{10}$", r"$P_C(F) = \frac{2}{5}$"],
  [r"$P_F(C) = \frac{2}{5}$", r"$P(F \cap C) = \frac{1}{4}$"],
  r"$P_F(C) = \frac{20}{80} = \frac{1}{4}$ (parmi les filles) ; $P(F \cap C) = \frac{20}{200} = \frac{1}{10}$ (parmi tous) ; $P_C(F) = \frac{20}{50} = \frac{2}{5}$ (parmi les compétiteurs). Même effectif 20 au numérateur, trois dénominateurs différents.")

Q("d3-01", 3, "deg2", r"2 est une racine de $2x^2 - 5x + 2$. Quelle est l'autre racine ?",
  r"$\frac{1}{2}$", [r"$1$", r"$-2$", r"$3$"],
  r"Le produit des racines vaut $\frac{c}{a} = \frac{2}{2} = 1$, donc l'autre racine est $\frac{1}{2}$. Contrôle par la somme : $2 + \frac{1}{2} = \frac{5}{2} = -\frac{b}{a}$. « 1 » prend $c$ pour le produit en oubliant de diviser par $a$ ; « 3 » prend 5 pour la somme.")
Q("d3-02", 3, "deg2", r"Quel est le sommet de la parabole d'équation $y = (x - 1)^2 + 3$ ?",
  "(1 ; 3)", ["(−1 ; 3)", "(1 ; −3)", "(3 ; 1)"],
  r"Forme canonique $a(x - \alpha)^2 + \beta$ : sommet $(\alpha ; \beta) = (1 ; 3)$. Le piège : lire $-1$ dans $(x - 1)$ ; c'est $x = 1$ qui annule le carré.")
Q("r3-01", 3, "der", r"Quelle est la dérivée de $f(x) = (2x + 1)(x - 3)$ ?",
  r"$4x - 5$", [r"$2$", r"$4x - 6$", r"$4x + 5$"],
  r"$(uv)' = u'v + uv' = 2(x - 3) + (2x + 1) \times 1 = 4x - 5$. Ou on développe : $2x^2 - 5x - 3$, de dérivée $4x - 5$. « 2 » multiplie les dérivées : $(uv)' \neq u'v'$.")
Q("r3-02", 3, "exp", r"Quelle est la dérivée de $f(t) = e^{-3t}$ ?",
  r"$-3e^{-3t}$", [r"$e^{-3t}$", r"$3e^{-3t}$", r"$-3t\,e^{-3t - 1}$"],
  r"$(e^{at})' = a\,e^{at}$ avec $a = -3$ : $f'(t) = -3e^{-3t}$. « $e^{-3t}$ » oublie le facteur $a$, « $3e^{-3t}$ » perd le signe de $a$, et « $-3t\,e^{-3t - 1}$ » applique à tort la règle de $x^n$.")
Q("r3-03", 3, "der", r"On sait que $f(2) = 5$ et $f'(2) = -1$. Quelle est la valeur approchée de $f(2{,}1)$ donnée par la tangente ?",
  "4,9", ["5,1", "4", "6"],
  r"$f(a + h) \approx f(a) + f'(a) \times h = 5 + (-1) \times 0{,}1 = 4{,}9$. « 4 » oublie de multiplier par $h = 0{,}1$ ; « 5,1 » ignore le signe de $f'(2)$.")
Q("x3-01", 3, "exp", r"Quelle est la solution de $e^{2x} = e^{x + 3}$ ?",
  r"$x = 3$", [r"$x = -3$", r"$x = \frac{3}{2}$", r"$x = 1$"],
  r"La fonction exponentielle est strictement croissante : $e^{a} = e^{b} \iff a = b$. Donc $2x = x + 3$, soit $x = 3$. « $\frac{3}{2}$ » oublie le $x$ du second membre.")
Q("t3-01", 3, "trig", r"Que vaut $\cos\left(\frac{2\pi}{3}\right)$ ?",
  r"$-\frac{1}{2}$", [r"$\frac{1}{2}$", r"$-\frac{\sqrt{3}}{2}$", r"$\frac{\sqrt{3}}{2}$"],
  r"$\frac{2\pi}{3} = \pi - \frac{\pi}{3}$ : le point est le symétrique de celui de $\frac{\pi}{3}$ par rapport à l'axe des ordonnées. Même sinus, cosinus opposé : $-\cos\frac{\pi}{3} = -\frac{1}{2}$. Le point est à gauche, donc le cosinus est négatif.")
Q("k3-01", 3, "ps", r"$\|\vec{u}\| = 2$, $\|\vec{v}\| = 3$ et l'angle entre les deux vecteurs mesure $\frac{\pi}{3}$. Que vaut $\vec{u} \cdot \vec{v}$ ?",
  "3", ["6", r"$3\sqrt{3}$", "5"],
  r"$\vec{u} \cdot \vec{v} = \|\vec{u}\| \times \|\vec{v}\| \times \cos\theta = 2 \times 3 \times \frac{1}{2} = 3$. « 6 » oublie le cosinus ; « $3\sqrt{3}$ » prend le sinus.")
Q("a3-01", 3, "va", "X prend la valeur 10 avec la probabilité 0,3 et la valeur 0 sinon. Que vaut la variance V(X) ?",
  "21", ["3", "30", "9"],
  r"$E(X) = 10 \times 0{,}3 = 3$ ; $E(X^2) = 100 \times 0{,}3 = 30$. König-Huygens : $V(X) = E(X^2) - E(X)^2 = 30 - 9 = 21$. « 30 » oublie de retirer $E(X)^2$ ; « 3 » est l'espérance.")


# ---------------------------------------------------------------------------
# RÉSUMÉ : une fiche méthode par bloc du programme
# ---------------------------------------------------------------------------
SECTIONS = [
    ("r-evo", "1. Évolutions", "1. Évolutions et pourcentages", r"""
> Tout passe par le **coefficient multiplicateur** $CM$ : hausse de $t$ → $CM = 1 + t$ ; baisse de $t$ → $CM = 1 - t$.

- **Proportion** : partie ÷ tout. 12 élèves sur 30 : $\frac{12}{30} = 0{,}4 = 40\,\%$.
- **Appliquer** : $+5\,\%$ → $\times 1{,}05$ ; $-20\,\%$ → $\times 0{,}8$ ; $\times 1{,}3$ → $+30\,\%$.
- **Taux d'évolution** = $\frac{\text{arrivée} - \text{départ}}{\text{départ}}$. De 80 à 92 : $\frac{12}{80} = +15\,\%$.
- **Valeur initiale** : on **divise** par le coefficient. Après $+25\,\%$, 50 € : $50 \div 1{,}25 = 40$ €.
- **Évolutions successives** : on **multiplie** les coefficients. $+10\,\%$ puis $+10\,\%$ : $1{,}1^2 = 1{,}21$, soit $+21\,\%$.
- **Évolution réciproque** : coefficient $\frac{1}{CM}$. Après $+25\,\%$, il faut $\times \frac{1}{1{,}25} = 0{,}8$, soit $-20\,\%$.
- **Taux fixe répété** $n$ fois : $\times CM^n$ (suite géométrique).

| Piège | Correct |
|---|---|
| $-20\,\%$ puis $+20\,\%$ = 0 % | $0{,}8 \times 1{,}2 = 0{,}96$ : $-4\,\%$ |
| HT = TTC − 20 % | HT = TTC ÷ 1,2 |
"""),
    ("r-num", "2. Calcul numérique", "2. Calcul numérique", r"""
- **Fractions** : même dénominateur pour additionner ; produit : haut × haut, bas × bas ; diviser = multiplier par l'inverse.
- **Comparer** deux nombres : signe de leur différence ; s'ils sont positifs, comparer leurs carrés ou leur quotient à 1.
- **Puissances** : $a^m \times a^n = a^{m+n}$ ; $\frac{a^m}{a^n} = a^{m-n}$ ; $(a^m)^n = a^{mn}$ ; $a^{-n} = \frac{1}{a^n}$.
- **Écriture scientifique** : $a \times 10^n$ avec $1 \leq a < 10$. $15 \times 10^{-3} = 1{,}5 \times 10^{-2}$.
- **Écritures d'un même nombre** : $0{,}125 = \frac{1}{8} = 12{,}5\,\%$ ; $0{,}4 = \frac{2}{5}$ ; $0{,}375 = \frac{3}{8}$.
- **Ordre de grandeur** : arrondir chaque facteur à un chiffre, puis vérifier la cohérence du résultat.
- **Conversions** : 1 h = 60 min ; km/h → m/s : $\div 3{,}6$ ; 1 L = 1 dm³ ; aires $\times 100$, volumes $\times 1\,000$ par unité.
"""),
    ("r-lit", "3. Calcul littéral", "3. Calcul littéral, équations, signes", r"""
- **Signe moins devant une parenthèse** : $-(a + b) = -a - b$ ; $-(a - b) = b - a$.
- **Identités** : $(a + b)^2 = a^2 + 2ab + b^2$ ; $(a - b)^2 = a^2 - 2ab + b^2$ ; $(a - b)(a + b) = a^2 - b^2$.
- **Factoriser** : facteur commun ($x^2 + 5x = x(x + 5)$), ou identité lue à l'envers ($9x^2 - 12x + 4 = (3x - 2)^2$).
- **Équations** : $ax + b = cx + d$ ; $x^2 = a$ ($a > 0$ : $\pm\sqrt{a}$ ; $a < 0$ : aucune solution) ; $\frac{a}{x} = b$ → $x = \frac{a}{b}$.
- **Produit nul** : $AB = 0 \iff A = 0$ ou $B = 0$.
- **Inéquation** : multiplier ou diviser par un **négatif** inverse le sens. $-5x < 15 \iff x > -3$.
- **Signe de $ax + b$** : signe de $a$ après la racine $-\frac{b}{a}$, signe contraire avant.
- **Signe d'un produit** $(x - x_1)(x - x_2)$ : tableau de signes ; négatif entre les racines.
- **Isoler une variable** : défaire les opérations dans l'ordre inverse. $V = \pi r^2 h \iff h = \frac{V}{\pi r^2}$.
"""),
    ("r-fon", "4. Fonctions, droites", "4. Fonctions, droites et lectures graphiques", r"""
- $f(a) = b$ : $b$ est l'**image** de $a$ ; $a$ est **un antécédent** de $b$ ; le point $(a ; b)$ est sur la courbe.
- **Point sur une courbe** : $M(x_M ; y_M)$ est sur $\mathcal{C}_f$ si et seulement si $f(x_M) = y_M$.
- **Droite** $y = mx + p$ : $m$ = coefficient directeur (pente), $p$ = ordonnée à l'origine.
- **Coefficient directeur** par deux points : $m = \frac{y_B - y_A}{x_B - x_A}$. Puis $p$ avec un point, et contrôle avec l'autre.
- **Lecture graphique** : $f(x) = k$ → abscisses des points d'ordonnée $k$ ; $f(x) < k$ → abscisses des points **sous** la droite $y = k$.
- **Tableau de variations** : le maximum est une valeur de $f(x)$, atteinte en une valeur de $x$. Ne pas inverser.
- **Intersection** de deux droites : on résout $m_1 x + p_1 = m_2 x + p_2$, puis on calcule $y$.
"""),
    ("r-sta", "5. Statistiques", "5. Statistiques", r"""
- **Moyenne** = somme ÷ effectif ; **pondérée** : $\frac{\sum n_i x_i}{\sum n_i}$. Avec des classes : on prend le **centre** de chaque classe.
- Ajouter une valeur : recalculer la **somme** ($\text{moyenne} \times \text{effectif}$), puis rediviser.
- **Médiane** : série rangée ; effectif impair → valeur du milieu ; pair → moyenne des deux valeurs du milieu.
- **Quartiles** : Q1 = plus petite valeur telle qu'au moins 25 % des valeurs lui sont inférieures ou égales (Q3 : 75 %).
- **Écart interquartile** = Q3 − Q1 ; **étendue** = max − min. Le diagramme en boîte montre min, Q1, médiane, Q3, max.
- **Diagramme circulaire** : 360° = 100 % ; un angle $\alpha$ représente $\frac{\alpha}{360}$ du total.
- **Lire un graphique** : repérer l'origine, les unités et l'échelle de chaque axe avant de lire une valeur.
"""),
    ("r-pro", "6. Probabilités", "6. Probabilités conditionnelles", r"""
- $0 \leq P(A) \leq 1$ ; $P(\overline{A}) = 1 - P(A)$ ; équiprobabilité : $P(A) = \frac{\text{nombre d'issues de } A}{\text{nombre d'issues}}$.
- **Trois probabilités à ne pas confondre** (tableau croisé) : même numérateur, dénominateurs différents.

| Notation | Se lit | On divise par |
|---|---|---|
| $P(A \cap B)$ | $A$ et $B$ | l'effectif **total** |
| $P_A(B)$ | $B$ sachant $A$ | l'effectif de $A$ |
| $P_B(A)$ | $A$ sachant $B$ | l'effectif de $B$ |

- $P_A(B) = \frac{P(A \cap B)}{P(A)}$, donc $P(A \cap B) = P(A) \times P_A(B)$ (on multiplie le long d'une branche).
- **Probabilités totales** : $P(B) = P(A) P_A(B) + P(\overline{A}) P_{\overline{A}}(B)$.
- **Indépendance** : $P(A \cap B) = P(A) \times P(B)$, ce qui revient à $P_A(B) = P(B)$.
"""),
    ("r-geo", "7. Géométrie", "7. Géométrie (rappels de 2nde)", r"""
- **Pythagore** : triangle rectangle d'hypoténuse $c$ : $a^2 + b^2 = c^2$.
- **Triangle rectangle** : $\cos = \frac{\text{adjacent}}{\text{hypoténuse}}$, $\sin = \frac{\text{opposé}}{\text{hypoténuse}}$, $\tan = \frac{\text{opposé}}{\text{adjacent}}$.
- **Aires** : disque $\pi r^2$ ; triangle $\frac{b \times h}{2}$. **Périmètre** du cercle $2\pi r$.
- **Volumes** : prisme et cylindre = base × hauteur ; pyramide et cône = $\frac{1}{3}$ base × hauteur ; boule $\frac{4}{3}\pi r^3$.
"""),
    ("r-nouv", "8. Notions de 1re", "8. Réflexes sur les notions de 1re", r"""
- **Suites** : arithmétique $u_n = u_0 + nr$ ; géométrique $v_n = v_0 \times q^n$. $1 + 2 + \dots + n = \frac{n(n + 1)}{2}$.
- **Second degré** $ax^2 + bx + c$ : $\Delta = b^2 - 4ac$ ; somme des racines $-\frac{b}{a}$, produit $\frac{c}{a}$ ; forme canonique $a(x - \alpha)^2 + \beta$, sommet $(\alpha ; \beta)$. Signe de $a$ à l'extérieur des racines.
- **Dérivées** : $(x^n)' = nx^{n-1}$ ; $\left(\frac{1}{x}\right)' = -\frac{1}{x^2}$ ; $(uv)' = u'v + uv'$ ; $(e^{at})' = a\,e^{at}$.
- **Tangente** en $a$ : $y = f'(a)(x - a) + f(a)$ ; et $f(a + h) \approx f(a) + f'(a)h$.
- **Exponentielle** : $e^{a} e^{b} = e^{a+b}$ ; $\frac{e^{a}}{e^{b}} = e^{a-b}$ ; $e^{a} = e^{b} \iff a = b$.
- **Cercle trigonométrique** : $\cos\frac{\pi}{3} = \frac{1}{2}$, $\sin\frac{\pi}{6} = \frac{1}{2}$, $\cos\frac{\pi}{6} = \frac{\sqrt{3}}{2}$, $\cos \pi = -1$.
- **Produit scalaire** : $xx' + yy'$ en repère orthonormé, ou $\|\vec{u}\| \|\vec{v}\| \cos\theta$.
- **Variable aléatoire** : $E(X) = \sum x_i p_i$ ; $V(X) = E(X^2) - E(X)^2$.
"""),
    ("r-jourj", "À retenir", "À retenir : la partie automatismes", r"""
> Pour l'épreuve anticipée de juin 2027, la 1re partie est une liste de **questions à réponses courtes** : pas de propositions, tu écris toi-même le résultat. Ici, les options servent à repérer tes erreurs : cherche la réponse **avant** de les lire.

1. Sans calculatrice : pose les calculs au brouillon et cherche les **valeurs simples** (fractions usuelles, carrés).
2. Contrôle la **vraisemblance** : une probabilité hors de [0 ; 1], un cosinus supérieur à 1, un signe incohérent trahissent une erreur.
3. Une équation ou une factorisation ? **Teste** ta réponse : remplace $x$, redéveloppe.
4. Un pourcentage ? Demande-toi « de quoi ? » : de la valeur de départ, du total, du sous-groupe.

| Piège classique | Bonne règle |
|---|---|
| $(x - 2)^2 = x^2 - 4$ | $x^2 - 4x + 4$ |
| $-5x < 15 \iff x < -3$ | on inverse le sens : $x > -3$ |
| $P(A \cap B) = P_A(B)$ | diviser par le **total** |
| $(uv)' = u'v'$ | $u'v + uv'$ |
| $e^{3} \times e^{4} = e^{12}$ | $e^{7}$ |
| $x^2 = 49 \Rightarrow x = 7$ | $x = 7$ ou $x = -7$ |
| $+10\,\%$ deux fois = $+20\,\%$ | $1{,}1^2$ : $+21\,\%$ |
"""),
]


def construire() -> dict:
    sections = [{"id": i, "nav": n, "titre": t, "format": "markdown", "contenu": c.strip()} for i, n, t, c in SECTIONS]
    return {
        "format": "partiel-pret/pack@1",
        "titre": "Automatismes de Première : 120 questions sans calculatrice",
        "sous_titre": "Pour la partie « automatismes » de l'épreuve anticipée de maths (fin de 1re, spécialité) : "
                      "9 fiches méthode et 120 questions corrigées, chaque erreur expliquée.",
        "matiere": "Maths",
        "niveau_etudes": "1re spécialité — épreuve anticipée",
        "niveau_scolaire": "1re",
        "etiquette": "1re spé · Automatismes",
        "type_source": "programme",
        "resume": {"sections": sections},
        "niveaux": ["Je reconnais", "Je comprends", "Je sais la règle", "Je calcule"],
        "questions": QUESTIONS,
        "meta": {
            "client": "",
            "date": "2026-12-22",
            "version": "1",
            "document_source": "programme de spécialité mathématiques de 1re générale et programme de 2nde "
                               "(BO n° 14 du 02/04/2026, en vigueur à la rentrée 2026), partie Automatismes ; épreuve anticipée : "
                               "note de service du 11/09/2026 (BO spécial n° 4 du 17/09/2026)",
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
