"""Construit pack.json pour « Bac spé maths Tle — 120 questions avant le bac blanc ».

Contenu 100 % original : aucun manuel, aucun sujet de bac (ni annale, ni sujet zéro), aucun cours d'enseignant ni
cours en ligne recopié. Le PÉRIMÈTRE seul vient du programme officiel de l'enseignement de spécialité de
mathématiques de la classe terminale générale, publié au BO spécial n° 8 du 25 juillet 2019 (arrêté du
19/07/2019), encore en vigueur pour le bac 2027 (catalogue/programmes.md). Les intitulés de rubriques cités dans
les références (« Analyse : Suites »…) ont été relus dans l'annexe PDF officielle (eduscol) le 22/12/2026.

Usage : python construire_pack.py   (écrit pack.json à côté)
La bonne réponse est écrite en premier, puis les options sont mélangées de façon reproductible.
"""
from __future__ import annotations

import json
import random
from pathlib import Path

ICI = Path(__file__).resolve().parent

BO = "BO spécial n° 8 du 25/07/2019, programme de spécialité de mathématiques de Tle générale"
# Intitulés de rubriques repris tels quels de l'annexe officielle (lue le 22/12/2026).
SRC = {
    "su": f"{BO}, Analyse : Suites",
    "li": f"{BO}, Analyse : Limites des fonctions",
    "co": f"{BO}, Analyse : Continuité des fonctions d'une variable réelle",
    "de": f"{BO}, Analyse : Compléments sur la dérivation",
    "ln": f"{BO}, Analyse : Fonction logarithme",
    "tr": f"{BO}, Analyse : Fonctions sinus et cosinus",
    "pr": f"{BO}, Analyse : Primitives, équations différentielles",
    "in": f"{BO}, Analyse : Calcul intégral",
    "dn": f"{BO}, Algèbre et géométrie : Combinatoire et dénombrement",
    "bi": f"{BO}, Probabilités : Succession d'épreuves indépendantes, schéma de Bernoulli",
    "so": f"{BO}, Probabilités : Sommes de variables aléatoires",
    "lg": f"{BO}, Probabilités : Concentration, loi des grands nombres",
    "ve": f"{BO}, Algèbre et géométrie : Manipulation des vecteurs, des droites et des plans de l'espace",
    "or": f"{BO}, Algèbre et géométrie : Orthogonalité et distances dans l'espace",
    "re": f"{BO}, Algèbre et géométrie : Représentations paramétriques et équations cartésiennes",
}

QUESTIONS: list[dict] = []
INSECABLE = "\u00a0"


def typo(texte: str) -> str:
    """Espaces insécables du français (« », %, ?, :, ;) hors des formules $…$ : pas de « % » ni de « ; » seul en
    début de ligne."""
    morceaux = texte.split("$")
    for i in range(0, len(morceaux), 2):
        m = morceaux[i]
        for a, b in ((" %", INSECABLE + "%"), ("« ", "«" + INSECABLE), (" »", INSECABLE + "»"),
                     (" ?", INSECABLE + "?"), (" :", INSECABLE + ":"), (" ;", INSECABLE + ";")):
            m = m.replace(a, b)
        morceaux[i] = m
    return "$".join(morceaux)


def Q(id_, niveau, src, enonce, bonnes, fausses, explication):
    """bonnes : texte (choix unique) ou liste de textes (trèfle ☘, plusieurs bonnes réponses)."""
    multi = isinstance(bonnes, list)
    bonnes = bonnes if multi else [bonnes]
    bonnes = [typo(b.replace(r"\frac", r"\dfrac")) for b in bonnes]
    fausses = [typo(f.replace(r"\frac", r"\dfrac")) for f in fausses]
    enonce, explication = typo(enonce), typo(explication)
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
Q("su0-01", 0, "su", r"Quelle est la limite de la suite définie par $u_n = 5 \times 0{,}8^n$ ?",
  "0", ["5", "4", r"$+\infty$"],
  r"$0 < 0{,}8 < 1$, donc $0{,}8^n \to 0$ et $u_n \to 5 \times 0 = 0$. « 5 » est le premier terme $u_0$, pas la limite ; « 4 » est $u_1 = 5 \times 0{,}8$ ; « $+\infty$ » serait la limite si la raison dépassait 1.")
Q("su0-02", 0, "su", r"Quelle est la limite de la suite définie par $u_n = 1{,}02^n$ ?",
  r"$+\infty$", ["1", "0", r"$1{,}02$"],
  r"La raison $q = 1{,}02$ est strictement supérieure à 1, donc $q^n \to +\infty$, même si la croissance est lente au début. « 1 » : une raison proche de 1 ne suffit pas, seule $q = 1$ donne une suite constante ; « 0 » est la limite quand $-1 < q < 1$ ; « $1{,}02$ » est le terme $u_1$.")
Q("su0-03", 0, "su", r"Quelle est la limite de la suite définie par $u_n = \frac{3n + 1}{n + 2}$ ?",
  "3", [r"$\frac{1}{2}$", "1", r"$+\infty$"],
  r"On factorise par $n$ en haut et en bas : $u_n = \frac{3 + \frac{1}{n}}{1 + \frac{2}{n}} \to \frac{3}{1} = 3$. « $\frac{1}{2}$ » est $u_0$ ; « $+\infty$ » ne regarde que le numérateur alors que le dénominateur grandit aussi ; « 1 » fait comme si « $\frac{\infty}{\infty} = 1$ », or c'est une forme indéterminée qu'il faut lever.")

Q("li0-01", 0, "li", r"Que vaut $\lim\limits_{x \to +\infty} \frac{2x^2 - x}{x^2 + 3}$ ?",
  "2", [r"$+\infty$", "1", "0"],
  r"Terme prépondérant : $\frac{2x^2 - x}{x^2 + 3} = \frac{2 - \frac{1}{x}}{1 + \frac{3}{x^2}} \to 2$. « $+\infty$ » ne regarde que le numérateur ; « 1 » croit que « $\frac{\infty}{\infty}$ » vaut 1 ; « 0 » est la valeur de la fraction en $x = 0$, pas sa limite en $+\infty$.")
Q("li0-02", 0, "li", r"Que vaut $\lim\limits_{x \to -\infty} (x^3 - 5x^2)$ ?",
  r"$-\infty$", [r"$+\infty$", "0", "on ne peut pas conclure : forme indéterminée"],
  r"En $-\infty$ : $x^3 \to -\infty$ et $-5x^2 \to -\infty$. La somme de deux termes qui tendent vers $-\infty$ tend vers $-\infty$ : ce n'est pas une forme indéterminée (pour une somme, seule « $+\infty - \infty$ » en est une). « $+\infty$ » oublie que $x^3$ est négatif pour $x < 0$ ; « 0 » est la valeur de l'expression en $x = 0$, pas sa limite en $-\infty$ ; « forme indéterminée » se trompe de cas.")
Q("li0-03", 0, "li", r"Soit $f(x) = 3 + \frac{1}{x - 2}$ pour $x \neq 2$. Quelles droites sont asymptotes à la courbe de $f$ ?",
  [r"la droite d'équation $x = 2$", r"la droite d'équation $y = 3$"],
  [r"la droite d'équation $x = 3$", r"la droite d'équation $y = 2$", r"la droite d'équation $y = 0$"],
  r"Quand $x \to 2$, $\frac{1}{x - 2}$ tend vers $\pm\infty$ : asymptote verticale $x = 2$. Quand $x \to \pm\infty$, $\frac{1}{x - 2} \to 0$ donc $f(x) \to 3$ : asymptote horizontale $y = 3$. « $x = 3$ » et « $y = 2$ » échangent les deux nombres ; « $y = 0$ » serait l'asymptote de $\frac{1}{x - 2}$ seul, sans le $+3$.")

Q("co0-01", 0, "co", r"$f$ est continue sur $[0 ; 2]$, avec $f(0) = -1$ et $f(2) = 3$. Que peut-on affirmer à coup sûr ?",
  r"l'équation $f(x) = 0$ a au moins une solution dans $[0 ; 2]$",
  [r"l'équation $f(x) = 0$ a exactement une solution dans $[0 ; 2]$", r"$f(1) = 1$, la valeur au milieu de $f(0)$ et $f(2)$", r"$f$ est croissante sur $[0 ; 2]$, puisque $f(0) < f(2)$"],
  r"Théorème des valeurs intermédiaires : $f$ est continue et 0 est entre $f(0) = -1$ et $f(2) = 3$, donc 0 a au moins un antécédent. « exactement une » demande en plus que $f$ soit strictement monotone : une fonction continue peut monter, redescendre sous 0 puis remonter, et s'annuler trois fois. « $f(1) = 1$ » suppose $f$ affine ; « croissante » n'est pas une conséquence de la continuité.")

Q("de0-01", 0, "de", r"Quelle est la dérivée de $f(x) = e^{3x + 1}$ ?",
  r"$3e^{3x + 1}$", [r"$e^{3x + 1}$", r"$(3x + 1)e^{3x}$", r"$3e^{3x}$"],
  r"$(e^u)' = u'e^u$ avec $u = 3x + 1$, $u' = 3$ : $f'(x) = 3e^{3x + 1}$. « $e^{3x + 1}$ » oublie le facteur $u'$ ; « $(3x + 1)e^{3x}$ » dérive comme une puissance (l'exposant ne « descend » pas pour l'exponentielle) ; « $3e^{3x}$ » perd le $+1$ de l'exposant.")
Q("de0-02", 0, "de", r"Quelle est la dérivée de $f(x) = (2x - 1)^5$ ?",
  r"$10(2x - 1)^4$", [r"$5(2x - 1)^4$", r"$10(2x - 1)^5$", r"$2(2x - 1)^4$"],
  r"$(u^n)' = n\,u'\,u^{n-1}$ avec $u = 2x - 1$, $u' = 2$ : $f'(x) = 5 \times 2 \times (2x - 1)^4 = 10(2x - 1)^4$. « $5(2x - 1)^4$ » oublie $u' = 2$ ; « $10(2x - 1)^5$ » garde l'exposant 5 ; « $2(2x - 1)^4$ » oublie l'exposant 5 qui descend.")
Q("de0-03", 0, "de", r"$f$ est deux fois dérivable sur $\mathbb{R}$ et $f''(x) = x - 2$. Sur quel intervalle $f$ est-elle convexe ?",
  r"$[2 ; +\infty[$", [r"$]-\infty ; 2]$", r"$\mathbb{R}$", r"$[0 ; +\infty[$"],
  r"$f$ est convexe là où $f'' \geq 0$, c'est-à-dire $x - 2 \geq 0$, soit $x \geq 2$. « $]-\infty ; 2]$ » est l'intervalle où $f'' \leq 0$ : $f$ y est concave ; « $\mathbb{R}$ » ignore le signe de $f''$ ; « $[0 ; +\infty[$ » confond « $x$ positif » et « $f''(x)$ positif ».")

Q("ln0-01", 0, "ln", r"Pour tous réels $a > 0$ et $b > 0$, quelles égalités sont vraies ?",
  [r"$\ln(ab) = \ln a + \ln b$", r"$\ln\left(\frac{a}{b}\right) = \ln a - \ln b$", r"$\ln\sqrt{a} = \frac{1}{2}\ln a$"],
  [r"$\ln(a + b) = \ln a \times \ln b$", r"$\ln\left(\frac{a}{b}\right) = \frac{\ln a}{\ln b}$"],
  r"Le logarithme transforme les produits en sommes : $\ln(ab) = \ln a + \ln b$, d'où $\ln\frac{a}{b} = \ln a - \ln b$ et $\ln\sqrt{a} = \frac{1}{2}\ln a$ (car $\sqrt{a} \times \sqrt{a} = a$). « $\ln(a + b) = \ln a \times \ln b$ » est faux : avec $a = b = 1$, on aurait $\ln 2 = 0$. « $\frac{\ln a}{\ln b}$ » confond la règle du quotient avec un quotient de logarithmes : avec $a = b = e$, $\ln 1 = 0$ alors que $\frac{1}{1} = 1$.")
Q("ln0-02", 0, "ln", r"Quelle est la solution de l'équation $\ln x = 2$ ?",
  r"$e^2$", [r"$\ln 2$", r"$2e$", r"$\sqrt{e}$"],
  r"$\ln$ est la réciproque de $\exp$ : $\ln x = 2 \iff x = e^2$ (environ 7,39). « $\ln 2$ » applique $\ln$ au lieu de $\exp$ ; « $2e$ » multiplie au lieu d'élever à la puissance ; « $\sqrt{e}$ » $= e^{1/2}$ correspond à $\ln x = \frac{1}{2}$.")
Q("ln0-03", 0, "ln", r"Sur $\left]-\frac{1}{3} ; +\infty\right[$, quelle est la dérivée de $f(x) = \ln(3x + 1)$ ?",
  r"$\frac{3}{3x + 1}$", [r"$\frac{1}{3x + 1}$", r"$\frac{3}{(3x + 1)^2}$", r"$\frac{1}{3}$"],
  r"$(\ln u)' = \frac{u'}{u}$ avec $u = 3x + 1$, $u' = 3$. « $\frac{1}{3x + 1}$ » oublie le facteur $u'$ ; « $\frac{3}{(3x + 1)^2}$ » mélange avec la dérivée de $\frac{1}{u}$ (au signe près) ; « $\frac{1}{3}$ » ne garde que l'inverse du coefficient.")

Q("tr0-01", 0, "tr", r"Quelle est la dérivée de $f(x) = \cos(2x)$ ?",
  r"$-2\sin(2x)$", [r"$2\sin(2x)$", r"$-\sin(2x)$", r"$-2\cos(2x)$"],
  r"$(\cos u)' = -u'\sin u$ avec $u = 2x$ : $f'(x) = -2\sin(2x)$. « $2\sin(2x)$ » oublie le signe moins de la dérivée de $\cos$ ; « $-\sin(2x)$ » oublie le facteur $u' = 2$ ; « $-2\cos(2x)$ » garde le cosinus.")

Q("pr0-01", 0, "pr", r"Quelle fonction est une primitive de $f(x) = 3x^2 + 2x$ sur $\mathbb{R}$ ?",
  r"$x^3 + x^2$", [r"$6x + 2$", r"$3x^3 + 2x^2$", r"$x^3 + 2x^2$"],
  r"Une primitive $F$ vérifie $F' = f$ : $(x^3 + x^2)' = 3x^2 + 2x$. « $6x + 2$ » est la dérivée de $f$, l'opération inverse ; « $3x^3 + 2x^2$ » oublie de diviser par le nouvel exposant ; « $x^3 + 2x^2$ » divise seulement le premier terme.")
