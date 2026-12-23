"""Construit pack.json pour « Seconde — automatismes et fonctions : 124 questions corrigées ».

Contenu 100 % original (aucun manuel, aucune annale, aucun site, aucun cours d'enseignant recopié).
Périmètre : programme de mathématiques de la classe de seconde générale et technologique,
arrêté du 26/02/2026 (JO du 27/03/2026, NOR MENE2602914A), BO n° 14 du 02/04/2026, appliqué en
seconde à la rentrée 2026 (donc en vigueur en 2026-2027). Annexe PDF officielle (education.gouv.fr) lue
le 23/12/2026 ; rubriques citées mot pour mot dans les sources. Les exemples officiels ne sont pas repris.

Public : élèves de 15 ans. Phrases courtes, tutoiement, contextes de la vie courante (forfait mobile,
soldes, sport, trajets, jeux), aucune consigne qui dépend d'une couleur, aucun lien, aucune collecte.
Conventions écrites dans les énoncés quand il le faut (intervalles avec « ; », courbe sans saut…).

Usage : python construire_pack.py   (écrit pack.json à côté)
La bonne réponse est écrite en premier, puis les options sont mélangées de façon reproductible.
"""
from __future__ import annotations

import json
import random
import re
from pathlib import Path

ICI = Path(__file__).resolve().parent

BO = "BO n° 14 du 02/04/2026, programme de 2nde"
# Intitulés repris tels quels des rubriques du programme officiel (annexe lue le 23/12/2026).
SRC = {
    "an": f"{BO}, Automatismes : calcul numérique et algébrique",
    "ap": f"{BO}, Automatismes : proportions et pourcentages",
    "ae": f"{BO}, Automatismes : évolutions et variations",
    "af": f"{BO}, Automatismes : fonctions et représentations",
    "as": f"{BO}, Automatismes : statistiques",
    "ab": f"{BO}, Automatismes : probabilités",
    "ag": f"{BO}, Automatismes : géométrie",
    "ar": f"{BO}, Nombres et calculs, algèbre : arithmétique",
    "re": f"{BO}, Nombres et calculs, algèbre : nombres réels (intervalles, valeur absolue)",
    "al": f"{BO}, Nombres et calculs, algèbre : algèbre",
    "ve": f"{BO}, Géométrie : vecteurs et problèmes de géométrie",
    "dr": f"{BO}, Géométrie : droites du plan",
    "fr": f"{BO}, Fonctions : représentation algébrique et graphique des fonctions",
    "fv": f"{BO}, Fonctions : variations et extrémums d'une fonction",
    "ic": f"{BO}, Statistiques et probabilités : information chiffrée et statistique descriptive",
    "cr": f"{BO}, Statistiques et probabilités : croisement de deux variables qualitatives",
    "pr": f"{BO}, Statistiques et probabilités : probabilités",
    "py": f"{BO}, Algorithmique et programmation : variables et instructions élémentaires",
    "pf": f"{BO}, Algorithmique et programmation : notion de fonction",
    "lo": f"{BO}, Vocabulaire ensembliste et logique",
}

QUESTIONS: list[dict] = []
POSITIONS = {0: 0, 1: 0, 2: 0, 3: 0}
NBSP = "\u00a0"


def typo(t: str) -> str:
    """Espaces insécables du français (« », %, ?, :, ;, €) hors des formules $…$ et du code <code>…</code>."""
    morceaux = re.split(r"(\$[^$]*\$|<code>.*?</code>)", t)
    for i in range(0, len(morceaux), 2):
        m = morceaux[i]
        m = re.sub(r" ([?!:;%€»])", NBSP + r"\1", m)
        m = m.replace("« ", "«" + NBSP)
        m = re.sub(r"(\d) (\d{3})\b", r"\1" + NBSP + r"\2", m)
        m = re.sub(r"(\d) (Go|km/h|m/s|km|cm|dm|m²|m|min|h|°C|°F|ans|élèves|L)\b", r"\1" + NBSP + r"\2", m)
        morceaux[i] = m
    return "".join(morceaux)


def Q(id_, niveau, src, enonce, bonnes, fausses, explication):
    """bonnes : texte (choix unique) ou liste de textes (trèfle ☘, plusieurs bonnes réponses)."""
    multi = isinstance(bonnes, list)
    bonnes = bonnes if multi else [bonnes]
    # Dans les options, les fractions s'affichent en grand (\dfrac) pour rester lisibles.
    bonnes = [typo(b.replace(r"\frac", r"\dfrac")) for b in bonnes]
    fausses = [typo(f.replace(r"\frac", r"\dfrac")) for f in fausses]
    options = bonnes + fausses
    assert len(set(options)) == len(options), id_
    rnd = random.Random(id_)
    rnd.shuffle(options)
    if not multi:  # bonne réponse placée sur une des positions les moins utilisées (A, B, C, D équilibrés)
        moins = min(POSITIONS.values())
        cible = rnd.choice([i for i in range(len(options)) if POSITIONS[i] == moins])
        options.remove(bonnes[0])
        options.insert(cible, bonnes[0])
        POSITIONS[cible] += 1
    QUESTIONS.append({
        "id": id_, "niveau": niveau, "multi": multi, "enonce": typo(enonce), "options": options,
        "reponses": bonnes, "explication": typo(explication), "source": SRC[src],
    })


def code(*lignes: str) -> str:
    """Programme Python affiché ligne par ligne (indentation gardée par des espaces insécables)."""
    rendu = []
    for ligne in lignes:
        retrait = len(ligne) - len(ligne.lstrip(" "))
        rendu.append("<code>" + NBSP * retrait + ligne.lstrip(" ") + "</code>")
    return "<br>".join(rendu)


def variations(xs, fs, fleches, nom="f"):
    """Tableau de variations en texte : x, puis f(x) avec ↗ (croissante) et ↘ (décroissante)."""
    l1 = "".join(f"<td>{a}</td>" + ("<td></td>" if i < len(fleches) else "") for i, a in enumerate(xs))
    l2 = "".join(f"<td>{b}</td>" + (f"<td>{fleches[i]}</td>" if i < len(fleches) else "") for i, b in enumerate(fs))
    return f"<table><tr><th>x</th>{l1}</tr><tr><th>{nom}(x)</th>{l2}</tr></table>"


TAB_TRAJET = ("<table><tr><th></th><th>Bus</th><th>Vélo</th><th>Total</th></tr>"
              "<tr><th>Seconde</th><td>45</td><td>15</td><td>60</td></tr>"
              "<tr><th>Première</th><td>30</td><td>30</td><td>60</td></tr>"
              "<tr><th>Total</th><td>75</td><td>45</td><td>120</td></tr></table>")
TAB_LUNETTES = ("<table><tr><th></th><th>L</th><th>Sans L</th><th>Total</th></tr>"
                "<tr><th>I</th><td>18</td><td>42</td><td>60</td></tr>"
                "<tr><th>Sans I</th><td>32</td><td>108</td><td>140</td></tr>"
                "<tr><th>Total</th><td>50</td><td>150</td><td>200</td></tr></table>")
TAB_CLUB = ("<table><tr><th></th><th>C</th><th>Sans C</th><th>Total</th></tr>"
            "<tr><th>S</th><td>30</td><td>90</td><td>120</td></tr>"
            "<tr><th>Sans S</th><td>50</td><td>30</td><td>80</td></tr>"
            "<tr><th>Total</th><td>80</td><td>120</td><td>200</td></tr></table>")
TAB_CLASSES = ("<table><tr><th>Durée (en minutes)</th><th>Effectif</th></tr>"
               "<tr><td>[0 ; 10[</td><td>6</td></tr><tr><td>[10 ; 20[</td><td>10</td></tr>"
               "<tr><td>[20 ; 30[</td><td>4</td></tr></table>")

# ---------------------------------------------------------------------------
# NIVEAU 0 — Je reconnais (28 + 3 ajoutées en fin de fichier)
# ---------------------------------------------------------------------------
Q("n0-01", 0, "an", r"$3^{2} \times 3^{5}$ est égal à :",
  r"$3^{7}$", [r"$3^{10}$", r"$9^{7}$", r"$3^{3}$"],
  r"Même base : on <b>ajoute</b> les exposants, $3^{2+5} = 3^{7}$. « $3^{10}$ » multiplie les exposants (c'est la règle de $(3^2)^5$). "
  r"« $9^{7}$ » multiplie aussi les bases : la base reste 3. « $3^{3}$ » soustrait les exposants (c'est la règle d'un quotient).")
Q("n0-02", 0, "an", "Un scooter roule à 72 km/h. Quelle est sa vitesse en m/s ?",
  "20 m/s", ["259,2 m/s", "1,2 m/s", "72 000 m/s"],
  r"72 km/h, c'est 72 000 m en 3 600 s : $72\,000 \div 3\,600 = 20$ m/s. Raccourci : de km/h vers m/s, on divise par 3,6. "
  r"« 259,2 » multiplie par 3,6 au lieu de diviser. « 1,2 » divise par 60 : une heure compte 3 600 secondes, pas 60. "
  r"« 72 000 » convertit les kilomètres en mètres mais oublie les heures.")
Q("n0-03", 0, "an", r"Lesquels de ces nombres sont égaux à $\frac{1}{4}$ ?",
  ["0,25", "25 %", r"$\frac{3}{12}$"], ["0,4", "1,4", "4 %"],
  r"$\frac{1}{4} = 1 \div 4 = 0{,}25 = \frac{25}{100} = 25\,\%$, et $\frac{3}{12} = \frac{3 \times 1}{3 \times 4} = \frac{1}{4}$. "
  r"« 0,4 » et « 4 % » recopient le 4 du dénominateur ; « 1,4 » colle le numérateur et le dénominateur.")
Q("l0-01", 0, "an", r"$-(x - 4)$ est égal à :",
  r"$-x + 4$", [r"$-x - 4$", r"$x - 4$", r"$x + 4$"],
  r"Un signe moins devant une parenthèse change le signe de <b>chaque</b> terme : $-(x - 4) = -x + 4$. "
  r"« $-x - 4$ » change le signe de $x$ mais pas celui du 4. « $x - 4$ » enlève la parenthèse sans rien changer. "
  r"« $x + 4$ » change seulement le signe du 4.")
Q("l0-02", 0, "an", r"Développe $(x + 3)^2$.",
  r"$x^2 + 6x + 9$", [r"$x^2 + 9$", r"$x^2 + 3x + 9$", r"$2x + 6$"],
  r"Identité $(a + b)^2 = a^2 + 2ab + b^2$ : $x^2 + 2 \times x \times 3 + 3^2 = x^2 + 6x + 9$. "
  r"« $x^2 + 9$ » oublie le double produit $2ab$. « $x^2 + 3x + 9$ » oublie le 2 du double produit. "
  r"« $2x + 6$ » confond « au carré » et « fois 2 ».")
Q("l0-03", 0, "an", r"Une forme factorisée de $4x^2 + 12x$ est :",
  r"$4x(x + 3)$", [r"$4x(x + 12)$", r"$x(4x + 3)$", r"$2x(2x + 3)$"],
  r"Le facteur commun est $4x$ : $4x^2 = 4x \times x$ et $12x = 4x \times 3$, donc $4x(x + 3)$. Contrôle en redéveloppant. "
  r"« $4x(x + 12)$ » oublie de diviser 12 par 4 ; il redonne $4x^2 + 48x$. « $x(4x + 3)$ » redonne $4x^2 + 3x$. "
  r"« $2x(2x + 3)$ » redonne $4x^2 + 6x$.")
Q("e0-01", 0, "al", r"Quelle est la solution de $4x + 7 = 19$ ?",
  "3", ["6,5", "12", "48"],
  r"On enlève 7 des deux côtés : $4x = 12$. Puis on divise par 4 : $x = 3$. Contrôle : $4 \times 3 + 7 = 19$. "
  r"« 6,5 » ajoute 7 au lieu de l'enlever ($4x = 26$). « 12 » oublie de diviser par 4. « 48 » multiplie par 4 au lieu de diviser.")
Q("e0-02", 0, "re", r"On note $[-2 ; 3[$ l'ensemble des réels $x$ tels que $-2 \leq x < 3$. Lesquels de ces nombres appartiennent à $[-2 ; 3[$ ?",
  [r"$-2$", r"$0$", r"$2{,}9$"], [r"$3$", r"$-2{,}5$", r"$3{,}1$"],
  r"Le crochet tourné vers l'intérieur en $-2$ dit que $-2$ est compris ; le crochet tourné vers l'extérieur en 3 dit que 3 est exclu. "
  r"0 et 2,9 sont entre les deux. « 3 » est la borne exclue. « $-2{,}5$ » est plus petit que $-2$ (sur la droite graduée, il est à gauche). « 3,1 » dépasse 3.")
Q("e0-03", 0, "re", r"Sur une droite graduée, quelle est la distance entre les points d'abscisses $3$ et $-5$ ?",
  "8", ["2", "−8", "15"],
  r"La distance entre $a$ et $b$ est $|a - b|$ : $|3 - (-5)| = |8| = 8$. On compte aussi les graduations : 5 de $-5$ à 0, puis 3 de 0 à 3. "
  r"« 2 » calcule $3 + (-5)$ et donne la valeur absolue du résultat. « −8 » est négatif : une distance ne l'est jamais. « 15 » multiplie au lieu de soustraire.")
Q("p0-01", 0, "ae", "Diminuer un prix de 15 %, c'est le multiplier par :",
  "0,85", ["1,15", "0,15", "0,985"],
  r"Baisse de 15 % : il reste 85 %, soit $1 - \frac{15}{100} = 0{,}85$. « 1,15 » correspond à une hausse de 15 %. "
  r"« 0,15 » donne seulement la part enlevée. « 0,985 » correspond à une baisse de 1,5 %.")
Q("p0-02", 0, "ap", "Combien font 30 % de 80 ?",
  "24", ["50", "2,4", "26,67"],
  r"$80 \times \frac{30}{100} = 80 \times 0{,}3 = 24$. Astuce : 10 % de 80 font 8, donc 30 % font $3 \times 8 = 24$. "
  r"« 50 » retire 30 au lieu de prendre 30 %. « 2,4 » se trompe de rang (c'est 3 %). « 26,67 » confond 30 % avec un tiers ($80 \div 3$).")
Q("p0-03", 0, "ae", "Le prix d'un jeu vidéo est multiplié par 0,9. Ce prix :",
  "baisse de 10 %", ["baisse de 90 %", "baisse de 9 %", "augmente de 90 %"],
  r"$0{,}9 = 1 - 0{,}1 = 1 - \frac{10}{100}$ : il reste 90 % du prix, il baisse donc de 10 %. "
  r"« baisse de 90 % » lit 0,9 comme la part enlevée : il ne resterait que 10 %. « baisse de 9 % » correspondrait à $\times 0{,}91$. "
  r"« augmente de 90 % » correspondrait à $\times 1{,}9$ ; or multiplier par un nombre plus petit que 1 fait baisser.")
Q("f0-01", 0, "af", r"On a $f(x) = 2x^2 - 1$. Quelle est l'image de 3 par $f$ ?",
  "17", ["35", "11", "5"],
  r"$f(3) = 2 \times 3^2 - 1 = 2 \times 9 - 1 = 17$. Le carré se calcule <b>avant</b> la multiplication par 2. "
  r"« 35 » calcule $(2 \times 3)^2 - 1$. « 11 » prend $3^2$ pour $3 \times 2$. « 5 » oublie le carré : $2 \times 3 - 1$.")
Q("f0-02", 0, "fr", r"On sait que $f(4) = 9$. Quelle phrase est juste ?",
  r"9 est l'image de 4 par $f$", [r"4 est l'image de 9 par $f$", r"9 est un antécédent de 4 par $f$",
                                  r"le point de coordonnées $(9 ; 4)$ est sur la courbe de $f$"],
  r"Dans $f(4) = 9$, on part de 4 (l'antécédent) et on arrive à 9 (l'image). Le point $(4 ; 9)$ est sur la courbe. "
  r"« 4 est l'image de 9 » et « 9 est un antécédent de 4 » inversent les deux rôles. "
  r"« $(9 ; 4)$ » inverse les coordonnées : l'abscisse est l'antécédent, l'ordonnée est l'image.")
