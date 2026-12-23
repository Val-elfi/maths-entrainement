"""Construit pack.json pour « Algèbre linéaire pour l'info : 120 questions pour les partiels » (L1-L2).

Contenu 100 % original : aucun manuel, aucun sujet d'examen, aucun cours (en ligne ou d'un enseignant)
recopié. Le PÉRIMÈTRE seul vient des maquettes publiques de licence relevées dans
catalogue/programmes.md (sources [S14] à [S16], lues le 21/12/2026) : ce sont des noms d'UE ; le découpage
en chapitres est notre synthèse de leurs points communs (« L1-L2 maths pour l'info », point 3 : systèmes,
matrices, espaces vectoriels, applications linéaires, déterminant, diagonalisation). Exemples tirés de
l'informatique : transformations 2D/3D et coordonnées homogènes, chaînes de Markov, PageRank simplifié,
codes correcteurs sur F2, moindres carrés.

Usage : python construire_pack.py   (écrit pack.json à côté)
La bonne réponse est écrite en premier, puis les options sont mélangées de façon reproductible.
"""
from __future__ import annotations

import json
import random
from fractions import Fraction as F
from pathlib import Path

ICI = Path(__file__).resolve().parent

# Périmètre : intitulés d'UE des maquettes publiques (catalogue/programmes.md, section 3 « Supérieur »).
UGA_L1 = "[S14] UGA, licence info L1 « introduction à l'algèbre linéaire » (MAT201)"
UGA_GEO = "[S14] UGA, licence info L1 « langage mathématique, algèbre et géométrie élémentaires » (MAT101)"
UGA_DIAG = "[S14] UGA, licence info-MIAGE L2 à Valence « diagonalisation, forme quadratique et séries de Fourier » (MAT454)"
UGA_ARI = "[S14] UGA, licence info-MIAGE L2 à Grenoble « algèbre et arithmétique » (MAT309)"
NANT_ALG = "[S15] Paris Nanterre, MIAGE L2 « algèbre S3 »"
NANT_ALI = "[S15] Paris Nanterre, MIAGE L2 « algèbre linéaire pour l'informatique » (S4)"
NANT_OPT = "[S15] Paris Nanterre, MIAGE L2 « algèbre et optimisation » (S4)"
DAUPH_AD = "[S16] Dauphine, L3 MIAGE S5 « analyse de données »"
SRC = {
    "sys": f"{UGA_L1} ; {NANT_ALG} — systèmes linéaires, pivot de Gauss",
    "mat": f"{UGA_L1} ; {NANT_ALI} — calcul matriciel : produit, transposée, inverse",
    "rang": f"{UGA_L1} ; {NANT_ALI} — rang d'une matrice, d'une famille",
    "det": f"{UGA_L1} ; {NANT_ALG} — déterminant",
    "ev": f"{UGA_L1} ; {NANT_ALG} — espaces vectoriels, sous-espaces",
    "fam": f"{UGA_L1} ; {NANT_ALI} — familles libres, génératrices, bases, dimension",
    "al": f"{UGA_L1} ; {NANT_ALI} — applications linéaires, noyau, image, théorème du rang",
    "mb": f"{UGA_DIAG} ; {NANT_ALI} — matrice dans une base, changement de base",
    "vp": f"{UGA_DIAG} ; {NANT_ALI} — valeurs propres, vecteurs propres, diagonalisation",
    "geo": f"{UGA_GEO} ; {NANT_ALI} — transformations du plan et de l'espace, coordonnées homogènes",
    "markov": f"{UGA_DIAG} ; {NANT_ALI} — matrices stochastiques, chaînes de Markov, PageRank",
    "f2": f"{UGA_ARI} ; {NANT_ALI} — algèbre linéaire sur F2, codes correcteurs",
    "mc": f"{NANT_OPT} ; {DAUPH_AD} — moindres carrés, projection orthogonale",
}

QUESTIONS: list[dict] = []
INSECABLE = "\u00a0"


def typo(texte: str) -> str:
    """Espaces insécables du français (« », %, ?, :) hors des formules $…$ : pas de « ? » seul en début de ligne."""
    morceaux = texte.split("$")
    for i in range(0, len(morceaux), 2):
        m = morceaux[i]
        for a, b in ((" %", INSECABLE + "%"), ("« ", "«" + INSECABLE), (" »", INSECABLE + "»"),
                     (" ?", INSECABLE + "?"), (" :", INSECABLE + ":")):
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


# --------------------------------------------------------------------------- écriture des objets
def nb(x) -> str:
    """Entier, fraction (\\frac) ou texte LaTeX déjà écrit."""
    if isinstance(x, F):
        if x.denominator == 1:
            return str(x.numerator)
        signe = "-" if x < 0 else ""
        return rf"{signe}\frac{{{abs(x.numerator)}}}{{{x.denominator}}}"
    return str(x)


def mi(lignes) -> str:
    """Matrice (liste de lignes) en LaTeX, sans les $."""
    corps = r" \\ ".join(" & ".join(nb(c) for c in ligne) for ligne in lignes)
    return rf"\begin{{pmatrix}} {corps} \end{{pmatrix}}"


def m(lignes) -> str:
    return f"${mi(lignes)}$"


def col(*c) -> str:
    """Vecteur colonne (pour un produit matrice × vecteur)."""
    return m([[x] for x in c])


def coli(*c) -> str:
    return mi([[x] for x in c])


def lig(*c) -> str:
    """Vecteur ligne (loi d'une chaîne de Markov)."""
    return m([list(c)])


def vi(*c) -> str:
    """Coordonnées (x, y, …), sans les $."""
    return "(" + ", ".join(nb(x) for x in c) + ")"


def v(*c) -> str:
    return f"${vi(*c)}$"


def fam(*vecteurs) -> str:
    """Famille de vecteurs, ex. ((1, 0), (0, 1))."""
    return r"$\big(" + ", ".join(vi(*u) for u in vecteurs) + r"\big)$"


R90 = mi([[0, -1], [1, 0]])
SX = mi([[1, 0], [0, -1]])
P_MARKOV = mi([["0{,}9", "0{,}1"], ["0{,}5", "0{,}5"]])
CONV_MARKOV = r"(ligne $i$ : probabilités de passer de l'état $i$ aux états 1 et 2 ; lois écrites en ligne, $\pi_{n+1} = \pi_n P$)"
GRAPHE_WEB = ("Mini-web de 3 pages : la page 1 a un lien vers 2 et un vers 3, la page 2 un lien vers 3, la page 3 "
              "un lien vers 1. Un surfeur suit un lien sortant de sa page, au hasard et uniformément.")
SYS3 = r"$\begin{cases} x + y + z = 6 \\ 2x + 3y + z = 11 \\ x - y + 2z = 5 \end{cases}$"
A_RANG2 = mi([[1, 2, 1], [2, 4, 2], [1, 2, 0]])
H_HAMMING = mi([[0, 0, 0, 1, 1, 1, 1], [0, 1, 1, 0, 0, 1, 1], [1, 0, 1, 0, 1, 0, 1]])
A_MC = mi([[0, 1], [1, 1], [2, 1]])

# ---------------------------------------------------------------------------
# NIVEAU 0 — Je reconnais (30)
# ---------------------------------------------------------------------------
Q("s0-01", 0, "sys", r"Quel couple $(x, y)$ est solution du système $\begin{cases} x + y = 5 \\ x - y = 1 \end{cases}$ ?",
  v(3, 2), [v(2, 3), v(4, 1), v(5, 1)],
  r"En additionnant les deux équations : $2x = 6$, donc $x = 3$, puis $y = 5 - 3 = 2$ ; on vérifie $3 + 2 = 5$ et $3 - 2 = 1$. « $(2, 3)$ » échange $x$ et $y$ : $2 - 3 = -1 \neq 1$. « $(4, 1)$ » vérifie seulement $x + y = 5$ (car $4 - 1 = 3$). « $(5, 1)$ » recopie les seconds membres : $5 + 1 = 6 \neq 5$.")
Q("s0-02", 0, "sys", r"Quelle est la matrice augmentée $(A \mid b)$ du système $\begin{cases} 2x - y = 3 \\ x + 4y = 0 \end{cases}$ (colonnes : $x$, puis $y$, puis le second membre) ?",
  m([[2, -1, 3], [1, 4, 0]]), [m([[2, 1, 3], [1, 4, 0]]), m([[2, -1, 3], [4, 1, 0]]), m([[2, -1, -3], [1, 4, 0]])],
  r"Une ligne par équation, les coefficients dans l'ordre $x$, $y$, puis le second membre : $(2, -1 \mid 3)$ et $(1, 4 \mid 0)$. La matrice avec $+1$ en haut oublie le signe de $-y$. Celle dont la ligne du bas commence par 4 échange les coefficients de $x$ et de $y$ dans $x + 4y = 0$. Celle avec $-3$ fait passer le second membre de l'autre côté : dans $(A \mid b)$, on recopie $b$ tel quel.")
Q("s0-03", 0, "sys", r"Le pivot de Gauss a donné le système triangulaire $\begin{cases} x + 2y - z = 4 \\ y + z = 3 \\ 2z = 4 \end{cases}$. Quelle est sa solution $(x, y, z)$ ?",
  v(4, 1, 2), [v(0, 1, 2), v(10, -1, 4), v(0, 3, 2)],
  r"On remonte de bas en haut : $z = 2$, puis $y = 3 - z = 1$, puis $x = 4 - 2y + z = 4 - 2 + 2 = 4$. « $(0, 1, 2)$ » écrit $x = 4 - 2y - z$ : en passant de l'autre côté, $-z$ devient $+z$. « $(10, -1, 4)$ » oublie de diviser par 2 dans $2z = 4$. « $(0, 3, 2)$ » oublie $z$ dans $y + z = 3$.")

Q("m0-01", 0, "mat", rf"Que vaut le produit ${mi([[1, 2], [0, 1]])} {coli(3, 4)}$ ?",
  col(11, 4), [col(3, 10), col(3, 8), col(3, 4)],
  rf"Ligne par colonne : $1 \times 3 + 2 \times 4 = 11$ et $0 \times 3 + 1 \times 4 = 4$. Le résultat ${coli(3, 10)}$ lit les colonnes de la matrice au lieu de ses lignes (c'est le produit par la transposée). ${coli(3, 8)}$ multiplie terme à terme $(1, 2)$ par $(3, 4)$ sans additionner. ${coli(3, 4)}$ fait comme si la matrice était l'identité.")
Q("m0-02", 0, "mat", r"$A$ est une matrice de taille $2 \times 3$ et $B$ une matrice de taille $3 \times 4$. Quelle est la taille de $AB$ ?",
  r"$2 \times 4$", [r"$4 \times 2$", r"$3 \times 3$", "non défini"],
  r"$(2 \times 3)(3 \times 4)$ : les tailles « intérieures » (3 et 3) coïncident, donc le produit existe, et il garde les tailles « extérieures » : $2 \times 4$ (lignes de $A$, colonnes de $B$). « $4 \times 2$ » est la taille de $(AB)^T$. « $3 \times 3$ » garde les tailles intérieures, qui disparaissent. « non défini » : c'est $BA$ qui ne l'est pas ($4 \neq 2$).")
Q("m0-03", 0, "mat", rf"Quelle est la transposée de $A = {mi([[1, 2, 3], [4, 5, 6]])}$ ?",
  m([[1, 4], [2, 5], [3, 6]]), [m([[4, 5, 6], [1, 2, 3]]), m([[3, 2, 1], [6, 5, 4]]), m([[1, 2], [3, 4], [5, 6]])],
  rf"Les lignes de $A$ deviennent les colonnes de $A^T$ : $(A^T)_{{ij}} = A_{{ji}}$, et la taille passe de $2 \times 3$ à $3 \times 2$. ${mi([[4, 5, 6], [1, 2, 3]])}$ échange seulement les deux lignes ; ${mi([[3, 2, 1], [6, 5, 4]])}$ retourne chaque ligne (miroir) ; ${mi([[1, 2], [3, 4], [5, 6]])}$ a la bonne taille mais range 1, 2, 3, 4, 5, 6 dans l'ordre de lecture : sa colonne 1 est $(1, 3, 5)$ au lieu de $(1, 2, 3)$.")
Q("m0-04", 0, "mat", rf"Avec $A = {mi([[1, 0], [2, -1]])}$ et $B = {mi([[3, 1], [0, 2]])}$, que vaut $2A - B$ ?",
  m([[-1, -1], [4, -4]]), [m([[5, 1], [4, 0]]), m([[-2, -1], [2, -3]]), m([[-4, -2], [4, -6]])],
  rf"Coefficient par coefficient : $2A = {mi([[2, 0], [4, -2]])}$, puis on retire $B$ : ${mi([[-1, -1], [4, -4]])}$. ${mi([[5, 1], [4, 0]])}$ est $2A + B$ (signe de $B$ oublié). ${mi([[-2, -1], [2, -3]])}$ est $A - B$ (facteur 2 oublié). ${mi([[-4, -2], [4, -6]])}$ est $2(A - B)$ : le 2 a aussi multiplié $B$.")
Q("m0-05", 0, "mat", rf"Quelle est l'inverse de $A = {mi([[2, 1], [5, 3]])}$ ?",
  m([[3, -1], [-5, 2]]), [m([[3, 1], [5, 2]]), m([[2, -1], [-5, 3]]), m([[F(1, 2), 1], [F(1, 5), F(1, 3)]])],
  rf"Pour une matrice $2 \times 2$ : ${mi([['a', 'b'], ['c', 'd']])}^{{-1}} = \frac{{1}}{{ad - bc}} {mi([['d', '-b'], ['-c', 'a']])}$. Ici $ad - bc = 6 - 5 = 1$ : on échange 2 et 3, on change le signe de 1 et de 5. ${mi([[3, 1], [5, 2]])}$ échange la diagonale sans changer les signes ; ${mi([[2, -1], [-5, 3]])}$ change les signes sans échanger la diagonale ; la matrice des inverses $\frac{{1}}{{2}}$, $1$, $\frac{{1}}{{5}}$, $\frac{{1}}{{3}}$ inverse chaque coefficient, ce qui n'a rien à voir avec l'inverse d'une matrice. Vérification : $A \times A^{{-1}} = I_2$.")

Q("r0-01", 0, "rang", rf"Quel est le rang de $A = {mi([[1, 2, 3], [2, 4, 6], [0, 0, 1]])}$ ?",
  "2", ["3", "1", "0"],
  r"La ligne 2 vaut 2 fois la ligne 1 : elle n'apporte rien. Les lignes 1 et 3 ne sont pas proportionnelles, donc le rang vaut 2. « 3 » compte les lignes sans vérifier qu'elles sont indépendantes. « 1 » s'arrête à $L_2 = 2L_1$ et oublie $L_3$. « 0 » confond « déterminant nul » (qui dit seulement rang $< 3$) et rang nul (seule la matrice nulle est de rang 0).")
Q("r0-02", 0, "rang", r"$A$ est une matrice carrée de taille $n$. Quelles conditions équivalent à « $A$ est inversible » ?",
  [r"$\operatorname{rg} A = n$", r"$\det A \neq 0$", r"$AX = 0$ n'a que la solution $X = 0$"],
  [r"aucun coefficient de $A$ n'est nul", r"$\det A = 1$"],
  rf"Les trois bonnes conditions sont les caractérisations classiques : rang maximal, déterminant non nul, noyau réduit à $\{{0\}}$. « Aucun coefficient nul » ne suffit pas (${mi([[1, 1], [1, 1]])}$ n'est pas inversible) et n'est pas nécessaire (${mi([[0, 1], [1, 0]])}$ est inversible). « $\det A = 1$ » est trop exigeant : ${mi([[2, 0], [0, 1]])}$ est inversible avec un déterminant égal à 2.")

Q("d0-01", 0, "det", rf"Que vaut $\det {mi([[3, 1], [4, 2]])}$ ?",
  "2", ["10", "-2", "6"],
  r"$\det = ad - bc = 3 \times 2 - 1 \times 4 = 2$. « 10 » additionne les deux produits ($6 + 4$) ; « $-2$ » calcule $bc - ad$ (signe inversé) ; « 6 » oublie le produit $bc$ des coefficients hors diagonale.")
Q("d0-02", 0, "det", rf"Que vaut le déterminant de la matrice triangulaire ${mi([[2, 5, 7], [0, 3, 1], [0, 0, -1]])}$ ?",
  "-6", ["6", "4", "0"],
  r"Matrice triangulaire : le déterminant est le produit des coefficients diagonaux, $2 \times 3 \times (-1) = -6$. « 6 » perd le signe du $-1$. « 4 » additionne la diagonale ($2 + 3 - 1$) : c'est la trace, pas le déterminant. « 0 » : les zéros sous la diagonale ne rendent pas le déterminant nul, seul un zéro SUR la diagonale le ferait.")
Q("d0-03", 0, "det", r"$A$ est une matrice $3 \times 3$ avec $\det A = 5$. Que vaut $\det(2A)$ ?",
  "40", ["10", "20", "30"],
  r"Multiplier $A$ par 2, c'est multiplier chacune des 3 lignes par 2 ; chaque ligne sort un facteur 2 : $\det(2A) = 2^3 \det A = 8 \times 5 = 40$. « 10 » sort le facteur une seule fois. « 20 » prend $2^2$ (bon pour une matrice $2 \times 2$). « 30 » multiplie par $2 \times 3$ au lieu de $2^3$.")