Q("pr0-02", 0, "pr", r"Quelles sont les solutions sur $\mathbb{R}$ de l'équation différentielle $y' = 3y$ ?",
  r"$x \mapsto Ce^{3x}$, $C \in \mathbb{R}$", [r"$x \mapsto Ce^{x/3}$, $C \in \mathbb{R}$", r"$x \mapsto e^{3x} + C$, $C \in \mathbb{R}$", r"$x \mapsto 3Ce^{x}$, $C \in \mathbb{R}$"],
  r"Les solutions de $y' = ay$ sont les $x \mapsto Ce^{ax}$ : ici $a = 3$. Pour $y = e^{3x} + C$, $y' = 3e^{3x}$ mais $3y = 3e^{3x} + 3C$ : ce n'est solution que si $C = 0$ (la constante se multiplie, elle ne s'ajoute pas). « $Ce^{x/3}$ » divise par 3 au lieu de multiplier ; « $3Ce^{x}$ » vérifie $y' = y$, pas $y' = 3y$.")
Q("pr0-03", 0, "pr", r"Quelle fonction est une primitive de $f(x) = e^{2x}$ sur $\mathbb{R}$ ?",
  r"$\frac{1}{2}e^{2x}$", [r"$2e^{2x}$", r"$e^{2x}$", r"$\frac{e^{2x + 1}}{2x + 1}$"],
  r"$\left(\frac{1}{2}e^{2x}\right)' = \frac{1}{2} \times 2e^{2x} = e^{2x}$. « $2e^{2x}$ » est la dérivée, pas une primitive ; « $e^{2x}$ » a pour dérivée $2e^{2x}$ ; « $\frac{e^{2x + 1}}{2x + 1}$ » applique à tort la règle des puissances $\frac{x^{n+1}}{n+1}$ à une exponentielle.")

Q("in0-01", 0, "in", r"Que vaut $\int_0^2 (3x^2 + 1)\,dx$ ?",
  "10", ["12", "8", "13"],
  r"Une primitive est $F(x) = x^3 + x$, donc l'intégrale vaut $F(2) - F(0) = 10 - 0 = 10$. « 12 » calcule $f(2) - f(0)$ avec $f$ au lieu de sa primitive ; « 8 » oublie la primitive de 1 ; « 13 » est $f(2)$.")
Q("in0-02", 0, "in", r"Quelle est la valeur moyenne de $f(x) = x^2$ sur $[0 ; 3]$ ?",
  "3", ["9", r"$\frac{9}{2}$", r"$\frac{9}{4}$"],
  r"Valeur moyenne : $\frac{1}{3 - 0}\int_0^3 x^2\,dx = \frac{1}{3} \times \frac{27}{3} = 3$. « 9 » est l'intégrale, non divisée par la longueur 3 ; « $\frac{9}{2}$ » fait la moyenne de $f(0)$ et $f(3)$, ce qui ne vaut que pour une fonction affine ; « $\frac{9}{4}$ » est $f(1{,}5)$, la valeur au milieu.")

Q("dn0-01", 0, "dn", "Un cadenas a un code de 4 chiffres (de 0 à 9), les répétitions étant permises. Combien de codes différents ?",
  "10 000", ["5 040", "210", "40"],
  r"Principe multiplicatif : 10 choix pour chaque chiffre, $10^4 = 10\,000$ (ce sont les 4-uplets de $\{0, \dots, 9\}$). « 5 040 » $= 10 \times 9 \times 8 \times 7$ interdit les répétitions ; « 210 » $= \binom{10}{4}$ interdit aussi l'ordre ; « 40 » multiplie $10 \times 4$.")
Q("dn0-02", 0, "dn", "Sept personnes se serrent la main, chacune une fois avec chacune des autres. Combien de poignées de main ?",
  "21", ["42", "49", "14"],
  r"Une poignée de main = une paire de personnes : $\binom{7}{2} = \frac{7 \times 6}{2} = 21$. « 42 » $= 7 \times 6$ compte chaque poignée deux fois (A avec B, puis B avec A) ; « 49 » $= 7^2$ compte aussi chacun avec lui-même ; « 14 » $= 7 \times 2$.")
Q("dn0-03", 0, "dn", r"Combien de parties (sous-ensembles) possède un ensemble à 5 éléments, en comptant l'ensemble vide et l'ensemble entier ?",
  "32", ["25", "120", "10"],
  r"Chaque élément est dans la partie ou non : une partie correspond à un mot de 5 lettres sur $\{0 ; 1\}$, d'où $2^5 = 32$. « 25 » $= 5^2$ ; « 120 » $= 5!$ compte les façons de ranger les éléments ; « 10 » $= \binom{5}{2}$ ne compte que les parties à 2 éléments.")

Q("bi0-01", 0, "bi", r"$X$ suit la loi binomiale $\mathcal{B}(20 ; 0{,}15)$. Que vaut $E(X)$ ?",
  "3", [r"$2{,}55$", r"$0{,}15$", "17"],
  r"$E(X) = np = 20 \times 0{,}15 = 3$. « 2,55 » est la variance $np(1 - p)$ ; « 0,15 » est l'espérance d'une seule épreuve ; « 17 » $= n(1 - p)$ est le nombre moyen d'échecs.")
Q("bi0-02", 0, "bi", r"$X$ suit la loi binomiale $\mathcal{B}(5 ; 0{,}2)$. Que vaut $P(X = 0)$ ?",
  r"$0{,}8^5$", [r"$0{,}2^5$", r"$1 - 0{,}8^5$", "0"],
  r"$X = 0$ : les 5 épreuves sont des échecs, chacun de probabilité $1 - 0{,}2 = 0{,}8$, et elles sont indépendantes : $0{,}8^5$. « $0{,}2^5$ » est $P(X = 5)$, cinq succès ; « $1 - 0{,}8^5$ » est $P(X \geq 1)$ ; « 0 » : n'obtenir aucun succès est possible.")

Q("so0-01", 0, "so", r"On sait que $E(X) = 4$ et $E(Y) = -1$. Que vaut $E(2X + 3Y)$ ?",
  "5", ["11", "3", "8"],
  r"Linéarité de l'espérance (vraie même sans indépendance) : $2 \times 4 + 3 \times (-1) = 5$. « 11 » oublie le signe de $E(Y)$ ; « 3 » $= E(X) + E(Y)$ oublie les coefficients ; « 8 » oublie le terme en $Y$.")
Q("so0-02", 0, "so", r"$X$ et $Y$ sont indépendantes, avec $V(X) = 2$ et $V(Y) = 3$. Que vaut $V(X - Y)$ ?",
  "5", [r"$-1$", "1", r"$\sqrt{5}$"],
  r"$V(X - Y) = V(X) + V(-Y) = V(X) + (-1)^2 V(Y) = 2 + 3 = 5$ : les variances s'ajoutent toujours pour des variables indépendantes. « $-1$ » soustrait les variances, or une variance n'est jamais négative ; « 1 » est $|2 - 3|$ ; « $\sqrt{5}$ » est l'écart-type de $X - Y$, pas sa variance.")

Q("lg0-01", 0, "lg", r"$X$ a pour espérance 50 et pour variance 25. Quelle majoration de $P(|X - 50| \geq 10)$ donne l'inégalité de Bienaymé-Tchebychev ?",
  r"$\frac{1}{4}$", [r"$\frac{5}{2}$", r"$\frac{1}{2}$", r"$\frac{1}{20}$"],
  r"$P(|X - \mu| \geq \delta) \leq \frac{V(X)}{\delta^2} = \frac{25}{10^2} = \frac{1}{4}$. « $\frac{5}{2}$ » divise par $\delta$ au lieu de $\delta^2$ (et une probabilité ne dépasse pas 1) ; « $\frac{1}{2}$ » $= \frac{\sigma}{\delta}$ utilise l'écart-type ; « $\frac{1}{20}$ » $= \frac{\sigma}{\delta^2}$ mélange écart-type et carré.")

Q("ve0-01", 0, "ve", r"Dans un repère de l'espace, $A(1 ; 2 ; -1)$ et $B(3 ; -1 ; 4)$. Quelles sont les coordonnées de $\overrightarrow{AB}$ ?",
  r"$(2 ; -3 ; 5)$", [r"$(-2 ; 3 ; -5)$", r"$(4 ; 1 ; 3)$", r"$(2 ; -3 ; 3)$"],
  r"$\overrightarrow{AB}$ a pour coordonnées $(x_B - x_A ; y_B - y_A ; z_B - z_A) = (2 ; -3 ; 5)$. « $(-2 ; 3 ; -5)$ » calcule $\overrightarrow{BA}$ ; « $(4 ; 1 ; 3)$ » additionne les coordonnées ; « $(2 ; -3 ; 3)$ » se trompe de signe sur $z$ : $4 - (-1) = 5$.")
Q("or0-01", 0, "or", r"Dans un repère orthonormé, $\vec{u}(1 ; -2 ; 3)$ et $\vec{v}(4 ; 1 ; -1)$. Que vaut $\vec{u} \cdot \vec{v}$ ?",
  r"$-1$", ["9", "5", r"$(4 ; -2 ; -3)$"],
  r"$\vec{u} \cdot \vec{v} = xx' + yy' + zz' = 4 - 2 - 3 = -1$. « 9 » ajoute les valeurs absolues et perd les signes ; « 5 » oublie le terme en $z$ ; « $(4 ; -2 ; -3)$ » multiplie coordonnée par coordonnée sans additionner : un produit scalaire est un nombre, pas un vecteur.")
Q("re0-01", 0, "re", r"Quelle est une équation cartésienne du plan passant par $A(1 ; -1 ; 2)$ et de vecteur normal $\vec{n}(2 ; 1 ; -3)$ ?",
  r"$2x + y - 3z + 5 = 0$", [r"$x - y + 2z + 5 = 0$", r"$2x + y - 3z - 5 = 0$", r"$2x + y - 3z = 0$"],
  r"Le plan a une équation $2x + y - 3z + d = 0$ (coefficients = coordonnées de $\vec{n}$) ; $A$ y est : $2 - 1 - 6 + d = 0$, donc $d = 5$. « $x - y + 2z + 5 = 0$ » prend les coordonnées de $A$ comme vecteur normal ; « $-5$ » se trompe de signe pour $d$ ($A$ ne vérifie pas l'équation) ; « $2x + y - 3z = 0$ » passe par l'origine, pas par $A$.")

# ---------------------------------------------------------------------------
# NIVEAU 1 — Je comprends (30)
# ---------------------------------------------------------------------------
Q("su1-01", 1, "su", r"La suite $(u_n)$ est définie par $u_0 = 0$ et $u_{n+1} = 2u_n + 1$. Quelle expression vaut $u_n$ pour tout entier $n$ ?",
  r"$2^n - 1$", [r"$2^n$", r"$2n - 1$", r"$2^{n+1} - 1$"],
  r"Par récurrence : $u_0 = 2^0 - 1 = 0$ ; si $u_n = 2^n - 1$, alors $u_{n+1} = 2(2^n - 1) + 1 = 2^{n+1} - 1$. « $2^n$ » donne $u_0 = 1 \neq 0$ ; « $2n - 1$ » donne $u_0 = -1$ et n'a pas une croissance doublante ; « $2^{n+1} - 1$ » donne $u_0 = 1$ (décalage d'indice).")
Q("su1-02", 1, "su", r"Quelle est la limite de la suite définie par $u_n = \frac{(-1)^n}{n + 1}$ ?",
  "0", ["la suite n'a pas de limite", "1", r"$-1$"],
  r"Pour tout $n$ : $-\frac{1}{n + 1} \leq u_n \leq \frac{1}{n + 1}$, et les deux bornes tendent vers 0 : par le théorème des gendarmes, $u_n \to 0$. « pas de limite » vaut pour $(-1)^n$ seul, mais ici l'oscillation est écrasée par le dénominateur ; « 1 » et « $-1$ » sont les valeurs de $(-1)^n$, pas des limites.")
Q("su1-03", 1, "su", r"La suite $(u_n)$ est croissante et majorée par 5. Quelles affirmations sont toujours vraies ?",
  [r"$(u_n)$ converge", r"sa limite $\ell$ vérifie $\ell \leq 5$", r"$u_n \leq \ell$ pour tout $n$, où $\ell$ est sa limite"],
  [r"$(u_n)$ converge vers 5", r"$(u_n)$ tend vers $+\infty$"],
  r"Théorème : toute suite croissante majorée converge. En passant à la limite dans $u_n \leq 5$ on obtient $\ell \leq 5$, et une suite croissante reste sous sa limite. « converge vers 5 » est faux : $u_n = 4 - \frac{1}{n + 1}$ est croissante, majorée par 5 et tend vers 4 ; 5 n'est qu'un majorant parmi d'autres. « tend vers $+\infty$ » contredit la majoration.")

Q("li1-01", 1, "li", r"Que vaut $\lim\limits_{x \to +\infty} x e^{-x}$ ?",
  "0", [r"$+\infty$", "1", "la fonction n'a pas de limite en $+\\infty$"],
  r"$xe^{-x} = \frac{x}{e^x}$ et, par croissance comparée, $\frac{e^x}{x} \to +\infty$, donc $\frac{x}{e^x} \to 0$ : l'exponentielle l'emporte sur toute puissance. « $+\infty$ » ne regarde que le facteur $x$ ; « 1 » croit que les deux facteurs se compensent ; « pas de limite » confond « forme indéterminée » (une méthode qui ne conclut pas) et « absence de limite ».")
Q("li1-02", 1, "li", r"Que vaut la limite de $\frac{x + 1}{1 - x}$ quand $x$ tend vers 1 en restant strictement supérieur à 1 ?",
  r"$-\infty$", [r"$+\infty$", "2", "0"],
  r"Le numérateur tend vers 2 ; pour $x > 1$, le dénominateur $1 - x$ est négatif et tend vers 0. Le quotient tend donc vers $-\infty$. « $+\infty$ » oublie le signe de $1 - x$ ; « 2 » est la limite du numérateur seul ; « 0 » inverse le rôle des deux termes.")

Q("co1-01", 1, "co", r"Combien de solutions réelles l'équation $x^3 + x - 1 = 0$ admet-elle ?",
  "1", ["0", "2", "3"],
  r"$f(x) = x^3 + x - 1$ a pour dérivée $3x^2 + 1 > 0$ : $f$ est continue et strictement croissante sur $\mathbb{R}$, avec $f(x) \to -\infty$ en $-\infty$ et $+\infty$ en $+\infty$. Par le théorème des valeurs intermédiaires (cas strictement monotone), 0 a exactement un antécédent. « 3 » est le maximum possible pour un polynôme de degré 3, pas le nombre réel ici ; « 0 » oublie que les limites sont de signes contraires ; « 2 » est impossible pour une fonction strictement monotone.")
Q("co1-02", 1, "co", r"L'équation $x^3 + x - 1 = 0$ a une unique solution réelle $\alpha$. Dans quel intervalle se trouve $\alpha$ ?",
  r"$[0{,}6 ; 0{,}7]$", [r"$[0{,}7 ; 0{,}8]$", r"$[0{,}5 ; 0{,}6]$", r"$[0 ; 0{,}5]$"],
  r"$f(x) = x^3 + x - 1$ est croissante. $f(0{,}6) = 0{,}216 + 0{,}6 - 1 = -0{,}184 < 0$ et $f(0{,}7) = 0{,}343 + 0{,}7 - 1 = 0{,}043 > 0$ : le changement de signe a lieu entre 0,6 et 0,7. Sur « $[0{,}7 ; 0{,}8]$ », $f$ est déjà positive ; sur « $[0{,}5 ; 0{,}6]$ » et « $[0 ; 0{,}5]$ », elle est encore négative.")