Q("f0-03", 0, "fv", "Une fonction $f$ est définie sur $[0 ; 8]$. Elle est croissante de 0 à 3, puis décroissante de 3 à 8. "
  "Son tableau de variations :" + variations(["0", "3", "8"], ["1", "5", "−2"], ["↗", "↘"])
  + "Quel est le maximum de $f$ sur $[0 ; 8]$ ?",
  "5", ["3", "8", "1"],
  r"Le maximum est la plus grande <b>valeur</b> de $f(x)$ : 5, atteinte pour $x = 3$. "
  r"« 3 » est l'endroit où le maximum est atteint, pas le maximum. « 8 » est la borne droite de l'intervalle. "
  r"« 1 » est la valeur de départ $f(0)$ : $f$ monte ensuite jusqu'à 5.")
Q("r0-01", 0, "fr", "Laquelle de ces fonctions de référence n'est pas définie en 0 ?",
  r"la fonction inverse $x \mapsto \frac{1}{x}$", [r"la fonction carré $x \mapsto x^2$",
                                                    r"la fonction racine carrée $x \mapsto \sqrt{x}$",
                                                    r"la fonction cube $x \mapsto x^3$"],
  r"On ne divise jamais par 0 : $\frac{1}{0}$ n'existe pas. La fonction inverse est définie sur $\mathbb{R}$ privé de 0. "
  r"La fonction carré est définie en 0 : $0^2 = 0$. La racine carrée aussi : $\sqrt{0} = 0$ (elle n'existe pas pour les nombres <b>négatifs</b>). "
  r"La fonction cube aussi : $0^3 = 0$.")
Q("r0-02", 0, "fv", "Quel est le sens de variation de la fonction carré ?",
  r"décroissante sur $]-\infty ; 0]$, puis croissante sur $[0 ; +\infty[$",
  [r"croissante sur $]-\infty ; 0]$, puis croissante sur $[0 ; +\infty[$", r"décroissante sur $]-\infty ; 0]$, puis décroissante sur $[0 ; +\infty[$",
   r"croissante sur $]-\infty ; 0]$, puis décroissante sur $[0 ; +\infty[$"],
  r"La courbe de $x \mapsto x^2$ est une parabole « en U » : elle descend jusqu'au point $(0 ; 0)$, puis remonte. "
  r"Par exemple $(-3)^2 = 9 > (-1)^2 = 1$ : sur les négatifs, quand $x$ augmente, $x^2$ diminue. "
  r"« croissante, puis croissante » (donc croissante partout) oublie les négatifs. « décroissante, puis décroissante » oublie les positifs : $1^2 < 3^2$. "
  r"« croissante puis décroissante » décrit un « U » à l'envers, comme la courbe de $x \mapsto -x^2$.")
Q("r0-03", 0, "fr", r"Pour quels réels $x$ le nombre $\sqrt{x}$ existe-t-il ?",
  r"$x \geq 0$", [r"$x > 0$", r"tous les réels $x$", r"$x \leq 0$"],
  r"La racine carrée d'un nombre négatif n'existe pas (aucun carré n'est négatif), et $\sqrt{0} = 0$. "
  r"« $x > 0$ » oublie 0. « tous les réels » oublie que $\sqrt{-4}$ n'existe pas. « $x \leq 0$ » garde justement les nombres interdits.")
Q("v0-01", 0, "ve", r"On donne $A(1 ; 2)$ et $B(4 ; 6)$. Quelles sont les coordonnées du vecteur $\overrightarrow{AB}$ ?",
  r"$(3 ; 4)$", [r"$(-3 ; -4)$", r"$(5 ; 8)$", r"$(2{,}5 ; 4)$"],
  r"$\overrightarrow{AB}$ va de $A$ vers $B$ : on fait arrivée moins départ, $(x_B - x_A ; y_B - y_A) = (4 - 1 ; 6 - 2) = (3 ; 4)$. "
  r"« $(-3 ; -4)$ » fait départ moins arrivée : c'est $\overrightarrow{BA}$. « $(5 ; 8)$ » ajoute les coordonnées. "
  r"« $(2{,}5 ; 4)$ » donne le milieu de $[AB]$, qui est un point, pas un vecteur.")
Q("v0-02", 0, "ve", r"On donne $A(-2 ; 5)$ et $B(4 ; 1)$. Quelles sont les coordonnées du milieu $I$ de $[AB]$ ?",
  r"$(1 ; 3)$", [r"$(3 ; -2)$", r"$(2 ; 6)$", r"$(6 ; -4)$"],
  r"Le milieu a pour coordonnées les moyennes : $\left(\frac{-2 + 4}{2} ; \frac{5 + 1}{2}\right) = (1 ; 3)$. "
  r"« $(3 ; -2)$ » divise par 2 la <b>différence</b> des coordonnées : c'est la moitié du vecteur $\overrightarrow{AB}$. "
  r"« $(2 ; 6)$ » oublie de diviser par 2. « $(6 ; -4)$ » donne les coordonnées de $\overrightarrow{AB}$.")
Q("v0-03", 0, "dr", r"Quelle droite est parallèle à la droite d'équation $y = 2x + 5$ ?",
  r"$y = 2x - 1$", [r"$y = 5x + 2$", r"$y = -2x + 5$", r"$y = -\frac{1}{2}x + 5$"],
  r"Deux droites (non verticales) sont parallèles quand elles ont la même pente. Ici la pente est 2 : seule $y = 2x - 1$ a la pente 2. "
  r"« $y = 5x + 2$ » échange pente et ordonnée à l'origine : sa pente est 5. « $y = -2x + 5$ » a la pente $-2$ : elle descend. "
  r"« $y = -\frac{1}{2}x + 5$ » a la pente $-\frac{1}{2}$ : elle coupe la première.")
Q("s0-01", 0, "as", "Voici les temps (en minutes) de 6 élèves sur un parcours : 7 ; 16 ; 10 ; 9 ; 13 ; 12. Quelle est la médiane ?",
  "11", ["9,5", "10", "9"],
  r"On range d'abord : 7 ; 9 ; 10 ; 12 ; 13 ; 16. Avec 6 valeurs (nombre pair), la médiane est la moyenne des deux valeurs du milieu : $\frac{10 + 12}{2} = 11$. "
  r"« 9,5 » prend le milieu sans ranger la série ($\frac{10 + 9}{2}$). « 10 » garde une seule des deux valeurs du milieu. "
  r"« 9 » est l'étendue : $16 - 7$.")
Q("s0-02", 0, "ap", "Un club de 40 membres compte 14 membres de moins de 16 ans. Quelle proportion cela représente-t-il ?",
  "35 %", ["14 %", "26 %", "2,86 %"],
  r"Proportion = partie ÷ tout $= \frac{14}{40} = 0{,}35 = 35\,\%$. "
  r"« 14 % » prend l'effectif pour un pourcentage. « 26 % » écrit $40 - 14 = 26$. « 2,86 % » divise à l'envers ($40 \div 14 \approx 2{,}86$).")
Q("b0-01", 0, "ab", "On lance un dé équilibré à 6 faces numérotées de 1 à 6. Quelle est la probabilité d'obtenir un multiple de 3 ?",
  r"$\frac{1}{3}$", [r"$\frac{1}{6}$", r"$\frac{2}{3}$", "2"],
  r"Les multiples de 3 sur le dé sont 3 et 6 : 2 issues favorables sur 6 issues de même probabilité. $P = \frac{2}{6} = \frac{1}{3}$. "
  r"« $\frac{1}{6}$ » ne compte qu'une issue (3 ou 6). « $\frac{2}{3}$ » est la probabilité de l'événement contraire. "
  r"« 2 » est le nombre d'issues favorables : une probabilité est toujours entre 0 et 1.")
Q("b0-02", 0, "ab", "La probabilité qu'il pleuve demain est estimée à 0,3. Quelle est la probabilité qu'il ne pleuve pas ?",
  "0,7", ["0,3", "−0,3", "1,3"],
  r"« Il ne pleut pas » est l'événement contraire : $P(\overline{A}) = 1 - P(A) = 1 - 0{,}3 = 0{,}7$. "
  r"« 0,3 » donne la même probabilité aux deux : la somme ferait 0,6, pas 1. « −0,3 » est négatif et « 1,3 » dépasse 1 : "
  r"une probabilité est toujours entre 0 et 1.")
Q("a0-01", 0, "py", "Quelle est la valeur de <code>a</code> à la fin de ce programme Python ?<br>"
  + code("a = 5", "a = a + 3", "a = 2 * a"),
  "16", ["13", "10", "8"],
  r"Les lignes s'exécutent dans l'ordre. <code>a</code> vaut 5, puis $5 + 3 = 8$, puis $2 \times 8 = 16$. "
  r"« 13 » fait les calculs dans le désordre ($2 \times 5 + 3$). « 10 » oublie la ligne <code>a = a + 3</code>. "
  r"« 8 » s'arrête avant la dernière ligne.")
Q("a0-02", 0, "py", "En Python, on écrit <code>x = 3.5</code>. De quel type est la variable <code>x</code> ?",
  "un flottant", ["un entier", "une chaîne de caractères", "un booléen"],
  r"En Python, le point sert de virgule : <code>3.5</code> est le nombre 3,5, un flottant, c'est-à-dire un nombre à virgule (type <code>float</code>). "
  r"Un entier (<code>int</code>) n'a pas de partie décimale, comme <code>3</code>. "
  r"Une chaîne de caractères s'écrit entre guillemets, comme <code>'3.5'</code>. Un booléen vaut <code>True</code> ou <code>False</code>.")
Q("k0-01", 0, "lo", "Quelle est la négation de la phrase « Léa a 15 ans et Léa joue au foot » ?",
  "Léa n'a pas 15 ans ou Léa ne joue pas au foot",
  ["Léa n'a pas 15 ans et Léa ne joue pas au foot", "Léa n'a pas 15 ans",
   "Léa a 15 ans et Léa ne joue pas au foot"],
  r"La phrase « P et Q » est fausse dès qu'<b>une</b> des deux parties est fausse : sa négation est « non P <b>ou</b> non Q ». "
  r"« … et Léa ne joue pas au foot » (les deux négations avec « et ») oublie le cas d'une Léa de 15 ans qui ne joue pas au foot. "
  r"« Léa n'a pas 15 ans » oublie le cas d'une Léa de 15 ans qui ne joue pas au foot. "
  r"« Léa a 15 ans et ne joue pas au foot » oublie le cas d'une Léa de 14 ans qui joue au foot.")

# ---------------------------------------------------------------------------
# NIVEAU 1 — Je comprends (28 + 3 ajoutées en fin de fichier)
# ---------------------------------------------------------------------------
Q("n1-01", 1, "al", r"Combien vaut $\sqrt{9 + 16}$ ?",
  "5", ["7", "25", "12,5"],
  r"On calcule d'abord sous la racine : $9 + 16 = 25$, puis $\sqrt{25} = 5$. "
  r"« 7 » coupe la racine en deux : $\sqrt{9} + \sqrt{16} = 3 + 4$. Or la racine d'une somme n'est pas la somme des racines. "
  r"« 25 » oublie la racine. « 12,5 » prend la moitié : la racine carrée n'est pas la moitié.")
Q("n1-02", 1, "al", r"$\sqrt{12}$ est égal à :",
  r"$2\sqrt{3}$", [r"$4\sqrt{3}$", r"$3\sqrt{2}$", r"$6$"],
  r"$12 = 4 \times 3$ et $\sqrt{4 \times 3} = \sqrt{4} \times \sqrt{3} = 2\sqrt{3}$. "
  r"« $4\sqrt{3}$ » sort 4 au lieu de $\sqrt{4} = 2$ : $4\sqrt{3} = \sqrt{48}$. « $3\sqrt{2}$ » vaut $\sqrt{18}$. « 6 » prend la moitié de 12.")
Q("n1-03", 1, "ar", r"Quelle est la forme irréductible de $\frac{42}{56}$ ?",
  r"$\frac{3}{4}$", [r"$\frac{6}{8}$", r"$\frac{4}{3}$", r"$\frac{7}{8}$"],
  r"42 et 56 sont tous les deux multiples de 14 : $\frac{42}{56} = \frac{14 \times 3}{14 \times 4} = \frac{3}{4}$. 3 et 4 n'ont plus de diviseur commun (autre que 1). "
  r"« $\frac{6}{8}$ » est égal mais pas irréductible : on peut encore diviser par 2. « $\frac{4}{3}$ » est l'inverse. "
  r"« $\frac{7}{8}$ » divise 42 par 6 mais 56 par 7 : il faut diviser le haut et le bas par le <b>même</b> nombre.")
Q("l1-01", 1, "an", r"Développe $(2x - 5)(2x + 5)$.",
  r"$4x^2 - 25$", [r"$2x^2 - 25$", r"$4x^2 + 25$", r"$4x^2 - 20x + 25$"],
  r"Identité $(a - b)(a + b) = a^2 - b^2$ avec $a = 2x$ et $b = 5$ : $(2x)^2 - 5^2 = 4x^2 - 25$. "
  r"« $2x^2 - 25$ » oublie d'élever le 2 au carré : $(2x)^2 = 4x^2$. « $4x^2 + 25$ » se trompe de signe : $-5 \times 5 = -25$. "
  r"« $4x^2 - 20x + 25$ » est le développement de $(2x - 5)^2$.")
Q("l1-02", 1, "an", r"Une forme factorisée de $x^2 - 36$ est :",
  r"$(x - 6)(x + 6)$", [r"$(x - 6)^2$", r"$(x - 18)(x + 18)$", r"$x(x - 36)$"],
  r"$x^2 - 36 = x^2 - 6^2$, de la forme $a^2 - b^2 = (a - b)(a + b)$. "
  r"« $(x - 6)^2$ » redonne $x^2 - 12x + 36$. « $(x - 18)(x + 18)$ » prend la moitié de 36 au lieu de sa racine : il redonne $x^2 - 324$. "
  r"« $x(x - 36)$ » redonne $x^2 - 36x$.")
Q("l1-03", 1, "al", r"La vitesse moyenne est $v = \frac{d}{t}$ ($d$ : distance, $t$ : durée). Exprime $t$ en fonction de $d$ et $v$.",
  r"$t = \frac{d}{v}$", [r"$t = d \times v$", r"$t = \frac{v}{d}$", r"$t = d - v$"],
  r"On multiplie les deux côtés par $t$ : $vt = d$, puis on divise par $v$ : $t = \frac{d}{v}$. Contrôle : 120 km à 60 km/h donnent 2 h. "
  r"« $t = d \times v$ » donnerait 7 200 h. « $t = \frac{v}{d}$ » met la fraction à l'envers ($\frac{60}{120}$ h). "
  r"« $t = d - v$ » soustrait des grandeurs d'unités différentes.")
Q("e1-01", 1, "al", r"Résous l'inéquation $-2x + 6 > 0$.",
  r"$x < 3$", [r"$x > 3$", r"$x < -3$", r"$x > -3$"],
  r"$-2x > -6$, puis on divise par $-2$, un nombre <b>négatif</b> : le sens de l'inégalité change, $x < 3$. Contrôle avec $x = 0$ : $6 > 0$, vrai. "
  r"« $x > 3$ » oublie de changer le sens. « $x < -3$ » se trompe de signe en passant le 6. « $x > -3$ » cumule les deux erreurs.")