Q("d0-04", 0, "det", r"$A$ et $B$ sont des matrices $3 \times 3$ avec $\det A = 3$ et $\det B = -2$. Que vaut $\det(AB)$ ?",
  "-6", ["1", "6", r"$-\frac{3}{2}$"],
  r"Le déterminant est multiplicatif : $\det(AB) = \det A \times \det B = 3 \times (-2) = -6$. « 1 » additionne les déterminants ; « 6 » perd le signe de $\det B$ ; « $-\frac{3}{2}$ » divise au lieu de multiplier.")

Q("e0-01", 0, "ev", r"Parmi ces parties de $\mathbb{R}^2$, lesquelles sont des sous-espaces vectoriels ?",
  [r"$\{(x, y) : y = 3x\}$", r"$\{(x, y) : x + y = 0\}$"],
  [r"$\{(x, y) : y = 3x + 1\}$", r"$\{(x, y) : x \geq 0\}$", r"$\{(x, y) : xy = 0\}$"],
  r"Un sous-espace contient $(0, 0)$ et est stable par somme et par multiplication par un réel : les droites passant par l'origine ($y = 3x$, $x + y = 0$) le sont. « $y = 3x + 1$ » ne contient pas $(0, 0)$ (droite qui ne passe pas par l'origine). « $x \geq 0$ » contient $(1, 0)$ mais pas $-1 \cdot (1, 0) = (-1, 0)$. « $xy = 0$ » (les deux axes) contient $(1, 0)$ et $(0, 1)$ mais pas leur somme $(1, 1)$.")
Q("e0-02", 0, "ev", r"Quelle est la dimension de l'espace $\mathcal{M}_{2,3}(\mathbb{R})$ des matrices réelles à 2 lignes et 3 colonnes ?",
  "6", ["5", "3", "9"],
  r"Une base est formée des 6 matrices qui ont un seul coefficient égal à 1 et tous les autres nuls ; la dimension vaut $2 \times 3 = 6$. « 5 » additionne $2 + 3$ ; « 3 » compte seulement les colonnes ; « 9 » $= 3^2$ est la dimension des matrices carrées $3 \times 3$.")
Q("f0-01", 0, "fam", r"Dans $\mathbb{R}^2$, la famille $(u, v)$ avec $u = (1, 2)$ et $v = (2, 4)$ est :",
  "liée", ["libre", r"une base de $\mathbb{R}^2$", r"génératrice de $\mathbb{R}^2$"],
  r"$v = 2u$ : il existe une combinaison nulle à coefficients non tous nuls ($2u - v = 0$), donc la famille est liée. Elle n'est donc pas libre, ni une base. Elle n'est pas génératrice non plus : elle n'engendre que la droite dirigée par $(1, 2)$ ; par exemple $(1, 0)$ n'est pas de la forme $t(1, 2)$.")
Q("f0-02", 0, "fam", r"Dans $\mathbb{R}^3$, une famille de 4 vecteurs est :",
  "toujours liée", ["toujours libre", r"toujours génératrice de $\mathbb{R}^3$", r"toujours une base de $\mathbb{R}^3$"],
  r"Dans un espace de dimension 3, une famille libre a au plus 3 vecteurs : 4 vecteurs sont toujours liés. « Toujours libre » contredit cette règle. « Toujours génératrice » est faux : 4 vecteurs tous égaux à $(1, 0, 0)$ n'engendrent qu'une droite. « Toujours une base » est faux deux fois : une base de $\mathbb{R}^3$ a exactement 3 vecteurs.")
Q("f0-03", 0, "fam", r"Dans $\mathbb{R}^3$, la famille $\big((1, 0, 0), (1, 1, 0), (1, 1, 1)\big)$ est :",
  r"une base de $\mathbb{R}^3$", ["liée", "libre mais pas génératrice", "génératrice mais pas libre"],
  r"La matrice de ces 3 vecteurs (en colonnes) est triangulaire avec des 1 sur la diagonale : déterminant 1, non nul, donc la famille est libre ; 3 vecteurs libres en dimension 3 forment une base. « Liée » : aucune combinaison nulle non triviale (on trouve successivement le coefficient de $(1, 1, 1)$, puis de $(1, 1, 0)$, puis de $(1, 0, 0)$ tous nuls). « Libre mais pas génératrice » et « génératrice mais pas libre » sont impossibles avec exactement 3 vecteurs en dimension 3 : libre équivaut à génératrice.")

Q("a0-01", 0, "al", r"Lesquelles de ces applications de $\mathbb{R}^2$ dans $\mathbb{R}^2$ sont linéaires ?",
  [r"$f(x, y) = (2x - y, 3y)$", r"$f(x, y) = (x + y, 0)$"],
  [r"$f(x, y) = (x + 1, y)$", r"$f(x, y) = (xy, x)$", r"$f(x, y) = (x^2, y)$"],
  r"Linéaire : chaque coordonnée de l'image est une combinaison $ax + by$, sans constante ni produit. « $(x + 1, y)$ » envoie $(0, 0)$ sur $(1, 0)$, or une application linéaire envoie 0 sur 0. « $(xy, x)$ » : doubler $(x, y)$ quadruple $xy$. « $(x^2, y)$ » : $f(-1, 0) = (1, 0) \neq -f(1, 0)$.")
Q("a0-02", 0, "al", r"Pour $f(x, y) = (x - y, 2x - 2y)$, quel vecteur appartient au noyau $\ker f$ ?",
  v(1, 1), [v(1, -1), v(2, 1), v(1, 2)],
  r"$\ker f = \{u : f(u) = 0\}$ : il faut $x - y = 0$, donc $x = y$. $f(1, 1) = (0, 0)$. Les autres ont une image non nulle : $f(1, -1) = (2, 4)$, $f(2, 1) = (1, 2)$, $f(1, 2) = (-1, -2)$.")
Q("a0-03", 0, "al", r"$f : \mathbb{R}^5 \to \mathbb{R}^3$ est linéaire et de rang 3. Quelle est la dimension de $\ker f$ ?",
  "2", ["3", "8", "0"],
  r"Théorème du rang : $\dim \ker f + \operatorname{rg} f = \dim(\text{espace de départ}) = 5$, donc $\dim \ker f = 5 - 3 = 2$. « 3 » confond noyau et image. « 8 » additionne les dimensions de départ et d'arrivée. « 0 » croit que surjective (rang 3 = dimension d'arrivée) entraîne injective : c'est faux quand le départ est plus grand que l'arrivée.")

Q("b0-01", 0, "mb", r"Quelle est la matrice, dans la base canonique, de $f(x, y) = (x + 2y, -x + 3y)$ ?",
  m([[1, 2], [-1, 3]]), [m([[1, -1], [2, 3]]), m([[2, 1], [3, -1]]), m([[1, 2], [1, 3]])],
  rf"La colonne $j$ est l'image du $j$-ième vecteur de base : $f(1, 0) = (1, -1)$ et $f(0, 1) = (2, 3)$, d'où ${mi([[1, 2], [-1, 3]])}$ (et l'on retrouve chaque ligne = une coordonnée de l'image). ${mi([[1, -1], [2, 3]])}$ range les images en lignes (transposée). ${mi([[2, 1], [3, -1]])}$ échange les colonnes. ${mi([[1, 2], [1, 3]])}$ oublie le signe de $-x$.")
Q("b0-02", 0, "mb", r"$f : \mathbb{R}^3 \to \mathbb{R}^2$ est linéaire. Quelle est la taille de sa matrice dans les bases canoniques ?",
  r"$2 \times 3$", [r"$3 \times 2$", r"$3 \times 3$", r"$2 \times 2$"],
  r"Une colonne par vecteur de la base de départ (3 colonnes), chaque colonne ayant autant de coordonnées que l'espace d'arrivée (2 lignes) : $2 \times 3$. Ainsi $AX$ part d'un vecteur de $\mathbb{R}^3$ et donne un vecteur de $\mathbb{R}^2$. « $3 \times 2$ » inverse lignes et colonnes ; « $3 \times 3$ » et « $2 \times 2$ » ne gardent qu'une des deux dimensions.")

Q("p0-01", 0, "vp", rf"Quelles sont les valeurs propres de $A = {mi([[3, 7], [0, -1]])}$ ?",
  r"$3$ et $-1$", [r"$3$ et $7$", r"$2$ et $-3$", r"$7$ et $0$"],
  r"$A$ est triangulaire : $\det(A - \lambda I) = (3 - \lambda)(-1 - \lambda)$, ses valeurs propres sont ses coefficients diagonaux 3 et $-1$. « 3 et 7 » lit la ligne du haut. « 2 et $-3$ » sont la trace et le déterminant (la somme et le produit des valeurs propres). « 7 et 0 » lit les coefficients hors de la diagonale.")
Q("p0-02", 0, "vp", rf"Quel vecteur est un vecteur propre de $A = {mi([[2, 1], [1, 2]])}$ ?",
  v(1, 1), [v(1, 0), v(1, 2), v(0, 0)],
  rf"$A {coli(1, 1)} = {coli(3, 3)} = 3 {coli(1, 1)}$ : vecteur propre pour la valeur propre 3. $A(1, 0) = (2, 1)$ et $A(1, 2) = (4, 5)$ ne sont pas proportionnels au vecteur de départ. « $(0, 0)$ » vérifie bien $A \cdot 0 = \lambda \cdot 0$, mais un vecteur propre est NON NUL par définition.")

Q("g0-01", 0, "geo", r"Quelle est la matrice de la rotation de centre $O$ et d'angle $\frac{\pi}{2}$ (un quart de tour dans le sens direct) dans le plan ?",
  m([[0, -1], [1, 0]]), [m([[0, 1], [-1, 0]]), m([[1, 0], [0, -1]]), m([[-1, 0], [0, -1]])],
  rf"Rotation d'angle $\theta$ : ${mi([[r'\cos\theta', r'-\sin\theta'], [r'\sin\theta', r'\cos\theta']])}$ ; pour $\theta = \frac{{\pi}}{{2}}$, $(1, 0) \mapsto (0, 1)$ et $(0, 1) \mapsto (-1, 0)$. ${mi([[0, 1], [-1, 0]])}$ tourne dans l'autre sens (angle $-\frac{{\pi}}{{2}}$). ${mi([[1, 0], [0, -1]])}$ est la symétrie par rapport à l'axe des abscisses. ${mi([[-1, 0], [0, -1]])}$ est le demi-tour (angle $\pi$).")
Q("g0-02", 0, "geo", r"Dans un logiciel de dessin, quelle matrice double les abscisses et garde les ordonnées ?",
  m([[2, 0], [0, 1]]), [m([[2, 0], [0, 2]]), m([[1, 0], [0, 2]]), m([[2, 0], [0, 0]])],
  rf"$(x, y) \mapsto (2x, y)$ : la colonne 1 est l'image de $(1, 0)$, soit $(2, 0)$ ; la colonne 2 celle de $(0, 1)$, soit $(0, 1)$. ${mi([[2, 0], [0, 2]])}$ agrandit dans les deux directions. ${mi([[1, 0], [0, 2]])}$ double les ordonnées. ${mi([[2, 0], [0, 0]])}$ écrase tout sur l'axe des abscisses (les ordonnées deviennent 0 au lieu d'être gardées).")

Q("k0-01", 0, "markov", rf"Une chaîne de Markov à deux états (1 = serveur disponible, 2 = serveur surchargé) a pour matrice de transition $P = {P_MARKOV}$ {CONV_MARKOV}. Si $\pi_0 = {mi([['0{,}5', '0{,}5']])}$, que vaut $\pi_1$ ?",
  lig("0{,}7", "0{,}3"), [lig("0{,}5", "0{,}5"), lig("1{,}4", "0{,}6"), lig("0{,}9", "0{,}1")],
  r"$\pi_1 = \pi_0 P$ : $0{,}5 \times 0{,}9 + 0{,}5 \times 0{,}5 = 0{,}7$ et $0{,}5 \times 0{,}1 + 0{,}5 \times 0{,}5 = 0{,}3$ (total 1, c'est bien une loi). « $(0{,}5 ; 0{,}5)$ » calcule $P\pi_0$ en colonne (ligne de $P$ × vecteur), ce qui ne suit pas la convention $\pi_{n+1} = \pi_n P$. « $(1{,}4 ; 0{,}6)$ » additionne les colonnes de $P$ sans les pondérer par $\pi_0$ (total 2 : ce n'est plus une loi). « $(0{,}9 ; 0{,}1)$ » suppose qu'on part sûrement de l'état 1.")
Q("c0-01", 0, "f2", rf"Dans $\mathbb{{F}}_2 = \{{0, 1\}}$ (où $1 + 1 = 0$), que vaut le produit ${mi([[1, 1, 0], [0, 1, 1], [1, 0, 1]])} {coli(1, 1, 0)}$ ?",
  col(0, 1, 1), [col(2, 1, 1), col(1, 1, 1), col(1, 1, 0)],
  rf"Ligne 1 : $1 + 1 + 0 = 0$ dans $\mathbb{{F}}_2$ (c'est le OU exclusif, XOR) ; ligne 2 : $0 + 1 + 0 = 1$ ; ligne 3 : $1 + 0 + 0 = 1$. ${coli(2, 1, 1)}$ calcule dans les entiers et oublie de réduire modulo 2. ${coli(1, 1, 1)}$ prend $1 + 1 = 1$ (le OU logique, pas l'addition de $\mathbb{{F}}_2$). ${coli(1, 1, 0)}$ recopie le vecteur, comme si la matrice était l'identité.")

# ---------------------------------------------------------------------------
# NIVEAU 1 — Je comprends (30)
# ---------------------------------------------------------------------------
Q("s1-01", 1, "sys", r"Combien de solutions a le système $\begin{cases} x + 2y = 3 \\ 2x + 4y = 6 \end{cases}$ ?",
  "une infinité", ["aucune", "une seule", "exactement deux"],
  r"La 2e équation vaut 2 fois la 1re : il reste une seule équation à deux inconnues, $x = 3 - 2y$ avec $y$ libre, soit une droite de solutions. « Aucune » serait le cas d'équations contradictoires (par exemple $2x + 4y = 7$). « Une seule » demanderait des équations non proportionnelles (déterminant non nul ; ici $1 \times 4 - 2 \times 2 = 0$). « Exactement deux » est impossible : un système linéaire a 0, 1 ou une infinité de solutions (avec deux solutions, toute la droite qui les joint en est aussi).")
Q("s1-02", 1, "sys", rf"Dans le système {SYS3}, on fait $L_2 \leftarrow L_2 - 2L_1$. Que devient l'équation $L_2$ ?",
  r"$y - z = -1$", [r"$y - z = 5$", r"$x + 2y = 5$", r"$y - z = 1$"],
  r"$(2x + 3y + z) - 2(x + y + z) = 11 - 2 \times 6$, soit $y - z = -1$ : le $x$ disparaît, c'est le but du pivot. « $y - z = 5$ » oublie de multiplier le second membre 6 par 2. « $x + 2y = 5$ » retire $L_1$ une seule fois ($L_2 - L_1$), donc $x$ reste. « $y - z = 1$ » se trompe de signe dans $11 - 12$.")
Q("s1-03", 1, "sys", r"Quel est l'ensemble des solutions $(x, y, z)$ du système $\begin{cases} x - y + z = 1 \\ y - 2z = 0 \end{cases}$ ?",
  r"$\{(1 + t, 2t, t) : t \in \mathbb{R}\}$",
  [r"$\{(1 - t, 2t, t) : t \in \mathbb{R}\}$", r"$\{(1 + 3t, 2t, t) : t \in \mathbb{R}\}$", r"$\{(1, 0, 0)\}$"],
  r"2 équations, 3 inconnues, système échelonné : $z = t$ est libre, $y = 2t$, puis $x = 1 + y - z = 1 + 2t - t = 1 + t$. « $(1 - t, 2t, t)$ » se trompe de signe en isolant $x$ (on vérifie : $1 - t - 2t + t = 1 - 2t \neq 1$). « $(1 + 3t, 2t, t)$ » écrit $x = 1 + y + z$. « $\{(1, 0, 0)\}$ » est une solution (celle de $t = 0$) mais pas toutes : avec une inconnue libre, il y en a une infinité.")

Q("m1-01", 1, "mat", rf"Avec $A = {mi([[1, 2], [3, 4]])}$ et $B = {mi([[0, 1], [1, 0]])}$, que vaut $AB$ ?",
  m([[2, 1], [4, 3]]), [m([[3, 4], [1, 2]]), m([[0, 2], [3, 0]]), m([[1, 2], [3, 4]])],
  rf"Multiplier à droite par $B$ échange les colonnes de $A$ : $AB = {mi([[2, 1], [4, 3]])}$ (ligne 1 : $1 \times 0 + 2 \times 1 = 2$ et $1 \times 1 + 2 \times 0 = 1$). ${mi([[3, 4], [1, 2]])}$ est $BA$ : multiplier à gauche échange les lignes, et $AB \neq BA$ en général. ${mi([[0, 2], [3, 0]])}$ multiplie terme à terme. ${mi([[1, 2], [3, 4]])}$ traite $B$ comme l'identité.")
Q("m1-02", 1, "mat", r"$A$, $B$, $C$ sont des matrices carrées de même taille. Quelles égalités sont toujours vraies ?",
  [r"$(A + B)^T = A^T + B^T$", r"$(AB)^T = B^T A^T$", r"$A(B + C) = AB + AC$"],
  [r"$AB = BA$", r"$(A + B)^2 = A^2 + 2AB + B^2$"],
  rf"Transposée d'une somme, transposée d'un produit (l'ordre s'inverse) et distributivité sont toujours vraies. « $AB = BA$ » est faux en général : avec $A = {mi([[1, 1], [0, 1]])}$ et $B = {mi([[1, 0], [1, 1]])}$, $AB = {mi([[2, 1], [1, 1]])}$ mais $BA = {mi([[1, 1], [1, 2]])}$. Pour la même raison, $(A + B)^2 = A^2 + AB + BA + B^2$, qui ne vaut $A^2 + 2AB + B^2$ que si $AB = BA$.")