Q("de1-01", 1, "de", r"Quelle est la dérivée de $f(x) = \sqrt{x^2 + 1}$ ?",
  r"$\frac{x}{\sqrt{x^2 + 1}}$", [r"$\frac{1}{2\sqrt{x^2 + 1}}$", r"$\frac{2x}{\sqrt{x^2 + 1}}$", r"$\frac{x}{2\sqrt{x^2 + 1}}$"],
  r"$(\sqrt{u})' = \frac{u'}{2\sqrt{u}}$ avec $u' = 2x$ : $f'(x) = \frac{2x}{2\sqrt{x^2 + 1}} = \frac{x}{\sqrt{x^2 + 1}}$. « $\frac{1}{2\sqrt{x^2 + 1}}$ » oublie $u'$ ; « $\frac{2x}{\sqrt{x^2 + 1}}$ » oublie le 2 du dénominateur ; « $\frac{x}{2\sqrt{x^2 + 1}}$ » divise deux fois par 2.")
Q("de1-02", 1, "de", r"En quelle abscisse la courbe de $f(x) = x^3 - 3x^2 + 1$ a-t-elle un point d'inflexion ?",
  r"$x = 1$", [r"$x = 0$", r"$x = 2$", r"$x = -1$"],
  r"$f''(x) = 6x - 6$ s'annule en changeant de signe en $x = 1$ : la courbe passe de concave à convexe. « $x = 0$ » et « $x = 2$ » annulent $f'(x) = 3x^2 - 6x$ : ce sont les extremums, pas l'inflexion ; « $x = -1$ » vient d'une erreur de signe ($6x + 6$).")
Q("de1-03", 1, "de", r"$f$ est deux fois dérivable et convexe sur $\mathbb{R}$, et la tangente à sa courbe au point d'abscisse 0 a pour équation $y = 2x + 1$. Quelles affirmations sont vraies ?",
  [r"$f(x) \geq 2x + 1$ pour tout réel $x$", r"$f'(0) = 2$", r"$f(0) = 1$"],
  [r"$f'$ est décroissante sur $\mathbb{R}$", r"$f(x) \leq 2x + 1$ pour tout réel $x$"],
  r"La tangente en 0 a pour coefficient directeur $f'(0) = 2$ et passe par $(0 ; f(0)) = (0 ; 1)$. Une courbe convexe est au-dessus de ses tangentes. « $f'$ décroissante » caractérise une fonction concave : convexe signifie $f'$ croissante ; « $f(x) \leq 2x + 1$ » inverse la position (avec $f(x) = e^{2x}$ : $f(1) \approx 7{,}4 > 3$).")

Q("ln1-01", 1, "ln", r"Quel est l'ensemble des solutions de l'inéquation $\ln(2x - 1) \leq 0$ ?",
  r"$\left]\frac{1}{2} ; 1\right]$", [r"$]-\infty ; 1]$", r"$[1 ; +\infty[$", r"$\left]\frac{1}{2} ; +\infty\right[$"],
  r"Il faut d'abord $2x - 1 > 0$, soit $x > \frac{1}{2}$ ; puis $\ln(2x - 1) \leq 0 = \ln 1 \iff 2x - 1 \leq 1 \iff x \leq 1$ ($\ln$ est croissante). « $]-\infty ; 1]$ » oublie le domaine de définition ; « $[1 ; +\infty[$ » inverse le sens de l'inégalité ; « $\left]\frac{1}{2} ; +\infty\right[$ » est seulement le domaine.")
Q("ln1-02", 1, "ln", r"Que vaut $\ln(e^3) + \ln\left(\frac{1}{e}\right)$ ?",
  "2", ["4", "3", r"$-3$"],
  r"$\ln(e^3) = 3$ et $\ln\left(\frac{1}{e}\right) = -\ln e = -1$, d'où $3 - 1 = 2$. « 4 » prend $\ln\frac{1}{e} = +1$ ; « 3 » oublie le second terme ; « $-3$ » multiplie les deux logarithmes au lieu de les additionner.")
Q("ln1-03", 1, "ln", r"Que vaut $\lim\limits_{x \to 0,\, x > 0} x \ln x$ ?",
  "0", [r"$-\infty$", "1", r"$+\infty$"],
  r"Croissance comparée en 0 : $x$ « l'emporte » sur $\ln x$, et $x\ln x \to 0$ (par exemple $0{,}001 \times \ln 0{,}001 \approx -0{,}007$). « $-\infty$ » ne regarde que $\ln x \to -\infty$ ; « 1 » traite « $0 \times \infty$ » comme s'il valait 1, alors que c'est une forme indéterminée ; « $+\infty$ » oublie le signe : le produit est même négatif pour $0 < x < 1$.")

Q("tr1-01", 1, "tr", r"Quelles sont les solutions dans $[-\pi ; \pi]$ de l'équation $\cos x = \frac{1}{2}$ ?",
  r"$-\frac{\pi}{3}$ et $\frac{\pi}{3}$", [r"$\frac{\pi}{3}$ seulement", r"$\frac{\pi}{6}$ et $\frac{5\pi}{6}$", r"$\frac{\pi}{3}$ et $\frac{2\pi}{3}$"],
  r"$\cos\frac{\pi}{3} = \frac{1}{2}$ et le cosinus est pair : $\cos\left(-\frac{\pi}{3}\right) = \frac{1}{2}$ aussi. « $\frac{\pi}{3}$ seulement » oublie la solution négative ; « $\frac{\pi}{6}$ et $\frac{5\pi}{6}$ » résout $\sin x = \frac{1}{2}$ ; « $\frac{2\pi}{3}$ » a pour cosinus $-\frac{1}{2}$.")

Q("pr1-01", 1, "pr", r"Quelles sont les solutions sur $\mathbb{R}$ de l'équation différentielle $y' = -2y + 6$ ?",
  r"$x \mapsto Ce^{-2x} + 3$, $C \in \mathbb{R}$", [r"$x \mapsto Ce^{-2x} - 3$, $C \in \mathbb{R}$", r"$x \mapsto Ce^{2x} + 3$, $C \in \mathbb{R}$", r"$x \mapsto Ce^{-2x} + 6$, $C \in \mathbb{R}$"],
  r"Solution constante : $0 = -2c + 6$, donc $c = 3$. On ajoute les solutions de $y' = -2y$ : $Ce^{-2x}$. « $-3$ » se trompe de signe pour la constante ; « $Ce^{2x}$ » oublie le signe de $a = -2$ ; « $+6$ » prend $b$ au lieu de $-\frac{b}{a}$ : la constante 6 n'est pas solution ($0 \neq -12 + 6$).")
Q("pr1-02", 1, "pr", r"Quelle fonction est une primitive de $f(x) = \frac{2x}{x^2 + 1}$ sur $\mathbb{R}$ ?",
  r"$\ln(x^2 + 1)$", [r"$\ln(2x)$", r"$2\ln(x^2 + 1)$", r"$\frac{x^2}{\frac{x^3}{3} + x}$"],
  r"$f$ est de la forme $\frac{u'}{u}$ avec $u = x^2 + 1 > 0$ : une primitive est $\ln(u)$. « $\ln(2x)$ » prend le numérateur pour $u$ (et n'est même pas défini pour $x \leq 0$) ; « $2\ln(x^2 + 1)$ » compte deux fois le facteur 2, déjà dans $u' = 2x$ ; « $\frac{x^2}{\frac{x^3}{3} + x}$ » divise une primitive du numérateur par une primitive du dénominateur, ce qui ne marche jamais.")

Q("in1-01", 1, "in", r"Que vaut $\int_0^1 x e^x\,dx$ (intégration par parties) ?",
  "1", [r"$e$", r"$e - 1$", r"$\frac{e}{2}$"],
  r"Avec $u = x$, $v' = e^x$ : $\int_0^1 xe^x\,dx = [xe^x]_0^1 - \int_0^1 e^x\,dx = e - (e - 1) = 1$. « $e$ » oublie de retrancher la seconde intégrale ; « $e - 1$ » est seulement $\int_0^1 e^x\,dx$ ; « $\frac{e}{2}$ » intègre chaque facteur séparément, $\left[\frac{x^2}{2}e^x\right]_0^1$, ce qui est faux.")
Q("in1-02", 1, "in", r"$f$ est continue sur $[0 ; 3]$, avec $\int_0^3 f(x)\,dx = 5$ et $\int_0^1 f(x)\,dx = 2$. Que vaut $\int_1^3 f(x)\,dx$ ?",
  "3", ["7", r"$-3$", r"$\frac{10}{3}$"],
  r"Relation de Chasles : $\int_0^3 f = \int_0^1 f + \int_1^3 f$, donc $\int_1^3 f = 5 - 2 = 3$. « 7 » additionne au lieu de soustraire ; « $-3$ » se trompe de sens ; « $\frac{10}{3}$ » répartit 5 au prorata des longueurs (2 sur 3), ce qui ne vaut que si $f$ est constante : ici, la moyenne de $f$ vaut 2 sur $[0 ; 1]$ et $\frac{3}{2}$ sur $[1 ; 3]$.")
Q("in1-03", 1, "in", r"Quelle est l'aire du domaine compris entre les courbes de $y = x$ et $y = x^2$ pour $x$ entre 0 et 1 ?",
  r"$\frac{1}{6}$", [r"$-\frac{1}{6}$", r"$\frac{1}{2}$", r"$\frac{5}{6}$"],
  r"Sur $[0 ; 1]$, $x^2 \leq x$ : aire $= \int_0^1 (x - x^2)\,dx = \frac{1}{2} - \frac{1}{3} = \frac{1}{6}$. « $-\frac{1}{6}$ » intègre $x^2 - x$ (la courbe du bas moins celle du haut) : une aire est positive ; « $\frac{1}{2}$ » est l'aire sous $y = x$ seule ; « $\frac{5}{6}$ » additionne les deux aires.")

Q("dn1-01", 1, "dn", "Combien de mots différents (avec ou sans sens) obtient-on en permutant les 6 lettres de « PAPAYE » ?",
  "180", ["720", "360", "90"],
  r"On place les deux P ($\binom{6}{2} = 15$ choix), puis les deux A parmi les 4 places restantes ($\binom{4}{2} = 6$), puis Y et E ($2$ façons) : $15 \times 6 \times 2 = 180$, soit aussi $\frac{6!}{2!\,2!}$. « 720 » $= 6!$ compte comme différents des mots identiques ; « 360 » ne tient compte que d'une lettre doublée ; « 90 » divise une fois de trop par 2.")
Q("dn1-02", 1, "dn", r"Pour des entiers $0 \leq k < n$, quelles égalités sont toujours vraies ?",
  [r"$\binom{n}{k} = \binom{n}{n - k}$", r"$\binom{n}{k} + \binom{n}{k + 1} = \binom{n + 1}{k + 1}$", r"$\binom{n}{0} + \binom{n}{1} + \dots + \binom{n}{n} = 2^n$"],
  [r"$\binom{n}{2} = n(n - 1)$", r"$\binom{n}{0} + \binom{n}{1} + \dots + \binom{n}{n} = n!$"],
  r"Symétrie (choisir les $k$ éléments pris, c'est choisir les $n - k$ laissés), relation de Pascal, et somme = nombre de parties d'un ensemble à $n$ éléments, $2^n$. « $\binom{n}{2} = n(n - 1)$ » oublie de diviser par $2!$ : chaque paire est comptée deux fois ($\binom{4}{2} = 6$, pas 12). « $n!$ » compte les permutations, pas les parties : pour $n = 3$, $1 + 3 + 3 + 1 = 8 \neq 6$.")

Q("bi1-01", 1, "bi", r"$X$ suit la loi binomiale $\mathcal{B}(10 ; 0{,}1)$. Que vaut $P(X \geq 1)$ ?",
  r"$1 - 0{,}9^{10}$", [r"$0{,}9^{10}$", r"$10 \times 0{,}1$", r"$1 - 0{,}1^{10}$"],
  r"Événement contraire : $P(X \geq 1) = 1 - P(X = 0) = 1 - 0{,}9^{10} \approx 0{,}65$. « $0{,}9^{10}$ » est $P(X = 0)$ ; « $10 \times 0{,}1$ » $= 1$ additionne des probabilités d'événements non incompatibles (c'est l'espérance) ; « $1 - 0{,}1^{10}$ » est $P(X \leq 9)$.")
Q("bi1-02", 1, "bi", r"On lance 4 fois une pièce équilibrée. Quelle est la probabilité d'obtenir exactement 2 fois « pile » ?",
  r"$\frac{3}{8}$", [r"$\frac{1}{4}$", r"$\frac{1}{16}$", r"$\frac{1}{2}$"],
  r"$X \sim \mathcal{B}\left(4 ; \frac{1}{2}\right)$ : $P(X = 2) = \binom{4}{2}\left(\frac{1}{2}\right)^4 = \frac{6}{16} = \frac{3}{8}$. « $\frac{1}{16}$ » compte un seul chemin (PPFF), or il y en a 6 ; « $\frac{1}{4}$ » $= \left(\frac{1}{2}\right)^2$ oublie les deux autres lancers ; « $\frac{1}{2}$ » $= \frac{2}{4}$ confond proportion de piles et probabilité.")

Q("so1-01", 1, "so", r"On lance deux dés équilibrés à 6 faces, indépendants ; $S$ est la somme des deux faces. Chaque dé a pour variance $\frac{35}{12}$. Que vaut $V(S)$ ?",
  r"$\frac{35}{6}$", [r"$\frac{35}{12}$", r"$\frac{35}{3}$", "7"],
  r"Les dés sont indépendants : $V(S) = \frac{35}{12} + \frac{35}{12} = \frac{35}{6}$. « $\frac{35}{12}$ » est la variance d'un seul dé ; « $\frac{35}{3}$ » $= 4 \times \frac{35}{12}$ est $V(2X)$, comme si les deux dés donnaient toujours la même face ; « 7 » est l'espérance de $S$.")
Q("so1-02", 1, "so", r"$M_{25}$ est la moyenne d'un échantillon de taille 25 d'une loi d'écart-type 10. Quel est l'écart-type de $M_{25}$ ?",
  "2", [r"$0{,}4$", "10", "4"],
  r"$V(M_n) = \frac{V}{n} = \frac{100}{25} = 4$, donc $\sigma(M_n) = \frac{\sigma}{\sqrt{n}} = \frac{10}{5} = 2$. « 0,4 » $= \frac{10}{25}$ divise par $n$ au lieu de $\sqrt{n}$ ; « 10 » oublie que la moyenne fluctue moins qu'une seule valeur ; « 4 » est la variance de $M_{25}$, pas son écart-type.")