Q("e1-02", 1, "re", r"Quel est l'ensemble des réels $x$ tels que $|x - 4| \leq 1$ ?",
  r"$[3 ; 5]$", [r"$[-5 ; -3]$", r"$]-\infty ; 5]$", r"$[2 ; 6]$"],
  r"$|x - 4|$ est la distance entre $x$ et 4. On veut les nombres à distance au plus 1 de 4 : de $4 - 1 = 3$ à $4 + 1 = 5$, bornes comprises. "
  r"« $[-5 ; -3]$ » prend le centre $-4$ : ce serait $|x + 4| \leq 1$. « $]-\infty ; 5]$ » oublie qu'on ne peut pas aller trop à gauche ($x = 0$ est à distance 4). "
  r"« $[2 ; 6]$ » prend 2 comme rayon au lieu de 1.")
Q("e1-03", 1, "re", r"L'ensemble des réels $x$ tels que $-1 < x \leq 4$ s'écrit :",
  r"$]-1 ; 4]$", [r"$[-1 ; 4[$", r"$]-1 ; 4[$", r"$[-1 ; 4]$"],
  r"$-1$ est exclu (inégalité stricte) : crochet tourné vers l'extérieur, $]-1$. 4 est compris : crochet tourné vers l'intérieur, $4]$. "
  r"« $[-1 ; 4[$ » inverse les deux crochets. « $]-1 ; 4[$ » exclut 4 à tort. « $[-1 ; 4]$ » inclut $-1$ à tort.")
Q("p1-01", 1, "ic", "Un abonnement passe de 20 € à 23 € par mois. Quel est le taux d'évolution ?",
  "+15 %", ["+3 %", "+13 %", "+1,15 %"],
  r"Taux = $\frac{\text{arrivée} - \text{départ}}{\text{départ}} = \frac{23 - 20}{20} = \frac{3}{20} = 0{,}15 = +15\,\%$. "
  r"« +3 % » prend la hausse en euros pour un pourcentage. « +13 % » divise par la valeur d'arrivée ($\frac{3}{23} \approx 0{,}13$). "
  r"« +1,15 % » confond le coefficient multiplicateur 1,15 avec le taux.")
Q("p1-02", 1, "ae", "Pendant les soldes, un jean coûte 42 € après une baisse de 30 %. Quel était son prix avant les soldes ?",
  "60 €", ["54,60 €", "72 €", "29,40 €"],
  r"Prix soldé = prix initial $\times 0{,}7$. Donc prix initial $= 42 \div 0{,}7 = 60$ €. Contrôle : 30 % de 60 font 18, et $60 - 18 = 42$. "
  r"« 54,60 € » ajoute 30 % de 42 : mais les 30 % portaient sur le prix de départ, pas sur 42. "
  r"« 72 € » ajoute 30 euros. « 29,40 € » applique encore la baisse ($42 \times 0{,}7$).")
Q("p1-03", 1, "ap", "Dans une classe, 18 élèves sont demi-pensionnaires. Ils représentent 60 % de la classe. Combien d'élèves la classe compte-t-elle ?",
  "30", ["10,8", "12", "36"],
  r"60 % du total font 18 : total $\times 0{,}6 = 18$, donc total $= 18 \div 0{,}6 = 30$. Contrôle : 60 % de 30 font 18. "
  r"« 10,8 » calcule 60 % de 18 : mais 18 est la partie, pas le tout. « 12 » donne les 40 % restants. "
  r"« 36 » fait comme si 18 était la moitié de la classe.")
Q("f1-01", 1, "af", r"On a $f(x) = x^2 - 3x$. Lequel de ces points est sur la courbe de $f$ ?",
  r"$(4 ; 4)$", [r"$(2 ; 2)$", r"$(-1 ; -2)$", r"$(3 ; 9)$"],
  r"Un point $(a ; b)$ est sur la courbe quand $f(a) = b$. $f(4) = 16 - 12 = 4$ : $(4 ; 4)$ convient. "
  r"Pour $(2 ; 2)$ : $f(2) = 4 - 6 = -2$, pas 2. Pour $(-1 ; -2)$ : $f(-1) = 1 + 3 = 4$, car $(-1)^2 = 1$ et $-3 \times (-1) = 3$. "
  r"Pour $(3 ; 9)$ : $f(3) = 9 - 9 = 0$ ; 9 n'est que $3^2$.")
Q("f1-02", 1, "af", "Voici un tableau de valeurs d'une fonction $f$ :"
  "<table><tr><th>x</th><td>−4</td><td>−2</td><td>0</td><td>2</td><td>4</td></tr>"
  "<tr><th>f(x)</th><td>3</td><td>0</td><td>−1</td><td>0</td><td>5</td></tr></table>"
  "Parmi ces nombres, lesquels sont des antécédents de 0 par $f$ ?",
  [r"$-2$", r"$2$"], [r"$0$", r"$-1$", r"$5$"],
  r"Un antécédent de 0 est un $x$ dont l'image est 0. On cherche 0 dans la ligne $f(x)$ : il apparaît sous $-2$ et sous 2. "
  r"« 0 » est un nombre de départ, mais son image est $-1$, pas 0. « $-1$ » est l'image de 0 : on a lu le tableau à l'envers. "
  r"« 5 » est l'image de 4.")
Q("f1-03", 1, "fr", r"On a $f(x) = 2x - 2$ pour $x$ dans $[-3 ; 5]$. Pour quels $x$ a-t-on $f(x) \geq 0$ ?",
  r"$[1 ; 5]$", [r"$]1 ; 5]$", r"$[-3 ; 1]$", r"$[2 ; 5]$"],
  r"$2x - 2 \geq 0 \iff 2x \geq 2 \iff x \geq 1$. On garde les $x$ de $[-3 ; 5]$ : $[1 ; 5]$. La pente 2 est positive : la droite monte, $f$ est négative avant 1, positive après. "
  r"« $]1 ; 5]$ » exclut 1, alors que $f(1) = 0$ et que l'inégalité est large. « $[-3 ; 1]$ » donne la partie où $f$ est négative. "
  r"« $[2 ; 5]$ » prend la pente 2 pour l'endroit où $f$ s'annule.")
Q("r1-01", 1, "fv", r"$f$ est la fonction carré. Compare $f(-3)$ et $f(2)$.",
  r"$f(-3) > f(2)$", [r"$f(-3) < f(2)$", r"$f(-3) = f(2)$", "on ne peut pas les comparer"],
  r"$f(-3) = (-3)^2 = 9$ et $f(2) = 2^2 = 4$, donc $f(-3) > f(2)$. "
  r"« $f(-3) < f(2)$ » croit que la fonction carré garde l'ordre ($-3 < 2$) : c'est faux quand on passe des négatifs aux positifs. "
  r"« $f(-3) = f(2)$ » confond avec $f(-2) = f(2)$. « on ne peut pas » : si, il suffit de calculer.")
Q("r1-02", 1, "fr", r"Résous $\frac{1}{x} = 4$.",
  r"$x = \frac{1}{4}$", [r"$x = 4$", r"$x = -4$", r"$x = 0{,}4$"],
  r"L'inverse de $x$ vaut 4, donc $x$ est l'inverse de 4 : $x = \frac{1}{4} = 0{,}25$. Contrôle : $1 \div 0{,}25 = 4$. "
  r"« $x = 4$ » donne $\frac{1}{4}$, pas 4. « $x = -4$ » confond inverse et opposé. « $x = 0{,}4$ » écrit 0, puis 4 : or $\frac{1}{0{,}4} = 2{,}5$.")
Q("r1-03", 1, "fr", r"Résous $x^3 = -8$.",
  r"$x = -2$", [r"$x = 2$", "aucune solution", r"$x = -\frac{8}{3}$"],
  r"$(-2)^3 = (-2) \times (-2) \times (-2) = -8$. La fonction cube prend des valeurs négatives : chaque réel a un seul antécédent. "
  r"« $x = 2$ » donne $2^3 = 8$, pas $-8$. « aucune solution » confond avec $x^2 = -8$ : un carré n'est jamais négatif, un cube peut l'être. "
  r"« $x = -\frac{8}{3}$ » divise par 3 au lieu de chercher le nombre dont le cube vaut $-8$.")
Q("v1-01", 1, "ve", r"On donne $\vec{u}(2 ; -1)$ et $\vec{v}(-3 ; 4)$. Quelles sont les coordonnées de $\vec{u} + 2\vec{v}$ ?",
  r"$(-4 ; 7)$", [r"$(-1 ; 3)$", r"$(-2 ; 6)$", r"$(1 ; 2)$"],
  r"$2\vec{v}(-6 ; 8)$, puis $\vec{u} + 2\vec{v} = (2 - 6 ; -1 + 8) = (-4 ; 7)$. "
  r"« $(-1 ; 3)$ » oublie le 2 : c'est $\vec{u} + \vec{v}$. « $(-2 ; 6)$ » multiplie aussi $\vec{u}$ par 2 : c'est $2(\vec{u} + \vec{v})$. "
  r"« $(1 ; 2)$ » met le 2 devant $\vec{u}$ : c'est $2\vec{u} + \vec{v}$.")
Q("v1-02", 1, "ve", r"Dans un repère orthonormé, $\vec{u}$ a pour coordonnées $(3 ; -4)$. Quelle est sa norme $\|\vec{u}\|$ ?",
  "5", ["7", "−1", "25"],
  r"$\|\vec{u}\| = \sqrt{x^2 + y^2} = \sqrt{9 + 16} = \sqrt{25} = 5$ (Pythagore). "
  r"« 7 » ajoute les longueurs 3 et 4 sans passer par les carrés. « −1 » ajoute 3 et $-4$ : une norme est une longueur, jamais négative. "
  r"« 25 » oublie la racine carrée.")
Q("v1-03", 1, "dr", r"Une droite passe par $A(1 ; 3)$ et $B(3 ; 11)$. Quelle est sa pente ?",
  "4", [r"$\frac{1}{4}$", "8", "3,5"],
  r"Pente $= \frac{y_B - y_A}{x_B - x_A} = \frac{11 - 3}{3 - 1} = \frac{8}{2} = 4$. "
  r"« $\frac{1}{4}$ » met la fraction à l'envers ($\frac{2}{8}$). « 8 » oublie de diviser par l'écart des abscisses. "
  r"« 3,5 » ajoute au lieu de soustraire : $\frac{11 + 3}{3 + 1}$.")
Q("s1-01", 1, "as", "Lina a eu 12 (coefficient 2), 15 (coefficient 1) et 9 (coefficient 3). Quelle est sa moyenne ?",
  "11", ["12", "22", "66"],
  r"Moyenne pondérée : $\frac{2 \times 12 + 1 \times 15 + 3 \times 9}{2 + 1 + 3} = \frac{24 + 15 + 27}{6} = \frac{66}{6} = 11$. "
  r"« 12 » ignore les coefficients : $\frac{12 + 15 + 9}{3}$. « 22 » divise par 3 (le nombre de notes) au lieu de 6 (la somme des coefficients). "
  r"« 66 » oublie de diviser.")
Q("s1-02", 1, "cr", "On a interrogé 120 élèves sur leur façon de venir au lycée :" + TAB_TRAJET
  + "Parmi les élèves de Seconde, quelle est la fréquence de ceux qui viennent à vélo ?",
  "25 %", ["12,5 %", "33,3 %", "37,5 %"],
  r"« Parmi les élèves de Seconde » : on se limite à la ligne Seconde, 60 élèves. $\frac{15}{60} = 0{,}25 = 25\,\%$ (fréquence conditionnelle). "
  r"« 12,5 % » divise par l'effectif total : $\frac{15}{120}$. « 33,3 % » divise par le total des cyclistes : $\frac{15}{45}$, la part des Secondes parmi les cyclistes. "
  r"« 37,5 % » est la part des cyclistes dans tout le lycée : $\frac{45}{120}$ (fréquence marginale).")
Q("b1-01", 1, "pr", r"Dans un arbre de probabilités, $P(A) = 0{,}4$ et, sur la branche qui suit $A$, $P_A(B) = 0{,}5$. Que vaut $P(A \cap B)$ ?",
  "0,2", ["0,9", "0,5", "1,25"],
  r"On <b>multiplie</b> le long du chemin : $P(A \cap B) = P(A) \times P_A(B) = 0{,}4 \times 0{,}5 = 0{,}2$. "
  r"« 0,9 » ajoute les probabilités du chemin. « 0,5 » recopie $P_A(B)$ : c'est la probabilité de $B$ quand $A$ est réalisé, pas celle de « $A$ et $B$ ». "
  r"« 1,25 » divise $0{,}5$ par $0{,}4$ : une probabilité ne dépasse jamais 1.")
Q("b1-02", 1, "ab", "Une roue de loterie a 4 secteurs numérotés 1, 2, 3 et 4. On sait que P(1) = 0,1 ; P(2) = 0,3 ; P(3) = 0,4. Que vaut P(4) ?",
  "0,2", ["0,8", "0,25", "0,6"],
  r"La somme des probabilités de toutes les issues vaut 1 : $P(4) = 1 - (0{,}1 + 0{,}3 + 0{,}4) = 1 - 0{,}8 = 0{,}2$. "
  r"« 0,8 » est la somme des trois probabilités données, pas ce qui manque. « 0,25 » suppose que les 4 secteurs ont la même chance : l'énoncé dit le contraire. "
  r"« 0,6 » ne retire que $P(3)$.")
Q("a1-01", 1, "py", "Qu'affiche ce programme Python ?<br>"
  + code("s = 0", "for i in range(4):", "    s = s + i", "print(s)"),
  "6", ["10", "4", "3"],
  r"<code>range(4)</code> donne $i$ = 0, 1, 2, 3 (4 tours, et 4 n'est pas compris). Donc <code>s</code> $= 0 + 1 + 2 + 3 = 6$. "
  r"« 10 » fait aller $i$ jusqu'à 4 ($1 + 2 + 3 + 4$). « 4 » compte les tours au lieu d'ajouter les valeurs de $i$. "
  r"« 3 » donne la dernière valeur de $i$.")
Q("a1-02", 1, "pf", "Un cinéma utilise cette fonction Python pour le prix d'une place :<br>"
  + code("def prix(age):", "    if age < 12:", "        return 5", "    else:", "        return 8")
  + "<br>Que renvoie <code>prix(12)</code> ?",
  "8", ["5", "12", "13"],
  r"Le test <code>age &lt; 12</code> demande « strictement plus petit que 12 ». Pour 12, il est faux : on passe dans <code>else</code>, qui renvoie 8. "
  r"« 5 » lit <code>&lt;</code> comme « plus petit ou égal » (ce serait <code>&lt;=</code>). « 12 » renvoie l'argument au lieu du prix. "
  r"« 13 » ajoute les deux prix : une seule des deux branches est exécutée.")
Q("k1-01", 1, "lo", "La phrase « Pour tout réel $x$, $x^2 \\geq x$ » est fausse. Lesquels de ces nombres sont des contre-exemples ?",
  [r"$\frac{1}{2}$", r"$0{,}1$"], [r"$2$", r"$-1$", r"$0$", r"$1$"],
  r"Un contre-exemple est un $x$ pour lequel $x^2 \geq x$ est <b>faux</b>. Pour $\frac{1}{2}$ : $\frac{1}{4} < \frac{1}{2}$. Pour 0,1 : $0{,}01 < 0{,}1$. "
  r"Entre 0 et 1, le carré est plus petit que le nombre. Pour 2 : $4 \geq 2$, vrai. Pour $-1$ : $1 \geq -1$, vrai. "
  r"Pour 0 et pour 1 : $x^2 = x$, et l'inégalité large $\geq$ est vraie.")