Q("m1-03", 1, "mat", rf"Quelle est l'inverse de $A = {mi([[4, 2], [3, 2]])}$ ?",
  m([[1, -1], [F(-3, 2), 2]]), [m([[2, -2], [-3, 4]]), m([[2, -1], [F(-3, 2), 1]]), m([[F(1, 4), F(1, 2)], [F(1, 3), F(1, 2)]])],
  rf"$\det A = 8 - 6 = 2$, puis $A^{{-1}} = \frac{{1}}{{2}} {mi([[2, -2], [-3, 4]])}$ : on échange la diagonale, on change le signe des autres coefficients, on divise par 2. ${mi([[2, -2], [-3, 4]])}$ oublie de diviser par le déterminant ($A$ fois elle donne $2I_2$). La matrice avec $2$ et $1$ sur la diagonale divise par 2 sans échanger la diagonale. Celle des inverses $\frac{{1}}{{4}}$, $\frac{{1}}{{2}}$, $\frac{{1}}{{3}}$, $\frac{{1}}{{2}}$ inverse chaque coefficient, ce qui ne donne pas l'inverse.")
Q("m1-04", 1, "mat", rf"Le cisaillement $C = {mi([[1, 1], [0, 1]])}$ envoie $(x, y)$ sur $(x + y, y)$. Que vaut $C^5$ ?",
  m([[1, 5], [0, 1]]), [m([[1, 1], [0, 1]]), m([[5, 5], [0, 5]]), m([[1, 32], [0, 1]])],
  rf"Chaque application de $C$ ajoute encore $y$ à l'abscisse : 5 fois de suite donnent $(x + 5y, y)$, d'où ${mi([[1, 5], [0, 1]])}$ (on vérifie $C^2 = {mi([[1, 2], [0, 1]])}$). ${mi([[1, 1], [0, 1]])}$ élève chaque coefficient à la puissance 5 ($1^5 = 1$, $0^5 = 0$) : une puissance de matrice ne se calcule pas coefficient par coefficient. ${mi([[5, 5], [0, 5]])}$ est $5C$. Le coefficient $32 = 2^5$ suppose qu'il double à chaque produit, alors qu'il augmente de 1.")

Q("r1-01", 1, "rang", rf"Quel est le rang de $A = {mi([[1, 2, 0, 1], [2, 4, 1, 3], [3, 6, 1, 4]])}$ ?",
  "2", ["3", "4", "1"],
  r"Pivot : $L_2 - 2L_1 = (0, 0, 1, 1)$ et $L_3 - 3L_1 = (0, 0, 1, 1)$, puis $L_3 - L_2$ donne une ligne nulle. Il reste 2 lignes non nulles échelonnées : rang 2. « 3 » compte les lignes sans faire le pivot ($L_3 = L_1 + L_2$). « 4 » compte les colonnes, or le rang ne dépasse jamais le nombre de lignes. « 1 » voit que les colonnes 1 et 2 sont proportionnelles et conclut trop vite.")
Q("r1-02", 1, "rang", rf"Pour quelles valeurs du réel $a$ la matrice ${mi([[1, 'a'], ['a', 4]])}$ n'est-elle pas inversible ?",
  r"$a = 2$ ou $a = -2$", [r"$a = 2$ seulement", r"$a = 4$ ou $a = -4$", r"$a = 0$"],
  r"Non inversible $\iff \det = 4 - a^2 = 0 \iff a^2 = 4 \iff a = 2$ ou $a = -2$. « $a = 2$ seulement » oublie la racine négative. « $a = 4$ ou $a = -4$ » résout $a^2 = 16$ (ou $a = \pm 4$ lu directement sur la matrice). « $a = 0$ » : la matrice devient diagonale de coefficients 1 et 4, donc inversible.")

Q("d1-01", 1, "det", rf"Que vaut $\det {mi([[1, 2, 0], [3, 1, 2], [0, 1, 1]])}$ ?",
  "-7", ["7", "5", "-1"],
  rf"Développement selon la ligne 1, avec les signes $+, -, +$ : $1 \times \det {mi([[1, 2], [1, 1]])} - 2 \times \det {mi([[3, 2], [0, 1]])} + 0 = 1 \times (-1) - 2 \times 3 = -7$. « 7 » perd le signe global. « 5 » oublie le signe $-$ devant le 2e terme ($-1 + 6$). « $-1$ » ne garde que le 1er terme.")
Q("d1-02", 1, "det", r"$A$ et $B$ sont des matrices $3 \times 3$, $\det A = 3$ et $\det B = -2$. Que vaut $\det(A^{-1} B)$ ?",
  r"$-\frac{2}{3}$", ["-6", r"$-\frac{3}{2}$", r"$-\frac{5}{3}$"],
  r"$\det(A^{-1}) = \frac{1}{\det A} = \frac{1}{3}$, puis $\det(A^{-1}B) = \frac{1}{3} \times (-2) = -\frac{2}{3}$. « $-6$ » oublie l'inverse. « $-\frac{3}{2}$ » inverse $B$ au lieu de $A$. « $-\frac{5}{3}$ » additionne $\frac{1}{3}$ et $-2$ au lieu de les multiplier.")
Q("d1-03", 1, "det", r"$A$ est une matrice $3 \times 3$ de déterminant 4. On échange deux lignes de $A$, puis on multiplie l'une de ses lignes par 3. Que vaut le déterminant obtenu ?",
  "-12", ["12", "-108", "-4"],
  r"Échanger deux lignes change le signe : $-4$. Multiplier UNE ligne par 3 multiplie le déterminant par 3 : $-12$. « 12 » oublie le changement de signe dû à l'échange. « $-108$ » multiplie par $3^3 = 27$, comme si toute la matrice était multipliée par 3. « $-4$ » oublie le facteur 3.")

Q("e1-01", 1, "ev", r"Quelle est la dimension du sous-espace $F = \{(x, y, z) \in \mathbb{R}^3 : x + y + z = 0\}$ ?",
  "2", ["1", "3", "0"],
  r"Une équation (non triviale) dans $\mathbb{R}^3$ enlève une dimension : $F$ est un plan, de base $\big((1, -1, 0), (1, 0, -1)\big)$ ($x = -y - z$, avec $y$ et $z$ libres). « 1 » croit qu'une seule équation donne une dimension 1 : c'est l'inverse, elle retire 1. « 3 » oublie la contrainte ($(1, 0, 0) \notin F$). « 0 » : $F$ contient d'autres vecteurs que 0, par exemple $(1, -1, 0)$.")
Q("e1-02", 1, "ev", r"Lequel de ces ensembles de matrices $2 \times 2$ est un sous-espace vectoriel de $\mathcal{M}_2(\mathbb{R})$ ?",
  "les matrices de trace nulle",
  ["les matrices inversibles", "les matrices de déterminant nul", "les matrices à coefficients positifs ou nuls"],
  rf"La trace est linéaire : $\operatorname{{tr}}(A + B) = \operatorname{{tr}}\,A + \operatorname{{tr}}\,B$ et $\operatorname{{tr}}(\lambda A) = \lambda\,\operatorname{{tr}}\,A$, donc les matrices de trace nulle forment un sous-espace (le noyau de la trace). Les inversibles ne contiennent pas la matrice nulle. Les matrices de déterminant nul ne sont pas stables par somme : ${mi([[1, 0], [0, 0]])} + {mi([[0, 0], [0, 1]])} = I_2$. Les coefficients positifs ne sont pas stables par multiplication par $-1$.")

Q("f1-01", 1, "fam", r"Dans la base $\big((1, 1), (1, -1)\big)$ de $\mathbb{R}^2$, quelles sont les coordonnées du vecteur $(3, 1)$ ?",
  v(2, 1), [v(3, 1), v(1, 2), v(4, 2)],
  r"On cherche $a$ et $b$ avec $a(1, 1) + b(1, -1) = (3, 1)$ : $a + b = 3$ et $a - b = 1$, d'où $a = 2$, $b = 1$. « $(3, 1)$ » donne les coordonnées dans la base canonique. « $(1, 2)$ » inverse $a$ et $b$ : $1 \cdot (1, 1) + 2 \cdot (1, -1) = (3, -1)$. « $(4, 2)$ » calcule $(3 + 1, 3 - 1)$, c'est-à-dire multiplie par la matrice de passage au lieu de son inverse.")
Q("f1-02", 1, "fam", r"Pour quelle valeur du réel $m$ la famille $\big((1, 2), (3, m)\big)$ est-elle liée ?",
  r"$m = 6$", [r"$m = 5$", r"$m = \frac{3}{2}$", r"$m = -6$"],
  r"Deux vecteurs du plan sont liés si et seulement si leur déterminant est nul : $1 \times m - 3 \times 2 = m - 6 = 0$. Pour $m = 6$, $(3, 6) = 3(1, 2)$. « $m = 5$ » additionne $3 + 2$. « $m = \frac{3}{2}$ » divise 3 par 2 au lieu de multiplier. « $m = -6$ » : $(3, -6)$ n'est pas proportionnel à $(1, 2)$ (déterminant $-12$).")
Q("f1-03", 1, "fam", r"$E$ est un espace vectoriel de dimension $n$. Quelles affirmations sont vraies ?",
  [r"toute famille libre de $E$ a au plus $n$ vecteurs", r"toute famille génératrice de $E$ a au moins $n$ vecteurs",
   r"une famille libre de $n$ vecteurs de $E$ est une base"],
  [r"toute famille de $n$ vecteurs de $E$ est une base", "toute famille génératrice de $E$ est libre"],
  r"Les trois bonnes affirmations sont les théorèmes sur la dimension : libre ⇒ au plus $n$, génératrice ⇒ au moins $n$, et avec exactement $n$ vecteurs, libre ⇔ génératrice ⇔ base. « Toute famille de $n$ vecteurs » oublie la condition : dans $\mathbb{R}^2$, $\big((1, 2), (2, 4)\big)$ a 2 vecteurs mais est liée. « Génératrice ⇒ libre » est faux : $\big((1, 0), (0, 1), (1, 1)\big)$ engendre $\mathbb{R}^2$ mais 3 vecteurs y sont liés.")

Q("a1-01", 1, "al", r"$f : \mathbb{R}^3 \to \mathbb{R}^2$ est définie par $f(x, y, z) = (x + y, y + z)$. Quelle famille est une base de $\ker f$ ?",
  fam((1, -1, 1)), [fam((1, 1, 0), (0, 1, 1)), fam((1, 1, 1)), fam((1, -1, 1), (0, 0, 1))],
  r"$f(x, y, z) = 0 \iff y = -x$ et $z = -y = x$ : $\ker f = \{(x, -x, x)\}$, droite de base $\big((1, -1, 1)\big)$ (et $\dim \ker f = 3 - \operatorname{rg} f = 3 - 2 = 1$). « $\big((1, 1, 0), (0, 1, 1)\big)$ » prend les lignes de la matrice de $f$ : leurs images $(2, 1)$ et $(1, 2)$ ne sont pas nulles. « $\big((1, 1, 1)\big)$ » perd le signe : $f(1, 1, 1) = (2, 2)$. « $\big((1, -1, 1), (0, 0, 1)\big)$ » a trop de vecteurs : $f(0, 0, 1) = (0, 1) \neq 0$.")
Q("a1-02", 1, "al", r"$f : \mathbb{R}^3 \to \mathbb{R}^2$ est définie par $f(x, y, z) = (x + y, y + z)$. Quelles affirmations sont vraies ?",
  [r"$f$ est surjective", r"$\dim \ker f = 1$"],
  [r"$f$ est injective", r"$\operatorname{rg} f = 3$", r"$\operatorname{Im} f$ est une droite"],
  r"$f(1, 0, 0) = (1, 0)$ et $f(0, 0, 1) = (0, 1)$ : l'image contient une base de $\mathbb{R}^2$, donc $\operatorname{Im} f = \mathbb{R}^2$ (surjective, rang 2), puis $\dim \ker f = 3 - 2 = 1$. « Injective » est faux : $f(1, -1, 1) = (0, 0)$. « $\operatorname{rg} f = 3$ » est impossible : le rang ne dépasse pas la dimension d'arrivée, 2. « $\operatorname{Im} f$ est une droite » : c'est tout le plan.")
Q("a1-03", 1, "al", r"$f : \mathbb{R}^4 \to \mathbb{R}^4$ est linéaire et $\dim \ker f = 1$. Que peut-on affirmer ?",
  r"$\operatorname{rg} f = 3$ et $f$ n'est pas bijective",
  [r"$\operatorname{rg} f = 1$ et $f$ n'est pas bijective", r"$\operatorname{rg} f = 3$ et $f$ est bijective", r"$\operatorname{rg} f = 5$ et $f$ est surjective"],
  r"Théorème du rang : $\operatorname{rg} f = 4 - 1 = 3 < 4$ ; et $\ker f \neq \{0\}$, donc $f$ n'est pas injective, ni bijective. « $\operatorname{rg} f = 1$ » confond rang et dimension du noyau. « $f$ est bijective » contredit $\ker f \neq \{0\}$ : en dimension finie, pour un endomorphisme, injective ⇔ surjective ⇔ bijective. « $\operatorname{rg} f = 5$ » additionne $4 + 1$ ; un rang ne dépasse pas 4 ici.")

Q("b1-01", 1, "mb", r"$D$ est la dérivation $P \mapsto P'$ sur l'espace $\mathbb{R}_2[X]$ des polynômes de degré au plus 2. Quelle est sa matrice dans la base $(1, X, X^2)$ ?",
  m([[0, 1, 0], [0, 0, 2], [0, 0, 0]]), [m([[0, 0, 0], [1, 0, 0], [0, 2, 0]]), m([[0, 1, 0], [0, 0, 1], [0, 0, 0]]), m([[0, 0, 0], [0, 1, 0], [0, 0, 2]])],
  r"Colonnes = coordonnées des images : $D(1) = 0$, $D(X) = 1$, $D(X^2) = 2X$, soit les colonnes $(0, 0, 0)$, $(1, 0, 0)$ et $(0, 2, 0)$. La matrice avec les 1 et 2 sous la diagonale range les images en lignes (transposée). Celle avec deux 1 au-dessus de la diagonale oublie le facteur 2 de $(X^2)' = 2X$. La matrice diagonale $0, 1, 2$ envoie $X^k$ sur $kX^k$ : elle garde le degré au lieu de l'abaisser.")
Q("b1-02", 1, "mb", r"La matrice de passage $P$ de la base $\mathcal{B}$ à la base $\mathcal{B}'$ a pour colonnes les coordonnées des vecteurs de $\mathcal{B}'$ dans $\mathcal{B}$. Si $X$ et $X'$ sont les coordonnées d'un même vecteur dans $\mathcal{B}$ et dans $\mathcal{B}'$, alors :",
  r"$X = PX'$", [r"$X' = PX$", r"$X = P^T X'$", r"$X = P^{-1} X'$"],
  r"Si $X' = (x'_1, \dots, x'_n)$, le vecteur vaut $\sum x'_j e'_j$, et $e'_j$ a pour coordonnées la colonne $j$ de $P$ : donc $X = PX'$ (et $X' = P^{-1}X$). Exemple : $\mathcal{B}' = \big((1, 2), (0, 1)\big)$, $P = \begin{pmatrix} 1 & 0 \\ 2 & 1 \end{pmatrix}$ ; le vecteur $(1, 3) = (1, 2) + (0, 1)$ a $X' = (1, 1)$ et $PX' = (1, 3) = X$. « $X' = PX$ » donne $(1, 5)$. « $X = P^T X'$ » donne $(3, 1)$ : la transposée n'est pas l'inverse. « $X = P^{-1}X'$ » donne $(1, -1)$ : c'est le sens inverse.")

Q("p1-01", 1, "vp", rf"Quelles sont les valeurs propres de $A = {mi([[4, 1], [2, 3]])}$ ?",
  r"$2$ et $5$", [r"$4$ et $3$", r"$7$ et $10$", r"$-2$ et $-5$"],
  r"$\det(A - \lambda I) = (4 - \lambda)(3 - \lambda) - 2 = \lambda^2 - 7\lambda + 10 = (\lambda - 2)(\lambda - 5)$. « 4 et 3 » lit la diagonale, ce qui ne marche que pour une matrice triangulaire. « 7 et 10 » sont la trace et le déterminant, c'est-à-dire la somme et le produit des valeurs propres ($2 + 5$ et $2 \times 5$). « $-2$ et $-5$ » se trompe de signe en résolvant $\lambda^2 - 7\lambda + 10 = 0$.")
Q("p1-02", 1, "vp", rf"Quel vecteur est un vecteur propre de $A = {mi([[4, 1], [2, 3]])}$ pour la valeur propre 5 ?",
  v(1, 1), [v(1, -2), v(1, 0), v(1, 5)],
  rf"On résout $(A - 5I)X = 0$ avec $A - 5I = {mi([[-1, 1], [2, -2]])}$ : $-x + y = 0$, donc $y = x$, et $A(1, 1) = (5, 5)$. « $(1, -2)$ » est un vecteur propre, mais pour la valeur propre 2 : $A(1, -2) = (2, -4)$. « $(1, 0)$ » : $A(1, 0) = (4, 2)$, non proportionnel. « $(1, 5)$ » écrit $(1, \lambda)$ par réflexe : $A(1, 5) = (9, 17)$.")