Q("lg1-01", 1, "lg", r"$M_{100}$ est la moyenne d'un échantillon de taille 100 d'une loi d'espérance $\mu$ et de variance 4. Quelle majoration de $P(|M_{100} - \mu| \geq 0{,}5)$ donne l'inégalité de concentration ?",
  r"$0{,}16$", ["16", r"$0{,}08$", r"$0{,}0016$"],
  r"$P(|M_n - \mu| \geq \delta) \leq \frac{V}{n\delta^2} = \frac{4}{100 \times 0{,}25} = 0{,}16$. « 16 » $= \frac{V}{\delta^2}$ oublie la taille $n$ de l'échantillon ; « 0,08 » $= \frac{V}{n\delta}$ oublie le carré de $\delta$ ; « 0,0016 » divise par $n^2$.")

Q("ve1-01", 1, "ve", r"Pour quelle valeur de $a$ les vecteurs $\vec{u}(2 ; -4 ; 6)$ et $\vec{v}(-1 ; a ; -3)$ sont-ils colinéaires ?",
  "2", [r"$-2$", r"$-8$", r"$\frac{1}{2}$"],
  r"$\vec{v} = -\frac{1}{2}\vec{u}$ d'après les coordonnées $x$ et $z$ ($-1 = -\frac{1}{2} \times 2$, $-3 = -\frac{1}{2} \times 6$), donc $a = -\frac{1}{2} \times (-4) = 2$. « $-2$ » oublie le signe du coefficient ; « $-8$ » multiplie par 2 au lieu de diviser ; « $\frac{1}{2}$ » prend le coefficient lui-même (sans son signe) pour $a$.")
Q("ve1-02", 1, "ve", r"Les vecteurs $\vec{u}(1 ; 0 ; 1)$, $\vec{v}(0 ; 1 ; 1)$ et $\vec{w}(1 ; 1 ; 2)$ forment-ils une base de l'espace ?",
  r"non, car $\vec{w} = \vec{u} + \vec{v}$",
  [r"oui, car aucun des trois n'est colinéaire à un autre", r"non, car $\vec{u}$ et $\vec{v}$ sont colinéaires", r"oui, car aucun des trois n'est nul"],
  r"$\vec{u} + \vec{v} = (1 ; 1 ; 2) = \vec{w}$ : $\vec{w}$ est combinaison linéaire des deux autres, les trois vecteurs sont coplanaires et ne forment pas une base. « aucun n'est colinéaire à un autre » ne suffit pas en dimension 3 : il faut qu'aucun ne soit combinaison des deux autres ; « $\vec{u}$ et $\vec{v}$ colinéaires » est faux (ils n'ont pas des coordonnées proportionnelles) ; « aucun n'est nul » est loin de suffire.")
Q("or1-01", 1, "or", r"Dans un repère orthonormé, quelle est la norme du vecteur $\vec{u}(2 ; -1 ; 2)$ ?",
  "3", ["9", "5", r"$\sqrt{3}$"],
  r"$\|\vec{u}\| = \sqrt{2^2 + (-1)^2 + 2^2} = \sqrt{9} = 3$. « 9 » oublie la racine ; « 5 » additionne les valeurs absolues des coordonnées ; « $\sqrt{3}$ » $= \sqrt{2 - 1 + 2}$ oublie les carrés.")
Q("re1-01", 1, "re", r"Quels systèmes sont des représentations paramétriques ($t \in \mathbb{R}$) de la droite passant par $A(2 ; 0 ; -1)$ et dirigée par $\vec{u}(1 ; -3 ; 2)$ ?",
  [r"$x = 2 + t$ ; $y = -3t$ ; $z = -1 + 2t$", r"$x = 3 - t$ ; $y = -3 + 3t$ ; $z = 1 - 2t$"],
  [r"$x = 1 + 2t$ ; $y = -3$ ; $z = 2 - t$", r"$x = 2 + t$ ; $y = 3t$ ; $z = -1 + 2t$"],
  r"Une représentation s'écrit « point + $t$ × vecteur directeur ». Avec $A$ et $\vec{u}$ : $x = 2 + t$ ; $y = -3t$ ; $z = -1 + 2t$. On peut aussi partir d'un autre point de la droite, $A + \vec{u} = (3 ; -3 ; 1)$, avec le vecteur directeur $-\vec{u}$ : c'est la même droite. « $x = 1 + 2t$ ; $y = -3$ ; $z = 2 - t$ » échange les rôles du point et du vecteur ; « $y = 3t$ » se trompe de signe : le vecteur directeur $(1 ; 3 ; 2)$ n'est pas colinéaire à $\vec{u}$.")

# ---------------------------------------------------------------------------
# NIVEAU 2 — J'applique (30)
# ---------------------------------------------------------------------------
Q("su2-01", 2, "su", r"$u_n = 1\,000 \times 0{,}9^n$. Quel est le plus petit entier $n$ tel que $u_n < 1$ ?",
  "66", ["65", "67", "10"],
  r"$1\,000 \times 0{,}9^n < 1 \iff n \ln 0{,}9 < -3\ln 10 \iff n > \frac{-3\ln 10}{\ln 0{,}9} \approx 65{,}6$ (le sens change car $\ln 0{,}9 < 0$). Donc $n = 66$. « 65 » arrondit par défaut : $u_{65} \approx 1{,}06 \geq 1$ ; « 67 » convient aussi mais n'est pas le plus petit ; « 10 » traite la baisse de 10 % comme une baisse fixe de 100 par étape (suite arithmétique).")
Q("su2-02", 2, "su", r"La suite $(u_n)$ est définie par $u_0 = 0$ et $u_{n+1} = \frac{1}{2}u_n + 3$. Quelle est sa limite ?",
  "6", ["3", r"$+\infty$", "0"],
  r"$v_n = u_n - 6$ vérifie $v_{n+1} = \frac{1}{2}u_n + 3 - 6 = \frac{1}{2}v_n$ : suite géométrique de raison $\frac{1}{2}$, donc $v_n \to 0$ et $u_n \to 6$ (6 est la solution de $\ell = \frac{1}{2}\ell + 3$). « 3 » est $u_1$ ; « $+\infty$ » oublie que les ajouts de 3 sont compensés par la division par 2 ; « 0 » est $u_0$.")
Q("su2-03", 2, "su", r"Pour $u_n = \frac{n}{n + 1}$, que vaut $u_{n+1} - u_n$ ?",
  r"$\frac{1}{(n + 1)(n + 2)}$", [r"$\frac{-1}{(n + 1)(n + 2)}$", r"$\frac{1}{n + 1}$", r"$\frac{1}{(n + 1)^2}$"],
  r"$\frac{n + 1}{n + 2} - \frac{n}{n + 1} = \frac{(n + 1)^2 - n(n + 2)}{(n + 1)(n + 2)} = \frac{1}{(n + 1)(n + 2)} > 0$ : la suite est croissante. « $\frac{-1}{\dots}$ » soustrait dans le mauvais ordre ; « $\frac{1}{n + 1}$ » soustrait les numérateurs sans réduire au même dénominateur ; « $\frac{1}{(n + 1)^2}$ » prend un faux dénominateur commun.")

Q("li2-01", 2, "li", r"Que vaut $\lim\limits_{x \to +\infty} \left(\sqrt{x^2 + x} - x\right)$ ?",
  r"$\frac{1}{2}$", ["0", r"$+\infty$", "1"],
  r"Forme « $\infty - \infty$ » : on multiplie par l'expression conjuguée, $\sqrt{x^2 + x} - x = \frac{x}{\sqrt{x^2 + x} + x} = \frac{1}{\sqrt{1 + \frac{1}{x}} + 1} \to \frac{1}{2}$. « 0 » croit que $\infty - \infty = 0$ ; « $+\infty$ » ne regarde que $\sqrt{x^2 + x}$ ; « 1 » oublie le second terme du dénominateur.")
Q("li2-02", 2, "li", r"Que vaut $\lim\limits_{x \to +\infty} \frac{3e^x + x}{e^x + 2}$ ?",
  "3", [r"$+\infty$", "1", "0"],
  r"On factorise par $e^x$ : $\frac{3 + xe^{-x}}{1 + 2e^{-x}} \to \frac{3 + 0}{1 + 0} = 3$ (croissance comparée : $xe^{-x} \to 0$). « $+\infty$ » ne regarde que le numérateur ; « 1 » est la valeur de la fraction en $x = 0$ ; « 0 » croit que l'exponentielle du dénominateur l'emporte, mais il y en a aussi une au numérateur.")

Q("co2-01", 2, "co", r"La suite définie par $u_0 = 1$ et $u_{n+1} = \frac{1}{2}\left(u_n + \frac{4}{u_n}\right)$ est à termes positifs et on admet qu'elle converge vers un réel $\ell > 0$. Que vaut $\ell$ ?",
  "2", ["4", r"$-2$", r"$\frac{5}{2}$"],
  r"$f(x) = \frac{1}{2}\left(x + \frac{4}{x}\right)$ est continue sur $]0 ; +\infty[$, donc la limite vérifie $\ell = f(\ell)$, soit $\ell = \frac{4}{\ell}$, $\ell^2 = 4$, $\ell = 2$ (car $\ell > 0$). « 4 » confond $\ell$ et $\ell^2$ ; « $-2$ » est l'autre racine, exclue car $\ell > 0$ ; « $\frac{5}{2}$ » est $u_1$.")
Q("co2-02", 2, "co", r"Combien de solutions réelles l'équation $x^3 - 3x + 1 = 0$ admet-elle ?",
  "3", ["1", "2", "0"],
  r"$h(x) = x^3 - 3x + 1$, $h'(x) = 3(x - 1)(x + 1)$. $h$ croît jusqu'à $h(-1) = 3 > 0$, décroît jusqu'à $h(1) = -1 < 0$, puis croît vers $+\infty$ ; et $h \to -\infty$ en $-\infty$. Le théorème des valeurs intermédiaires, appliqué sur chacun des 3 intervalles de monotonie, donne une solution par intervalle : 3. « 1 » ne regarde que le comportement aux infinis ; « 2 » oublie une branche ; « 0 » est impossible, $h$ change de signe.")

Q("de2-01", 2, "de", r"Quelle est la valeur maximale de $f(x) = xe^{-x}$ sur $\mathbb{R}$ ?",
  r"$\frac{1}{e}$", ["1", r"$e$", "0"],
  r"$f'(x) = (1 - x)e^{-x}$ : positive avant 1, négative après. Maximum en $x = 1$ : $f(1) = e^{-1} = \frac{1}{e}$. « 1 » est l'abscisse du maximum, pas sa valeur ; « $e$ » inverse l'exposant ; « 0 » est $f(0)$ et aussi la limite en $+\infty$, pas le maximum.")
Q("de2-02", 2, "de", r"Soit $f(x) = x^4 - 6x^2$. Quelle affirmation est vraie ?",
  r"$f$ est concave sur $[-1 ; 1]$", [r"$f$ est convexe sur $[-1 ; 1]$", r"$f$ est concave sur $[-\sqrt{3} ; \sqrt{3}]$", r"$f$ est convexe sur $\mathbb{R}$"],
  r"$f''(x) = 12x^2 - 12 = 12(x - 1)(x + 1)$, négatif exactement sur $[-1 ; 1]$ : $f$ y est concave, et convexe en dehors. « convexe sur $[-1 ; 1]$ » inverse le signe ; « $[-\sqrt{3} ; \sqrt{3}]$ » vient de $f'(x) = 4x(x^2 - 3)$, qui donne les variations, pas la convexité ; « convexe sur $\mathbb{R}$ » ignore le signe négatif de $f''$ entre $-1$ et 1.")
Q("de2-03", 2, "de", r"Quelle inégalité est vraie pour tout réel $x$ ?",
  r"$e^x \geq x + 1$", [r"$e^x \geq 2x + 1$", r"$e^x \leq x + 1$", r"$e^x \geq x + 2$"],
  r"$\exp$ est convexe ($\exp'' = \exp > 0$) donc sa courbe est au-dessus de sa tangente en 0, d'équation $y = x + 1$. « $2x + 1$ » n'est pas une tangente : pour $x = 0{,}1$, $e^{0{,}1} \approx 1{,}105 < 1{,}2$ ; « $e^x \leq x + 1$ » inverse la position ; « $x + 2$ » échoue en $x = 0$ ($1 < 2$).")

Q("ln2-01", 2, "ln", r"Quelles sont les solutions réelles de l'équation $e^{2x} - 3e^x + 2 = 0$ ?",
  r"$x = 0$ et $x = \ln 2$", [r"$x = 1$ et $x = 2$", r"$x = \ln 2$ seulement", r"$x = 0$ seulement"],
  r"Avec $X = e^x > 0$ : $X^2 - 3X + 2 = 0$, soit $X = 1$ ou $X = 2$. Puis $e^x = 1 \iff x = 0$ et $e^x = 2 \iff x = \ln 2$. « $x = 1$ et $x = 2$ » s'arrête aux valeurs de $X$ sans revenir à $x$ ; « $\ln 2$ seulement » et « 0 seulement » perdent une des deux racines (toutes deux positives, donc acceptables pour $X = e^x$).")
Q("ln2-02", 2, "ln", r"Quel est l'ensemble des solutions de l'équation $\ln x + \ln(x - 2) = \ln 3$ ?",
  r"$\{3\}$", [r"$\{-1 ; 3\}$", r"$\{-1\}$", r"$\left\{\frac{5}{2}\right\}$"],
  r"Domaine : $x > 2$. Alors $\ln(x(x - 2)) = \ln 3 \iff x^2 - 2x - 3 = 0 \iff x = 3$ ou $x = -1$, et seul 3 est dans le domaine. « $\{-1 ; 3\}$ » oublie le domaine ($\ln(-1)$ n'existe pas) ; « $\{-1\}$ » garde la mauvaise racine ; « $\frac{5}{2}$ » croit que $\ln x + \ln(x - 2) = \ln(2x - 2)$, alors que la somme des logarithmes est le logarithme du produit.")
Q("ln2-03", 2, "ln", r"Quel est le maximum de $f(x) = \frac{\ln x}{x}$ sur $]0 ; +\infty[$ ?",
  r"$\frac{1}{e}$", [r"$e$", "1", "0"],
  r"$f'(x) = \frac{1 - \ln x}{x^2}$ : positive pour $x < e$, négative après. Maximum en $x = e$ : $f(e) = \frac{1}{e}$. « $e$ » est l'abscisse du maximum ; « 1 » est $\ln e$, sans la division par $e$ ; « 0 » est $f(1)$ et la limite en $+\infty$.")

Q("tr2-01", 2, "tr", r"Que vaut $\int_0^{\pi} \sin x\,dx$ ?",
  "2", ["0", r"$-2$", "1"],
  r"Une primitive de $\sin$ est $-\cos$ : $[-\cos x]_0^{\pi} = -\cos\pi + \cos 0 = 1 + 1 = 2$. « 0 » confond avec l'intégrale sur une période entière $[0 ; 2\pi]$ ; « $-2$ » prend $\cos$ comme primitive de $\sin$ (erreur de signe) ; « 1 » oublie l'un des deux termes.")