# ---------------------------------------------------------------------------
# NIVEAU 2 — Je calcule (28 + 3 ajoutées en fin de fichier)
# ---------------------------------------------------------------------------
Q("n2-01", 2, "an", r"Calcule $\frac{2}{3} - \frac{3}{4} \times \frac{2}{9}$.",
  r"$\frac{1}{2}$", [r"$-\frac{1}{54}$", r"$\frac{1}{6}$", r"$\frac{2}{9}$"],
  r"La multiplication passe d'abord : $\frac{3}{4} \times \frac{2}{9} = \frac{6}{36} = \frac{1}{6}$. Puis $\frac{2}{3} - \frac{1}{6} = \frac{4}{6} - \frac{1}{6} = \frac{3}{6} = \frac{1}{2}$. "
  r"« $-\frac{1}{54}$ » fait la soustraction en premier : $\left(\frac{2}{3} - \frac{3}{4}\right) \times \frac{2}{9}$. "
  r"« $\frac{1}{6}$ » s'arrête au produit. « $\frac{2}{9}$ » soustrait les numérateurs et les dénominateurs ($\frac{2 - 3}{3 - 4} = 1$), puis multiplie par $\frac{2}{9}$.")
Q("n2-02", 2, "al", r"$\sqrt{50} - \sqrt{18}$ est égal à :",
  r"$2\sqrt{2}$", [r"$\sqrt{32}$", r"$8\sqrt{2}$", r"$2$"],
  r"$\sqrt{50} = \sqrt{25 \times 2} = 5\sqrt{2}$ et $\sqrt{18} = \sqrt{9 \times 2} = 3\sqrt{2}$. Donc $5\sqrt{2} - 3\sqrt{2} = 2\sqrt{2}$. "
  r"« $\sqrt{32}$ » soustrait sous la racine ; or $\sqrt{32} = 4\sqrt{2}$. « $8\sqrt{2}$ » ajoute au lieu de soustraire. "
  r"« 2 » oublie le $\sqrt{2}$ commun : $5\sqrt{2} - 3\sqrt{2}$ fait 2 fois $\sqrt{2}$.")
Q("n2-03", 2, "ar", "Lesquels de ces nombres sont des diviseurs de 18 ?",
  ["6", "9", "18"], ["4", "12", "36"],
  r"$b$ est un diviseur de 18 si 18 est un multiple de $b$ : $18 = 6 \times 3 = 9 \times 2 = 18 \times 1$. "
  r"« 4 » : $18 \div 4 = 4{,}5$, pas un entier. « 12 » : $18 \div 12 = 1{,}5$. « 36 » est un multiple de 18 ($2 \times 18$), pas un diviseur.")
Q("l2-01", 2, "an", r"Développe et réduis $(x - 3)^2 - (x + 1)(x - 1)$.",
  r"$-6x + 10$", [r"$-6x + 8$", r"$2x^2 - 6x + 8$", r"$10$"],
  r"$(x - 3)^2 = x^2 - 6x + 9$ et $(x + 1)(x - 1) = x^2 - 1$. Puis $x^2 - 6x + 9 - (x^2 - 1) = x^2 - 6x + 9 - x^2 + 1 = -6x + 10$. "
  r"« $-6x + 8$ » oublie que le moins change le signe de $-1$ : $-(x^2 - 1) = -x^2 + 1$. "
  r"« $2x^2 - 6x + 8$ » ajoute $x^2 - 1$ au lieu de le soustraire. « 10 » écrit $(x - 3)^2 = x^2 + 9$ et perd le double produit $-6x$.")
Q("l2-02", 2, "an", r"Factorise $(x + 2)^2 - 9$.",
  r"$(x - 1)(x + 5)$", [r"$(x - 7)(x + 11)$", r"$(x + 1)(x - 5)$", r"$(x - 1)^2$"],
  r"$9 = 3^2$ : c'est $a^2 - b^2$ avec $a = x + 2$ et $b = 3$. $(x + 2 - 3)(x + 2 + 3) = (x - 1)(x + 5)$. "
  r"« $(x - 7)(x + 11)$ » prend $b = 9$ au lieu de $\sqrt{9} = 3$. « $(x + 1)(x - 5)$ » inverse les signes : il redonne $x^2 - 4x - 5$. "
  r"« $(x - 1)^2$ » garde seulement la première parenthèse, deux fois.")
Q("l2-03", 2, "al", r"Pour $x$ différent de 0 et de $-1$, $\frac{1}{x} + \frac{1}{x + 1}$ est égal à :",
  r"$\frac{2x + 1}{x(x + 1)}$", [r"$\frac{2}{2x + 1}$", r"$\frac{2}{x(x + 1)}$", r"$\frac{1}{x(x + 1)}$"],
  r"Dénominateur commun $x(x + 1)$ : $\frac{x + 1}{x(x + 1)} + \frac{x}{x(x + 1)} = \frac{2x + 1}{x(x + 1)}$. Contrôle avec $x = 1$ : $1 + \frac{1}{2} = \frac{3}{2}$. "
  r"« $\frac{2}{2x + 1}$ » ajoute les numérateurs entre eux et les dénominateurs entre eux (pour $x = 1$ : $\frac{2}{3}$). "
  r"« $\frac{2}{x(x + 1)}$ » oublie de multiplier chaque numérateur (pour $x = 1$ : 1). "
  r"« $\frac{1}{x(x + 1)}$ » soustrait les fractions au lieu de les ajouter (pour $x = 1$ : $\frac{1}{2}$).")
Q("e2-01", 2, "al", r"Résous $3(x - 2) = 5x + 4$.",
  r"$x = -5$", [r"$x = 5$", r"$x = -3$", r"$x = \frac{5}{4}$"],
  r"$3x - 6 = 5x + 4$, donc $3x - 5x = 4 + 6$, soit $-2x = 10$ et $x = -5$. Contrôle : $3 \times (-7) = -21$ et $5 \times (-5) + 4 = -21$. "
  r"« $x = 5$ » perd le signe en divisant par $-2$. « $x = -3$ » oublie de multiplier le 2 par 3 ($3x - 2$). "
  r"« $x = \frac{5}{4}$ » passe $5x$ à gauche sans changer son signe ($8x = 10$).")
Q("e2-02", 2, "al", r"Résous $5 - 2x \leq 3x + 20$.",
  r"$[-3 ; +\infty[$", [r"$]-\infty ; -3]$", r"$[3 ; +\infty[$", r"$]-3 ; +\infty[$"],
  r"$-2x - 3x \leq 20 - 5$, soit $-5x \leq 15$. On divise par $-5$ (négatif) : le sens change, $x \geq -3$, c'est-à-dire $[-3 ; +\infty[$. Contrôle avec $x = 0$ : $5 \leq 20$, vrai. "
  r"« $]-\infty ; -3]$ » oublie de changer le sens. « $[3 ; +\infty[$ » se trompe de signe ($15 \div (-5) = -3$). "
  r"« $]-3 ; +\infty[$ » exclut $-3$, alors que l'inégalité est large : pour $x = -3$, on a $11 \leq 11$.")
Q("e2-03", 2, "al", r"Quelles sont les solutions de $(2x + 6)(5 - x) = 0$ ?",
  r"$-3$ et $5$", [r"$3$ et $-5$", r"$-6$ et $5$", r"$-3$ et $-5$"],
  r"Un produit est nul si l'un des facteurs est nul : $2x + 6 = 0$ donne $x = -3$ ; $5 - x = 0$ donne $x = 5$. "
  r"« $3$ et $-5$ » se trompe de signe dans les deux équations. « $-6$ et $5$ » oublie de diviser par 2. "
  r"« $-3$ et $-5$ » lit $5 - x = 0$ comme $x + 5 = 0$.")
Q("p2-01", 2, "ic", "Le prix d'une paire de baskets augmente de 20 %, puis baisse de 20 %. Au total, le prix :",
  "baisse de 4 %", ["ne change pas", "augmente de 4 %", "baisse de 0,4 %"],
  r"Évolutions successives : on multiplie les coefficients, $1{,}2 \times 0{,}8 = 0{,}96 = 1 - 0{,}04$. Le prix baisse de 4 %. Exemple : 100 € → 120 € → 96 €. "
  r"« ne change pas » ajoute $+20$ et $-20$ ; or la baisse porte sur un prix plus grand. « augmente de 4 % » se trompe de sens : $0{,}96 < 1$. "
  r"« baisse de 0,4 % » lit mal 0,96 : $1 - 0{,}96 = 0{,}04 = 4\,\%$.")
Q("p2-02", 2, "ic", "Le prix d'un forfait mobile baisse de 20 %. De quel pourcentage faut-il l'augmenter pour revenir au prix de départ ?",
  "25 %", ["20 %", "80 %", "120 %"],
  r"Coefficient de la baisse : 0,8. Pour revenir, il faut le coefficient inverse : $\frac{1}{0{,}8} = 1{,}25$, soit +25 %. Exemple : 20 € → 16 € → 20 €. "
  r"« 20 % » : $16 \times 1{,}2 = 19{,}20$ €, pas assez, car les 20 % portent sur 16 €. « 80 % » est ce qui reste après la baisse. "
  r"« 120 % » confond taux et coefficient : une hausse de 120 % multiplierait le prix par 2,2 (20 € → 44 €).")
Q("p2-03", 2, "ae", "Lesquelles de ces opérations augmentent un prix de 50 % ?",
  ["multiplier le prix par 1,5", "ajouter au prix la moitié du prix", "multiplier le prix par 3, puis diviser par 2"],
  ["multiplier le prix par 0,5", "ajouter 50 € au prix", "multiplier le prix par 50"],
  r"+50 % donne le coefficient $1 + 0{,}5 = 1{,}5$. Ajouter la moitié revient au même ($p + 0{,}5p$), et $\frac{3}{2} = 1{,}5$. "
  r"« multiplier par 0,5 » divise le prix par 2 (baisse de 50 %). « ajouter 50 € » ne fait +50 % que pour un prix de 100 €. "
  r"« multiplier par 50 » ferait +4 900 %.")
Q("f2-01", 2, "fv", "Une fonction $f$ est définie sur $[-2 ; 6]$. Sa courbe est tracée sans lever le crayon. Son tableau de variations :"
  + variations(["−2", "1", "6"], ["3", "−4", "2"], ["↘", "↗"])
  + "($f$ décroît de 3 à $-4$, puis croît de $-4$ à 2.) Combien de solutions l'équation $f(x) = 0$ a-t-elle sur $[-2 ; 6]$ ?",
  "2", ["1", "0", "3"],
  r"Sur $[-2 ; 1]$, $f$ descend de 3 à $-4$ : elle passe une fois par 0. Sur $[1 ; 6]$, elle monte de $-4$ à 2 : elle repasse une fois par 0. Total : 2. "
  r"« 1 » ne regarde qu'une des deux parties. « 0 » cherche 0 parmi les nombres du tableau : il n'y est pas, mais $f$ le traverse. "
  r"« 3 » compte les nombres de la ligne $x$.")
Q("f2-02", 2, "fr", r"Pour quels réels $x$ a-t-on $(x - 2)(x + 3) < 0$ ?",
  r"$]-3 ; 2[$", [r"$]-\infty ; -3[ \cup ]2 ; +\infty[$", r"$]-2 ; 3[$", r"$[-3 ; 2]$"],
  r"Tableau de signes : $x - 2$ change de signe en 2, $x + 3$ en $-3$. Le produit est négatif quand les deux facteurs ont des signes contraires, c'est-à-dire entre $-3$ et 2. Contrôle avec 0 : $(-2) \times 3 = -6 < 0$. "
  r"« $]-\infty ; -3[ \cup ]2 ; +\infty[$ » donne là où le produit est positif. « $]-2 ; 3[$ » se trompe de signe sur les valeurs qui annulent. "
  r"« $[-3 ; 2]$ » inclut $-3$ et 2, où le produit vaut 0, qui n'est pas strictement négatif.")
Q("f2-03", 2, "fr", r"On pose $g(x) = \frac{3}{x - 5}$. Quel est l'ensemble de définition de $g$ ?",
  r"$\mathbb{R}$ privé de $5$", [r"$\mathbb{R}$ privé de $-5$", r"$\mathbb{R}$ privé de $0$", r"$]5 ; +\infty[$"],
  r"On ne peut pas diviser par 0. $x - 5 = 0$ pour $x = 5$ : seul 5 est interdit. "
  r"« privé de $-5$ » se trompe de signe : pour $x = -5$, on divise par $-10$, c'est permis. "
  r"« privé de 0 » pense à la fonction inverse : $g(0) = -\frac{3}{5}$ existe. « $]5 ; +\infty[$ » confond avec une racine carrée : $g(0)$ existe pourtant.")
Q("r2-01", 2, "fr", r"Pour quels réels $x$ a-t-on $x^2 \leq 9$ ?",
  r"$[-3 ; 3]$", [r"$]-\infty ; 3]$", r"$[0 ; 3]$", r"$]-\infty ; -3] \cup [3 ; +\infty[$"],
  r"Sur la parabole $y = x^2$, les points situés sous la droite $y = 9$, ou sur elle, ont une abscisse entre $-3$ et 3. Contrôle : $(-2)^2 = 4 \leq 9$, mais $(-4)^2 = 16 > 9$. "
  r"« $]-\infty ; 3]$ » oublie que $(-4)^2 = 16$. « $[0 ; 3]$ » oublie les négatifs comme $-2$. "
  r"« $]-\infty ; -3] \cup [3 ; +\infty[$ » donne les solutions de $x^2 \geq 9$.")
Q("r2-02", 2, "fv", r"Quand $x$ va de 2 à 5, quelle est la plus grande valeur prise par $\frac{1}{x}$ ?",
  r"$\frac{1}{2}$", [r"$\frac{1}{5}$", r"$5$", r"$2$"],
  r"La fonction inverse est décroissante sur $]0 ; +\infty[$ : plus $x$ est grand, plus $\frac{1}{x}$ est petit. La plus grande valeur est donc pour $x = 2$ : $\frac{1}{2}$. "
  r"« $\frac{1}{5}$ » est la plus petite valeur (pour $x = 5$). « 5 » et « 2 » donnent des valeurs de $x$, pas de $\frac{1}{x}$.")
Q("r2-03", 2, "fr", r"Quelles sont les solutions de $|x| = 5$ ?",
  r"$-5$ et $5$", [r"$5$ seulement", r"$-5$ seulement", "aucune solution"],
  r"$|x|$ est la distance de $x$ à 0. Deux nombres sont à distance 5 de 0 : $5$ et $-5$. "
  r"« 5 seulement » oublie que $|-5| = 5$. « $-5$ seulement » oublie que $|5| = 5$. "
  r"« aucune solution » serait vrai pour $|x| = -5$ (une distance n'est jamais négative), pas ici.")
Q("v2-01", 2, "ve", r"Lesquels de ces vecteurs sont colinéaires à $\vec{u}(2 ; -3)$ ?",
  [r"$(-4 ; 6)$", r"$(1 ; -1{,}5)$", r"$(6 ; -9)$"], [r"$(3 ; 2)$", r"$(-2 ; -3)$", r"$(4 ; -1)$"],
  r"Colinéaires : coordonnées proportionnelles, ou déterminant nul. $(-4 ; 6) = -2\vec{u}$, $(1 ; -1{,}5) = \frac{1}{2}\vec{u}$, $(6 ; -9) = 3\vec{u}$. "
  r"« $(3 ; 2)$ » échange les coordonnées et un signe : $\det = 2 \times 2 - (-3) \times 3 = 13 \neq 0$. "
  r"« $(-2 ; -3)$ » ne change le signe que de la première : $\det = 2 \times (-3) - (-3) \times (-2) = -12$. "
  r"« $(4 ; -1)$ » ajoute 2 à chaque coordonnée : on doit multiplier, pas ajouter.")
Q("v2-02", 2, "ve", r"Dans un repère orthonormé, on donne $A(-1 ; 2)$ et $B(5 ; -6)$. Combien vaut la distance $AB$ ?",
  "10", ["14", "100", r"$\sqrt{32}$"],
  r"$AB = \sqrt{(x_B - x_A)^2 + (y_B - y_A)^2} = \sqrt{6^2 + (-8)^2} = \sqrt{36 + 64} = \sqrt{100} = 10$. "
  r"« 14 » ajoute les écarts 6 et 8 sans passer par les carrés. « 100 » oublie la racine carrée. "
  r"« $\sqrt{32}$ » ajoute les coordonnées au lieu de les soustraire : $(5 - 1)^2 + (-6 + 2)^2 = 32$.")