Q("p1-03", 1, "vp", r"$A$ est une matrice réelle carrée de taille $n$. Quelles affirmations sont vraies ?",
  [r"si $A$ a $n$ valeurs propres réelles distinctes, elle est diagonalisable",
   r"$A$ est diagonalisable si et seulement s'il existe une base de $\mathbb{R}^n$ formée de vecteurs propres de $A$"],
  [r"toute matrice réelle $2 \times 2$ est diagonalisable sur $\mathbb{R}$",
   r"si $0$ est valeur propre de $A$, alors $A$ n'est pas diagonalisable", "toute matrice diagonalisable est inversible"],
  rf"Les deux bonnes affirmations sont la définition (base de vecteurs propres) et le critère suffisant ($n$ valeurs propres distinctes). « Toute $2 \times 2$ » : la rotation ${R90}$ n'a aucune valeur propre réelle, et ${mi([[1, 1], [0, 1]])}$ n'a qu'une droite propre. « 0 valeur propre » ne gêne pas : ${mi([[0, 0], [0, 1]])}$ est diagonale. Cette même matrice montre qu'une matrice diagonalisable peut ne pas être inversible (déterminant 0).")

Q("g1-01", 1, "geo", rf"On applique d'abord la rotation $R = {R90}$ (quart de tour direct), puis la symétrie $S = {SX}$ par rapport à l'axe des abscisses. Quelle est la matrice de la transformation obtenue ?",
  m([[0, -1], [-1, 0]]), [m([[0, 1], [1, 0]]), m([[1, -1], [1, -1]]), m([[0, 1], [-1, 0]])],
  rf"« D'abord $R$, puis $S$ » s'écrit $S \circ R$, de matrice $SR = {mi([[0, -1], [-1, 0]])}$ : la matrice appliquée en premier est à DROITE. On vérifie : $(1, 0) \mapsto (0, 1) \mapsto (0, -1)$. ${mi([[0, 1], [1, 0]])}$ est $RS$ (ordre inversé : symétrie puis rotation). ${mi([[1, -1], [1, -1]])}$ est $R + S$, qui n'est pas une composition. ${mi([[0, 1], [-1, 0]])}$ est la rotation d'angle $-\frac{{\pi}}{{2}}$ : elle envoie $(1, 0)$ sur $(0, -1)$ elle aussi, mais $(0, 1)$ sur $(1, 0)$ au lieu de $(-1, 0)$.")
Q("g1-02", 1, "geo", rf"En infographie, on représente le point $(x, y)$ par la colonne ${coli('x', 'y', 1)}$ (coordonnées homogènes) pour écrire une translation comme un produit matriciel : l'image est $M {coli('x', 'y', 1)}$. Quelle matrice $M$ réalise la translation de vecteur $(3, -2)$ ?",
  m([[1, 0, 3], [0, 1, -2], [0, 0, 1]]), [m([[1, 0, 0], [0, 1, 0], [3, -2, 1]]), m([[3, 0, 0], [0, -2, 0], [0, 0, 1]]), m([[1, 0, -3], [0, 1, 2], [0, 0, 1]])],
  rf"${mi([[1, 0, 3], [0, 1, -2], [0, 0, 1]])} {coli('x', 'y', 1)} = {coli('x + 3', 'y - 2', 1)}$ : la translation est dans la dernière colonne. La matrice avec $3, -2$ sur la dernière ligne est la transposée : elle serait la bonne avec des vecteurs en ligne (image $(x, y, 1)M$, convention de certains logiciels), mais pas ici, où $M$ multiplie une colonne : elle donne $(x, y, 3x - 2y + 1)$. La matrice diagonale $3, -2, 1$ est un changement d'échelle, pas une translation. Celle avec $-3$ et $2$ est la translation inverse.")

Q("k1-01", 1, "markov", rf"Une chaîne de Markov à deux états a pour matrice de transition $P = {P_MARKOV}$ {CONV_MARKOV}. Quelle est sa loi stationnaire $\pi$ (loi telle que $\pi P = \pi$) ?",
  lig(F(5, 6), F(1, 6)), [lig(F(1, 2), F(1, 2)), lig(F(1, 6), F(5, 6)), lig(F(9, 14), F(5, 14))],
  r"$\pi = (p, 1 - p)$ et $\pi P = \pi$ donne $0{,}9p + 0{,}5(1 - p) = p$, soit $0{,}5 = 0{,}6p$, $p = \frac{5}{6}$. L'état 1 (« disponible ») est le plus stable, il garde la plus grande part. « $(\frac{1}{2} ; \frac{1}{2})$ » suppose la loi uniforme : $\pi P = (0{,}7 ; 0{,}3) \neq \pi$ ; c'est aussi ce que donne l'équation en colonne $P\pi = \pi$, que la loi uniforme vérifie toujours (lignes de somme 1), d'où l'importance de la convention. « $(\frac{1}{6} ; \frac{5}{6})$ » inverse les deux états. « $(\frac{9}{14} ; \frac{5}{14})$ » prend la colonne 1 de $P$, $(0{,}9 ; 0{,}5)$, ramenée à une somme 1 : une colonne de $P$ n'est pas une loi (ses coefficients viennent de deux états de départ différents) ; on vérifie $\pi P \neq \pi$.")
Q("c1-01", 1, "f2", r"Code de parité : à un mot de 3 bits, on ajoute à la fin un 4e bit égal à la somme des 3 bits dans $\mathbb{F}_2$ (ainsi la somme des 4 bits vaut 0). Quel est le mot codé de 101 ?",
  "1010", ["1011", "1012", "0101"],
  r"$1 + 0 + 1 = 0$ dans $\mathbb{F}_2$ (deux 1 s'annulent) : on ajoute 0, d'où 1010, dont la somme des bits vaut bien 0. « 1011 » rend la somme impaire (parité inverse) ou prend le OU logique des bits. « 1012 » calcule la somme dans les entiers : un bit vaut 0 ou 1. « 0101 » place le bit de contrôle en tête et décale le mot, alors que l'énoncé l'ajoute à la fin.")
Q("q1-01", 1, "mc", rf"On cherche la droite $y = ax + b$ la plus proche, au sens des moindres carrés, des points $(0, 1)$, $(1, 3)$, $(2, 4)$. Avec $A = {A_MC}$ (une ligne par point : $x_i$ puis 1), les équations normales s'écrivent $A^T A {coli('a', 'b')} = A^T Y$. Que vaut $A^T A$ ?",
  m([[5, 3], [3, 3]]), [m([[3, 3], [3, 5]]), m([[1, 1, 1], [1, 2, 3], [1, 3, 5]]), m([[9, 3], [3, 3]])],
  r"$A^T A = \begin{pmatrix} \sum x_i^2 & \sum x_i \\ \sum x_i & n \end{pmatrix} = \begin{pmatrix} 0 + 1 + 4 & 0 + 1 + 2 \\ 3 & 3 \end{pmatrix}$, une matrice $2 \times 2$ (autant que d'inconnues $a$, $b$). La matrice avec 3 en haut à gauche range les colonnes dans l'ordre (1, $x$), contraire à $A$. La matrice $3 \times 3$ est $AA^T$ : produit dans le mauvais ordre. Le 9 vient de $(\sum x_i)^2 = 3^2$ au lieu de $\sum x_i^2 = 5$.")

# ---------------------------------------------------------------------------
# NIVEAU 2 — J'applique (30)
# ---------------------------------------------------------------------------
Q("s2-01", 2, "sys", rf"Quelle est la solution $(x, y, z)$ du système {SYS3} ?",
  v(1, 2, 3), [v(3, 1, 2), v(4, 1, 1), v(-1, 3, 4)],
  r"Pivot : $L_2 - 2L_1$ donne $y - z = -1$ ; $L_3 - L_1$ donne $-2y + z = -1$ ; en ajoutant : $-y = -2$, donc $y = 2$, $z = 3$, $x = 6 - 2 - 3 = 1$. Toujours vérifier dans TOUTES les équations : « $(3, 1, 2)$ » et « $(-1, 3, 4)$ » vérifient les deux équations du haut mais donnent 6 et 4 au lieu de 5 dans $x - y + 2z = 5$ ; « $(4, 1, 1)$ » vérifie la 1re et la 3e équation mais donne 12 au lieu de 11 dans $2x + 3y + z = 11$.")
Q("s2-02", 2, "sys", r"Pour quelles valeurs du réel $m$ le système $\begin{cases} x + y = 1 \\ x + my = 2 \end{cases}$ n'a-t-il aucune solution ?",
  r"$m = 1$", [r"$m = 2$", r"$m = 0$", r"aucune valeur de $m$"],
  r"$L_2 - L_1$ : $(m - 1)y = 1$. Si $m = 1$, on obtient $0 = 1$ : aucune solution. Sinon $y = \frac{1}{m - 1}$ et une seule solution. « $m = 2$ » donne $y = 1$, $x = 0$. « $m = 0$ » donne $y = -1$, $x = 2$. « Aucune valeur » oublie que pour $m = 1$ les deux équations ont les mêmes coefficients et des seconds membres différents (droites parallèles distinctes).")
Q("s2-03", 2, "sys", r"Dans $\mathbb{R}^3$, l'ensemble des solutions du système $\begin{cases} x + y + z = 1 \\ x - y + 3z = 3 \end{cases}$ est :",
  "une droite", ["un plan", "un point", "l'ensemble vide"],
  r"Deux plans non parallèles (vecteurs normaux $(1, 1, 1)$ et $(1, -1, 3)$ non proportionnels) se coupent selon une droite : rang 2, donc $3 - 2 = 1$ inconnue libre (on trouve $(2 - 2t, t - 1, t)$). « Un plan » oublie la 2e équation. « Un point » demanderait 3 équations indépendantes. « L'ensemble vide » serait le cas de deux plans parallèles distincts.")

Q("m2-01", 2, "mat", rf"Quelle est l'inverse de $A = {mi([[1, 0, 0], [2, 1, 0], [0, 3, 1]])}$ ?",
  m([[1, 0, 0], [-2, 1, 0], [6, -3, 1]]), [m([[1, 0, 0], [-2, 1, 0], [0, -3, 1]]), m([[1, 2, 0], [0, 1, 3], [0, 0, 1]]), m([[1, 0, 0], [-2, 1, 0], [-6, -3, 1]])],
  rf"Gauss-Jordan sur $(A \mid I_3)$ : $L_2 - 2L_1$, puis $L_3 - 3L_2$ fait apparaître $3 \times 2 = 6$ en bas à gauche. Vérification : la ligne 3 de $A$, $(0, 3, 1)$, fois la colonne 1 de $A^{{-1}}$, $(1, -2, 6)$, donne $-6 + 6 = 0$. La matrice avec 0 en bas à gauche change seulement le signe des coefficients sous la diagonale : le produit de $A$ par elle donne $-6$ au lieu de 0 en bas à gauche. La matrice triangulaire supérieure est $A^T$, pas $A^{{-1}}$. Celle avec $-6$ se trompe de signe : $(0, 3, 1) \cdot (1, -2, -6) = -12$.")
Q("m2-02", 2, "mat", rf"Avec $N = {mi([[0, 1, 2], [0, 0, 3], [0, 0, 0]])}$, que vaut $N^2$ ?",
  m([[0, 0, 3], [0, 0, 0], [0, 0, 0]]), [m([[0, 1, 4], [0, 0, 9], [0, 0, 0]]), m([[0, 0, 0], [0, 0, 0], [0, 0, 0]]), m([[0, 0, 6], [0, 0, 0], [0, 0, 0]])],
  r"Le seul coefficient non nul est $(N^2)_{13} = N_{12} N_{23} = 1 \times 3 = 3$ ; puis $N^3 = 0$ ($N$ est nilpotente). La matrice avec 1, 4, 9 élève chaque coefficient au carré. La matrice nulle anticipe d'un cran : c'est $N^3$ qui est nulle, pas $N^2$. Le 6 multiplie $2 \times 3$ : le 2 ($N_{13}$) est multiplié par $N_{33} = 0$, pas par $N_{23}$.")
Q("m2-03", 2, "mat", r"$A$ et $B$ sont des matrices carrées inversibles de même taille. Que vaut $(AB)^{-1}$ ?",
  r"$B^{-1} A^{-1}$", [r"$A^{-1} B^{-1}$", r"$A^{-1} + B^{-1}$", r"$BA$"],
  r"$(AB)(B^{-1}A^{-1}) = A(BB^{-1})A^{-1} = AA^{-1} = I$ : l'ordre s'inverse (on enlève d'abord ce qui a été mis en dernier, comme des chaussettes et des chaussures). « $A^{-1}B^{-1}$ » garde l'ordre : faux dès que $A$ et $B$ ne commutent pas. « $A^{-1} + B^{-1}$ » : l'inverse ne se distribue pas sur un produit (ni sur une somme). « $BA$ » n'a aucune raison d'être un inverse : avec $A = B = 2I$, $(AB)^{-1} = \frac{1}{4}I$ alors que $BA = 4I$.")

Q("r2-01", 2, "rang", rf"Quel est le rang de $A = {mi([[1, 1, 1], [1, 2, 3], [1, 3, 'm']])}$ selon le réel $m$ ?",
  r"3 si $m \neq 5$, 2 si $m = 5$",
  [r"3 pour tout $m$", r"3 si $m \neq 5$, 1 si $m = 5$", r"2 si $m \neq 5$, 3 si $m = 5$"],
  r"$L_2 - L_1 = (0, 1, 2)$, $L_3 - L_1 = (0, 2, m - 1)$, puis $L_3 - 2L_2$ donne $(0, 0, m - 5)$ ; $\det A = m - 5$. Si $m \neq 5$ : 3 pivots, rang 3 ; si $m = 5$ : rang 2 (les deux premières lignes restent indépendantes). « 3 pour tout $m$ » oublie le cas où le dernier pivot s'annule. « 1 si $m = 5$ » : une seule ligne s'annule, pas deux. Le cas « 2 si $m \neq 5$ » échange les deux situations.")
Q("r2-02", 2, "rang", r"Dans $\mathbb{R}^4$, $u_1 = (1, 0, 1, 0)$, $u_2 = (0, 1, 0, 1)$, $u_3 = (1, 1, 1, 1)$, $u_4 = (1, -1, 1, -1)$. Quelle est la dimension de $\operatorname{Vect}(u_1, u_2, u_3, u_4)$ ?",
  "2", ["4", "3", "1"],
  r"$u_3 = u_1 + u_2$ et $u_4 = u_1 - u_2$ ; $u_1$ et $u_2$ ne sont pas proportionnels : rang 2. « 4 » compte les vecteurs sans chercher de relation. « 3 » voit seulement $u_3 = u_1 + u_2$. « 1 » voudrait dire que tous sont proportionnels, or $u_1$ et $u_2$ ne le sont pas.")

Q("d2-01", 2, "det", rf"Que vaut $\det {mi([[1, 2, 3], [4, 5, 6], [7, 8, 10]])}$ ?",
  "-3", ["0", "3", "-11"],
  rf"Selon la ligne 1 : $1 \times (50 - 48) - 2 \times (40 - 42) + 3 \times (32 - 35) = 2 + 4 - 9 = -3$. « 0 » est la valeur pour la matrice qui finit par 9 (lignes en progression arithmétique, $L_1 + L_3 = 2L_2$) : ici le 10 casse cette relation. « 3 » perd le signe. « $-11$ » oublie le signe $-$ du 2e terme ($2 - 4 - 9$).")
Q("d2-02", 2, "det", r"$A$ et $B$ sont des matrices carrées de même taille $n$ quelconque, $\lambda$ est un réel. Quelles égalités sont toujours vraies ?",
  [r"$\det(AB) = \det(BA)$", r"$\det(A^T) = \det A$"],
  [r"$\det(A + B) = \det A + \det B$", r"$\det(\lambda A) = \lambda \det A$", r"$\det(-A) = -\det A$"],
  r"$\det(AB) = \det A \det B = \det B \det A = \det(BA)$, même si $AB \neq BA$ ; et la transposition ne change pas le déterminant. « $\det(A + B)$ » : avec $A = B = I_2$, $\det(2I_2) = 4 \neq 1 + 1$. « $\det(\lambda A) = \lambda \det A$ » : chaque ligne sort un $\lambda$, donc $\lambda^n \det A$. « $\det(-A) = -\det A$ » n'est vrai que pour $n$ impair : $(-1)^n$ vaut 1 si $n$ est pair ($\det(-I_2) = 1$).")
Q("d2-03", 2, "det", r"$A$ est une matrice $3 \times 3$ inversible de déterminant 2. Que vaut $\det(3\, A^{-1} A^T)$ ?",
  "27", ["3", "54", r"$\frac{27}{4}$"],
  r"$\det(3M) = 3^3 \det M$ pour une matrice $3 \times 3$, et $\det(A^{-1}A^T) = \frac{1}{\det A} \times \det A = 1$, donc 27. « 3 » sort le facteur 3 une seule fois. « 54 » oublie que $\det(A^{-1}) = \frac{1}{2}$ compense $\det(A^T) = 2$. « $\frac{27}{4}$ » prend $\det(A^T) = \frac{1}{\det A}$ : c'est la transposée, pas l'inverse, et elle garde le déterminant.")

Q("e2-01", 2, "ev", r"Dans $\mathbb{R}^3$, $F = \operatorname{Vect}\big((1, 0, 1)\big)$ et $G = \{(x, y, z) : x + y + z = 0\}$. Que vaut $\dim(F + G)$ ?",
  "3", ["2", "4", "1"],
  r"$(1, 0, 1) \notin G$ car $1 + 0 + 1 = 2 \neq 0$, donc $F \cap G = \{0\}$ et $\dim(F + G) = 1 + 2 - 0 = 3$ : $F + G = \mathbb{R}^3$. « 2 » croit $F \subset G$. « 4 » additionne $1 + 2 + 1$ ; de toute façon un sous-espace de $\mathbb{R}^3$ est de dimension au plus 3. « 1 » confond somme et intersection.")