Q("pr2-01", 2, "pr", r"Quelle est la solution de l'équation différentielle $y' = 0{,}5y - 2$ qui vérifie $y(0) = 1$ ?",
  r"$x \mapsto 4 - 3e^{0{,}5x}$", [r"$x \mapsto -4 + 5e^{0{,}5x}$", r"$x \mapsto e^{0{,}5x}$", r"$x \mapsto 4 - 3e^{-0{,}5x}$"],
  r"Solution constante : $0 = 0{,}5c - 2$, $c = 4$. Solutions : $y = Ce^{0{,}5x} + 4$, et $y(0) = C + 4 = 1$ donne $C = -3$. « $-4 + 5e^{0{,}5x}$ » se trompe de signe pour la constante (on aurait $y' = 0{,}5y + 2$) ; « $e^{0{,}5x}$ » oublie le terme $-2$ (elle vérifie $y' = 0{,}5y$) ; « $e^{-0{,}5x}$ » change le signe de $a$.")
Q("pr2-02", 2, "pr", r"Quelle est la primitive $F$ de $f(x) = \frac{1}{x}$ sur $]0 ; +\infty[$ telle que $F(1) = 2$ ?",
  r"$\ln x + 2$", [r"$\ln x$", r"$\ln(x + 2)$", r"$-\frac{1}{x^2} + 3$"],
  r"Les primitives de $\frac{1}{x}$ sur $]0 ; +\infty[$ sont les $\ln x + C$ ; $F(1) = 0 + C = 2$ donne $C = 2$. « $\ln x$ » vaut 0 en 1 ; « $\ln(x + 2)$ » met la constante dans le logarithme : sa dérivée est $\frac{1}{x + 2}$ ; « $-\frac{1}{x^2} + 3$ » est la dérivée de $\frac{1}{x}$ (plus une constante), pas une primitive.")
Q("pr2-03", 2, "pr", r"Un café refroidit dans une pièce à 20 °C. Sa température $T(t)$ (en °C, $t$ en minutes) vérifie $T' = -0{,}1(T - 20)$ et $T(0) = 80$. Que vaut $T(t)$ ?",
  r"$20 + 60e^{-0{,}1t}$", [r"$80e^{-0{,}1t}$", r"$20 + 80e^{-0{,}1t}$", r"$60 + 20e^{-0{,}1t}$"],
  r"$T' = -0{,}1T + 2$ : la solution constante est 20 (la température de la pièce), donc $T = 20 + Ce^{-0{,}1t}$ et $T(0) = 20 + C = 80$ donne $C = 60$. « $80e^{-0{,}1t}$ » oublie le 20 : le café descendrait sous la température de la pièce ; « $20 + 80e^{-0{,}1t}$ » vaut 100 en 0 ; « $60 + 20e^{-0{,}1t}$ » échange les rôles de 20 et 60 et tendrait vers 60 °C.")

Q("in2-01", 2, "in", r"Que vaut $\int_1^e \ln x\,dx$ (intégration par parties) ?",
  "1", [r"$e$", r"$e - 1$", r"$-1$"],
  r"Avec $u = \ln x$, $v' = 1$ : $\int_1^e \ln x\,dx = [x\ln x]_1^e - \int_1^e 1\,dx = e - (e - 1) = 1$. « $e$ » oublie de retrancher $\int_1^e 1\,dx$ ; « $e - 1$ » est seulement ce terme retranché ; « $-1$ » se trompe de signe en évaluant la primitive $x\ln x - x$ entre 1 et $e$.")
Q("in2-02", 2, "in", r"Pour $x \in [0 ; 1]$, on a $0 \leq \frac{x^2}{1 + x} \leq x^2$. Quel encadrement de $I = \int_0^1 \frac{x^2}{1 + x}\,dx$ en découle ?",
  r"$0 \leq I \leq \frac{1}{3}$", [r"$\frac{1}{3} \leq I \leq \frac{1}{2}$", r"$I \leq 0$", r"$\frac{1}{2} \leq I \leq 1$"],
  r"On intègre l'encadrement sur $[0 ; 1]$ (positivité de l'intégrale) : $0 \leq I \leq \int_0^1 x^2\,dx = \frac{1}{3}$. En fait $I = \ln 2 - \frac{1}{2} \approx 0{,}19$. « $\frac{1}{3} \leq I \leq \frac{1}{2}$ » inverse le sens de la majoration : $\frac{1}{3}$ est un majorant de $I$, pas un minorant ; « $I \leq 0$ » oublie que l'intégrale d'une fonction positive est positive ; « $\frac{1}{2} \leq I \leq 1$ » est incompatible avec $I \leq \frac{1}{3}$.")

Q("dn2-01", 2, "dn", "Une classe compte 6 filles et 5 garçons. Combien de groupes de 4 élèves contiennent exactement 2 filles ?",
  "150", ["330", "25", "300"],
  r"On choisit 2 filles parmi 6 et 2 garçons parmi 5 : $\binom{6}{2} \times \binom{5}{2} = 15 \times 10 = 150$. « 330 » $= \binom{11}{4}$ compte tous les groupes de 4 ; « 25 » additionne $15 + 10$ au lieu de multiplier ; « 300 » multiplie encore par 2 comme si l'ordre filles / garçons comptait.")
Q("dn2-02", 2, "dn", "Un jeu de 10 cartes contient 4 rouges et 6 noires. Combien de mains de 3 cartes contiennent au moins une carte rouge ?",
  "100", ["144", "120", "20"],
  r"Par le contraire : $\binom{10}{3} - \binom{6}{3} = 120 - 20 = 100$ (toutes les mains moins celles sans rouge). « 144 » $= 4 \times \binom{9}{2}$ choisit « la » rouge puis 2 cartes quelconques, et compte plusieurs fois les mains à 2 ou 3 rouges ; « 120 » compte toutes les mains ; « 20 » compte les mains sans rouge.")

Q("bi2-01", 2, "bi", r"$X$ suit une loi binomiale $\mathcal{B}(n ; p)$ avec $E(X) = 6$ et $V(X) = 4{,}2$. Quels sont ses paramètres ?",
  r"$n = 20$ et $p = 0{,}3$", [r"$n = 10$ et $p = 0{,}6$", r"$n = 20$ et $p = 0{,}7$", r"$n = 60$ et $p = 0{,}1$"],
  r"$1 - p = \frac{V(X)}{E(X)} = \frac{4{,}2}{6} = 0{,}7$, donc $p = 0{,}3$ et $n = \frac{6}{0{,}3} = 20$. « $n = 10$, $p = 0{,}6$ » a la bonne espérance mais une variance de 2,4 ; « $p = 0{,}7$ » confond $p$ et $1 - p$ (espérance 14) ; « $n = 60$, $p = 0{,}1$ » a la bonne espérance mais une variance de 5,4.")
Q("bi2-02", 2, "bi", r"Chaque essai réussit avec la probabilité 0,1, indépendamment des autres. Quel est le plus petit nombre $n$ d'essais pour que la probabilité d'au moins un succès soit au moins 0,99 ?",
  "44", ["43", "45", "10"],
  r"$1 - 0{,}9^n \geq 0{,}99 \iff 0{,}9^n \leq 0{,}01 \iff n \geq \frac{\ln 0{,}01}{\ln 0{,}9} \approx 43{,}7$ (le sens change car $\ln 0{,}9 < 0$), donc $n = 44$. « 43 » arrondit par défaut : $1 - 0{,}9^{43} \approx 0{,}989 < 0{,}99$ ; « 45 » convient mais n'est pas le plus petit ; « 10 » $= \frac{1}{p}$ est le nombre moyen d'essais jusqu'au premier succès, une autre question.")

Q("so2-01", 2, "so", "Une urne contient 10 boules numérotées de 1 à 10. On tire successivement 3 boules, sans remise ; $S$ est la somme des 3 numéros. Que vaut $E(S)$ ?",
  r"$16{,}5$", [r"$5{,}5$", "15", "on ne peut pas la calculer, car les tirages ne sont pas indépendants"],
  r"Par symétrie (aucune boule n'est favorisée, à aucun rang), chaque tirage, pris seul, donne un numéro uniforme sur $\{1, \dots, 10\}$, d'espérance 5,5. La linéarité de l'espérance ne demande pas l'indépendance : $E(S) = 3 \times 5{,}5 = 16{,}5$. « 5,5 » est l'espérance d'un seul numéro ; « 15 » est $3 \times 5$, avec une fausse moyenne ; l'indépendance n'est nécessaire que pour additionner les variances, pas les espérances.")

Q("lg2-01", 2, "lg", r"Une variable aléatoire a pour espérance $\mu$ et pour variance 1. Quelle est la plus petite taille $n$ d'échantillon pour laquelle l'inégalité de concentration garantit $P(|M_n - \mu| \geq 0{,}1) \leq 0{,}05$ ?",
  "2 000", ["200", "100", "40 000"],
  r"Il suffit que $\frac{V}{n\delta^2} \leq 0{,}05$, soit $n \geq \frac{1}{0{,}05 \times 0{,}01} = 2\,000$. « 200 » utilise $\delta$ au lieu de $\delta^2$ ; « 100 » $= \frac{1}{\delta^2}$ oublie le risque 0,05 ; « 40 000 » met le risque au carré : cette taille suffit aussi, mais elle n'est pas la plus petite.")
Q("lg2-02", 2, "lg", r"On lance $n = 1\,000$ fois un dé équilibré ; $F$ est la fréquence des 6, de variance $\frac{1}{n} \times \frac{1}{6} \times \frac{5}{6}$. Quelle majoration de $P\left(\left|F - \frac{1}{6}\right| \geq 0{,}05\right)$ donne l'inégalité de Bienaymé-Tchebychev ?",
  r"$\frac{1}{18}$", [r"$\frac{1}{360}$", r"$\frac{1}{15}$", r"$\frac{500}{9}$"],
  r"$V(F) = \frac{5}{36\,000}$, d'où $\frac{V(F)}{0{,}05^2} = \frac{5}{36\,000 \times 0{,}0025} = \frac{1}{18} \approx 0{,}056$. « $\frac{1}{360}$ » divise par $\delta$ au lieu de $\delta^2$ ; « $\frac{1}{15}$ » prend $p = \frac{1}{6}$ au lieu de $p(1 - p)$ ; « $\frac{500}{9}$ » oublie le facteur $\frac{1}{n}$ (et dépasse 1, ce qui ne majore rien).")

Q("ve2-01", 2, "ve", r"La droite $d_1$ passe par $A(1 ; 0 ; 0)$, dirigée par $\vec{u}(1 ; 1 ; 0)$ ; la droite $d_2$ passe par $B(0 ; 0 ; 2)$, dirigée par $\vec{v}(0 ; 1 ; 1)$. Quelle est leur position relative ?",
  "non coplanaires", ["sécantes", "parallèles", "confondues"],
  r"$\vec{u}$ et $\vec{v}$ ne sont pas colinéaires : ni parallèles ni confondues. Intersection : $(1 + t ; t ; 0) = (0 ; s ; 2 + s)$ donne $t = -1$, puis $s = t = -1$, et $0 = 2 + s = 1$ : impossible. Pas de point commun et pas parallèles : non coplanaires. « sécantes » oublie de vérifier la troisième équation ; « parallèles » et « confondues » demandent des vecteurs directeurs colinéaires.")
Q("or2-01", 2, "or", r"Dans un repère orthonormé, quelle est la mesure de l'angle entre $\vec{u}(1 ; 1 ; 0)$ et $\vec{v}(1 ; 0 ; 1)$ ?",
  r"$\frac{\pi}{3}$", [r"$\frac{\pi}{6}$", r"$\frac{\pi}{4}$", r"$\frac{\pi}{2}$"],
  r"$\cos\theta = \frac{\vec{u} \cdot \vec{v}}{\|\vec{u}\|\,\|\vec{v}\|} = \frac{1}{\sqrt{2} \times \sqrt{2}} = \frac{1}{2}$, donc $\theta = \frac{\pi}{3}$. « $\frac{\pi}{6}$ » a pour cosinus $\frac{\sqrt{3}}{2}$ (confusion avec le sinus) ; « $\frac{\pi}{4}$ » correspond à $\cos\theta = \frac{1}{\sqrt{2}}$, en ne divisant que par une norme ; « $\frac{\pi}{2}$ » voudrait un produit scalaire nul, or il vaut 1.")
Q("or2-02", 2, "or", r"Quel vecteur est normal au plan passant par $A(1 ; 0 ; 0)$, $B(0 ; 2 ; 0)$ et $C(0 ; 0 ; 3)$ ?",
  r"$(6 ; 3 ; 2)$", [r"$(1 ; 2 ; 3)$", r"$(3 ; 2 ; 1)$", r"$(-6 ; 3 ; 2)$"],
  r"$\overrightarrow{AB}(-1 ; 2 ; 0)$ et $\overrightarrow{AC}(-1 ; 0 ; 3)$. Pour $\vec{n}(6 ; 3 ; 2)$ : $-6 + 6 + 0 = 0$ et $-6 + 0 + 6 = 0$, orthogonal aux deux. « $(1 ; 2 ; 3)$ » reprend les longueurs sur les axes ($\vec{n} \cdot \overrightarrow{AB} = 3 \neq 0$) ; « $(3 ; 2 ; 1)$ » donne $\vec{n} \cdot \overrightarrow{AB} = 1 \neq 0$ ; « $(-6 ; 3 ; 2)$ » se trompe de signe ($\vec{n} \cdot \overrightarrow{AB} = 12 \neq 0$).")
Q("re2-01", 2, "re", r"La droite de représentation paramétrique $x = 1 + t$ ; $y = 2 - t$ ; $z = 3t$ ($t \in \mathbb{R}$) coupe le plan d'équation $x + y + z - 9 = 0$. En quel point ?",
  r"$(3 ; 0 ; 6)$", [r"$(1 ; 2 ; 0)$", r"$(3 ; 4 ; 6)$", r"$(2 ; 1 ; 3)$"],
  r"On remplace : $(1 + t) + (2 - t) + 3t - 9 = 0 \iff 3t = 6 \iff t = 2$, d'où le point $(3 ; 0 ; 6)$, qui vérifie bien $3 + 0 + 6 = 9$. « $(1 ; 2 ; 0)$ » est le point de la droite pour $t = 0$ ; « $(3 ; 4 ; 6)$ » se trompe de signe sur $y$ ($2 + t$) ; « $(2 ; 1 ; 3)$ » est le point pour $t = 1$, qui n'est pas dans le plan ($2 + 1 + 3 = 6$).")

# ---------------------------------------------------------------------------
# NIVEAU 3 — Je calcule sans piège (30)
# ---------------------------------------------------------------------------
Q("su3-01", 3, "su", r"La suite $(u_n)$ est définie par $u_0 = 1$ et $u_{n+1} = \sqrt{2 + u_n}$. On admet que $1 \leq u_n \leq u_{n+1} \leq 2$ pour tout $n$. Quelle est sa limite ?",
  "2", [r"$-1$", r"$\sqrt{2}$", r"$+\infty$"],
  r"Croissante et majorée par 2 : la suite converge vers $\ell$, et $f(x) = \sqrt{2 + x}$ étant continue, $\ell = \sqrt{2 + \ell}$, d'où $\ell^2 - \ell - 2 = 0$ : $\ell = 2$ ou $\ell = -1$. « $-1$ » est l'autre racine, exclue car $u_n \geq 1$ (et une racine carrée est positive) ; « $\sqrt{2}$ » oublie le $u_n$ sous la racine ; « $+\infty$ » contredit la majoration par 2.")