Q("v2-03", 2, "dr", r"Quelle est l'équation réduite de la droite passant par $A(2 ; 1)$ et $B(4 ; 7)$ ?",
  r"$y = 3x - 5$", [r"$y = 3x + 1$", r"$y = \frac{1}{3}x + \frac{1}{3}$", r"$y = 3x - 2$"],
  r"Pente : $m = \frac{7 - 1}{4 - 2} = 3$. Puis $A$ est sur la droite : $1 = 3 \times 2 + p$, donc $p = -5$. Contrôle avec $B$ : $3 \times 4 - 5 = 7$. "
  r"« $y = 3x + 1$ » prend l'ordonnée de $A$ pour l'ordonnée à l'origine. « $y = \frac{1}{3}x + \frac{1}{3}$ » met la pente à l'envers. "
  r"« $y = 3x - 2$ » oublie de multiplier la pente par $x_A$ : $p = 1 - 3$.")
Q("s2-01", 2, "ic", r"La température moyenne d'une semaine est 20 °C. Pour passer en degrés Fahrenheit, on calcule $1{,}8 \times C + 32$ pour chaque valeur $C$. Quelle est la moyenne en °F ?",
  "68 °F", ["36 °F", "52 °F", "93,6 °F"],
  r"Linéarité de la moyenne : si chaque valeur devient $1{,}8 \times C + 32$, la moyenne devient $1{,}8 \times 20 + 32 = 36 + 32 = 68$. "
  r"« 36 » oublie d'ajouter 32. « 52 » oublie de multiplier par 1,8. « 93,6 » ajoute 32 avant de multiplier : $(20 + 32) \times 1{,}8$.")
Q("s2-02", 2, "ic", "Sur 4 contrôles, Noé a 12 de moyenne. Il a 17 au 5e contrôle (même coefficient). Quelle est sa nouvelle moyenne ?",
  "13", ["14,5", "16,25", "29"],
  r"Somme des 4 notes : $4 \times 12 = 48$. Nouvelle somme : $48 + 17 = 65$, pour 5 notes : $\frac{65}{5} = 13$. "
  r"« 14,5 » fait la moyenne de 12 et 17, comme si l'ancienne moyenne ne comptait que pour une note. "
  r"« 16,25 » divise 65 par 4 au lieu de 5. « 29 » ajoute 12 et 17 sans diviser.")
Q("b2-01", 2, "cr", "Voici les 200 élèves d'un lycée. L : « porte des lunettes » ; I : « joue d'un instrument »." + TAB_LUNETTES
  + "On choisit au hasard un élève parmi ceux qui portent des lunettes. Quelle est la probabilité qu'il joue d'un instrument ?",
  "0,36", ["0,3", "0,09", "0,25"],
  r"On se limite aux 50 élèves à lunettes, dont 18 jouent d'un instrument : $P_L(I) = \frac{18}{50} = 0{,}36$. "
  r"« 0,3 » divise par les 60 musiciens : $\frac{18}{60} = P_I(L)$, la probabilité inverse. "
  r"« 0,09 » divise par les 200 élèves : $P(I \cap L)$. « 0,25 » est $P(L) = \frac{50}{200}$.")
Q("b2-02", 2, "pr", r"Dans un arbre : $P(A) = 0{,}6$ ; $P_A(B) = 0{,}3$ ; $P_{\overline{A}}(B) = 0{,}5$. Que vaut $P(\overline{A} \cap B)$ ?",
  "0,2", ["0,3", "0,5", "0,38"],
  r"$P(\overline{A}) = 1 - 0{,}6 = 0{,}4$. Sur le chemin $\overline{A}$ puis $B$ : $0{,}4 \times 0{,}5 = 0{,}2$. "
  r"« 0,3 » multiplie $P(A)$ par $0{,}5$ : mauvais chemin. « 0,5 » recopie $P_{\overline{A}}(B)$ sans multiplier. "
  r"« 0,38 » ajoute les deux chemins qui mènent à $B$ ($0{,}18 + 0{,}2$) : c'est $P(B)$, pas $P(\overline{A} \cap B)$.")
Q("a2-01", 2, "py", "Qu'affiche ce programme Python ?<br>"
  + code("n = 1", "k = 0", "while n < 100:", "    n = n * 3", "    k = k + 1", "print(k)"),
  "5", ["4", "243", "81"],
  r"<code>n</code> prend les valeurs 1, 3, 9, 27, 81, 243. La boucle s'arrête quand <code>n</code> atteint 243 (plus de 100), après 5 tours : <code>k</code> vaut 5. "
  r"« 4 » arrête la boucle à 81, mais $81 < 100$ : il faut encore un tour. « 243 » est la valeur de <code>n</code>, pas de <code>k</code>. "
  r"« 81 » est la dernière valeur de <code>n</code> plus petite que 100.")
Q("a2-02", 2, "pf", "Ce programme Python devait calculer une moyenne :<br>"
  + code("def moyenne(a, b, c):", "    return a + b + c / 3")
  + "<br>Que renvoie <code>moyenne(3, 6, 9)</code> ?",
  "12.0", ["6.0", "18", "3.0"],
  r"Python respecte les priorités : seule <code>c</code> est divisée par 3. On obtient $3 + 6 + \frac{9}{3} = 12$. Il fallait écrire <code>(a + b + c) / 3</code>. "
  r"La division <code>/</code> donne toujours un flottant : <code>9 / 3</code> vaut <code>3.0</code>, donc la fonction renvoie <code>12.0</code> (et non <code>12</code>). "
  r"« 6.0 » est la vraie moyenne, que la fonction ne calcule pas. « 18 » oublie la division (sans division, le résultat serait l'entier 18). « 3.0 » donne seulement <code>c / 3</code>.")
Q("k2-01", 2, "lo", "On donne la phrase vraie : « Si un entier est multiple de 6, alors il est pair. » Quelle est sa réciproque, et est-elle vraie ?",
  "« Si un entier est pair, alors il est multiple de 6 » : elle est fausse",
  ["« Si un entier est pair, alors il est multiple de 6 » : elle est vraie",
   "« Si un entier n'est pas pair, alors il n'est pas multiple de 6 » : elle est vraie",
   "« Si un entier n'est pas multiple de 6, alors il n'est pas pair » : elle est fausse"],
  r"La réciproque de « si P, alors Q » est « si Q, alors P ». Elle est fausse : 4 est pair mais pas multiple de 6 (contre-exemple). "
  r"« … : elle est vraie » se trompe sur le contre-exemple 4. « Si un entier n'est pas pair… » est la <b>contraposée</b> : elle est vraie, mais ce n'est pas la réciproque. "
  r"« Si un entier n'est pas multiple de 6… » ajoute deux négations sans échanger : ce n'est pas la réciproque (et 4 la rend fausse).")

# ---------------------------------------------------------------------------
# NIVEAU 3 — Problèmes et défis (28 + 3 ajoutées en fin de fichier)
# ---------------------------------------------------------------------------
Q("n3-01", 3, "al", r"$\frac{5^{3} \times 5^{-5}}{5^{-4}}$ est égal à :",
  r"$5^{2}$", [r"$5^{-6}$", r"$5^{-2}$", r"$5^{12}$"],
  r"Au numérateur, $5^{3 + (-5)} = 5^{-2}$. Puis on divise : $5^{-2 - (-4)} = 5^{-2 + 4} = 5^{2} = 25$. "
  r"« $5^{-6}$ » soustrait $-4$ en oubliant que « moins moins » donne « plus » ($-2 - 4$). « $5^{-2}$ » oublie le dénominateur. "
  r"« $5^{12}$ » ajoute 3, 5 et 4 en oubliant tous les signes.")
Q("n3-02", 3, "an", r"Une carte mémoire contient $2 \times 10^{12}$ octets. Une photo occupe $4 \times 10^{6}$ octets. Combien de photos peut-on y mettre ?",
  r"$5 \times 10^{5}$", [r"$8 \times 10^{18}$", r"$5 \times 10^{6}$", r"$5 \times 10^{2}$"],
  r"On divise : $\frac{2}{4} \times 10^{12 - 6} = 0{,}5 \times 10^{6} = 5 \times 10^{5}$, soit 500 000 photos. "
  r"« $8 \times 10^{18}$ » multiplie au lieu de diviser. « $5 \times 10^{6}$ » écrit $0{,}5$ comme 5 sans corriger la puissance : $0{,}5 = 5 \times 10^{-1}$. "
  r"« $5 \times 10^{2}$ » divise les exposants ($12 \div 6$) au lieu de les soustraire.")
Q("n3-03", 3, "ar", r"$n$ est un entier impair. Lesquels de ces nombres sont <b>toujours</b> impairs ?",
  [r"$n^2$", r"$3n$", r"$n + 2$"], [r"$n + 1$", r"$n^2 + 1$", r"$5n + 1$"],
  r"On écrit $n = 2k + 1$. $n^2 = 4k^2 + 4k + 1 = 2(2k^2 + 2k) + 1$ : impair. $3n = 6k + 3 = 2(3k + 1) + 1$ : impair. $n + 2 = 2(k + 1) + 1$ : impair. "
  r"« $n + 1$ » est pair : $2k + 2$. « $n^2 + 1$ » est pair, car $n^2$ est impair. « $5n + 1$ » est pair : $5n$ est impair, et impair + 1 donne pair.")
Q("l3-01", 3, "an", r"Factorise $(2x + 1)^2 - (x + 3)^2$.",
  r"$(x - 2)(3x + 4)$", [r"$(x + 4)(3x + 4)$", r"$(x - 2)(x + 4)$", r"$(-x + 2)(3x + 4)$"],
  r"$a^2 - b^2 = (a - b)(a + b)$ avec $a = 2x + 1$ et $b = x + 3$. $a - b = 2x + 1 - x - 3 = x - 2$ et $a + b = 3x + 4$. "
  r"« $(x + 4)(3x + 4)$ » enlève la parenthèse $-(x + 3)$ sans changer le signe du 3. "
  r"« $(x - 2)(x + 4)$ » se trompe dans la somme : $2x + x = 3x$. "
  r"« $(-x + 2)(3x + 4)$ » calcule $b - a$ au lieu de $a - b$ : il redonne l'opposé.")
Q("l3-02", 3, "al", r"On a $3x + 2y = 12$. Exprime $y$ en fonction de $x$.",
  r"$y = -\frac{3}{2}x + 6$", [r"$y = -3x + 6$", r"$y = \frac{3}{2}x + 6$", r"$y = -3x + 10$"],
  r"$2y = 12 - 3x$, puis on divise <b>tout</b> par 2 : $y = 6 - \frac{3}{2}x$. Contrôle avec $x = 2$ : $y = 3$, et $6 + 6 = 12$. "
  r"« $y = -3x + 6$ » divise 12 par 2 mais pas $3x$. « $y = \frac{3}{2}x + 6$ » oublie que $3x$ change de signe en passant à droite. "
  r"« $y = -3x + 10$ » soustrait 2 au lieu de diviser par 2.")
Q("l3-03", 3, "al", r"Résous $\frac{2x - 1}{x + 3} = 1$.",
  r"$x = 4$", [r"$x = -3$", r"$x = \frac{1}{2}$", r"$x = 2$"],
  r"Il faut $x \neq -3$. On multiplie par $x + 3$ : $2x - 1 = x + 3$, donc $x = 4$. Contrôle : $\frac{7}{7} = 1$. "
  r"« $x = -3$ » est justement la valeur interdite (division par 0). « $x = \frac{1}{2}$ » annule le numérateur : le quotient vaut alors 0, pas 1. "
  r"« $x = 2$ » oublie de changer le signe du $-1$ en le passant à droite ($x = 3 - 1$).")
Q("e3-01", 3, "re", "La température d'un aquarium doit rester à 25 °C, à 1,5 °C près. Quelle inéquation traduit cette condition pour la température $T$ ?",
  r"$|T - 25| \leq 1{,}5$", [r"$|T + 25| \leq 1{,}5$", r"$|T - 1{,}5| \leq 25$", r"$T - 25 \leq 1{,}5$"],
  r"« À 1,5 près » : la distance entre $T$ et 25 est au plus 1,5, soit $|T - 25| \leq 1{,}5$, c'est-à-dire $T$ dans $[23{,}5 ; 26{,}5]$. "
  r"« $|T + 25|$ » mesure la distance à $-25$. « $|T - 1{,}5| \leq 25$ » échange le centre et l'écart. "
  r"« $T - 25 \leq 1{,}5$ » oublie la limite basse : 10 °C la vérifierait.")
Q("e3-02", 3, "lo", r"On donne $A = [-2 ; 5]$ et $B = ]3 ; 8]$. Quel est l'ensemble $A \cap B$ ?",
  r"$]3 ; 5]$", [r"$[-2 ; 8]$", r"$[3 ; 5]$", r"$]3 ; 5[$"],
  r"$A \cap B$ (« A inter B ») contient les nombres qui sont dans $A$ <b>et</b> dans $B$ : plus grands que 3 (strictement) et au plus 5. "
  r"« $[-2 ; 8]$ » est la réunion $A \cup B$ (dans $A$ <b>ou</b> dans $B$). « $[3 ; 5]$ » inclut 3, qui n'est pas dans $B$. "
  r"« $]3 ; 5[$ » exclut 5, qui est dans $A$ et dans $B$.")
Q("e3-03", 3, "al", "Forfait A : 15 € par mois. Forfait B : 6 € par mois plus 0,50 € par Go. Pour quelles consommations $g$ (en Go, avec $g \\geq 0$) le forfait B coûte-t-il au plus autant que le A ?",
  r"$0 \leq g \leq 18$", [r"$g \geq 18$", r"$0 \leq g \leq 30$", r"$0 \leq g \leq 42$"],
  r"B coûte $6 + 0{,}5g$. On veut $6 + 0{,}5g \leq 15$, donc $0{,}5g \leq 9$ et $g \leq 18$. Contrôle : 18 Go coûtent $6 + 9 = 15$ €. "
  r"« $g \geq 18$ » renverse le sens : au-delà de 18 Go, B devient plus cher. « $0 \leq g \leq 30$ » oublie les 6 € fixes ($15 \div 0{,}5$). "
  r"« $0 \leq g \leq 42$ » ajoute les 6 € au lieu de les retirer ($(15 + 6) \div 0{,}5$).")
Q("p3-01", 3, "ic", "Dans un lycée, 40 % des élèves sont en Seconde. Parmi les élèves de Seconde, 25 % font du théâtre. Quelle part des élèves du lycée est en Seconde et fait du théâtre ?",
  "10 %", ["65 %", "15 %", "62,5 %"],
  r"Pourcentage de pourcentage : 25 % de 40 %, soit $0{,}25 \times 0{,}4 = 0{,}1 = 10\,\%$. Exemple : sur 1 000 élèves, 400 en Seconde, dont 100 au théâtre. "
  r"« 65 % » ajoute les pourcentages. « 15 % » les soustrait. « 62,5 % » divise 25 par 40.")
Q("p3-02", 3, "ic", "Une chaîne vidéo gagne 10 % d'abonnés en janvier, puis 20 % en février. Quelle est l'évolution sur les deux mois ?",
  "hausse de 32 %", ["hausse de 30 %", "hausse de 132 %", "hausse de 20 %"],
  r"On multiplie les coefficients : $1{,}1 \times 1{,}2 = 1{,}32$, soit +32 %. Exemple : 1 000 abonnés → 1 100 → 1 320. "
  r"« 30 % » ajoute les taux ; or les 20 % de février portent sur un nombre déjà augmenté. "
  r"« 132 % » prend le coefficient 1,32 pour le taux. « 20 % » ne garde que février.")