Q("e2-02", 2, "ev", r"Quels vecteurs forment une base de $F = \{(x, y, z, t) \in \mathbb{R}^4 : x + y = 0 \text{ et } z - t = 0\}$ ?",
  r"$(1, -1, 0, 0)$ et $(0, 0, 1, 1)$",
  [r"$(1, 1, 0, 0)$ et $(0, 0, 1, -1)$", r"$(1, -1, 0, 0)$ seul", r"$(1, -1, 0, 0)$, $(0, 0, 1, 1)$ et $(1, -1, 1, 1)$"],
  r"$y = -x$ et $t = z$ : $(x, -x, z, z) = x(1, -1, 0, 0) + z(0, 0, 1, 1)$, deux vecteurs libres, $\dim F = 4 - 2 = 2$. « $(1, 1, 0, 0), (0, 0, 1, -1)$ » inverse les signes : $1 + 1 \neq 0$, ces vecteurs ne sont pas dans $F$. « $(1, -1, 0, 0)$ » seul n'engendre pas $(0, 0, 1, 1) \in F$. La famille de 3 vecteurs est liée : $(1, -1, 1, 1)$ est la somme des deux autres.")

Q("f2-01", 2, "fam", r"Avec $u = (1, 1, 0)$ et $v = (0, 1, 1)$, quel vecteur $w$ fait de $(u, v, w)$ une base de $\mathbb{R}^3$ ?",
  v(0, 0, 1), [v(1, 2, 1), v(1, 0, -1), v(2, 2, 0)],
  r"$\det(u, v, (0, 0, 1)) = 1 \neq 0$ : la famille est libre, donc une base. Les autres sont déjà dans le plan $\operatorname{Vect}(u, v)$, donc rendent la famille liée : $(1, 2, 1) = u + v$, $(1, 0, -1) = u - v$, $(2, 2, 0) = 2u$.")
Q("f2-02", 2, "fam", r"Dans $\mathbb{R}_2[X]$, quelle est la dimension de $\operatorname{Vect}(1 + X,\ X + X^2,\ 1 - X^2)$ ?",
  "2", ["3", "1", "0"],
  r"$(1 + X) - (X + X^2) = 1 - X^2$ : le 3e polynôme est combinaison des deux autres, qui ne sont pas proportionnels ; dimension 2. « 3 » compte les polynômes sans chercher de relation. « 1 » voudrait dire qu'ils sont tous proportionnels. « 0 » confond « famille liée » (ou déterminant nul) et espace réduit à $\{0\}$.")
Q("f2-03", 2, "fam", r"Quelles sont les coordonnées du vecteur $(2, 3, 4)$ dans la base $\big((1, 0, 0), (1, 1, 0), (1, 1, 1)\big)$ de $\mathbb{R}^3$ ?",
  v(-1, -1, 4), [v(2, 3, 4), v(9, 7, 4), v(4, -1, -1)],
  r"$a(1, 0, 0) + b(1, 1, 0) + c(1, 1, 1) = (a + b + c, b + c, c) = (2, 3, 4)$ : $c = 4$, $b = -1$, $a = -1$. « $(2, 3, 4)$ » donne les coordonnées canoniques. « $(9, 7, 4)$ » calcule $(2 + 3 + 4, 3 + 4, 4)$ : il multiplie par la matrice de passage $P$ au lieu de $P^{-1}$. « $(4, -1, -1)$ » range les bonnes valeurs dans l'ordre inverse.")

Q("a2-01", 2, "al", rf"$f$ est l'application linéaire de $\mathbb{{R}}^3$ dans $\mathbb{{R}}^3$ de matrice $A = {A_RANG2}$. Quelle famille est une base de $\ker f$ ?",
  fam((-2, 1, 0)), [fam((1, 2, 1)), fam((2, -1, 1)), fam((-2, 1, 0), (1, 0, -1))],
  r"$AX = 0$ : $x + 2y + z = 0$ et $x + 2y = 0$ (la ligne 2 est le double de la ligne 1), d'où $z = 0$ et $x = -2y$. Rang 2, donc $\dim \ker f = 1$. « $(1, 2, 1)$ » est une ligne (et une colonne) de $A$ : $f(1, 2, 1) = (6, 12, 5)$. « $(2, -1, 1)$ » : $f(2, -1, 1) = (1, 2, 0) \neq 0$. La famille de 2 vecteurs est trop grande : $f(1, 0, -1) = (0, 0, 1) \neq 0$.")
Q("a2-02", 2, "al", rf"$f$ est l'application linéaire de $\mathbb{{R}}^3$ dans $\mathbb{{R}}^3$ de matrice $A = {A_RANG2}$. Quelles affirmations sont vraies ?",
  [r"$\operatorname{Im} f$ est un plan", r"$(1, 2, 1) \in \operatorname{Im} f$", r"$(0, 0, 1) \in \operatorname{Im} f$"],
  [r"$f$ est injective", r"$(1, 0, 0) \in \operatorname{Im} f$"],
  r"$\operatorname{Im} f$ est engendrée par les colonnes $(1, 2, 1)$, $(2, 4, 2)$, $(1, 2, 0)$, de rang 2 : c'est un plan, qui contient $(1, 2, 1) = f(1, 0, 0)$ et $(0, 0, 1) = f(1, 0, -1)$. « Injective » : $f(-2, 1, 0) = 0$. « $(1, 0, 0)$ » : tout vecteur de $\operatorname{Im} f$ a sa 2e coordonnée égale au double de la 1re, or $0 \neq 2 \times 1$.")
Q("a2-03", 2, "al", r"$f$ est la dérivation $P \mapsto P'$ sur l'espace $\mathbb{R}_3[X]$ des polynômes de degré au plus 3 (dimension 4). Que valent $\dim \ker f$ et $\operatorname{rg} f$ ?",
  r"$\dim \ker f = 1$ et $\operatorname{rg} f = 3$",
  [r"$\dim \ker f = 0$ et $\operatorname{rg} f = 4$", r"$\dim \ker f = 1$ et $\operatorname{rg} f = 4$", r"$\dim \ker f = 3$ et $\operatorname{rg} f = 1$"],
  r"$P' = 0 \iff P$ constant : $\ker f$ est la droite des constantes. $\operatorname{Im} f = \mathbb{R}_2[X]$ (tout polynôme de degré $\leq 2$ est une dérivée), de dimension 3 ; on vérifie $1 + 3 = 4$. « 0 et 4 » oublie que les constantes ont une dérivée nulle. « 1 et 4 » viole le théorème du rang ($1 + 4 \neq 4$). « 3 et 1 » échange les rôles du noyau et de l'image.")

Q("b2-01", 2, "mb", rf"$f$ a pour matrice $A = {mi([[3, 1], [0, 2]])}$ dans la base canonique. Quelle est sa matrice dans la base $(u_1, u_2)$ avec $u_1 = (1, -1)$ et $u_2 = (1, 0)$ (matrice de passage $P = {mi([[1, 1], [-1, 0]])}$) ?",
  m([[2, 0], [0, 3]]), [m([[3, 0], [0, 2]]), m([[3, 0], [-1, 2]]), m([[3, 1], [0, 2]])],
  rf"$A' = P^{{-1}}AP$. Plus rapide : $Au_1 = (2, -2) = 2u_1$ et $Au_2 = (3, 0) = 3u_2$, donc $A' = {mi([[2, 0], [0, 3]])}$ (colonne $j$ = coordonnées de $f(u_j)$ dans la nouvelle base). ${mi([[3, 0], [0, 2]])}$ a les bonnes valeurs dans le mauvais ordre : l'ordre suit celui de la base. ${mi([[3, 0], [-1, 2]])}$ est $PAP^{{-1}}$, formule à l'envers. ${mi([[3, 1], [0, 2]])}$ suppose que la matrice ne dépend pas de la base.")
Q("b2-02", 2, "mb", r"$f$ est l'endomorphisme de $\mathbb{R}^2$ tel que $f(u) = 2u$ et $f(v) = 0$, avec $u = (1, 1)$ et $v = (1, -1)$. Quelle est sa matrice dans la base canonique ?",
  m([[1, 1], [1, 1]]), [m([[2, 0], [0, 0]]), m([[2, 0], [2, 0]]), m([[1, -1], [-1, 1]])],
  rf"Dans la base $(u, v)$, la matrice est $D = {mi([[2, 0], [0, 0]])}$ ; avec $P = {mi([[1, 1], [1, -1]])}$ : $A = PDP^{{-1}} = {mi([[1, 1], [1, 1]])}$. Vérification : $A(1, 1) = (2, 2)$ et $A(1, -1) = (0, 0)$. ${mi([[2, 0], [0, 0]])}$ est la matrice dans la base $(u, v)$, pas dans la base canonique. ${mi([[2, 0], [2, 0]])}$ est $PD$ : il manque $P^{{-1}}$. ${mi([[1, -1], [-1, 1]])}$ échange les rôles de $u$ et $v$ : elle envoie $v$ sur $2v$ et $u$ sur 0.")

Q("p2-01", 2, "vp", rf"$A = {mi([[1, 2], [2, 1]])}$ et $P = {mi([[1, 1], [1, -1]])}$. Que vaut $D = P^{{-1}}AP$ ?",
  m([[3, 0], [0, -1]]), [m([[-1, 0], [0, 3]]), m([[1, 0], [0, 1]]), m([[3, 0], [0, 1]])],
  rf"Les colonnes de $P$ sont des vecteurs propres : $A(1, 1) = (3, 3)$, valeur propre 3 ; $A(1, -1) = (-1, 1)$, valeur propre $-1$. $D$ porte les valeurs propres dans l'ORDRE des colonnes de $P$. ${mi([[-1, 0], [0, 3]])}$ les range dans l'autre ordre. ${mi([[1, 0], [0, 1]])}$ recopie la diagonale de $A$. ${mi([[3, 0], [0, 1]])}$ perd le signe de $-1$ (trace $3 + 1 = 4 \neq 2$).")
Q("p2-02", 2, "vp", rf"Avec $A = {mi([[1, 2], [2, 1]])} = PDP^{{-1}}$, $D = {mi([[3, 0], [0, -1]])}$, $P = {mi([[1, 1], [1, -1]])}$, que vaut $A^3$ ?",
  m([[13, 14], [14, 13]]), [m([[1, 8], [8, 1]]), m([[27, 0], [0, -1]]), m([[14, 13], [13, 14]])],
  rf"$A^3 = PD^3P^{{-1}}$ avec $D^3 = {mi([[27, 0], [0, -1]])}$ ; on obtient $\frac{{1}}{{2}}{mi([['27 + (-1)', '27 - (-1)'], ['27 - (-1)', '27 + (-1)']])} = {mi([[13, 14], [14, 13]])}$. ${mi([[1, 8], [8, 1]])}$ élève chaque coefficient au cube. ${mi([[27, 0], [0, -1]])}$ est $D^3$ : il faut revenir à la base de départ avec $P$ et $P^{{-1}}$. ${mi([[14, 13], [13, 14]])}$ prend $(-1)^3 = +1$.")
Q("p2-03", 2, "vp", rf"Pour $A = {mi([[2, 1], [0, 2]])}$, quelles affirmations sont vraies ?",
  [r"2 est la seule valeur propre de $A$", r"le sous-espace propre associé à 2 est une droite", r"$A$ est inversible"],
  [r"$A$ est diagonalisable", r"$(0, 1)$ est un vecteur propre de $A$"],
  rf"$A$ est triangulaire, de valeur propre double 2. $A - 2I = {mi([[0, 1], [0, 0]])}$ est de rang 1, donc $E_2 = \ker(A - 2I) = \operatorname{{Vect}}\big((1, 0)\big)$ : une droite. $\det A = 4 \neq 0$ : inversible. « Diagonalisable » : il faudrait une base de vecteurs propres, mais ils sont tous sur une seule droite (sinon $A$ serait $2I$). « $(0, 1)$ » : $A(0, 1) = (1, 2)$, non proportionnel.")

Q("g2-01", 2, "geo", r"En coordonnées homogènes ($(x, y)$ représenté par la colonne $X = (x, y, 1)$, l'image par une matrice $M$ étant $MX$), on applique d'abord la rotation d'angle $\frac{\pi}{2}$ de centre $O$, puis la translation de vecteur $(2, 0)$. Quelle est la matrice de la transformation obtenue ?",
  m([[0, -1, 2], [1, 0, 0], [0, 0, 1]]), [m([[0, -1, 0], [1, 0, 2], [0, 0, 1]]), m([[0, 1, 2], [-1, 0, 0], [0, 0, 1]]), m([[0, 1, 0], [-1, 0, 0], [2, 0, 1]])],
  rf"$(x, y) \mapsto (-y, x)$ puis $\mapsto (-y + 2, x)$ : produit $TR$ (la rotation, appliquée d'abord, est à droite). La matrice avec 2 sur la ligne 2 est $RT$ : translater d'abord puis tourner fait aussi tourner le vecteur de translation, devenu $(0, 2)$. ${mi([[0, 1, 2], [-1, 0, 0], [0, 0, 1]])}$ tourne dans le sens indirect (angle $-\frac{{\pi}}{{2}}$). ${mi([[0, 1, 0], [-1, 0, 0], [2, 0, 1]])}$ est la transposée de la bonne : elle conviendrait avec des vecteurs en ligne (image $XM$), pas avec la convention de l'énoncé.")
Q("g2-02", 2, "geo", rf"Une application linéaire du plan a pour matrice ${mi([[3, 1], [2, 2]])}$. Un triangle d'aire 2 a une image d'aire :",
  "8", ["10", "32", "4"],
  r"Une application linéaire multiplie les aires par $|\det|$ : ici $\det = 3 \times 2 - 1 \times 2 = 4$, donc $2 \times 4 = 8$. « 10 » multiplie par la trace $3 + 2 = 5$. « 32 » multiplie par $\det^2 = 16$. « 4 » est le facteur $|\det|$ seul : il faut encore le multiplier par l'aire de départ, 2.")

Q("k2-01", 2, "markov", rf"Chaîne de Markov de matrice de transition $P = {P_MARKOV}$ {CONV_MARKOV}. On part de l'état 1. Quelle est la probabilité d'être dans l'état 2 après exactement 2 étapes ?",
  "0,14", ["0,01", "0,2", "0,86"],
  r"C'est le coefficient $(P^2)_{12}$ : chemins $1 \to 1 \to 2$ et $1 \to 2 \to 2$, soit $0{,}9 \times 0{,}1 + 0{,}1 \times 0{,}5 = 0{,}09 + 0{,}05 = 0{,}14$. « 0,01 » $= 0{,}1^2$ réutilise 0,1 pour la 2e étape, alors que depuis l'état 2 on reste en 2 avec probabilité 0,5, et il oublie le chemin $1 \to 1 \to 2$. « 0,2 » double la probabilité d'une étape. « 0,86 » est $(P^2)_{11}$, la probabilité d'être dans l'état 1.")
Q("k2-02", 2, "markov", rf"{GRAPHE_WEB} Le PageRank sans amortissement est le vecteur $r = (r_1, r_2, r_3)$ de somme 1 tel que $r = Mr$, où la colonne $j$ de $M$ répartit $r_j$ également entre les liens sortants de la page $j$. Que vaut $r$ ?",
  v(F(2, 5), F(1, 5), F(2, 5)), [v(F(1, 3), F(1, 3), F(1, 3)), v(F(1, 4), F(1, 4), F(1, 2)), v(F(1, 2), F(1, 4), F(1, 4))],
  r"$r_1 = r_3$ (seule la page 3 pointe vers 1, avec tout son poids), $r_2 = \frac{r_1}{2}$, $r_3 = \frac{r_1}{2} + r_2 = r_1$ ; avec $r_1 + r_2 + r_3 = 1$ : $\frac{5}{2}r_1 = 1$. « $(\frac{1}{3}, \frac{1}{3}, \frac{1}{3})$ » ignore les liens : $Mr = (\frac{1}{3}, \frac{1}{6}, \frac{1}{2}) \neq r$. « $(\frac{1}{4}, \frac{1}{4}, \frac{1}{2})$ » compte les liens entrants (1, 1, 2) sans tenir compte du poids de la page qui pointe. « $(\frac{1}{2}, \frac{1}{4}, \frac{1}{4})$ » compte les liens sortants.")
Q("c2-01", 2, "f2", rf"Le code $C = \{{x \in \mathbb{{F}}_2^5 : Hx = 0\}}$ a pour matrice de contrôle $H = {mi([[1, 1, 0, 0, 1], [0, 1, 1, 1, 0]])}$. Combien de mots contient $C$ ?",
  "8", ["3", "32", "4"],
  r"$H$ est de rang 2 (lignes non nulles, différentes), donc $\dim C = 5 - 2 = 3$ (théorème du rang, sur $\mathbb{F}_2$), et un espace de dimension 3 sur $\mathbb{F}_2$ contient $2^3 = 8$ vecteurs. « 3 » est la dimension, pas le nombre de mots. « 32 » $= 2^5$ compte tous les mots de 5 bits. « 4 » $= 2^2$ utilise le rang au lieu de la dimension du noyau.")