Q("su3-02", 3, "su", r"Quelle est la limite de la suite définie par $u_n = \frac{n^{10}}{1{,}1^n}$ ?",
  "0", [r"$+\infty$", "1", "10"],
  r"$1{,}1^n = e^{n\ln 1{,}1}$ avec $\ln 1{,}1 > 0$, et par croissance comparée l'exponentielle l'emporte sur toute puissance de $n$ : $u_n \to 0$. « $+\infty$ » se fie aux premiers termes, qui sont énormes ($u_{100} \approx 7 \times 10^{15}$), mais la suite finit par décroître vers 0 ; « 1 » croit que numérateur et dénominateur se compensent ; « 10 » prend l'exposant.")
Q("su3-03", 3, "su", r"La suite $(u_n)$ est définie par $u_0 = 5$ et $u_{n+1} = 0{,}5u_n + 1$. Quelles affirmations sont vraies ?",
  [r"$(u_n)$ est décroissante", r"$u_n \geq 2$ pour tout $n$", r"$(u_n)$ converge vers 2"],
  [r"$(u_n)$ converge vers 0", r"$u_n = 5 \times 0{,}5^n + 1$ pour tout $n$"],
  r"Avec $v_n = u_n - 2$ : $v_{n+1} = 0{,}5\,v_n$ et $v_0 = 3$, donc $u_n = 2 + 3 \times 0{,}5^n$ : décroissante, toujours au-dessus de 2, de limite 2. « converge vers 0 » oublie le $+1$ (c'est $v_n$ qui tend vers 0) ; « $5 \times 0{,}5^n + 1$ » donne $u_0 = 6$ au lieu de 5 : la forme $a q^n + b$ se construit avec le point fixe 2, pas avec la constante 1.")

Q("li3-01", 3, "li", r"Que vaut $\lim\limits_{x \to 0} \frac{e^x - 1}{x}$ ?",
  "1", ["0", r"$e$", r"$+\infty$"],
  r"C'est le taux d'accroissement de $\exp$ en 0 : sa limite est $\exp'(0) = e^0 = 1$. « 0 » croit que « $\frac{0}{0} = 0$ » ; « $e$ » confond $\exp'(0)$ et $\exp(1)$ ; « $+\infty$ » ne regarde que le dénominateur qui tend vers 0, alors que le numérateur aussi.")
Q("li3-02", 3, "li", r"Pour tout $x > 1$, $\frac{x - 1}{x} \leq f(x) \leq \frac{x + 1}{x}$. Que peut-on dire de $f$ en $+\infty$ ?",
  r"$\lim\limits_{x \to +\infty} f(x) = 1$", [r"$\lim\limits_{x \to +\infty} f(x) = 0$", r"$\lim\limits_{x \to +\infty} f(x) = +\infty$", "on ne peut rien conclure sans l'expression de $f$"],
  r"Les deux bornes tendent vers 1 : $\frac{x - 1}{x} = 1 - \frac{1}{x}$ et $\frac{x + 1}{x} = 1 + \frac{1}{x}$. Par le théorème des gendarmes, $f(x) \to 1$, sans connaître $f$ : la droite $y = 1$ est asymptote. « 0 » et « $+\infty$ » ne sont compatibles avec aucune des bornes ; « on ne peut rien conclure » oublie le théorème des gendarmes, fait pour cela.")

Q("co3-01", 3, "co", r"$g$ est continue et strictement croissante sur $[0 ; 4]$, avec $g(0) = -2$ et $g(4) = 6$. Combien de solutions l'équation $g(x) = 7$ a-t-elle dans $[0 ; 4]$ ?",
  "0", ["1", "2", "on ne peut pas savoir"],
  r"$g$ est strictement croissante : pour $x \in [0 ; 4]$, $g(x) \leq g(4) = 6 < 7$. L'équation n'a donc aucune solution dans $[0 ; 4]$. « 1 » applique le théorème des valeurs intermédiaires sans vérifier que 7 est entre $g(0)$ et $g(4)$ ; « 2 » est impossible pour une fonction strictement monotone ; « on ne peut pas savoir » oublie que la monotonie suffit à conclure.")

Q("de3-01", 3, "de", r"Où se trouvent les points d'inflexion de la courbe de $f(x) = \ln(x^2 + 1)$ ?",
  r"en $x = -1$ et en $x = 1$", [r"en $x = 0$ seulement", "nulle part", r"en $x = 1$ seulement"],
  r"$f'(x) = \frac{2x}{x^2 + 1}$ et $f''(x) = \frac{2(1 - x^2)}{(x^2 + 1)^2}$, qui change de signe en $-1$ et en 1 : deux points d'inflexion. « $x = 0$ » annule $f'$ : c'est le minimum ; « nulle part » oublie que $f''$ devient négative pour $|x| > 1$ ; « $x = 1$ seulement » oublie la symétrie ($f$ est paire).")
Q("de3-02", 3, "de", r"Soit $f(x) = e^{-x^2}$. Que vaut $f''(x)$ ?",
  r"$(4x^2 - 2)e^{-x^2}$", [r"$-2xe^{-x^2}$", r"$4x^2e^{-x^2}$", r"$(2 - 4x^2)e^{-x^2}$"],
  r"$f'(x) = -2xe^{-x^2}$ ; on dérive le produit : $f''(x) = -2e^{-x^2} + (-2x)(-2x)e^{-x^2} = (4x^2 - 2)e^{-x^2}$. « $-2xe^{-x^2}$ » est $f'$ ; « $4x^2e^{-x^2}$ » oublie la dérivée du facteur $-2x$ ; « $(2 - 4x^2)e^{-x^2}$ » se trompe de signe partout.")

Q("ln3-01", 3, "ln", r"Que vaut $\lim\limits_{x \to +\infty} \frac{(\ln x)^2}{x}$ ?",
  "0", [r"$+\infty$", "1", "2"],
  r"Croissance comparée : toute puissance de $\ln x$ est négligeable devant $x$. Avec $X = \sqrt{x}$ : $\frac{(\ln x)^2}{x} = \left(\frac{2\ln X}{X}\right)^2 \to 0$. « $+\infty$ » ne regarde que le numérateur ; « 1 » croit que les deux infinis se compensent ; « 2 » prend l'exposant.")
Q("ln3-02", 3, "ln", r"Quelle inégalité est vraie pour tout réel $x > 0$ ?",
  r"$\ln x \leq x - 1$", [r"$\ln x \geq x - 1$", r"$\ln x \leq x - 2$", r"$\ln x \geq 1 - x$"],
  r"$\ln$ est concave ($\ln''(x) = -\frac{1}{x^2} < 0$) : sa courbe est sous sa tangente en 1, d'équation $y = x - 1$. « $\ln x \geq x - 1$ » inverse la position (en $x = 2$ : $0{,}69 < 1$) ; « $x - 2$ » échoue en $x = 1$ ($0 > -1$) ; « $1 - x$ » échoue pour $x = 0{,}5$ ($\ln 0{,}5 \approx -0{,}69 < 0{,}5$).")

Q("tr3-01", 3, "tr", r"Quel est le maximum de $f(x) = x + 2\cos x$ sur $[0 ; \pi]$ ?",
  r"$\frac{\pi}{6} + \sqrt{3}$", ["2", r"$\pi - 2$", r"$\frac{\pi}{6}$"],
  r"$f'(x) = 1 - 2\sin x$ s'annule en $\frac{\pi}{6}$ et $\frac{5\pi}{6}$ : $f$ croît sur $\left[0 ; \frac{\pi}{6}\right]$, décroît sur $\left[\frac{\pi}{6} ; \frac{5\pi}{6}\right]$, puis croît. On compare $f\left(\frac{\pi}{6}\right) = \frac{\pi}{6} + \sqrt{3} \approx 2{,}26$ et $f(\pi) = \pi - 2 \approx 1{,}14$ : le maximum vaut $\frac{\pi}{6} + \sqrt{3}$. « 2 » est $f(0)$ ; « $\pi - 2$ » est $f(\pi)$, un maximum local seulement à la borne ; « $\frac{\pi}{6}$ » est l'abscisse du maximum.")

Q("pr3-01", 3, "pr", r"L'équation différentielle $y' = 2y - 4x$ admet la solution particulière $x \mapsto 2x + 1$. Quelles sont toutes ses solutions sur $\mathbb{R}$ ?",
  r"$x \mapsto Ce^{2x} + 2x + 1$, $C \in \mathbb{R}$", [r"$x \mapsto Ce^{2x}(2x + 1)$, $C \in \mathbb{R}$", r"$x \mapsto Ce^{-2x} + 2x + 1$, $C \in \mathbb{R}$", r"$x \mapsto 2x + 1 + C$, $C \in \mathbb{R}$"],
  r"Solutions = solution particulière + solutions de l'équation sans second membre $y' = 2y$, soit $Ce^{2x} + 2x + 1$. « $Ce^{2x}(2x + 1)$ » multiplie au lieu d'additionner ; « $Ce^{-2x}$ » se trompe de signe pour $a = 2$ ; « $2x + 1 + C$ » traite l'équation comme $y' = f$, où l'on ajoute une constante.")
Q("pr3-02", 3, "pr", r"Quelles fonctions sont des primitives de $f(x) = xe^{x^2}$ sur $\mathbb{R}$ ?",
  [r"$\frac{1}{2}e^{x^2}$", r"$\frac{1}{2}e^{x^2} + 5$", r"$\frac{e^{x^2} + 1}{2}$"],
  [r"$e^{x^2}$", r"$\frac{x^2}{2}e^{x^2}$"],
  r"$f = \frac{1}{2}u'e^u$ avec $u = x^2$ : une primitive est $\frac{1}{2}e^{x^2}$, et les autres en diffèrent d'une constante ($+5$, ou $+\frac{1}{2}$). « $e^{x^2}$ » a pour dérivée $2xe^{x^2}$, le double de $f$ ; « $\frac{x^2}{2}e^{x^2}$ » prend une primitive de chaque facteur séparément, ce qui ne donne jamais une primitive d'un produit.")

Q("in3-01", 3, "in", r"Pour tout entier $n \geq 0$, on pose $I_n = \int_0^1 \frac{x^n}{1 + x}\,dx$. Que vaut $I_n + I_{n+1}$ ?",
  r"$\frac{1}{n + 1}$", [r"$\frac{1}{n + 2}$", r"$\ln 2$", r"$\frac{1}{(n + 1)(n + 2)}$"],
  r"$I_n + I_{n+1} = \int_0^1 \frac{x^n(1 + x)}{1 + x}\,dx = \int_0^1 x^n\,dx = \frac{1}{n + 1}$. « $\frac{1}{n + 2}$ » intègre $x^{n+1}$ au lieu de $x^n$ ; « $\ln 2$ » est $I_0$ seul ; « $\frac{1}{(n + 1)(n + 2)}$ » multiplie au lieu d'additionner.")
Q("in3-02", 3, "in", r"Que vaut $\int_0^{\pi} x\sin x\,dx$ (intégration par parties) ?",
  r"$\pi$", ["0", "2", r"$-\pi$"],
  r"Avec $u = x$, $v' = \sin x$, $v = -\cos x$ : $[-x\cos x]_0^{\pi} + \int_0^{\pi}\cos x\,dx = \pi + 0 = \pi$. « 0 » pense que l'intégrande change de signe sur $[0 ; \pi]$, or $x\sin x \geq 0$ ; « 2 » est $\int_0^{\pi}\sin x\,dx$, sans le facteur $x$ ; « $-\pi$ » prend $\cos$ comme primitive de $\sin$.")
Q("in3-03", 3, "in", r"$f$ est continue sur $[0 ; 2]$ et $1 \leq f(x) \leq 3$ pour tout $x$ de $[0 ; 2]$. Quelles affirmations sont toujours vraies ?",
  [r"$2 \leq \int_0^2 f(x)\,dx \leq 6$", r"la valeur moyenne de $f$ sur $[0 ; 2]$ est comprise entre 1 et 3", r"$\int_0^2 f(x)\,dx \geq 0$"],
  [r"$\int_0^2 f(x)\,dx = 4$", r"$1 \leq \int_0^2 f(x)\,dx \leq 3$"],
  r"On intègre l'encadrement sur un intervalle de longueur 2 : $2 \times 1 \leq \int_0^2 f \leq 2 \times 3$ ; en divisant par 2, la valeur moyenne est entre 1 et 3 ; et $f$ positive donne une intégrale positive. « $= 4$ » n'est vrai que pour certaines fonctions (avec $f = 1$, l'intégrale vaut 2) ; « entre 1 et 3 » oublie de multiplier par la longueur 2 (avec $f = 3$, l'intégrale vaut 6).")

Q("dn3-01", 3, "dn", "Sur un quadrillage, on va du point (0 ; 0) au point (4 ; 3) par des pas d'une unité, vers la droite ou vers le haut uniquement. Combien de chemins différents ?",
  "35", ["12", "128", "5 040"],
  r"Un chemin = un mot de 7 pas contenant 4 « droite » et 3 « haut » : on choisit la place des 3 « haut », $\binom{7}{3} = 35$. « 12 » $= 4 \times 3$ ; « 128 » $= 2^7$ autorise n'importe quelle suite de pas, même celles qui n'arrivent pas en $(4 ; 3)$ ; « 5 040 » $= 7!$ traite les 7 pas comme tous différents.")
Q("dn3-02", 3, "dn", r"Combien de parties à 4 éléments de $\{1, 2, \dots, 10\}$ contiennent le nombre 1 ?",
  "84", ["210", "126", "504"],
  r"Le 1 est imposé ; on choisit les 3 autres éléments parmi les 9 restants : $\binom{9}{3} = 84$. « 210 » $= \binom{10}{4}$ compte toutes les parties ; « 126 » $= \binom{9}{4}$ compte celles qui ne contiennent pas 1 (et $84 + 126 = 210$) ; « 504 » $= 9 \times 8 \times 7$ tient compte de l'ordre.")

Q("bi3-01", 3, "bi", r"$X$ suit la loi binomiale $\mathcal{B}(100 ; 0{,}5)$. Que vaut $P(X = 50)$, arrondi au millième ?",
  r"$0{,}080$", [r"$0{,}500$", r"$0{,}010$", r"$0{,}000$"],
  r"$P(X = 50) = \binom{100}{50} \times 0{,}5^{100} \approx 0{,}0796$, soit 0,080 : la valeur la plus probable reste peu probable. « 0,500 » confond « 50 % des lancers » et « probabilité 0,5 » ; « 0,010 » $= \frac{1}{100}$ suppose les 101 valeurs à peu près équiprobables ; « 0,000 » calcule seulement $0{,}5^{100}$ (une seule liste de 100 résultats) et oublie le coefficient $\binom{100}{50}$, le nombre de façons de placer les 50 succès.")