Q("p3-03", 3, "ae", "Un téléphone perd 25 % de sa valeur chaque année. Après 2 ans, il vaut 450 €. Combien valait-il neuf ?",
  "800 €", ["675 €", "703,13 €", "900 €"],
  r"Chaque année, la valeur est multipliée par 0,75. En 2 ans : $\times 0{,}75^2 = \times 0{,}5625$. Valeur neuve $= 450 \div 0{,}5625 = 800$ €. Contrôle : 800 → 600 → 450. "
  r"« 675 € » ajoute 50 % à 450. « 703,13 € » multiplie deux fois par 1,25 : remonter de 25 % ne compense pas une baisse de 25 %. "
  r"« 900 € » divise par 0,5, comme si la perte était de 50 % en tout ; or $0{,}75^2 \neq 0{,}5$.")
Q("f3-01", 3, "fv", r"On fabrique un enclos rectangulaire avec 40 m de grillage. Si un côté mesure $x$ m, l'aire est $A(x) = x(20 - x)$, et on admet que $A(x) = 100 - (x - 10)^2$. Quelle est l'aire maximale ?",
  "100 m²", ["10 m²", "400 m²", "75 m²"],
  r"$(x - 10)^2 \geq 0$, donc $A(x) \leq 100$, et $A(10) = 100$. L'aire maximale est 100 m², pour un carré de 10 m de côté. "
  r"« 10 m² » donne la valeur de $x$ où le maximum est atteint, pas l'aire. « 400 m² » calcule $20^2$ : avec $x = 20$, l'autre côté vaut 0. "
  r"« 75 m² » est l'aire pour $x = 5$ ($5 \times 15$), pas la plus grande.")
Q("f3-02", 3, "fr", r"Pour quels réels $x$ a-t-on $\frac{x - 4}{x + 1} \geq 0$ ?",
  r"$]-\infty ; -1[ \cup [4 ; +\infty[$", [r"$]-\infty ; -1] \cup [4 ; +\infty[$", r"$]-1 ; 4]$", r"$[4 ; +\infty[$"],
  r"Tableau de signes : $x - 4$ s'annule en 4, $x + 1$ en $-1$. Le quotient est positif quand les deux ont le même signe : avant $-1$ ou après 4. "
  r"4 est compris (le quotient vaut 0) ; $-1$ est exclu (on ne divise pas par 0). "
  r"« $]-\infty ; -1] \cup [4 ; +\infty[$ » garde la valeur interdite $-1$. « $]-1 ; 4]$ » donne là où le quotient est négatif. "
  r"« $[4 ; +\infty[$ » oublie les $x$ plus petits que $-1$ : pour $x = -2$, $\frac{-6}{-1} = 6 \geq 0$.")
Q("f3-03", 3, "fr", r"On a $f(x) = x^2$ et $g(x) = 2x + 3$. On admet que $x^2 - 2x - 3 = (x - 3)(x + 1)$. En quels $x$ les courbes de $f$ et $g$ se coupent-elles ?",
  r"$-1$ et $3$", [r"$1$ et $-3$", r"$3$ seulement", r"$-1$ seulement"],
  r"Les courbes se coupent quand $f(x) = g(x)$ : $x^2 = 2x + 3 \iff x^2 - 2x - 3 = 0 \iff (x - 3)(x + 1) = 0$, soit $x = 3$ ou $x = -1$. "
  r"Contrôle : $f(3) = 9 = g(3)$ et $f(-1) = 1 = g(-1)$. « $1$ et $-3$ » se trompe de signes : $f(1) = 1$ mais $g(1) = 5$. "
  r"« 3 seulement » et « $-1$ seulement » oublient une des deux solutions de l'équation produit nul.")
Q("r3-01", 3, "fv", r"On pose $a = 0{,}7$. Range $a$, $a^2$ et $\sqrt{a}$ dans l'ordre croissant.",
  r"$a^2 < a < \sqrt{a}$", [r"$\sqrt{a} < a < a^2$", r"$a < a^2 < \sqrt{a}$", r"$a^2 < \sqrt{a} < a$"],
  r"Entre 0 et 1, élever au carré fait diminuer ($0{,}7^2 = 0{,}49$), et prendre la racine fait augmenter ($\sqrt{0{,}7} \approx 0{,}84$). "
  r"« $\sqrt{a} < a < a^2$ » applique la règle des nombres plus grands que 1 (comme $\sqrt{4} < 4 < 16$). "
  r"« $a < a^2 < \sqrt{a}$ » croit qu'un carré est toujours plus grand. « $a^2 < \sqrt{a} < a$ » croit qu'une racine est toujours plus petite.")
Q("r3-02", 3, "fr", r"Pour quels réels $x$ a-t-on $\sqrt{x} < 3$ ?",
  r"$[0 ; 9[$", [r"$]-\infty ; 9[$", r"$[0 ; 3[$", r"$[0 ; 9]$"],
  r"$\sqrt{x}$ existe pour $x \geq 0$. La fonction racine est croissante : $\sqrt{x} < 3 \iff x < 9$. Donc $[0 ; 9[$. "
  r"« $]-\infty ; 9[$ » oublie que $\sqrt{-1}$ n'existe pas. « $[0 ; 3[$ » oublie d'élever 3 au carré : $\sqrt{5} \approx 2{,}24 < 3$. "
  r"« $[0 ; 9]$ » inclut 9 : $\sqrt{9} = 3$, qui n'est pas strictement plus petit que 3.")
Q("r3-03", 3, "fr", r"Pour quels réels $x$ non nuls a-t-on $\frac{1}{x} > 2$ ?",
  r"$]0 ; \frac{1}{2}[$", [r"$]\frac{1}{2} ; +\infty[$", r"$]-\infty ; \frac{1}{2}[$", r"$]2 ; +\infty[$"],
  r"Si $x < 0$, $\frac{1}{x}$ est négatif : impossible. Si $x > 0$, la fonction inverse est décroissante : $\frac{1}{x} > 2 \iff x < \frac{1}{2}$. Donc $]0 ; \frac{1}{2}[$. Contrôle : $\frac{1}{0{,}25} = 4 > 2$. "
  r"« $]\frac{1}{2} ; +\infty[$ » oublie que l'inverse renverse l'ordre ($\frac{1}{1} = 1 < 2$). "
  r"« $]-\infty ; \frac{1}{2}[$ » oublie les négatifs ($\frac{1}{-1} = -1$). « $]2 ; +\infty[$ » ne passe pas à l'inverse ($\frac{1}{3} < 2$).")
Q("v3-01", 3, "ve", r"Pour quelle valeur de $k$ les vecteurs $\vec{u}(2 ; -6)$ et $\vec{v}(-3 ; k)$ sont-ils colinéaires ?",
  r"$k = 9$", [r"$k = -9$", r"$k = 18$", r"$k = 1$"],
  r"Déterminant nul : $2 \times k - (-6) \times (-3) = 2k - 18 = 0$, donc $k = 9$. Contrôle : $\vec{v} = -1{,}5\,\vec{u}$ donne $-1{,}5 \times (-6) = 9$. "
  r"« $k = -9$ » se trompe de signe : $(-6) \times (-3) = +18$. « $k = 18$ » oublie de diviser par 2. "
  r"« $k = 1$ » mélange les coordonnées dans le déterminant ($2 \times (-3) - (-6) \times k$) ; la formule est $xy' - yx'$.")
Q("v3-02", 3, "dr", r"Quel est le point d'intersection des droites d'équations $y = 2x - 1$ et $y = -x + 5$ ?",
  r"$(2 ; 3)$", [r"$(3 ; 2)$", r"$(\frac{4}{3} ; \frac{5}{3})$", r"$(2 ; 7)$"],
  r"On égalise : $2x - 1 = -x + 5 \iff 3x = 6 \iff x = 2$. Puis $y = 2 \times 2 - 1 = 3$. Contrôle sur l'autre droite : $-2 + 5 = 3$. "
  r"« $(3 ; 2)$ » échange $x$ et $y$ : pour $x = 3$, la première droite donne $y = 5$. « $(\frac{4}{3} ; \frac{5}{3})$ » passe le $-1$ à droite sans changer son signe ($3x = 4$). "
  r"« $(2 ; 7)$ » calcule $y$ avec $x + 5$ au lieu de $-x + 5$.")
Q("v3-03", 3, "ve", r"On donne $A(1 ; 2)$, $B(3 ; 5)$ et $C(7 ; k)$. Pour quelle valeur de $k$ ces trois points sont-ils alignés ?",
  r"$k = 11$", [r"$k = 9$", r"$k = 6$", r"$k = 10{,}5$"],
  r"$\overrightarrow{AB}(2 ; 3)$ et $\overrightarrow{AC}(6 ; k - 2)$ doivent être colinéaires : $2(k - 2) - 3 \times 6 = 0$, donc $k - 2 = 9$ et $k = 11$. "
  r"On peut aussi voir que $\overrightarrow{AC} = 3\overrightarrow{AB}$. « $k = 9$ » oublie de retirer $y_A$ : c'est $k - 2$ qui vaut 9. "
  r"« $k = 6$ » écrit la proportion à l'envers ($\frac{k - 2}{6} = \frac{2}{3}$). « $k = 10{,}5$ » multiplie $x_C$ par la pente $\frac{3}{2}$, comme si la droite passait par l'origine ; or elle passe par $A(1 ; 2)$.")
Q("s3-01", 3, "ic", "Durée du trajet de 20 élèves, regroupée en classes :" + TAB_CLASSES
  + "On suppose que dans chaque classe, les durées sont réparties de façon uniforme. Quelle est la durée moyenne estimée ?",
  "14 min", ["9 min", "15 min", "19 min"],
  r"On remplace chaque classe par son centre (5, 15 et 25) : $\frac{6 \times 5 + 10 \times 15 + 4 \times 25}{20} = \frac{30 + 150 + 100}{20} = \frac{280}{20} = 14$. "
  r"« 9 min » prend la borne de gauche de chaque classe (0, 10, 20). « 19 min » prend la borne de droite (10, 20, 30). "
  r"« 15 min » fait la moyenne des trois centres sans tenir compte des effectifs.")
Q("s3-02", 3, "ic", "Deux basketteurs ont joué 10 matchs. Ambre a marqué 15 points en moyenne, avec un écart type de 2 points. Bilal a marqué 15 points en moyenne, avec un écart type de 6 points. Quelle phrase est juste ?",
  "Les scores d'Ambre sont plus réguliers que ceux de Bilal",
  ["Bilal marque plus qu'Ambre en moyenne", "Les scores des deux joueurs sont aussi réguliers",
   "Les scores de Bilal sont plus réguliers, car son écart type est plus grand"],
  r"L'écart type mesure la dispersion autour de la moyenne : plus il est petit, plus les valeurs sont regroupées. 2 < 6 : Ambre est plus régulière. "
  r"« Bilal marque plus » : les moyennes sont égales (15 et 15). « aussi réguliers » regarde seulement les moyennes. "
  r"« Bilal plus régulier » lit l'écart type à l'envers : un grand écart type veut dire des scores très variables.")
Q("b3-01", 3, "pr", "Dans une ville, 50 personnes sur 1 000 ont une maladie. Un test est positif pour 45 des 50 malades et pour 95 personnes non malades. On choisit au hasard une personne dont le test est positif. Quelle est la probabilité qu'elle soit malade ?",
  r"$\frac{9}{28}$", [r"$\frac{9}{10}$", r"$\frac{9}{200}$", r"$\frac{7}{50}$"],
  r"Il y a $45 + 95 = 140$ tests positifs, dont 45 malades : $P_T(M) = \frac{45}{140} = \frac{9}{28} \approx 0{,}32$. Les « faux positifs » sont nombreux, car les non-malades sont nombreux. "
  r"« $\frac{9}{10}$ » calcule $\frac{45}{50} = P_M(T)$ : la probabilité d'un test positif <b>sachant</b> qu'on est malade (inversion du conditionnement). "
  r"« $\frac{9}{200}$ » divise par toute la ville : $\frac{45}{1\,000} = P(M \cap T)$. « $\frac{7}{50}$ » est la part des tests positifs, $\frac{140}{1\,000}$.")
Q("b3-02", 3, "pr", "Voici les 200 élèves d'un lycée. On note $S$ « l'élève est en Seconde » et $C$ « l'élève fait du sport en club »." + TAB_CLUB
  + "On choisit un élève au hasard. Quelles égalités sont justes ?",
  [r"$P(C) = 0{,}4$", r"$P_S(C) = 0{,}25$", r"$P(S \cap C) = 0{,}15$"],
  [r"$P_C(S) = 0{,}25$", r"$P(S) = 0{,}4$", r"$P(S \cap C) = 0{,}25$"],
  r"$P(C) = \frac{80}{200} = 0{,}4$. $P_S(C) = \frac{30}{120} = 0{,}25$ (on se limite aux Secondes). $P(S \cap C) = \frac{30}{200} = 0{,}15$. "
  r"« $P_C(S) = 0{,}25$ » inverse le conditionnement : $P_C(S) = \frac{30}{80} = 0{,}375$. "
  r"« $P(S) = 0{,}4$ » confond $S$ et $C$ : $P(S) = \frac{120}{200} = 0{,}6$. « $P(S \cap C) = 0{,}25$ » divise par 120 au lieu de 200.")
Q("a3-01", 3, "pf", "On lance un dé équilibré avec ce programme Python :<br>"
  + code("from random import randint", "def experience():", "    n = 0", "    for i in range(100):",
         "        if randint(1, 6) == 6:", "            n = n + 1", "    return n / 100")
  + "<br>Que renvoie <code>experience()</code> ?",
  "la fréquence des 6 sur 100 lancers", ["la probabilité exacte d'obtenir 6", "le nombre de 6 obtenus sur 100 lancers",
                                         "le nombre de lancers faits avant le premier 6"],
  r"La boucle fait 100 lancers ; <code>n</code> compte les 6 ; on renvoie <code>n / 100</code>, la fréquence. Elle change à chaque appel et se rapproche de $\frac{1}{6}$ quand on lance beaucoup (loi des grands nombres). "
  r"« la probabilité exacte » vaut $\frac{1}{6}$ et ne change pas : le programme, lui, simule. « le nombre de 6 » est <code>n</code>, mais on le divise par 100. "
  r"« avant le premier 6 » : la boucle ne s'arrête pas au premier 6, elle fait toujours 100 lancers.")
Q("a3-02", 3, "pf", "Que renvoie <code>plus_grand_multiple(50)</code> ?<br>"
  + code("def plus_grand_multiple(b):", "    m = 0", "    while m + 7 <= b:", "        m = m + 7", "    return m"),
  "49", ["56", "42", "7"],
  r"<code>m</code> avance de 7 en 7 tant que le multiple suivant ne dépasse pas 50 : 0, 7, 14, …, 42, 49. À 49, $49 + 7 = 56 > 50$ : la boucle s'arrête. On obtient le plus grand multiple de 7 inférieur ou égal à 50. "
  r"« 56 » fait un tour de trop ; or 56 dépasse 50. « 42 » s'arrête un tour trop tôt, alors que $42 + 7 = 49 \leq 50$. "
  r"« 7 » est le nombre de tours de boucle, pas la valeur de <code>m</code>.")
Q("k3-01", 3, "lo", "Laquelle de ces implications est vraie pour tous les réels $x$ ?",
  r"Si $x > 3$, alors $x^2 > 9$", [r"Si $x^2 > 9$, alors $x > 3$", r"Si $x^2 = 9$, alors $x = 3$",
                                    r"Si $x > -3$, alors $x^2 > 9$"],
  r"Si $x > 3$, $x$ est positif et la fonction carré est croissante sur $[0 ; +\infty[$ : $x^2 > 9$. "
  r"« Si $x^2 > 9$, alors $x > 3$ » est la réciproque, fausse : contre-exemple $x = -4$ ($16 > 9$). "
  r"« Si $x^2 = 9$, alors $x = 3$ » oublie $x = -3$. « Si $x > -3$… » est fausse pour $x = 0$ ($0 > 9$ est faux).")