Q("q2-01", 2, "mc", rf"Droite des moindres carrés $y = ax + b$ pour les points $(0, 1)$, $(1, 3)$, $(2, 4)$ : les équations normales sont $\begin{{cases}} 5a + 3b = 11 \\ 3a + 3b = 8 \end{{cases}}$. Que valent $a$ et $b$ ?",
  r"$a = \frac{3}{2}$ et $b = \frac{7}{6}$", [r"$a = 2$ et $b = 1$", r"$a = \frac{3}{2}$ et $b = 1$", r"$a = 1$ et $b = 2$"],
  r"En soustrayant : $2a = 3$, $a = \frac{3}{2}$, puis $3b = 8 - \frac{9}{2} = \frac{7}{2}$, $b = \frac{7}{6}$. Les trois autres droites passent exactement par deux des trois points, ce qui n'est pas le critère des moindres carrés : « $a = 2$, $b = 1$ » par $(0, 1)$ et $(1, 3)$ ; « $a = \frac{3}{2}$, $b = 1$ » par $(0, 1)$ et $(2, 4)$ ; « $a = 1$, $b = 2$ » par $(1, 3)$ et $(2, 4)$. Aucune ne vérifie les équations normales.")

# ---------------------------------------------------------------------------
# NIVEAU 3 — Je calcule sans piège (30)
# ---------------------------------------------------------------------------
Q("s3-01", 3, "f2", r"Combien de solutions $(x, y, z) \in \mathbb{F}_2^3$ a le système $\begin{cases} x + y = 1 \\ y + z = 1 \end{cases}$ (calculs dans $\mathbb{F}_2$, où $1 + 1 = 0$) ?",
  "2", ["une infinité", "1", "4"],
  r"Rang 2, une inconnue libre, $z$, qui ne prend que 2 valeurs dans $\mathbb{F}_2$ : $z = 0$ donne $(0, 1, 0)$, $z = 1$ donne $(1, 0, 1)$. « Une infinité » applique le réflexe des réels : sur un corps fini, une inconnue libre donne autant de solutions que d'éléments du corps. « 1 » oublie l'inconnue libre. « 4 » $= 2^2$ compte 2 inconnues libres au lieu d'une.")
Q("s3-02", 3, "sys", r"On étudie le système $\begin{cases} x + y + z = 1 \\ x + 2y + 3z = 2 \\ x + 3y + mz = b \end{cases}$ selon les réels $m$ et $b$. Quelles affirmations sont vraies ?",
  [r"si $m \neq 5$, il a une seule solution quel que soit $b$", r"si $m = 5$ et $b = 3$, il a une infinité de solutions",
   r"si $m = 5$ et $b \neq 3$, il n'a aucune solution"],
  [r"si $m = 5$, il n'a aucune solution quel que soit $b$", r"si $b = 3$, il a une infinité de solutions quel que soit $m$"],
  r"Pivot : $L_2 - L_1 = (0, 1, 2 \mid 1)$, $L_3 - L_1 = (0, 2, m - 1 \mid b - 1)$, puis $L_3 - 2L_2 = (0, 0, m - 5 \mid b - 3)$. Si $m \neq 5$ : 3 pivots, solution unique. Si $m = 5$ : la dernière ligne devient $0 = b - 3$, vraie seulement pour $b = 3$ (alors une droite de solutions), impossible sinon. « Aucune solution quel que soit $b$ » oublie le cas compatible $b = 3$. « Si $b = 3$, quel que soit $m$ » oublie que pour $m \neq 5$ la solution est unique.")
Q("s3-03", 3, "sys", r"Quelle est la solution du système $\begin{cases} 2x + y - z = 1 \\ 4x + 2y + z = 8 \\ x - y + z = 2 \end{cases}$ ?",
  v(1, 1, 2), [r"$\left(\frac{3}{2}, 0, 2\right)$", "aucune solution", "une infinité de solutions"],
  r"$L_2 - 2L_1$ donne $3z = 6$ : le coefficient de $y$ s'annule (pivot nul en 2e position). Ce n'est PAS un blocage : on échange avec la ligne suivante. On trouve $z = 2$, puis $L_1$ et $L_3$ donnent $x = 1$, $y = 1$ ; le déterminant vaut 9, la solution est unique. « $\left(\frac{3}{2}, 0, 2\right)$ » vérifie les deux équations du haut, mais donne $\frac{7}{2}$ au lieu de 2 dans la 3e. « Aucune » et « une infinité » concluent trop vite à partir du pivot nul : seule une ligne entière $0 = c$ décide de ces cas.")

Q("m3-01", 3, "mat", rf"Avec $A = {mi([[1, 1], [0, 0]])}$, que vaut $A^{{100}}$ ?",
  m([[1, 1], [0, 0]]), [m([[1, 100], [0, 0]]), m([[0, 0], [0, 0]]), m([[1, 0], [0, 0]])],
  rf"$A^2 = {mi([['1 \\times 1 + 1 \\times 0', '1 \\times 1 + 1 \\times 0'], [0, 0]])} = A$ : $A$ est un projecteur, donc $A^n = A$ pour tout $n \geq 1$. ${mi([[1, 100], [0, 0]])}$ la traite comme le cisaillement ${mi([[1, 1], [0, 1]])}$, dont les puissances font grandir le coin. La matrice nulle suppose $A$ nilpotente : c'est faux car $A^2 = A \neq 0$. ${mi([[1, 0], [0, 0]])}$ ne garde que la diagonale, comme si $A$ était diagonale : le coefficient du coin reste pourtant 1 à chaque produit.")
Q("m3-02", 3, "mat", r"$A$ et $B$ sont des matrices carrées de même taille $n$. Quelles affirmations sont vraies ?",
  [r"si $AB = I_n$, alors $BA = I_n$", r"$\operatorname{tr}(AB) = \operatorname{tr}(BA)$", r"si $A^2 = A$ et $A$ est inversible, alors $A = I_n$"],
  [r"si $AB = 0$, alors $A = 0$ ou $B = 0$", r"si $A^2 = 0$, alors $A = 0$"],
  rf"$AB = I_n$ donne $\det A \det B = 1$ : $A$ est inversible, $B = A^{{-1}}$, et $BA = I_n$ (vrai pour des matrices carrées). La trace d'un produit ne dépend pas de l'ordre. $A^2 = A$ : on multiplie par $A^{{-1}}$, $A = I_n$. « $AB = 0$ » : ${mi([[1, 0], [0, 0]])} {mi([[0, 0], [0, 1]])} = 0$ sans qu'aucune ne soit nulle (il y a des diviseurs de zéro). « $A^2 = 0$ » : ${mi([[0, 1], [0, 0]])}$ est nilpotente et non nulle.")
Q("m3-03", 3, "mat", rf"Quelle est l'inverse de $A = {mi([[1, 1, 0], [0, 1, 1], [0, 0, 1]])}$ ?",
  m([[1, -1, 1], [0, 1, -1], [0, 0, 1]]), [m([[1, -1, 0], [0, 1, -1], [0, 0, 1]]), m([[1, 0, 0], [-1, 1, 0], [1, -1, 1]]), m([[1, -1, -1], [0, 1, -1], [0, 0, 1]])],
  rf"On résout $AX = Y$ en remontant : $x_3 = y_3$, $x_2 = y_2 - y_3$, $x_1 = y_1 - x_2 = y_1 - y_2 + y_3$ : le $+1$ en haut à droite vient de cette remontée. La matrice avec 0 dans le coin change seulement le signe des coefficients hors diagonale ; le produit par $A$ donne 1 au lieu de 0 en haut à droite. La matrice triangulaire inférieure est la transposée de la bonne. Celle avec $-1$ dans le coin se trompe de signe : $x_1 = y_1 - (y_2 - y_3)$.")

Q("r3-01", 3, "rang", r"$A$ est une matrice réelle $5 \times 3$ de rang 2. Quel est le rang de $A^T A$ ?",
  "2", ["3", "5", "4"],
  r"$\ker(A^TA) = \ker A$ : si $A^TAX = 0$, alors $X^TA^TAX = \|AX\|^2 = 0$, donc $AX = 0$. Donc $\operatorname{rg}(A^TA) = 3 - \dim \ker A = \operatorname{rg} A = 2$. « 3 » est la taille de $A^TA$ ($3 \times 3$), qui n'est pas inversible ici. « 5 » est le nombre de lignes de $A$. « 4 » additionne les rangs de $A^T$ et de $A$ ; le rang d'un produit ne dépasse jamais celui de chaque facteur.")
Q("r3-02", 3, "rang", r"$u$ et $v$ sont deux vecteurs colonnes non nuls de $\mathbb{R}^n$ ($n \geq 2$). Quel est le rang de la matrice $n \times n$ $uv^T$ ?",
  "1", ["$n$", "0", "2"],
  r"La colonne $j$ de $uv^T$ vaut $v_j u$ : toutes les colonnes sont proportionnelles à $u$, et l'une n'est pas nulle (un $v_j \neq 0$). Rang 1. « $n$ » confond la taille et le rang. « 0 » : la matrice n'est pas nulle, son coefficient $u_i v_j$ est non nul pour un bon choix de $i$ et $j$. « 2 » compte les deux vecteurs ; or $uv^T$ n'est engendrée que par $u$.")

Q("d3-01", 3, "det", rf"Que vaut $\det {mi([[1, 1, 1, 1], [1, 2, 2, 2], [1, 2, 3, 3], [1, 2, 3, 4]])}$ ?",
  "1", ["24", "0", "10"],
  r"On remplace $L_4$ par $L_4 - L_3$, puis $L_3$ par $L_3 - L_2$, puis $L_2$ par $L_2 - L_1$ (dans cet ordre, chaque fois avec l'ancienne ligne, ce qui ne change pas le déterminant) : on obtient une matrice triangulaire supérieure de 1, de déterminant 1. « 24 » multiplie la diagonale $1 \times 2 \times 3 \times 4$, valable seulement pour une matrice triangulaire. « 0 » : aucune ligne n'est combinaison des autres. « 10 » additionne la diagonale (la trace).")
Q("d3-02", 3, "det", rf"Pour quelles valeurs du réel $\lambda$ la matrice ${mi([[r'\lambda', 1, 1], [1, r'\lambda', 1], [1, 1, r'\lambda']])}$ n'est-elle pas inversible ?",
  r"$\lambda = 1$ ou $\lambda = -2$", [r"$\lambda = 1$ seulement", r"$\lambda = -1$ ou $\lambda = 2$", r"$\lambda = 0$"],
  r"En ajoutant toutes les colonnes à la 1re, on fait apparaître le facteur $\lambda + 2$ ; on trouve $\det = (\lambda - 1)^2(\lambda + 2)$. Pour $\lambda = 1$, les 3 lignes sont égales ; pour $\lambda = -2$, la somme des lignes est nulle. « $\lambda = 1$ seulement » oublie le facteur $\lambda + 2$. « $-1$ ou $2$ » se trompe de signe dans les racines. « $\lambda = 0$ » : $\det = (-1)^2 \times 2 = 2 \neq 0$.")
Q("d3-03", 3, "det", r"$A$ est une matrice réelle $3 \times 3$ antisymétrique ($A^T = -A$). Que vaut $\det A$ ?",
  "0", ["1", "-1", "impossible à dire sans ses coefficients"],
  r"$\det A = \det(A^T) = \det(-A) = (-1)^3 \det A = -\det A$, donc $\det A = 0$, quels que soient les coefficients. « 1 » et « $-1$ » : la matrice nulle est antisymétrique et son déterminant vaut 0, donc ces valeurs ne sont jamais forcées (et le calcul montre qu'elles sont impossibles). « Impossible à dire » : le raisonnement suffit (en taille paire, en revanche, $\det$ n'est pas forcément nul).")

Q("e3-01", 3, "ev", r"Quelle est la dimension de l'espace des suites réelles $(u_n)$ vérifiant $u_{n+2} = u_{n+1} + 2u_n$ pour tout $n$ ?",
  "2", ["infinie", "1", "3"],
  r"Une telle suite est entièrement déterminée par $(u_0, u_1)$, choisis librement : l'application $(u_n) \mapsto (u_0, u_1)$ est linéaire et bijective, donc dimension 2 (base : $(2^n)$ et $((-1)^n)$, racines de $r^2 = r + 2$). « Infinie » est la dimension de l'espace de TOUTES les suites. « 1 » ne compte qu'une condition initiale. « 3 » compte les 3 termes de la relation.")
Q("e3-02", 3, "ev", r"Dans $\mathbb{R}^3$, quelle est l'intersection des plans $F : x + y + z = 0$ et $G : x - y + 2z = 0$ ?",
  r"la droite dirigée par $(3, -1, -2)$",
  [r"la droite dirigée par $(1, 1, 1)$", r"la droite dirigée par $(2, -1, -1)$", r"la droite dirigée par $(1, -1, 2)$"],
  r"Les deux plans sont distincts (normales non proportionnelles), leur intersection est une droite. $(3, -1, -2)$ vérifie $3 - 1 - 2 = 0$ et $3 + 1 - 4 = 0$ (c'est le produit vectoriel des deux normales). « $(1, 1, 1)$ » et « $(1, -1, 2)$ » sont les vecteurs normaux des plans, orthogonaux à ces plans : $1 + 1 + 1 \neq 0$, et $1 + 1 + 4 \neq 0$. « $(2, -1, -1)$ » est dans $F$ mais pas dans $G$ : $2 + 1 - 2 = 1 \neq 0$.")

Q("f3-01", 3, "fam", r"Quelles sont les coordonnées de $X^2$ dans la base $\big(1,\ X - 1,\ (X - 1)^2\big)$ de $\mathbb{R}_2[X]$ ?",
  v(1, 2, 1), [v(0, 0, 1), v(1, -2, 1), v(1, 1, 1)],
  r"On écrit $X = (X - 1) + 1$ : $X^2 = (X - 1)^2 + 2(X - 1) + 1$ (formule de Taylor en 1 : $P(1) = 1$, $P'(1) = 2$, $\frac{P''(1)}{2} = 1$). « $(0, 0, 1)$ » donne les coordonnées dans la base $(1, X, X^2)$ : or $(X - 1)^2 \neq X^2$. « $(1, -2, 1)$ » recopie les coefficients de $(X - 1)^2 = X^2 - 2X + 1$. « $(1, 1, 1)$ » donne $1 + (X - 1) + (X - 1)^2 = X^2 - X + 1$.")
Q("f3-02", 3, "fam", r"Quelle est la dimension de l'espace des matrices symétriques réelles $4 \times 4$ ?",
  "10", ["16", "8", "6"],
  r"Une matrice symétrique est fixée par ses coefficients sur et au-dessus de la diagonale : $4 + 3 + 2 + 1 = 10 = \frac{4 \times 5}{2}$. « 16 » compte toutes les matrices $4 \times 4$. « 8 » prend la moitié de 16 en oubliant que la diagonale n'est pas partagée. « 6 » $= \frac{4 \times 3}{2}$ est la dimension des matrices antisymétriques (diagonale nulle) ; on vérifie $10 + 6 = 16$.")
Q("f3-03", 3, "fam", r"Dans l'espace des fonctions de $\mathbb{R}$ dans $\mathbb{R}$, la famille $(\cos^2, \sin^2, 1)$, où $1$ désigne la fonction constante, est :",
  "liée, et elle engendre un espace de dimension 2",
  ["libre, car aucune n'est multiple d'une autre", "liée, et elle engendre un espace de dimension 1", "libre, et elle engendre un espace de dimension 3"],
  r"$\cos^2 + \sin^2 - 1 = 0$ : relation non triviale, la famille est liée. $\cos^2$ et $\sin^2$ ne sont pas proportionnelles (en 0 elles valent 1 et 0, en $\frac{\pi}{2}$ elles valent 0 et 1), donc le rang est 2. « Aucune n'est multiple d'une autre » ne suffit pas pour être libre dès 3 vecteurs : une relation peut faire intervenir les trois. « Dimension 1 » demanderait des fonctions toutes proportionnelles. « Dimension 3 » contredit la relation trouvée.")

Q("a3-01", 3, "al", r"Quelle est la matrice (base canonique) de la projection orthogonale de $\mathbb{R}^3$ sur le plan $x + y + z = 0$ ?",
  r"$\frac{1}{3}" + mi([[2, -1, -1], [-1, 2, -1], [-1, -1, 2]]) + "$",
  [r"$\frac{1}{3}" + mi([[1, 1, 1], [1, 1, 1], [1, 1, 1]]) + "$", m([[2, -1, -1], [-1, 2, -1], [-1, -1, 2]]), m([[0, -1, -1], [-1, 0, -1], [-1, -1, 0]])],
  r"Avec la normale $n = (1, 1, 1)$ : $p(u) = u - \frac{u \cdot n}{n \cdot n}n$, soit $I_3 - \frac{1}{3}J$ ($J$ : que des 1). On vérifie $p(n) = 0$ et $p(1, -1, 0) = (1, -1, 0)$. $\frac{1}{3}J$ est la projection sur la DROITE dirigée par $n$ (le complément). La matrice sans le $\frac{1}{3}$ oublie de diviser par $n \cdot n = 3$ : elle n'est pas un projecteur ($M^2 = 3M$). $I_3 - J$ (diagonale nulle) oublie aussi le $\frac{1}{3}$ : elle envoie $n$ sur $-2n$ au lieu de 0.")
Q("a3-02", 3, "al", rf"$f$ est l'endomorphisme de $\mathbb{{R}}^2$ de matrice $A = {mi([[1, -1], [1, -1]])}$ (on vérifie $A^2 = 0$). Quelles affirmations sont vraies ?",
  [r"$\operatorname{Im} f = \ker f$", r"$\operatorname{rg} f = 1$", r"$A + I_2$ est inversible"],
  [r"$f$ est l'application nulle", r"$f$ est injective"],
  r"Les colonnes sont égales à $(1, 1)$ : $\operatorname{Im} f = \operatorname{Vect}\big((1, 1)\big)$, rang 1 ; et $f(1, 1) = (0, 0)$, donc $\ker f$ est cette même droite. $(A + I)(I - A) = I - A^2 = I$ : $A + I$ est inversible. « $f$ nulle » : $A \neq 0$ bien que $A^2 = 0$. « Injective » : $\ker f$ contient $(1, 1) \neq 0$.")