Q("bi3-02", 3, "bi", r"$X$ suit la loi binomiale $\mathcal{B}(10 ; 0{,}35)$. Quelle est la valeur de $k$ pour laquelle $P(X = k)$ est la plus grande ?",
  "3", ["4", r"$3{,}5$", "10"],
  r"Le rapport $\frac{P(X = k + 1)}{P(X = k)} = \frac{(10 - k) \times 0{,}35}{(k + 1) \times 0{,}65}$ dépasse 1 seulement pour $k \leq 2$ : la probabilité croît jusqu'à $k = 3$ puis décroît ($P(X = 3) \approx 0{,}252$, $P(X = 4) \approx 0{,}238$). « 4 » arrondit l'espérance 3,5 vers le haut, sans calcul ; « 3,5 » est l'espérance, qui n'est pas une valeur prise par $X$ ; « 10 » est le nombre d'épreuves.")
Q("bi3-03", 3, "bi", r"$X$ suit la loi binomiale $\mathcal{B}(n ; p)$, avec $n \geq 2$ et $0 < p < 1$. Quelles affirmations sont toujours vraies ?",
  [r"$P(X = n) = p^n$", r"$V(X) \leq \frac{n}{4}$", r"$n - X$ suit la loi $\mathcal{B}(n ; 1 - p)$"],
  [r"$P(X \leq 1) = (1 - p)^n + p(1 - p)^{n-1}$", r"$E(X^2) = (np)^2$"],
  r"$X = n$ : $n$ succès, $p^n$. $V(X) = np(1 - p)$ et $p(1 - p) \leq \frac{1}{4}$. $n - X$ compte les échecs, de probabilité $1 - p$ chacun. « $P(X \leq 1)$ » oublie le coefficient $\binom{n}{1} = n$ devant $p(1 - p)^{n-1}$ : le succès peut arriver à n'importe laquelle des $n$ épreuves. « $E(X^2) = (np)^2$ » oublie la variance : $E(X^2) = V(X) + E(X)^2$.")
Q("bi3-04", 3, "bi", r"Une compagnie vend 52 billets pour un vol de 50 places. Chaque passager se présente avec la probabilité 0,9, indépendamment des autres. Quelle est la probabilité, arrondie au millième, que des passagers présents restent sans place ?",
  r"$0{,}028$", [r"$0{,}004$", r"$0{,}024$", r"$0{,}100$"],
  r"$X \sim \mathcal{B}(52 ; 0{,}9)$ compte les passagers présents ; il y a surréservation si $X \geq 51$ : $P(X = 51) + P(X = 52) = 52 \times 0{,}9^{51} \times 0{,}1 + 0{,}9^{52} \approx 0{,}024\,1 + 0{,}004\,2 \approx 0{,}028$. « 0,004 » ne garde que $X = 52$ ; « 0,024 » ne garde que $X = 51$ ; « 0,100 » est la probabilité qu'un passager donné ne vienne pas.")

Q("so3-01", 3, "so", r"$X_1, \dots, X_{36}$ sont indépendantes, de même loi, d'espérance 2 et de variance 9. Quel est l'écart-type de $S = X_1 + \dots + X_{36}$ ?",
  "18", ["324", "108", r"$0{,}5$"],
  r"$V(S) = 36 \times 9 = 324$, donc $\sigma(S) = \sqrt{324} = 18 = 3\sqrt{36}$. « 324 » est la variance, pas l'écart-type ; « 108 » $= 36 \times 3$ additionne les écarts-types : ce sont les variances qui s'ajoutent ; « 0,5 » $= \frac{3}{6}$ est l'écart-type de la moyenne $\frac{S}{36}$.")
Q("so3-02", 3, "so", r"$X$ et $Y$ sont indépendantes, avec $V(X) = 1$ et $V(Y) = 4$. Que vaut $V(2X + Y)$ ?",
  "8", ["6", "16", "5"],
  r"$V(2X + Y) = 2^2 V(X) + V(Y) = 4 + 4 = 8$. « 6 » $= 2 \times 1 + 4$ oublie le carré du coefficient ; « 16 » $= (2 \times 1 + 2)^2$ additionne les écarts-types puis élève au carré ; « 5 » oublie le coefficient 2.")

Q("lg3-01", 3, "lg", r"$X_1, \dots, X_n$ sont indépendantes, de même loi, d'espérance 3 et de variance 2 ; $M_n$ est leur moyenne. Quelles affirmations sont vraies ?",
  [r"$E(M_n) = 3$", r"$V(M_n) = \frac{2}{n}$", r"pour tout $\delta > 0$, $P(|M_n - 3| \geq \delta) \to 0$ quand $n \to +\infty$"],
  [r"$V(M_n) = 2$", r"$M_n = 3$ dès que $n$ est assez grand"],
  r"$E(M_n) = \frac{n \times 3}{n} = 3$ ; $V(M_n) = \frac{n \times 2}{n^2} = \frac{2}{n}$ ; l'inégalité de concentration donne $P(|M_n - 3| \geq \delta) \leq \frac{2}{n\delta^2} \to 0$ : c'est la loi des grands nombres. « $V(M_n) = 2$ » oublie la division par $n^2$ ; « $M_n = 3$ » confond « proche de 3 avec une forte probabilité » et « égal à 3 » : par exemple si $X$ vaut $3 - \sqrt{2}$ ou $3 + \sqrt{2}$ avec probabilité $\frac{1}{2}$, $M_n$ n'est jamais égal à 3 quand $n$ est impair.")
Q("lg3-02", 3, "lg", r"$X$ suit la loi binomiale $\mathcal{B}(100 ; 0{,}5)$. L'inégalité de Bienaymé-Tchebychev donne $P(|X - 50| \geq 10) \leq 0{,}25$. Quelle est la valeur exacte de $P(|X - 50| \geq 10)$, arrondie au centième ?",
  r"$0{,}06$", [r"$0{,}25$", r"$0{,}03$", r"$0{,}94$"],
  r"$P(X \leq 40) + P(X \geq 60) \approx 0{,}028\,4 + 0{,}028\,4 \approx 0{,}057$, soit 0,06 : l'inégalité est vraie mais loin d'être optimale. « 0,25 » est la majoration, pas la probabilité ; « 0,03 » ne compte qu'une des deux queues ; « 0,94 » est la probabilité de l'événement contraire, $P(|X - 50| < 10)$.")

Q("ve3-01", 3, "ve", r"Pour quelle valeur de $m$ les points $A(1 ; 2 ; 3)$, $B(2 ; 4 ; 5)$ et $C(4 ; 8 ; m)$ sont-ils alignés ?",
  "9", ["6", "15", "5"],
  r"$\overrightarrow{AB}(1 ; 2 ; 2)$ et $\overrightarrow{AC}(3 ; 6 ; m - 3)$ : les deux premières coordonnées donnent $\overrightarrow{AC} = 3\overrightarrow{AB}$, donc $m - 3 = 6$ et $m = 9$. « 6 » oublie de retrancher $z_A$ (il pose $m = 3 \times 2$) ; « 15 » $= 3 \times 5$ multiplie la cote de $B$ au lieu de celle de $\overrightarrow{AB}$ ; « 5 » est la cote de $B$.")
Q("or3-01", 3, "or", r"Quel est le projeté orthogonal du point $M(1 ; 2 ; 5)$ sur le plan d'équation $x + 2y + 2z - 6 = 0$ ?",
  r"$(0 ; 0 ; 3)$", [r"$(2 ; 4 ; 7)$", r"$(-8 ; -16 ; -13)$", r"$(1 ; 2 ; 0)$"],
  r"Le projeté $H$ est sur la droite passant par $M$ et dirigée par $\vec{n}(1 ; 2 ; 2)$ : $H = (1 + t ; 2 + 2t ; 5 + 2t)$, et $H$ est dans le plan : $9 + 9t = 0$, $t = -1$, d'où $H(0 ; 0 ; 3)$ (et $MH = \|\vec{n}\| = 3$). « $(2 ; 4 ; 7)$ » prend $t = 1$, du mauvais côté ; « $(-8 ; -16 ; -13)$ » prend $t = -9$ en oubliant de diviser par $\|\vec{n}\|^2 = 9$ ; « $(1 ; 2 ; 0)$ » projette sur le plan $z = 0$, pas sur le plan donné.")
Q("re3-01", 3, "re", r"Quelle est la distance du point $A(1 ; 2 ; 3)$ au plan d'équation $2x - y + 2z + 3 = 0$ ?",
  "3", ["9", "1", r"$\frac{9}{5}$"],
  r"La distance est $AH$, où $H$ est le projeté orthogonal : $H = A + t\vec{n}$ avec $\vec{n}(2 ; -1 ; 2)$, et $H$ dans le plan donne $9 + 9t = 0$, $t = -1$, donc $AH = \|\vec{n}\| = 3$ (c'est aussi $\frac{|2 - 2 + 6 + 3|}{\sqrt{9}}$). « 9 » est la valeur de l'équation en $A$, non divisée par $\|\vec{n}\|$ ; « 1 » divise par $\|\vec{n}\|^2$ ; « $\frac{9}{5}$ » divise par la somme $2 + 1 + 2$ au lieu de la norme.")
Q("re3-02", 3, "re", r"On considère le plan $\mathcal{P}$ d'équation $x + y - z - 1 = 0$. Quelles affirmations sont vraies ?",
  [r"le point $(1 ; 1 ; 1)$ appartient à $\mathcal{P}$", r"le vecteur $(1 ; 1 ; -1)$ est normal à $\mathcal{P}$", r"la droite $x = t$ ; $y = t$ ; $z = 2t - 1$ ($t \in \mathbb{R}$) est contenue dans $\mathcal{P}$"],
  [r"le point $(1 ; 1 ; -1)$ appartient à $\mathcal{P}$", r"le plan d'équation $x + y - z + 5 = 0$ est sécant à $\mathcal{P}$"],
  r"$1 + 1 - 1 - 1 = 0$ : $(1 ; 1 ; 1) \in \mathcal{P}$. Les coefficients donnent un vecteur normal. Pour la droite : $t + t - (2t - 1) - 1 = 0$ pour tout $t$, elle est donc dans le plan. « $(1 ; 1 ; -1)$ appartient » confond le vecteur normal avec un point ($1 + 1 + 1 - 1 = 2 \neq 0$) ; « $x + y - z + 5 = 0$ » a le même vecteur normal et une autre constante : ce plan est parallèle à $\mathcal{P}$ (strictement), pas sécant.")