# ---------------------------------------------------------------------------
# AJOUTS DE LA RELECTURE TIERCE (23/12/2026) : géométrie des automatismes (Pythagore, Thalès,
# trigonométrie, aires, volumes, conversions) et statistiques par classes (histogramme, classe
# médiane, quartiles). Écrites en fin de fichier pour ne pas changer la place des bonnes réponses
# des 112 premières questions ; le moteur les range dans leur niveau.
# ---------------------------------------------------------------------------
TAB_ECRAN = ("<table><tr><th>Durée (en heures)</th><th>Effectif</th></tr>"
             "<tr><td>[0 ; 2[</td><td>14</td></tr><tr><td>[2 ; 4[</td><td>10</td></tr>"
             "<tr><td>[4 ; 6[</td><td>12</td></tr><tr><td>[6 ; 8[</td><td>4</td></tr></table>")
TAB_BOITES = ("<table><tr><th></th><th>Min</th><th>Q1</th><th>Méd.</th><th>Q3</th><th>Max</th></tr>"
              "<tr><th>A</th><td>4</td><td>8</td><td>11</td><td>13</td><td>18</td></tr>"
              "<tr><th>B</th><td>6</td><td>10</td><td>11</td><td>12</td><td>15</td></tr></table>")

Q("g0-01", 0, "ag", "Un triangle est rectangle. Les deux côtés de l'angle droit mesurent 5 cm et 12 cm. Combien mesure l'hypoténuse ?",
  "13 cm", ["17 cm", "169 cm", r"$\sqrt{119}$ cm"],
  r"Théorème de Pythagore : le carré de l'hypoténuse est la somme des carrés des deux autres côtés. $5^2 + 12^2 = 25 + 144 = 169$, et $\sqrt{169} = 13$. "
  r"Contrôle : l'hypoténuse est le plus long côté, et $13 > 12$. « 17 cm » ajoute les longueurs sans passer par les carrés. "
  r"« 169 cm » oublie la racine carrée : 169 est le carré de l'hypoténuse. "
  r"« $\sqrt{119}$ cm » soustrait les carrés ($144 - 25$) : on ne soustrait que pour trouver un côté de l'angle droit.")
Q("g0-02", 0, "ag", "Un disque a un rayon de 3 cm. Quelle est son aire ?",
  r"$9\pi$ cm²", [r"$6\pi$ cm²", r"$3\pi$ cm²", r"$36\pi$ cm²"],
  r"Aire d'un disque : $\pi r^2 = \pi \times 3^2 = 9\pi$ cm², soit environ 28,3 cm². "
  r"« $6\pi$ » utilise la formule du périmètre, $2\pi r$ : c'est une longueur (en cm), pas une aire. "
  r"« $3\pi$ » oublie le carré du rayon. « $36\pi$ » met le diamètre (6 cm) à la place du rayon : $\pi \times 6^2$.")
Q("g0-03", 0, "ag", r"Le triangle $ABC$ est rectangle en $A$. Que vaut le cosinus de l'angle $\widehat{ABC}$ ?",
  r"$\frac{AB}{BC}$", [r"$\frac{AC}{BC}$", r"$\frac{AC}{AB}$", r"$\frac{BC}{AB}$"],
  r"Rectangle en $A$ : l'hypoténuse est $[BC]$, le côté opposé à l'angle droit. Pour l'angle de sommet $B$, le côté adjacent est $[AB]$ et le côté opposé est $[AC]$. "
  r"Cosinus = adjacent ÷ hypoténuse $= \frac{AB}{BC}$. « $\frac{AC}{BC}$ » est le sinus (opposé ÷ hypoténuse). "
  r"« $\frac{AC}{AB}$ » est la tangente (opposé ÷ adjacent). « $\frac{BC}{AB}$ » met la fraction à l'envers : elle dépasse 1, "
  r"or le cosinus d'un angle aigu est entre 0 et 1.")
Q("g1-01", 1, "ag", r"Dans le triangle $ABC$, le point $M$ est sur le segment $[AB]$, le point $N$ est sur le segment $[AC]$, et les droites $(MN)$ et $(BC)$ sont parallèles. "
  r"On sait que $AM = 3$ cm, $AB = 5$ cm et $BC = 10$ cm. Combien mesure $MN$ ?",
  "6 cm", ["8 cm", "4 cm", r"$\frac{50}{3}$ cm"],
  r"Théorème de Thalès : le triangle $AMN$ est une réduction du triangle $ABC$, donc $\frac{AM}{AB} = \frac{AN}{AC} = \frac{MN}{BC}$. "
  r"Ici $\frac{MN}{10} = \frac{3}{5}$, donc $MN = 10 \times \frac{3}{5} = 6$ cm. "
  r"« 8 cm » enlève à $BC$ l'écart $AB - AM = 2$ : Thalès parle de rapports (on multiplie), pas de différences. "
  r"« 4 cm » utilise $MB = 2$ au lieu de $AM$ ($10 \times \frac{2}{5}$) : $[MN]$ correspond à $[BC]$ dans les triangles de sommet $A$. "
  r"« $\frac{50}{3}$ cm » écrit le rapport à l'envers ($10 \times \frac{5}{3}$) : $MN$ serait plus long que $BC$, alors que $AMN$ est une réduction.")
Q("g1-02", 1, "as", "Deux classes ont eu le même contrôle (notes sur 20). Voici, pour chaque classe, les cinq nombres de la boîte à moustaches "
  "(Q1 et Q3 : premier et troisième quartiles ; Méd. : médiane) :" + TAB_BOITES + "Quelles phrases sont justes ?",
  ["Les deux classes ont la même médiane", "L'écart interquartile de la classe A est 5",
   "Au moins la moitié des élèves de B ont 11 ou plus"],
  ["L'étendue des notes de B est 15", "Les notes de A sont plus regroupées que celles de B",
   "L'écart interquartile de la classe B est 9"],
  r"Médiane : 11 dans les deux classes. Écart interquartile $= Q_3 - Q_1$ : $13 - 8 = 5$ pour A, $12 - 10 = 2$ pour B. "
  r"Au moins la moitié des valeurs sont supérieures ou égales à la médiane : c'est sa définition. "
  r"« L'étendue de B est 15 » donne le maximum ; l'étendue est max − min $= 15 - 6 = 9$. "
  r"« A plus regroupée » se trompe : l'écart interquartile (5 contre 2) et l'étendue (14 contre 9) de A sont plus grands, ses notes sont donc plus dispersées. "
  r"« L'écart interquartile de B est 9 » donne l'étendue de B, pas $Q_3 - Q_1$.")
Q("s1-03", 1, "ic", "Temps d'écran quotidien de 40 élèves, regroupé en classes de même amplitude :" + TAB_ECRAN
  + "Quelle est la classe médiane ?",
  r"$[2 ; 4[$", [r"$[0 ; 2[$", r"$[4 ; 6[$", r"$[6 ; 8[$"],
  r"La médiane partage les 40 élèves, rangés par durée croissante, en deux moitiés de 20. Effectifs cumulés : 14 à la fin de la 1re classe, puis $14 + 10 = 24$. "
  r"Le 20e et le 21e élève sont donc dans $[2 ; 4[$. « $[0 ; 2[$ » est la classe du plus grand effectif ; elle ne contient que 14 élèves, moins de la moitié. "
  r"« $[4 ; 6[$ » prend le milieu des durées ($\frac{0 + 8}{2} = 4$) : la médiane partage les élèves, pas l'axe des durées. "
  r"« $[6 ; 8[$ » est la classe où l'effectif cumulé atteint 40, le total, et non 20, la moitié.")
Q("g2-01", 2, "ag", r"Une échelle de 5 m est posée contre un mur vertical, sur un sol horizontal. Elle fait avec le sol un angle de 60°. "
  r"On donne $\cos 60° = 0{,}5$. À quelle distance du mur se trouve le pied de l'échelle ?",
  "2,5 m", ["10 m", "0,1 m", "4,5 m"],
  r"Le mur, le sol et l'échelle forment un triangle rectangle (l'angle droit est au pied du mur) ; l'échelle est l'hypoténuse. "
  r"Le côté adjacent à l'angle de 60° est la distance $d$ au mur : $\cos 60° = \frac{d}{5}$, donc $d = 5 \times 0{,}5 = 2{,}5$ m. "
  r"« 10 m » divise par le cosinus : $d$ serait plus long que l'échelle, c'est impossible. "
  r"« 0,1 m » calcule $\frac{0{,}5}{5}$ : de $\frac{d}{5} = 0{,}5$, on tire $d$ en multipliant par 5. "
  r"« 4,5 m » soustrait le cosinus à la longueur : un cosinus est un rapport de longueurs, il se multiplie.")
Q("g2-02", 2, "ag", "Un aquarium a la forme d'un pavé droit de 50 cm de long, 30 cm de large et 40 cm de haut. Combien de litres contient-il quand il est plein ?",
  "60 L", ["6 L", "600 L", "60 000 L"],
  r"Volume : $50 \times 30 \times 40 = 60\,000$ cm³. Or 1 L = 1 dm³ = 1 000 cm³ (un cube de 10 cm de côté). Donc $60\,000 \div 1\,000 = 60$ L. "
  r"Contrôle en dm : $5 \times 3 \times 4 = 60$ dm³. « 6 L » divise par 10 000, comme si 1 L valait 10 000 cm³. "
  r"« 600 L » divise par 100, comme pour passer de cm² à dm² ; pour des volumes, c'est 1 000. « 60 000 L » oublie de convertir : ce sont des cm³.")
Q("s2-03", 2, "ic", "Temps d'écran quotidien de 40 élèves :" + TAB_ECRAN
  + "On suppose que, dans chaque classe, les durées sont réparties de façon uniforme. On estime la médiane par la durée "
    "à laquelle l'effectif cumulé vaut 20 (la moitié de 40). Quelle est cette estimation ?",
  "3,2 h", ["3 h", "4 h", "6 h"],
  r"La classe médiane est $[2 ; 4[$ : l'effectif cumulé passe de 14 à 24. Il faut avancer de $20 - 14 = 6$ élèves sur les 10 de la classe, "
  r"soit $\frac{6}{10}$ de l'amplitude de 2 h : $2 + \frac{6}{10} \times 2 = 3{,}2$ h, c'est-à-dire 3 h 12 min ($0{,}2 \times 60 = 12$). "
  r"« 3 h » prend le centre de la classe médiane, sans tenir compte de la place du 20e élève dans la classe. "
  r"« 4 h » prend le milieu des durées (0 et 8) : la médiane partage les élèves, pas les durées. "
  r"« 6 h » avance de 20 élèves dans la classe au lieu de 6 : les 14 élèves de la 1re classe sont oubliés.")
Q("s3-03", 3, "ic", r"Les temps de trajet de 80 élèves sont représentés par un histogramme. Les classes $[0 ; 5[$, $[5 ; 10[$ et $[10 ; 15[$ (en minutes) "
  r"ont la même amplitude, et leurs rectangles mesurent 2 cm, 5 cm et 3 cm de haut. Combien d'élèves mettent entre 5 et 10 minutes (classe $[5 ; 10[$) ?",
  "40", ["5", "27", "50"],
  r"Quand les classes ont la même amplitude, la hauteur des rectangles est proportionnelle à l'effectif. Hauteur totale : $2 + 5 + 3 = 10$ cm pour 80 élèves, "
  r"soit 8 élèves par cm. Classe $[5 ; 10[$ : $5 \times 8 = 40$ élèves. "
  r"« 5 » lit la hauteur comme un effectif : l'histogramme n'est pas gradué en élèves. "
  r"« 27 » partage les 80 élèves également entre les 3 classes ($80 \div 3 \approx 26{,}7$) : les rectangles n'ont pas la même hauteur. "
  r"« 50 » suppose 10 élèves par cm : il y aurait alors 100 élèves en tout, pas 80.")
Q("g3-01", 3, "ag", "Un triangle a des côtés de 6 cm, 8 cm et 11 cm. Est-il rectangle ?",
  r"non, car $6^2 + 8^2 \neq 11^2$", [r"oui, car $6^2 + 8^2 = 10^2$", r"oui, car $6 + 8 > 11$",
                                       "on ne peut pas savoir sans mesurer un angle"],
  r"S'il était rectangle, l'hypoténuse serait le plus long côté, 11 cm, et on aurait $6^2 + 8^2 = 11^2$. "
  r"Or $6^2 + 8^2 = 36 + 64 = 100$ et $11^2 = 121$ : $100 \neq 121$, il n'est donc pas rectangle. "
  r"« $6^2 + 8^2 = 10^2$ » est une égalité vraie, mais aucun côté ne mesure 10 cm : c'est à $11^2$ qu'il faut comparer. "
  r"« $6 + 8 > 11$ » montre seulement que le triangle existe (le plus long côté est plus court que la somme des deux autres). "
  r"« on ne peut pas savoir » : si, le calcul avec Pythagore suffit, que la réponse soit oui ou non.")
Q("g3-02", 3, "ag", "On carrelle le sol d'une pièce rectangulaire de 6 m sur 3,6 m avec des carreaux carrés de 30 cm de côté, "
  "posés bord à bord, sans en couper aucun. Combien de carreaux faut-il ?",
  "240", ["24", "2 400", "64"],
  r"Aire de la pièce : $6 \times 3{,}6 = 21{,}6$ m². Un carreau : $0{,}3 \times 0{,}3 = 0{,}09$ m². $21{,}6 \div 0{,}09 = 240$. "
  r"Contrôle par rangées : $600 \div 30 = 20$ carreaux sur la longueur, $360 \div 30 = 12$ sur la largeur, et $20 \times 12 = 240$. "
  r"« 24 » écrit $0{,}3^2 = 0{,}9$ : or $0{,}3 \times 0{,}3 = 0{,}09$. « 2 400 » prend 0,009 m² pour un carreau (un zéro de trop). "
  r"« 64 » divise le périmètre de la pièce ($19{,}2$ m) par 0,3 m : le périmètre est une longueur, c'est l'aire qu'il faut couvrir.")