Q("a3-03", 3, "al", r"$f : \mathbb{R}^4 \to \mathbb{R}^3$ est linéaire de rang 3, et $g : \mathbb{R}^3 \to \mathbb{R}^2$ est linéaire de rang 2. Quel est le rang de $g \circ f$ ?",
  "2", ["3", "1", "6"],
  r"$f$ est surjective (rang 3 = dimension d'arrivée), donc $(g \circ f)(\mathbb{R}^4) = g(\mathbb{R}^3) = \operatorname{Im} g$, de dimension 2. « 3 » prend le rang de $f$ ; or $\operatorname{rg}(g \circ f) \leq \operatorname{rg} g = 2$. « 1 » applique $\operatorname{rg} f + \operatorname{rg} g - 4$ avec la mauvaise dimension (la bonne inégalité de Sylvester utilise la dimension intermédiaire 3, et donne $3 + 2 - 3 = 2$). « 6 » multiplie les rangs.")

Q("b3-01", 3, "mb", r"$A$ et $B = P^{-1}AP$ sont deux matrices semblables ($P$ inversible). Laquelle de ces quantités n'est PAS toujours la même pour $A$ et pour $B$ ?",
  "la diagonale", ["la trace", "le déterminant", "le rang"],
  rf"Trace, déterminant et rang ne dépendent que de l'endomorphisme, pas de la base : $\operatorname{{tr}}(P^{{-1}}AP) = \operatorname{{tr}}(APP^{{-1}}) = \operatorname{{tr}}\,A$, $\det(P^{{-1}}AP) = \det A$, et multiplier par une matrice inversible ne change pas le rang. La diagonale, elle, change : avec $A = {mi([[1, 2], [0, 3]])}$ et $P = {mi([[1, 0], [2, 1]])}$, $P^{{-1}}AP = {mi([[5, 2], [-4, -1]])}$ : diagonale $(5, -1)$ au lieu de $(1, 3)$, alors que la trace (4), le déterminant (3) et le rang (2) sont conservés.")
Q("b3-02", 3, "mb", r"$T$ est la transposition $M \mapsto M^T$ sur $\mathcal{M}_2(\mathbb{R})$. Quelle est sa matrice dans la base $(E_{11}, E_{12}, E_{21}, E_{22})$, où $E_{ij}$ a un seul coefficient non nul, égal à 1, en ligne $i$ et colonne $j$ ?",
  m([[1, 0, 0, 0], [0, 0, 1, 0], [0, 1, 0, 0], [0, 0, 0, 1]]),
  [m([[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]]), m([[0, 0, 0, 1], [0, 0, 1, 0], [0, 1, 0, 0], [1, 0, 0, 0]]), m([[0, 1, 0, 0], [1, 0, 0, 0], [0, 0, 0, 1], [0, 0, 1, 0]])],
  r"$T(E_{11}) = E_{11}$, $T(E_{12}) = E_{21}$, $T(E_{21}) = E_{12}$, $T(E_{22}) = E_{22}$ : la matrice échange les vecteurs de base n° 2 et 3 (valeurs propres 1 pour les matrices symétriques, $-1$ pour les antisymétriques). $I_4$ suppose $T$ égale à l'identité, vrai seulement sur les matrices symétriques. L'anti-diagonale renverse l'ordre ($E_{11} \leftrightarrow E_{22}$) : c'est une autre opération. La matrice qui échange $E_{11} \leftrightarrow E_{12}$ et $E_{21} \leftrightarrow E_{22}$ permute les colonnes de $M$, au lieu de la transposer.")

Q("p3-01", 3, "vp", rf"Quelles sont les valeurs propres RÉELLES de la rotation $R = {R90}$ ?",
  "aucune", [r"$1$ et $-1$", r"$0$", r"$i$ et $-i$"],
  r"$\det(R - \lambda I) = \lambda^2 + 1$, sans racine réelle : un quart de tour ne laisse aucune direction invariante. « 1 et $-1$ » sont les valeurs propres d'une symétrie. « 0 » : $R$ est inversible ($\det R = 1$), 0 n'est pas valeur propre. « $i$ et $-i$ » sont les racines complexes : $R$ est diagonalisable sur $\mathbb{C}$, mais ces nombres ne sont pas réels.")
Q("p3-02", 3, "vp", rf"Pour quelles valeurs du réel $a$ la matrice $A = {mi([[1, 'a', 0], [0, 1, 0], [0, 0, 2]])}$ est-elle diagonalisable ?",
  r"seulement pour $a = 0$", [r"pour tout réel $a$", r"pour aucun réel $a$", r"seulement pour $a \neq 0$"],
  r"Valeurs propres 1 (double) et 2. Diagonalisable ⇔ $\dim E_1 = 2$ ⇔ $\operatorname{rg}(A - I) = 1$. Or $A - I$ a les lignes $(0, a, 0)$, $(0, 0, 0)$, $(0, 0, 1)$ : rang 2 si $a \neq 0$, rang 1 si $a = 0$ (alors $A$ est déjà diagonale). « Pour tout $a$ » croit qu'il suffit d'avoir 2 valeurs propres différentes ; il en faut 3 distinctes pour conclure sans calcul. « Pour aucun » oublie $a = 0$. « Seulement $a \neq 0$ » inverse la conclusion.")
Q("p3-03", 3, "vp", r"Une matrice réelle $2 \times 2$ a pour trace 5 et pour déterminant 6. Quelles sont ses valeurs propres ?",
  r"$2$ et $3$", [r"$5$ et $6$", r"$-2$ et $-3$", r"$1$ et $6$"],
  r"Le polynôme caractéristique d'une $2 \times 2$ est $\lambda^2 - (\operatorname{tr})\lambda + \det = \lambda^2 - 5\lambda + 6 = (\lambda - 2)(\lambda - 3)$ : somme 5 et produit 6. « 5 et 6 » recopie trace et déterminant. « $-2$ et $-3$ » ont la bonne somme au signe près ($-5$) : erreur de signe dans $\lambda^2 - 5\lambda + 6$. « 1 et 6 » a le bon produit mais une somme de 7.")
Q("p3-04", 3, "vp", rf"La suite de Fibonacci vérifie ${coli('u_{n+1}', 'u_n')} = A {coli('u_n', 'u_{n-1}')}$ avec $A = {mi([[1, 1], [1, 0]])}$. Quelles sont les valeurs propres de $A$ ?",
  r"$\frac{1 + \sqrt{5}}{2}$ et $\frac{1 - \sqrt{5}}{2}$",
  [r"$1$ et $0$", r"$\frac{-1 + \sqrt{5}}{2}$ et $\frac{-1 - \sqrt{5}}{2}$", r"$1 + \sqrt{5}$ et $1 - \sqrt{5}$"],
  r"$\det(A - \lambda I) = (1 - \lambda)(-\lambda) - 1 = \lambda^2 - \lambda - 1$, de discriminant 5 : $\lambda = \frac{1 \pm \sqrt{5}}{2}$ (le nombre d'or 1,618… explique la croissance exponentielle de $u_n$). « 1 et 0 » lit la diagonale d'une matrice non triangulaire. « $\frac{-1 \pm \sqrt{5}}{2}$ » résout $\lambda^2 + \lambda - 1 = 0$ (signe de $-b$). « $1 \pm \sqrt{5}$ » oublie de diviser par $2a = 2$.")

Q("g3-01", 3, "geo", rf"On applique d'abord la symétrie par rapport à la droite $y = x$, de matrice ${mi([[0, 1], [1, 0]])}$, puis la symétrie par rapport à l'axe des abscisses, de matrice ${SX}$. La transformation obtenue est :",
  r"la rotation d'angle $-\frac{\pi}{2}$", [r"la rotation d'angle $\frac{\pi}{2}$", r"la symétrie par rapport à la droite $y = -x$", "l'identité"],
  rf"Produit dans l'ordre « dernière appliquée à gauche » : ${SX} {mi([[0, 1], [1, 0]])} = {mi([[0, 1], [-1, 0]])}$, qui envoie $(1, 0)$ sur $(0, -1)$ : quart de tour indirect. La composée de deux symétries axiales est une rotation (déterminant $(-1)(-1) = 1$), d'angle double de l'angle entre les axes. « Angle $\frac{{\pi}}{{2}}$ » correspond à l'autre ordre. « Symétrie par rapport à $y = -x$ » a pour déterminant $-1$ : impossible pour un produit de deux symétries. « L'identité » ne vaudrait que pour deux fois la même symétrie.")
Q("g3-02", 3, "geo", r"En 3D (jeu vidéo, modélisation), quelle est la matrice de la rotation d'angle $\frac{\pi}{2}$ autour de l'axe $Oz$ (sens direct quand on regarde depuis les $z$ positifs) ?",
  m([[0, -1, 0], [1, 0, 0], [0, 0, 1]]), [m([[1, 0, 0], [0, 0, -1], [0, 1, 0]]), m([[0, -1, 0], [1, 0, 0], [0, 0, 0]]), m([[0, 1, 0], [-1, 0, 0], [0, 0, 1]])],
  r"Autour de $Oz$, $z$ ne bouge pas et le plan $(x, y)$ tourne : $(1, 0, 0) \mapsto (0, 1, 0)$, $(0, 1, 0) \mapsto (-1, 0, 0)$, $(0, 0, 1) \mapsto (0, 0, 1)$. La matrice avec le 1 en haut à gauche tourne autour de $Ox$. Celle avec un 0 en bas à droite écrase la hauteur ($z \mapsto 0$) : ce n'est plus une rotation (déterminant 0). Celle avec $1$ en haut au milieu tourne dans le sens indirect.")

Q("k3-01", 3, "markov", rf"{GRAPHE_WEB} Avec un facteur d'amortissement $d = \frac{{1}}{{2}}$ (on prend souvent 0,85), le PageRank est le vecteur $r$ de somme 1 tel que $r = \frac{{1 - d}}{{3}} {coli(1, 1, 1)} + d\,Mr$, où $M$ (colonne $j$ : $r_j$ réparti également entre les liens sortants de la page $j$) vaut ${mi([[0, 0, 1], [F(1, 2), 0, 0], [F(1, 2), 1, 0]])}$. Que vaut $r$ ?",
  v(F(14, 39), F(10, 39), F(5, 13)), [v(F(2, 5), F(1, 5), F(2, 5)), v(F(1, 3), F(1, 3), F(1, 3)), v(F(1, 4), F(1, 4), F(1, 2))],
  r"$r_1 = \frac{1}{6} + \frac{1}{2}r_3$, $r_2 = \frac{1}{6} + \frac{1}{4}r_1$, $r_3 = \frac{1}{6} + \frac{1}{4}r_1 + \frac{1}{2}r_2$ ; on trouve $r = \left(\frac{14}{39}, \frac{10}{39}, \frac{15}{39}\right)$ (et $\frac{15}{39} = \frac{5}{13}$). L'amortissement rapproche les scores de l'uniforme. « $(\frac{2}{5}, \frac{1}{5}, \frac{2}{5})$ » est le PageRank sans amortissement ($d = 1$). « $(\frac{1}{3}, \frac{1}{3}, \frac{1}{3})$ » correspond à $d = 0$. « $(\frac{1}{4}, \frac{1}{4}, \frac{1}{2})$ » compte seulement les liens entrants.")
Q("c3-01", 3, "f2", rf"Code de Hamming (7, 4) : la matrice de contrôle $H = {H_HAMMING}$ a pour colonne $j$ l'écriture binaire de $j$ (bit de poids fort en haut). On reçoit $y = 1011000$, avec au plus une erreur. Le syndrome $Hy$ (dans $\mathbb{{F}}_2$) donne la position de l'erreur. Quel mot a été envoyé ?",
  "1011010", ["1001000", "1011000", "1111000"],
  r"$Hy$ : ligne 1, bits 4 à 7 : $1 + 0 + 0 + 0 = 1$ ; ligne 2, bits 2, 3, 6, 7 : $0 + 1 + 0 + 0 = 1$ ; ligne 3, bits 1, 3, 5, 7 : $1 + 1 + 0 + 0 = 0$. Syndrome $(1, 1, 0)$ = 6 en binaire : on corrige le bit 6, d'où 1011010 (syndrome nul, on vérifie). « 1001000 » lit le syndrome à l'envers, $(0, 1, 1) = 3$, et corrige le bit 3. « 1011000 » garde le mot reçu malgré un syndrome non nul. « 1111000 » additionne les bits du syndrome ($1 + 1 = 2$) et corrige le bit 2.")
Q("q3-01", 3, "mc", r"Quelle est la projection orthogonale du vecteur $y = (1, 2, 3)$ sur la droite dirigée par $u = (1, 1, 1)$ ?",
  v(2, 2, 2), [v(6, 6, 6), v(1, 1, 1), v(-1, 0, 1)],
  r"$p = \frac{y \cdot u}{u \cdot u}u = \frac{6}{3}(1, 1, 1) = (2, 2, 2)$ : la moyenne des coordonnées, répétée (c'est la meilleure approximation de $y$ par une constante, au sens des moindres carrés). On vérifie que $y - p = (-1, 0, 1)$ est orthogonal à $u$. « $(6, 6, 6)$ » oublie de diviser par $u \cdot u = 3$. « $(1, 1, 1)$ » recopie $u$, comme si $u$ était unitaire et que l'on n'avait pas besoin de $y \cdot u$. « $(-1, 0, 1)$ » est le résidu $y - p$, la partie orthogonale, pas la projection.")