# ---------------------------------------------------------------------------
# FICHES MÉTHODE (onglet Résumé)
# ---------------------------------------------------------------------------
SECTIONS = [
    ("r-suites", "1. Suites", "1. Suites : récurrence, limites, convergence", r"""
- **Récurrence** : pour montrer $P(n)$ pour tout $n \geq n_0$ : **initialisation** ($P(n_0)$ vraie), **hérédité** (si $P(n)$ est vraie, alors $P(n + 1)$ l'est), puis conclusion. Sert à prouver une formule ($u_n = 2^n - 1$), un encadrement ($1 \leq u_n \leq 2$), une monotonie ($u_n \leq u_{n+1}$).
- **Suites géométriques** $q^n$ : si $q > 1$, $q^n \to +\infty$ ; si $-1 < q < 1$, $q^n \to 0$ ; si $q = 1$, constante ; si $q \leq -1$, pas de limite.
- **Lever une indétermination** : factoriser par le terme prépondérant ($\frac{3n + 1}{n + 2} = \frac{3 + 1/n}{1 + 2/n}$) ; croissances comparées ($\frac{n^k}{q^n} \to 0$ pour $q > 1$).
- **Comparaison** : si $u_n \geq v_n$ et $v_n \to +\infty$, alors $u_n \to +\infty$. **Gendarmes** : si $v_n \leq u_n \leq w_n$ et $v_n, w_n \to \ell$, alors $u_n \to \ell$.
- **Convergence monotone** : croissante et majorée ⇒ converge (limite $\leq$ tout majorant) ; croissante non majorée ⇒ $+\infty$. Un majorant n'est **pas** forcément la limite.
- **Suite récurrente** $u_{n+1} = f(u_n)$, avec $f$ continue : si $u_n \to \ell$, alors $\ell = f(\ell)$ (point fixe). Pour $u_{n+1} = au_n + b$ avec $a \neq 1$, on pose $\ell = \frac{b}{1 - a}$ (le point fixe : $\ell = a\ell + b$) ; la suite $v_n = u_n - \ell$ est géométrique de raison $a$.
- **Seuil** : $q^n < s$ se résout avec $\ln$ ; si $\ln q < 0$, **le sens de l'inégalité change** quand on divise.
"""),
    ("r-limites", "2. Limites, continuité", "2. Limites de fonctions et continuité", r"""
- **Formes indéterminées** : $\infty - \infty$, $0 \times \infty$, $\frac{\infty}{\infty}$, $\frac{0}{0}$. Les autres cas se concluent directement (ex. $-\infty - \infty = -\infty$).
- **Méthodes** : terme prépondérant ; expression conjuguée ($\sqrt{x^2 + x} - x = \frac{x}{\sqrt{x^2 + x} + x}$) ; taux d'accroissement ($\frac{e^x - 1}{x} \to \exp'(0) = 1$).
- **Croissances comparées** : en $+\infty$, $\frac{e^x}{x^n} \to +\infty$, $\frac{\ln x}{x} \to 0$ ; en 0, $x \ln x \to 0$.
- **Asymptotes** : $\lim\limits_{x \to a} f(x) = \pm\infty$ ⇒ droite $x = a$ ; $\lim\limits_{x \to \pm\infty} f(x) = \ell$ ⇒ droite $y = \ell$.
- **Quotient par un 0 signé** : $\frac{2}{0^-} = -\infty$. Toujours étudier le signe du dénominateur.
- **Théorème des valeurs intermédiaires** : $f$ continue sur $[a ; b]$, $k$ entre $f(a)$ et $f(b)$ ⇒ $f(x) = k$ a **au moins** une solution. Si de plus $f$ est **strictement monotone** : **exactement une**.
- **Encadrer une solution** : chercher un changement de signe (balayage au dixième, dichotomie).
- Toute fonction dérivable est continue.
"""),
    ("r-derivation", "3. Dérivation, convexité", "3. Dérivation et convexité", r"""
| Fonction | Dérivée |
|---|---|
| $u^n$ | $n\,u'\,u^{n-1}$ |
| $\sqrt{u}$ | $\frac{u'}{2\sqrt{u}}$ |
| $e^u$ | $u'e^u$ |
| $\ln u$ ($u > 0$) | $\frac{u'}{u}$ |
| $\cos u$ ; $\sin u$ | $-u'\sin u$ ; $u'\cos u$ |
| $v \circ u$ | $(v' \circ u) \times u'$ |

- **Convexe** sur $I$ : courbe sous ses cordes (définition) ; pour $f$ deux fois dérivable, cela équivaut à : courbe au-dessus de ses tangentes, $f'$ croissante, $f'' \geq 0$. **Concave** : l'inverse.
- **Point d'inflexion** : la courbe traverse sa tangente ; $f''$ s'annule **en changeant de signe**. Ne pas confondre avec $f'(x) = 0$ (extremum).
- **Inégalités par convexité** : $e^x \geq x + 1$ (tangente en 0) ; $\ln x \leq x - 1$ (tangente en 1).
- **Extremum** : étudier le signe de $f'$, puis **calculer la valeur** $f(x_0)$ (ne pas répondre par l'abscisse).
"""),
    ("r-ln", "4. Logarithme", "4. Fonction logarithme (et repères sur sinus, cosinus)", r"""
- $\ln$ est la réciproque de $\exp$ : pour $x > 0$, $y = \ln x \iff x = e^y$. $\ln 1 = 0$, $\ln e = 1$.
- **Règles** ($a, b > 0$) : $\ln(ab) = \ln a + \ln b$ ; $\ln\frac{a}{b} = \ln a - \ln b$ ; $\ln a^n = n\ln a$ ; $\ln\sqrt{a} = \frac{1}{2}\ln a$. **Faux** : $\ln(a + b) = \ln a \times \ln b$, $\ln\frac{a}{b} = \frac{\ln a}{\ln b}$.
- **Équations, inéquations** : d'abord le **domaine** ($\ln u$ exige $u > 0$), puis $\ln A = \ln B \iff A = B$ et $\ln A \leq \ln B \iff A \leq B$ ($\ln$ croissante). Vérifier les solutions trouvées.
- **Changement d'inconnue** : $e^{2x} - 3e^x + 2 = 0$ avec $X = e^x > 0$, puis revenir à $x = \ln X$.
- **Dérivée** $\frac{1}{x}$ ; **limites** : $\ln x \to -\infty$ en $0^+$, $+\infty$ en $+\infty$ ; $\frac{\ln x}{x} \to 0$, $x\ln x \to 0$ en $0^+$.
- **Sinus, cosinus** : $\cos' = -\sin$, $\sin' = \cos$ ; $\cos x = \frac{1}{2}$ sur $[-\pi ; \pi]$ : $x = \pm\frac{\pi}{3}$ ($\cos$ est paire).
"""),
    ("r-primitives", "5. Primitives, éq. diff.", "5. Primitives et équations différentielles", r"""
- $F$ est une primitive de $f$ sur $I$ si $F' = f$. Deux primitives diffèrent d'une **constante**. Vérifier une primitive : la dériver.

| $f$ | Primitive |
|---|---|
| $x^n$ ($n \neq -1$) | $\frac{x^{n+1}}{n + 1}$ |
| $\frac{1}{x}$ ($x > 0$) | $\ln x$ |
| $e^{ax}$ ($a \neq 0$) | $\frac{1}{a}e^{ax}$ |
| $u'e^u$ ; $\frac{u'}{u}$ ($u > 0$) | $e^u$ ; $\ln u$ |
| $u'u^n$ ($n \neq -1$) | $\frac{u^{n+1}}{n + 1}$ |
| $\sin$ ; $\cos$ | $-\cos$ ; $\sin$ |

- **Équation sans second membre** $y' = ay$ : solutions $x \mapsto Ce^{ax}$, $C \in \mathbb{R}$.
- **Équation** $y' = ay + b$, avec $a \neq 0$ : solution constante $-\frac{b}{a}$, puis $y = Ce^{ax} - \frac{b}{a}$. Une condition initiale $y(0) = y_0$ fixe $C$.
- **Équation** $y' = ay + f$ : toutes les solutions = **une** solution particulière **+** $Ce^{ax}$.
- Piège : la constante d'une primitive s'**ajoute** ; celle de $y' = ay$ **multiplie** $e^{ax}$.
"""),
    ("r-integrales", "6. Intégrales", "6. Calcul intégral", r"""
- Pour $f$ continue : $\int_a^b f(x)\,dx = F(b) - F(a)$ pour toute primitive $F$. Pour $f \geq 0$ : aire sous la courbe (en unités d'aire).
- **Linéarité**, **Chasles** ($\int_a^b + \int_b^c = \int_a^c$), **positivité** ($f \geq 0$ et $a \leq b$ ⇒ $\int_a^b f \geq 0$), **intégration des inégalités** ($f \leq g$ et $a \leq b$ ⇒ $\int_a^b f \leq \int_a^b g$).
- **Valeur moyenne** : $\mu = \frac{1}{b - a}\int_a^b f(x)\,dx$. Si $m \leq f \leq M$, alors $m(b - a) \leq \int_a^b f \leq M(b - a)$.
- **Aire entre deux courbes** ($g \leq f$ sur $[a ; b]$) : $\int_a^b (f - g)$, la courbe du haut moins celle du bas.
- **Intégration par parties** : $\int_a^b u v' = [uv]_a^b - \int_a^b u'v$. On dérive le facteur qui se simplifie ($x$, $\ln x$), on intègre l'autre ($e^x$, $\sin x$, $1$).
- **Suites d'intégrales** : $I_n + I_{n+1}$ se simplifie souvent ; encadrer l'intégrande pour trouver la limite.
"""),
    ("r-denombrement", "7. Dénombrement", "7. Combinatoire et dénombrement", r"""
| On choisit $k$ objets parmi $n$ | Nombre |
|---|---|
| ordre compte, répétition permise ($k$-uplets) | $n^k$ |
| ordre compte, sans répétition | $\frac{n!}{(n - k)!} = n(n - 1)\cdots(n - k + 1)$ |
| ordre ne compte pas, sans répétition (parties) | $\binom{n}{k} = \frac{n!}{k!\,(n - k)!}$ |
| ranger les $n$ objets (permutations) | $n!$ |

- **Principe additif** (cas disjoints : on ajoute) ; **principe multiplicatif** (étapes successives : on multiplie).
- Parties d'un ensemble à $n$ éléments : $2^n$ = mots de longueur $n$ sur $\{0 ; 1\}$ = issues de $n$ épreuves de Bernoulli.
- $\binom{n}{k} = \binom{n}{n - k}$ ; **Pascal** : $\binom{n}{k} + \binom{n}{k + 1} = \binom{n + 1}{k + 1}$ ; $\binom{n}{2} = \frac{n(n - 1)}{2}$.
- **« Au moins un »** : total moins « aucun ». Un **chemin** dans une grille ou un **mot** avec $k$ lettres imposées : choisir les places, $\binom{n}{k}$.
- **Lettres répétées** : placer chaque lettre répétée par un coefficient binomial ($\frac{6!}{2!\,2!}$ pour PAPAYE).
"""),
    ("r-probas", "8. Probabilités", "8. Bernoulli, binomiale, sommes, loi des grands nombres", r"""
- **Épreuves indépendantes** : la probabilité d'une liste d'issues est le **produit** des probabilités. **Schéma de Bernoulli** : $n$ épreuves identiques indépendantes à deux issues.
- **Loi binomiale** $\mathcal{B}(n ; p)$ (nombre de succès) : $P(X = k) = \binom{n}{k}p^k(1 - p)^{n-k}$, $E(X) = np$, $V(X) = np(1 - p)$, $\sigma = \sqrt{np(1 - p)}$. $P(X \geq 1) = 1 - (1 - p)^n$.
- **Linéarité** : $E(X + Y) = E(X) + E(Y)$ et $E(aX) = aE(X)$, **même sans indépendance**.
- **Variance** : $V(aX) = a^2V(X)$ ; si $X$ et $Y$ sont **indépendantes**, $V(X + Y) = V(X) + V(Y)$ et $V(X - Y) = V(X) + V(Y)$. Ce sont les variances qui s'ajoutent, pas les écarts-types.
- **Échantillon** de taille $n$ d'une loi d'espérance $\mu$, de variance $V$ et d'écart-type $\sigma$ : $E(S_n) = n\mu$, $V(S_n) = nV$ ; pour la moyenne $M_n = \frac{S_n}{n}$, $E(M_n) = \mu$, $V(M_n) = \frac{V}{n}$, $\sigma(M_n) = \frac{\sigma}{\sqrt{n}}$.
- **Bienaymé-Tchebychev** : $P(|X - \mu| \geq \delta) \leq \frac{V(X)}{\delta^2}$. **Concentration** : $P(|M_n - \mu| \geq \delta) \leq \frac{V}{n\delta^2}$.
- **Loi des grands nombres** : pour tout $\delta > 0$, $P(|M_n - \mu| \geq \delta) \to 0$. $M_n$ se rapproche de $\mu$ avec une forte probabilité, sans jamais être « égal à $\mu$ à coup sûr ».
- **Taille d'échantillon** : choisir $n$ tel que $\frac{V}{n\delta^2} \leq$ risque voulu. Cette majoration est sûre mais souvent large.
"""),
    ("r-espace", "9. Géométrie dans l'espace", "9. Vecteurs, droites, plans, produit scalaire", r"""
- **Vecteurs** : $\overrightarrow{AB}(x_B - x_A ; y_B - y_A ; z_B - z_A)$. **Colinéaires** : coordonnées proportionnelles. **Alignés** : $\overrightarrow{AC} = k\overrightarrow{AB}$.
- **Base** : trois vecteurs non coplanaires (aucun n'est combinaison linéaire des deux autres). « Deux à deux non colinéaires » **ne suffit pas**.
- **Droite** par $A$, dirigée par $\vec{u}$ : $x = x_A + at$, $y = y_A + bt$, $z = z_A + ct$ ($t \in \mathbb{R}$). Une droite a une infinité de représentations (autre point, vecteur colinéaire).
- **Positions de deux droites** : parallèles (vecteurs colinéaires), sécantes (un seul point commun), **non coplanaires** (ni l'un ni l'autre).
- **Produit scalaire** (repère orthonormé) : $\vec{u} \cdot \vec{v} = xx' + yy' + zz'$ ; $\|\vec{u}\| = \sqrt{x^2 + y^2 + z^2}$ ; $\cos\theta = \frac{\vec{u} \cdot \vec{v}}{\|\vec{u}\|\,\|\vec{v}\|}$ ; orthogonaux ⇔ $\vec{u} \cdot \vec{v} = 0$.
- **Plan** de vecteur normal $\vec{n}(a ; b ; c)$ : $ax + by + cz + d = 0$ ; $d$ se trouve avec un point du plan. $\vec{n}$ est orthogonal à deux vecteurs non colinéaires du plan.
- **Plans** : normaux colinéaires ⇒ parallèles (ou confondus) ; normaux orthogonaux ⇒ perpendiculaires.
- **Projeté orthogonal** de $M$ sur un plan : $H = M + t\vec{n}$, avec $t$ trouvé en écrivant que $H$ est dans le plan ; la distance de $M$ au plan est $MH$.
- **Intersection droite-plan** : remplacer $x, y, z$ par la représentation paramétrique, trouver $t$.
"""),
    ("r-pieges", "À retenir", "À retenir : pièges et périmètre", r"""
| Piège classique | Bonne règle |
|---|---|
| « $\frac{\infty}{\infty} = 1$ », « $\infty - \infty = 0$ » | formes indéterminées : factoriser, conjuguer |
| croissante majorée par 5 ⇒ limite 5 | limite $\leq 5$, pas forcément 5 |
| TVI ⇒ « exactement une solution » | il faut en plus la **stricte monotonie** |
| point d'inflexion là où $f' = 0$ | là où $f''$ change de signe |
| $\ln(a + b) = \ln a \times \ln b$ | $\ln(ab) = \ln a + \ln b$ |
| oublier le domaine de $\ln$ | poser $u > 0$ avant de résoudre |
| $y' = ay$ : $e^{ax} + C$ | $Ce^{ax}$ |
| $\int_a^b f = f(b) - f(a)$ | $F(b) - F(a)$ avec $F' = f$ |
| $\sigma(X + Y) = \sigma(X) + \sigma(Y)$ | $V(X + Y) = V(X) + V(Y)$ (indépendantes) |
| $V(M_n) = \frac{V}{n^2}$ ou $V$ | $V(M_n) = \frac{V}{n}$ |
| trois vecteurs 2 à 2 non colinéaires = base | vérifier qu'ils ne sont pas coplanaires |

**Le jour du bac (session 2027)** : épreuve écrite de 4 h, 4 exercices indépendants notés chacun sur 4 à 8 points ; la note sur 20 compte 2 points de maîtrise de la langue (raisonnement rédigé, vocabulaire juste) ; le sujet dit si la calculatrice est autorisée (note de service du 11/09/2026, BO spécial n° 4 du 17/09/2026). Les QCM y sont limités : pour chaque question de ce pack, entraîne-toi à **écrire la justification** en une ou deux phrases, pas seulement à choisir une option.

**Réflexes** : une probabilité est entre 0 et 1, une variance et une aire sont positives ; tester une option sur une valeur simple, comme $x = 0$ ou $n = 0$ ; vérifier une primitive en la dérivant, une solution d'équation différentielle en la remplaçant ; répondre par une **valeur** quand on demande un maximum.

**Périmètre de ce pack** : programme de l'enseignement de spécialité de mathématiques de terminale générale publié au BO spécial n° 8 du 25 juillet 2019, en vigueur pour le bac 2027 : suites ; limites des fonctions ; compléments sur la dérivation ; continuité ; fonction logarithme ; fonctions sinus et cosinus ; primitives, équations différentielles ; calcul intégral ; combinatoire et dénombrement ; vecteurs, droites et plans de l'espace ; orthogonalité et distances ; représentations paramétriques et équations cartésiennes ; schéma de Bernoulli ; sommes de variables aléatoires ; concentration, loi des grands nombres. Les questions et les exemples sont écrits par nous : ce ne sont pas des sujets de bac. **Vérifie toujours avec ton cours et ton professeur** (notations et méthodes attendues peuvent varier).
"""),
]


def construire() -> dict:
    sections = [{"id": i, "nav": n, "titre": t, "format": "markdown", "contenu": typo(c.strip())} for i, n, t, c in SECTIONS]
    return {
        "format": "partiel-pret/pack@1",
        "titre": "Bac spé maths Tle : 120 questions avant le bac blanc",
        "sous_titre": "Spécialité mathématiques de terminale générale : suites, limites, dérivation, logarithme, "
                      "intégrales, équations différentielles, dénombrement, probabilités et géométrie dans l'espace. "
                      "10 fiches méthode et 120 questions corrigées, chaque erreur expliquée.",
        "matiere": "Mathématiques (spécialité)",
        "niveau_etudes": "Terminale générale, spécialité mathématiques",
        "niveau_scolaire": "Tle",
        "etiquette": "Tle spé maths · Bac",
        "type_source": "programme",
        "resume": {"sections": sections},
        "niveaux": ["Je reconnais", "Je comprends", "J'applique", "Je calcule sans piège"],
        "questions": QUESTIONS,
        "meta": {
            "client": "",
            "date": "2026-12-22",
            "version": "1",
            "document_source": "programme de l'enseignement de spécialité de mathématiques de terminale générale "
                               "(BO spécial n° 8 du 25/07/2019) : périmètre seulement, contenu original ; format de l'épreuve "
                               "écrite 2027 : note de service du 11/09/2026 (BO spécial n° 4 du 17/09/2026)",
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
    print("par thème :", dict(Counter(q['id'][:2] for q in QUESTIONS)))