# ---------------------------------------------------------------------------
# RÉSUMÉ : 10 fiches méthode
# ---------------------------------------------------------------------------
SECTIONS = [
    ("r-num", "1. Calcul numérique", "1. Calcul numérique : fractions, puissances, racines", r"""
> Sans calculatrice : priorités d'abord (puissances, puis × et ÷, puis + et −), et un contrôle d'ordre de grandeur à la fin.

- **Fractions** : même dénominateur pour additionner ; $\frac{a}{b} \times \frac{c}{d} = \frac{ac}{bd}$ ; diviser, c'est multiplier par l'inverse.
- **Forme irréductible** : on divise le haut et le bas par le **même** nombre, jusqu'à ce qu'ils n'aient plus de diviseur commun. $\frac{42}{56} = \frac{3}{4}$.
- **Puissances** : $a^m \times a^n = a^{m+n}$ ; $\frac{a^m}{a^n} = a^{m-n}$ ; $(a^m)^n = a^{mn}$ ; $a^{-n} = \frac{1}{a^n}$.
- **Écriture scientifique** : $a \times 10^n$ avec $1 \leq a < 10$. $0{,}5 \times 10^{6} = 5 \times 10^{5}$.
- **Racines carrées** ($a, b \geq 0$) : $\sqrt{ab} = \sqrt{a}\sqrt{b}$, donc $\sqrt{12} = 2\sqrt{3}$. Mais $\sqrt{a + b} \neq \sqrt{a} + \sqrt{b}$ : $\sqrt{9 + 16} = 5$, pas 7.
- **Multiples et diviseurs** : $a$ est multiple de $b$ s'il existe un entier $k$ avec $a = kb$. Pair : $2k$ ; impair : $2k + 1$.
- **Conversions** : km/h → m/s : $\div 3{,}6$ ; 1 h = 3 600 s.
"""),
    ("r-lit", "2. Calcul littéral", "2. Calcul littéral : développer, factoriser", r"""
- **Signe moins devant une parenthèse** : $-(a + b) = -a - b$ et $-(a - b) = -a + b$.
- **Identités remarquables** : $(a + b)^2 = a^2 + 2ab + b^2$ ; $(a - b)^2 = a^2 - 2ab + b^2$ ; $(a - b)(a + b) = a^2 - b^2$.
- **Factoriser** : chercher un facteur commun ($4x^2 + 12x = 4x(x + 3)$), ou reconnaître $a^2 - b^2$ ($(x + 2)^2 - 9 = (x - 1)(x + 5)$).
- **Toujours contrôler** : redévelopper la forme factorisée, ou tester avec $x = 1$.
- **Isoler une variable** : défaire les opérations dans l'ordre inverse. $v = \frac{d}{t} \iff t = \frac{d}{v}$ ; $3x + 2y = 12 \iff y = -\frac{3}{2}x + 6$.

| Piège | Correct |
|---|---|
| $(x + 3)^2 = x^2 + 9$ | $x^2 + 6x + 9$ |
| $(2x)^2 = 2x^2$ | $4x^2$ |
| $-(x^2 - 1) = -x^2 - 1$ | $-x^2 + 1$ |
"""),
    ("r-equ", "3. Équations, intervalles", "3. Équations, inéquations, intervalles, valeur absolue", r"""
- **Équation du 1er degré** : on regroupe les $x$ d'un côté, les nombres de l'autre. Puis on **teste** la solution.
- **Inéquation** : multiplier ou diviser par un nombre **négatif** change le sens. $-2x > -6 \iff x < 3$.
- **Produit nul** : $AB = 0 \iff A = 0$ ou $B = 0$. **Quotient** $\frac{A}{B} = k$ : d'abord les valeurs interdites ($B = 0$).
- **Intervalles** : le programme écrit $[a, b]$ ; dans ce pack, on écrit $[a ; b]$, autre écriture courante, de même sens. Crochet tourné vers le nombre : il est compris ; tourné vers l'extérieur : il est exclu. Toujours ouvert en $\pm\infty$.
- $A \cap B$ : dans $A$ **et** dans $B$. $A \cup B$ : dans $A$ **ou** dans $B$.
- **Valeur absolue** : $|a|$ est la distance de $a$ à 0 ; $|a - b|$ est la distance entre $a$ et $b$.
- $|x - a| \leq r \iff x \in [a - r ; a + r]$. Exemple : $|x - 4| \leq 1 \iff x \in [3 ; 5]$.
"""),
    ("r-evo", "4. Pourcentages", "4. Proportions et évolutions", r"""
> Tout passe par le **coefficient multiplicateur** : hausse de $t\,\%$ → $\times\left(1 + \frac{t}{100}\right)$ ; baisse de $t\,\%$ → $\times\left(1 - \frac{t}{100}\right)$.

- **Proportion** = partie ÷ tout. **Partie** = proportion × tout. **Tout** = partie ÷ proportion.
- **Pourcentage de pourcentage** : 25 % de 40 % = $0{,}25 \times 0{,}4 = 10\,\%$.
- **Taux d'évolution** $= \frac{V_2 - V_1}{V_1}$ : on divise par la valeur de **départ**.
- **Valeur de départ** : on **divise** par le coefficient. Après −30 %, 42 € : $42 \div 0{,}7 = 60$ €.
- **Évolutions successives** : on **multiplie** les coefficients. +10 % puis +20 % : $1{,}1 \times 1{,}2 = 1{,}32$, soit +32 %.
- **Évolution réciproque** : coefficient inverse. Après −20 % ($\times 0{,}8$), il faut $\times \frac{1}{0{,}8} = 1{,}25$, soit +25 %.

| Piège | Correct |
|---|---|
| +20 % puis −20 % = 0 % | $1{,}2 \times 0{,}8 = 0{,}96$ : −4 % |
| Pour annuler −20 %, faire +20 % | +25 % |
"""),
    ("r-fon", "5. Fonctions", "5. Fonctions : vocabulaire, variations, signe", r"""
- $f(a) = b$ : $b$ est **l'image** de $a$ ; $a$ est **un antécédent** de $b$ ; le point $(a ; b)$ est sur la courbe.
- **Un point** $(a ; b)$ est sur la courbe de $f$ si et seulement si $f(a) = b$.
- **Ensemble de définition** : pas de division par 0, pas de racine d'un nombre négatif.
- **Tableau de variations** : ↗ croissante, ↘ décroissante. Le **maximum** est une valeur de $f(x)$, atteinte en une valeur de $x$ : ne pas les confondre.
- **Lecture graphique** : $f(x) = k$ → abscisses des points d'ordonnée $k$ ; $f(x) < k$ → abscisses des points **sous** la droite $y = k$.
- **Fonction affine** $f(x) = mx + p$ : $m$ = pente (taux d'accroissement), $p$ = ordonnée à l'origine. $m > 0$ : croissante ; $m < 0$ : décroissante.
- **Signe d'un produit ou d'un quotient** : tableau de signes, une ligne par facteur. Dans un quotient, la valeur interdite est toujours **exclue** (double barre).
- **$f(x) = g(x)$** : abscisses des points d'intersection des deux courbes.
"""),
    ("r-ref", "6. Fonctions de référence", "6. Fonctions de référence", r"""
- **Carré** $x \mapsto x^2$ : définie sur $\mathbb{R}$ ; décroissante sur $]-\infty ; 0]$, croissante sur $[0 ; +\infty[$ ; toujours positive. $x^2 = a$ a deux solutions $\pm\sqrt{a}$ si $a > 0$, aucune si $a < 0$.
- **Inverse** $x \mapsto \frac{1}{x}$ : définie sur $\mathbb{R}$ privé de 0 ; décroissante sur $]-\infty ; 0[$ et sur $]0 ; +\infty[$ ; du signe de $x$.
- **Racine carrée** $x \mapsto \sqrt{x}$ : définie sur $[0 ; +\infty[$ ; croissante. $\sqrt{x} < 3 \iff 0 \leq x < 9$.
- **Cube** $x \mapsto x^3$ : définie sur $\mathbb{R}$ ; croissante ; du signe de $x$. $x^3 = -8 \iff x = -2$.
- Racine carrée et cube : le programme de 2026 demande surtout de **résoudre** $f(x) = k$ et $f(x) < k$ avec elles ; leur étude complète n'est plus au programme de Seconde.
- **Valeur absolue** $x \mapsto |x|$ : définie sur $\mathbb{R}$ ; décroissante sur $]-\infty ; 0]$, croissante sur $[0 ; +\infty[$. $|x| = 5 \iff x = 5$ ou $x = -5$.

- **Fonction croissante** : elle garde l'ordre ; **décroissante** : elle le renverse. $2 \leq x \leq 5 \Rightarrow \frac{1}{5} \leq \frac{1}{x} \leq \frac{1}{2}$.
- **Entre 0 et 1** : $x^2 < x < \sqrt{x}$ ($0{,}49 < 0{,}7 < 0{,}84$). **Au-delà de 1** : $\sqrt{x} < x < x^2$.
- Pour comparer $f(-3)$ et $f(2)$ avec la fonction carré, on **calcule** : 9 > 4.
"""),
    ("r-vec", "7. Vecteurs, droites", "7. Vecteurs, repérage et droites", r"""
- $\overrightarrow{AB}(x_B - x_A ; y_B - y_A)$ : arrivée moins départ.
- **Milieu** de $[AB]$ : $\left(\frac{x_A + x_B}{2} ; \frac{y_A + y_B}{2}\right)$. **Distance** (repère orthonormé) : $AB = \sqrt{(x_B - x_A)^2 + (y_B - y_A)^2}$.
- **Somme, produit par un réel** : coordonnée par coordonnée. $\vec{u}(2 ; -1) + 2\vec{v}(-3 ; 4) = (-4 ; 7)$.
- **Norme** : $\|\vec{u}\| = \sqrt{x^2 + y^2}$.
- **Déterminant** : $\det(\vec{u}, \vec{v}) = xy' - yx'$. Colinéaires $\iff \det = 0$ $\iff$ coordonnées proportionnelles.
- **Alignement** : $A$, $B$, $C$ alignés $\iff \overrightarrow{AB}$ et $\overrightarrow{AC}$ colinéaires.
- **Droite** $y = mx + p$ : pente (ou coefficient directeur) $m = \frac{y_B - y_A}{x_B - x_A}$, puis $p$ avec un point, puis contrôle avec l'autre.
- **Parallèles** : même pente. **Intersection** : on résout $m_1 x + p_1 = m_2 x + p_2$, puis on calcule $y$.
"""),
    ("r-geo", "8. Géométrie", "8. Géométrie : Pythagore, Thalès, trigonométrie, aires et volumes", r"""
> Pas de figure fournie ? On en fait une à main levée, avec les longueurs connues : c'est le premier réflexe.

- **Pythagore** : dans un triangle rectangle, l'**hypoténuse** est le côté opposé à l'angle droit (le plus long). Son carré est la somme des carrés des deux autres côtés : $5^2 + 12^2 = 13^2$.
- Pour un **côté de l'angle droit**, on soustrait : $\text{côté}^2 = \text{hypoténuse}^2 - \text{autre côté}^2$.
- **Est-il rectangle ?** On compare le carré du plus long côté à la somme des carrés des deux autres. Égalité : rectangle ; sinon : pas rectangle ($6^2 + 8^2 = 100 \neq 11^2$).
- **Thalès** : $M$ sur $[AB]$, $N$ sur $[AC]$, $(MN) \parallel (BC)$. Alors $\frac{AM}{AB} = \frac{AN}{AC} = \frac{MN}{BC}$ : on **multiplie** par un rapport, on ne soustrait jamais.
- **Trigonométrie** (triangle rectangle, angle aigu) : $\cos = \frac{\text{adjacent}}{\text{hypoténuse}}$ ; $\sin = \frac{\text{opposé}}{\text{hypoténuse}}$ ; $\tan = \frac{\text{opposé}}{\text{adjacent}}$. Le cosinus et le sinus sont entre 0 et 1.
- **Périmètres** : cercle $2\pi r$. **Aires** : rectangle $L \times \ell$ ; triangle $\frac{\text{base} \times \text{hauteur}}{2}$ ; disque $\pi r^2$ (en cm², m²…).
- **Volumes** : pavé droit $L \times \ell \times h$ ; prisme et cylindre : aire de la base $\times h$ ; pyramide et cône : $\frac{1}{3} \times$ aire de la base $\times h$ ; boule $\frac{4}{3}\pi r^3$.
- **Conversions** : 1 m = 100 cm, mais 1 m² = 10 000 cm² et 1 m³ = 1 000 000 cm³. **1 L = 1 dm³ = 1 000 cm³** ; 1 m³ = 1 000 L.

| Piège | Correct |
|---|---|
| $0{,}3^2 = 0{,}9$ | $0{,}09$ |
| aire du disque $= 2\pi r$ | $\pi r^2$ ($2\pi r$ est le périmètre) |
"""),
    ("r-sta", "9. Stats et probas", "9. Statistiques et probabilités", r"""
- **Moyenne pondérée** : $\frac{\sum n_i x_i}{\sum n_i}$. Classes : on prend le **centre** de chaque classe.
- **Linéarité** : si chaque valeur devient $ax + b$, la moyenne devient $a\bar{x} + b$.
- **Ajouter une valeur** : recalculer la somme (moyenne × effectif), puis rediviser.
- **Médiane** : série **rangée** ; effectif pair → moyenne des deux valeurs du milieu.
- **Écart type** : mesure la dispersion autour de la moyenne. Petit écart type = valeurs régulières.
- **Quartiles** : $Q_1$ est la plus petite valeur de la série telle qu'au moins 25 % des valeurs lui sont inférieures ou égales ; $Q_3$, pareil avec 75 %. **Écart interquartile** : $Q_3 - Q_1$ ; **étendue** : max − min.
- **Boîte à moustaches** : min, $Q_1$, médiane, $Q_3$, max. Boîte plus courte (écart interquartile plus petit) = valeurs plus regroupées autour de la médiane.
- **Classes de même amplitude** : dans l'histogramme, la hauteur des rectangles est proportionnelle à l'effectif. **Classe médiane** : la première classe où l'effectif cumulé atteint ou dépasse la moitié de l'effectif total. Avec une répartition uniforme, on estime la médiane en avançant dans la classe à proportion.
- **Probabilités** : entre 0 et 1 ; $P(\overline{A}) = 1 - P(A)$ ; équiprobabilité : $P(A) = \frac{\text{Card}(A)}{\text{Card}(\Omega)}$.
- **Tableau croisé** : $P(A \cap B)$ → on divise par le **total** ; $P_A(B)$ → on divise par l'effectif de $A$ ; $P_B(A)$ → par l'effectif de $B$.
- **Arbre** : on multiplie le long d'un chemin, $P(A \cap B) = P(A) \times P_A(B)$.
- **Faux positifs** : $P_M(T)$ et $P_T(M)$ sont très différents. Toujours se demander « parmi qui ? ».
"""),
    ("r-log", "10. Logique, Python", "10. Logique, ensembles et Python", r"""
- **Négation** : non (P et Q) = (non P) **ou** (non Q) ; non (P ou Q) = (non P) **et** (non Q).
- **Contre-exemple** : un seul cas où la phrase est fausse suffit à la réfuter. $x^2 \geq x$ est faux pour $x = \frac{1}{2}$.
- « Si P, alors Q » : **réciproque** « si Q, alors P » (pas toujours vraie) ; **contraposée** « si non Q, alors non P » (vraie en même temps que la phrase).
- **Python** : `a = a + 3` remplace la valeur de `a` ; types `int` (entier), `float` (flottant), `str` (texte), `bool` (vrai ou faux).
- `range(4)` donne 0, 1, 2, 3 (4 valeurs, sans le 4). `while` répète **tant que** la condition est vraie.
- Priorités : `a + b + c / 3` ne divise que `c`. Écrire `(a + b + c) / 3`.
- Pour suivre un programme : un tableau avec une colonne par variable, une ligne par tour de boucle.
"""),
]


def construire() -> dict:
    sections = [{"id": i, "nav": n, "titre": t, "format": "markdown", "contenu": typo(c.strip())}
                for i, n, t, c in SECTIONS]
    return {
        "format": "partiel-pret/pack@1",
        "titre": "Seconde — automatismes et fonctions : 124 questions corrigées",
        "sous_titre": "Calculs, pourcentages, équations, fonctions, vecteurs, géométrie, statistiques, probabilités et Python "
                      "du nouveau programme de Seconde : 10 fiches méthode et 124 questions, chaque erreur expliquée.",
        "matiere": "Maths",
        "niveau_etudes": "2nde générale et technologique",
        "niveau_scolaire": "2nde",
        "etiquette": "Maths 2nde · Automatismes et fonctions",
        "type_source": "programme",
        "resume": {"sections": sections},
        "niveaux": ["Je reconnais", "Je comprends", "Je calcule", "Problèmes et défis"],
        # Tri stable par niveau : les ajouts écrits en fin de fichier rejoignent leur niveau ; les positions
        # des bonnes réponses, fixées au moment de chaque Q(…), ne bougent pas.
        "questions": sorted(QUESTIONS, key=lambda q: q["niveau"]),
        "meta": {
            "client": "",
            "date": "2026-12-23",
            "version": "2",
            "document_source": "programme de mathématiques de la classe de seconde générale et technologique "
                               "(arrêté du 26/02/2026, BO n° 14 du 02/04/2026), appliqué à la rentrée 2026",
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