# ---------------------------------------------------------------------------
# Fiches méthode (onglet Résumé)
# ---------------------------------------------------------------------------
SECTIONS = [
    ("r-sys", "1. Systèmes, Gauss", "1. Systèmes linéaires et pivot de Gauss", r"""
- **Écriture matricielle** : $AX = b$ ; matrice augmentée $(A \mid b)$, une ligne par équation, colonnes dans l'ordre des inconnues.
- **Opérations permises** (elles ne changent pas les solutions) : échanger deux lignes ; multiplier une ligne par un réel **non nul** ; $L_i \leftarrow L_i + c\,L_j$ ($j \neq i$). On applique l'opération **aux deux membres** (piège : oublier de multiplier le second membre).
- **Pivot de Gauss** : on élimine colonne par colonne jusqu'à une forme échelonnée, puis on **remonte** (dernière équation d'abord). Un **pivot nul** n'est pas un blocage : on échange avec une ligne plus bas.
- **Nombre de solutions** : 0, 1 ou une infinité, jamais 2. Une ligne $0 = c$ avec $c \neq 0$ : aucune solution. Sinon, avec $n$ inconnues et $r$ = nombre de pivots (le rang) : $n - r$ inconnues libres.

| Situation après échelonnement | Solutions (dans $\mathbb{R}$) |
|---|---|
| une ligne $0 = c$, $c \neq 0$ | aucune |
| $r = n$ pivots, pas de ligne $0 = c$ | une seule |
| $r < n$, pas de ligne $0 = c$ | infinité ($n - r$ paramètres) |
| système homogène $AX = 0$ | toujours au moins $X = 0$ |

- **Paramètre** : chercher pour quelles valeurs un pivot s'annule (souvent $\det A = 0$), puis traiter ces cas à part (compatible ou non selon le second membre).
- **Sur les bits** (calculs dans $\mathbb{F}_2$) : mêmes règles, mais une inconnue libre donne **2** solutions, pas une infinité.
- **Toujours vérifier** la solution dans **toutes** les équations.
"""),
    ("r-mat", "2. Matrices", "2. Calcul matriciel : produit, transposée, inverse", r"""
- **Notations du pack** : un vecteur $(x, y)$ est identifié à la **colonne** $\begin{pmatrix} x \\ y \end{pmatrix}$, et $A(x, y)$ désigne le produit de $A$ par cette colonne ; $A^T$ = transposée (souvent notée ${}^t\!A$ en cours) ; $\operatorname{rg}$ = rang ; $\ker f$ = noyau (souvent $\operatorname{Ker} f$) ; $\operatorname{Im} f$ = image ; $\operatorname{tr}$ = trace ; $\mathbb{F}_2 = \{0, 1\}$ avec $1 + 1 = 0$. Seules exceptions, dites dans l'énoncé : les lois des chaînes de Markov, écrites en ligne.
- **Produit** $AB$ défini si (colonnes de $A$) = (lignes de $B$) : $(n \times p)(p \times q) = n \times q$. Coefficient : $(AB)_{ij} = \sum_k A_{ik}B_{kj}$ (ligne de $A$ × colonne de $B$).
- **Pas commutatif** : $AB \neq BA$ en général, donc $(A + B)^2 = A^2 + AB + BA + B^2$. Multiplier **à droite** agit sur les colonnes, **à gauche** sur les lignes.
- **Diviseurs de zéro** : $AB = 0$ ou $A^2 = 0$ n'impose pas $A = 0$ (matrices nilpotentes).
- **Transposée** : lignes ↔ colonnes ; $(A + B)^T = A^T + B^T$, $(AB)^T = B^T A^T$ (l'ordre s'inverse).
- **Inverse** : $AA^{-1} = A^{-1}A = I$ ; pour des matrices carrées, $AB = I$ suffit. $(AB)^{-1} = B^{-1}A^{-1}$, $(A^T)^{-1} = (A^{-1})^T$.
- **Formule** pour une matrice $2 \times 2$ : si $ad - bc \neq 0$, $\begin{pmatrix} a & b \\ c & d \end{pmatrix}^{-1} = \frac{1}{ad - bc}\begin{pmatrix} d & -b \\ -c & a \end{pmatrix}$.
- **En général** : Gauss-Jordan sur $(A \mid I)$ jusqu'à $(I \mid A^{-1})$. Vérifier avec $AA^{-1} = I$.
- **Puissances** : jamais coefficient par coefficient. Repérer $A^2 = A$ (projecteur), $N^k = 0$ (nilpotente), ou diagonaliser.
- **Trace** : $\operatorname{tr}(A + B) = \operatorname{tr}\,A + \operatorname{tr}\,B$, $\operatorname{tr}(AB) = \operatorname{tr}(BA)$.
"""),
    ("r-det", "3. Déterminant", "3. Déterminant", r"""
- **Taille 2** : $\det\begin{pmatrix} a & b \\ c & d \end{pmatrix} = ad - bc$. **Taille 3** : développer selon une ligne ou une colonne avec les signes $\begin{pmatrix} + & - & + \\ - & + & - \\ + & - & + \end{pmatrix}$, ou règle de Sarrus.
- **Triangulaire** : produit des coefficients diagonaux (la somme est la trace, pas le déterminant).
- **Opérations sur les lignes** :

| Opération | Effet sur $\det$ |
|---|---|
| échanger deux lignes | change le signe |
| multiplier **une** ligne par $c$ | multiplie par $c$ |
| $L_i \leftarrow L_i + cL_j$ | ne change rien |
| multiplier toute la matrice $n \times n$ par $c$ | multiplie par $c^n$ |

- **Propriétés** : $\det(AB) = \det A \det B$ (donc $\det(AB) = \det(BA)$), $\det(A^T) = \det A$, $\det(A^{-1}) = \frac{1}{\det A}$, $\det(\lambda A) = \lambda^n \det A$. **Faux** : $\det(A + B) = \det A + \det B$.
- $A$ inversible $\iff \det A \neq 0 \iff \operatorname{rg}\,A = n \iff \ker A = \{0\}$.
- **Aire, volume** : une application linéaire multiplie les aires (en 2D) ou les volumes (en 3D) par $|\det|$.
- Antisymétrique de taille impaire : $\det = 0$.
"""),
    ("r-ev", "4. Espaces vectoriels", "4. Espaces vectoriels et sous-espaces", r"""
- **Sous-espace** $F$ de $E$ : contient $0$, stable par somme et par multiplication par un réel (en pratique : $u, v \in F \Rightarrow \lambda u + \mu v \in F$).
- **Réflexes** : ne contient pas 0 ⇒ pas un sous-espace ($y = 3x + 1$, matrices inversibles). Un contre-exemple suffit pour dire « non » ($x \geq 0$ : $-1 \cdot (1, 0)$ sort ; les deux axes $xy = 0$ : $(1, 0) + (0, 1)$ sort).
- **Façons sûres d'obtenir un sous-espace** : un $\operatorname{Vect}(u_1, \dots, u_k)$ ; l'ensemble des solutions d'un système **homogène** ; un noyau, une image d'application linéaire.
- **Exemples d'espaces** : $\mathbb{R}^n$ (dim $n$) ; $\mathcal{M}_{n,p}(\mathbb{R})$ (dim $np$) ; $\mathbb{R}_n[X]$ (dim $n + 1$) ; matrices symétriques $n \times n$ (dim $\frac{n(n+1)}{2}$), antisymétriques (dim $\frac{n(n-1)}{2}$) ; suites vérifiant $u_{n+2} = au_{n+1} + bu_n$ (dim 2).
- **Équations et dimension** : dans $\mathbb{R}^n$, $k$ équations indépendantes définissent un sous-espace de dimension $n - k$ (un plan de $\mathbb{R}^3$ : une équation).
- **Somme, intersection** : $\dim(F + G) = \dim F + \dim G - \dim(F \cap G)$. Intersection de deux plans distincts de $\mathbb{R}^3$ : une droite (dirigée par le produit vectoriel des normales).
"""),
    ("r-base", "5. Bases, dimension", "5. Familles libres, génératrices, bases, dimension, rang", r"""
- **Libre** : $\lambda_1 u_1 + \dots + \lambda_k u_k = 0 \Rightarrow$ tous les $\lambda_i = 0$. **Liée** sinon (un vecteur est combinaison des autres). Deux vecteurs : liés ⇔ proportionnels ; dans $\mathbb{R}^2$ ⇔ déterminant nul.
- **Génératrice** de $E$ : tout vecteur de $E$ est combinaison des $u_i$. **Base** = libre + génératrice ; coordonnées uniques.
- **En dimension** $n$ : libre ⇒ au plus $n$ vecteurs ; génératrice ⇒ au moins $n$ ; avec **exactement** $n$ vecteurs : libre ⇔ génératrice ⇔ base.
- **Rang d'une famille** = dimension de l'espace engendré = rang de la matrice des vecteurs (en colonnes) = nombre de pivots. « Aucun n'est multiple d'un autre » ne prouve pas qu'une famille de 3 vecteurs est libre ($\cos^2 + \sin^2 - 1 = 0$).
- **Coordonnées dans une base** : résoudre $a_1 u_1 + \dots + a_n u_n = x$ (système de matrice $P$, les $u_i$ en colonnes), c'est-à-dire $X' = P^{-1}X$ — et non $PX$.
- **Compléter en base** : ajouter un vecteur hors de $\operatorname{Vect}(u_1, \dots, u_k)$, vérifier avec un déterminant non nul.
- **Rang d'une matrice** = rang de ses colonnes = rang de ses lignes ; $\operatorname{rg}(A^T A) = \operatorname{rg}\,A$ pour $A$ **réelle** (faux sur $\mathbb{F}_2$ : $A = \begin{pmatrix} 1 \\ 1 \end{pmatrix}$ donne $A^TA = 1 + 1 = 0$) ; $\operatorname{rg}(uv^T) = 1$ si $u$ et $v$ sont non nuls ; $\operatorname{rg}(AB) \leq \min(\operatorname{rg}\,A, \operatorname{rg}\,B)$.
"""),
    ("r-al", "6. Applications linéaires", "6. Applications linéaires : noyau, image, théorème du rang", r"""
- **Linéaire** : $f(\lambda u + \mu v) = \lambda f(u) + \mu f(v)$. En coordonnées : chaque composante est une combinaison $ax + by + \dots$, sans constante ni produit ni carré. Toujours $f(0) = 0$.
- **Noyau** $\ker f = \{u : f(u) = 0\}$ : résoudre le système homogène $AX = 0$. **Image** $\operatorname{Im} f$ : engendrée par les **colonnes** de la matrice.
- $f$ injective ⇔ $\ker f = \{0\}$ ; surjective ⇔ $\operatorname{Im} f$ = tout l'espace d'arrivée.
- **Théorème du rang** ($f : E \to F$, $E$ de dimension finie) : $\dim \ker f + \operatorname{rg} f = \dim E$ (dimension de **départ**).
- **Endomorphisme en dimension finie** ($E \to E$) : injective ⇔ surjective ⇔ bijective ⇔ $\det \neq 0$.
- $\operatorname{rg} f \leq \min(\dim E, \dim F)$. Composée : si $f$ est surjective, $\operatorname{Im}(g \circ f) = \operatorname{Im} g$.
- **Exemples à connaître** : dérivation sur $\mathbb{R}_n[X]$ (noyau : les constantes ; rang $n$) ; projection orthogonale sur un plan de normale $n$ : $u \mapsto u - \frac{u \cdot n}{n \cdot n}n$ ; $A^2 = 0$ ⇒ $\operatorname{Im} f \subset \ker f$.
"""),
    ("r-mb", "7. Changement de base", "7. Matrice dans une base, changement de base", r"""
- **Matrice dans une base** : la colonne $j$ de la matrice de $f$ contient les coordonnées de $f(e_j)$. Taille : (dimension d'arrivée) × (dimension de départ).
- **Matrice de passage** $P$ de $\mathcal{B}$ à $\mathcal{B}'$ : colonnes = vecteurs de $\mathcal{B}'$ écrits dans $\mathcal{B}$.
- **Coordonnées** : $X = PX'$, donc $X' = P^{-1}X$ ($X$ dans l'ancienne base, $X'$ dans la nouvelle).
- **Endomorphisme** : $A' = P^{-1}AP$ (matrice dans la nouvelle base) ; et $A = PA'P^{-1}$.
- **Raccourci** : si $f(u_j) = \lambda_j u_j$, la matrice dans la base $(u_1, \dots, u_n)$ est diagonale, avec les $\lambda_j$ **dans l'ordre de la base**.
- **Invariants** (ne dépendent pas de la base) : trace, déterminant, rang, valeurs propres. **Pas** les coefficients diagonaux eux-mêmes.
- **Polynômes** : coordonnées de $P$ dans $(1, X - a, (X - a)^2, \dots)$ = $\left(P(a), P'(a), \frac{P''(a)}{2}, \dots\right)$ (Taylor).
"""),
    ("r-vp", "8. Diagonalisation", "8. Valeurs propres, vecteurs propres, diagonalisation", r"""
- **Vecteur propre** : $u \neq 0$ (jamais le vecteur nul) avec $Au = \lambda u$ ; $\lambda$ est une valeur propre.
- **Valeurs propres** : racines de $\det(A - \lambda I) = 0$. Triangulaire : coefficients diagonaux (sinon, ne pas lire la diagonale !).
- **Taille 2** : $\lambda^2 - (\operatorname{tr}\,A)\lambda + \det A = 0$ ; somme des valeurs propres = trace, produit = déterminant.
- **Sous-espace propre** $E_\lambda = \ker(A - \lambda I)$, de dimension $n - \operatorname{rg}(A - \lambda I)$.
- **Diagonalisable** ⇔ base de vecteurs propres ⇔ somme des $\dim E_\lambda$ = $n$. Suffisant : $n$ valeurs propres **distinctes**. Une valeur propre double peut empêcher la diagonalisation ($\begin{pmatrix} 2 & 1 \\ 0 & 2 \end{pmatrix}$).
- **Diagonaliser** : $P$ = vecteurs propres en colonnes, $D = P^{-1}AP$ = valeurs propres **dans le même ordre**.
- **Puissances** : $A^k = PD^kP^{-1}$, avec $D^k$ diagonale des $\lambda_i^k$ (attention aux signes : $(-1)^3 = -1$).
- **Pas de valeur propre réelle** : rotation d'angle $\frac{\pi}{2}$ ($\lambda^2 + 1 = 0$) ; elle est diagonalisable sur $\mathbb{C}$ seulement.
- 0 valeur propre ⇔ $A$ non inversible (mais $A$ peut rester diagonalisable).
"""),
    ("r-info", "9. En informatique", "9. Algèbre linéaire en informatique", r"""
**Graphismes 2D/3D**
- Rotation d'angle $\theta$ : $\begin{pmatrix} \cos\theta & -\sin\theta \\ \sin\theta & \cos\theta \end{pmatrix}$ ; en 3D autour de $Oz$, on ajoute une ligne et une colonne $(0, 0, 1)$. Symétrie d'axe $Ox$ : $\begin{pmatrix} 1 & 0 \\ 0 & -1 \end{pmatrix}$ ; changement d'échelle : diagonale.
- **Composer** : « d'abord $R$, puis $S$ » = $SR$ (la première appliquée est à droite). Deux symétries axiales donnent une rotation.
- **Coordonnées homogènes** : $(x, y) \to (x, y, 1)$ ; la translation de vecteur $(a, b)$ devient la matrice $3 \times 3$ avec $a, b$ dans la dernière colonne (point écrit en colonne, image $MX$). Translater puis tourner ≠ tourner puis translater. **Attention** : certains logiciels écrivent les points en ligne ($XM$) ; tout est alors transposé et l'ordre des produits s'inverse.

**Chaînes de Markov et PageRank**
- Matrice de transition $P$ (lignes de somme 1) ; loi en ligne : $\pi_{n+1} = \pi_n P$ ; $P(X_k = j \mid X_0 = i) = (P^k)_{ij}$.
- Loi stationnaire : $\pi P = \pi$ et somme des $\pi_i$ égale à 1 (vecteur propre pour la valeur propre 1).
- PageRank : $r = Mr$ (colonne $j$ de $M$ : poids de la page $j$ réparti entre ses liens sortants) ; avec amortissement $d$ et $n$ pages : $r = \frac{1 - d}{n}\mathbf{1} + d\,Mr$, où $\mathbf{1}$ est la colonne de $n$ uns. Ce n'est ni le nombre de liens entrants, ni sortants. **Convention** : $M$ est stochastique en **colonnes** et $r$ est une colonne ; c'est la transposée de la matrice de transition $P$ du surfeur (stochastique en lignes) : $r = Mr$ équivaut à $r^T = r^T P$.

**Codes correcteurs** (calculs dans $\mathbb{F}_2$)
- $\mathbb{F}_2 = \{0, 1\}$, $1 + 1 = 0$ (XOR). Code $C = \ker H$ : $\dim C = n - \operatorname{rg}\,H$, et $C$ contient $2^{\dim C}$ mots.
- Bit de parité : somme des bits = 0. Hamming (7, 4) : la colonne $j$ de $H$ est $j$ en binaire ; s'il y a au plus une erreur, le syndrome $Hy$ donne sa position (syndrome nul : pas d'erreur détectée).

**Moindres carrés**
- Système surdéterminé $AX \approx Y$ : on résout les **équations normales** $A^T A X = A^T Y$. Droite $y = ax + b$ : $A^T A = \begin{pmatrix} \sum x_i^2 & \sum x_i \\ \sum x_i & n \end{pmatrix}$.
- Projection orthogonale sur la droite dirigée par $u$ : $\frac{y \cdot u}{u \cdot u}u$ ; le résidu $y - p$ est orthogonal à $u$.
"""),
    ("r-pieges", "À retenir", "À retenir : pièges et périmètre", r"""
| Piège classique | Bonne règle |
|---|---|
| $AB = BA$ | faux en général ; $(A + B)^2 \neq A^2 + 2AB + B^2$ |
| $(AB)^{-1} = A^{-1}B^{-1}$ | $B^{-1}A^{-1}$ (idem pour la transposée) |
| $A^k$ coefficient par coefficient | diagonaliser, ou repérer $A^2 = A$, $N^k = 0$ |
| $\det(2A) = 2\det A$ | $2^n \det A$ pour une matrice $n \times n$ |
| $\det(A + B) = \det A + \det B$ | faux ; seul le produit marche |
| valeurs propres = diagonale | seulement pour une matrice triangulaire |
| le vecteur nul est propre | un vecteur propre est non nul |
| coordonnées : $X' = PX$ | $X = PX'$, donc $X' = P^{-1}X$ |
| « d'abord $R$ puis $S$ » = $RS$ | $SR$ |
| $\dim \ker f = \operatorname{rg} f$ | $\dim \ker f + \operatorname{rg} f$ = dimension de départ |
| sur $\mathbb{F}_2$ : $1 + 1 = 1$ ou 2 | $1 + 1 = 0$ |

**Réflexes de vérification** (à écrire sur la copie : un partiel d'algèbre linéaire est le plus souvent rédigé) : vérifier les tailles avant de multiplier ; tester la solution dans **toutes** les équations ; vérifier un inverse par $AA^{-1} = I$ ; contrôler qu'une loi de probabilité a une somme égale à 1 ; contrôler trace et déterminant d'une diagonalisation.

**Périmètre de ce pack** (pas de programme national dans le supérieur) : thèmes communs aux maquettes publiques de licence informatique et MIAGE de l'université Grenoble Alpes [S14] (introduction à l'algèbre linéaire et algèbre et géométrie élémentaires en L1 ; algèbre et arithmétique, ou diagonalisation et forme quadratique à Valence, en L2), de Paris Nanterre [S15] (algèbre S3, algèbre linéaire pour l'informatique S4) et de Paris Dauphine-PSL [S16] (analyse de données, en L3), relevées le 21/12/2026 (la maquette de Nanterre date de 2022). Ces maquettes donnent des noms d'UE ; le découpage en chapitres, les questions et les exemples sont écrits par nous. Le contenu de ton propre cours peut différer : **vérifie toujours avec ton cours** (notations $\operatorname{rg}$ ou $\mathrm{rang}$, convention des vecteurs en ligne ou en colonne pour Markov et les coordonnées homogènes, sens de la matrice de passage).
"""),
]


def construire() -> dict:
    sections = [{"id": i, "nav": n, "titre": t, "format": "markdown", "contenu": c.strip()} for i, n, t, c in SECTIONS]
    return {
        "format": "partiel-pret/pack@1",
        "titre": "Algèbre linéaire pour l'info : 120 questions pour les partiels",
        "sous_titre": "Algèbre linéaire de L1-L2 informatique et MIAGE, avec des exemples d'informatique "
                      "(graphismes 2D/3D, chaînes de Markov, PageRank, codes correcteurs, moindres carrés) : "
                      "10 fiches méthode et 120 questions corrigées, chaque erreur expliquée.",
        "matiere": "Algèbre linéaire",
        "niveau_etudes": "L1-L2 informatique, MIAGE, MIASHS",
        "niveau_scolaire": "L1",
        "etiquette": "L1-L2 info · Algèbre linéaire",
        "type_source": "programme",
        "resume": {"sections": sections},
        "niveaux": ["Je reconnais", "Je comprends", "J'applique", "Je calcule sans piège"],
        "questions": QUESTIONS,
        "meta": {
            "client": "",
            "date": "2026-12-22",
            "version": "1",
            "document_source": "maquettes publiques de licence informatique et MIAGE (UGA [S14], Paris Nanterre [S15], "
                               "Dauphine-PSL [S16]) : périmètre seulement, contenu original",
            "licence": "Usage personnel. Reproduction et revente interdites.",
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
