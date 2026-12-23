"""Vérifie chaque réponse du pack « 1re sans spécialité : automatismes et modèles » par calcul exact (sympy).

Principe : pour chaque question, un test indépendant, écrit ici à partir de l'énoncé (données recopiées, calcul
refait par la machine), est appliqué à CHAQUE option, lue telle qu'elle s'affiche dans pack.json (LaTeX léger →
expression sympy, ou phrase → affirmation recalculée). L'ensemble des options qui passent le test doit être
exactement l'ensemble des bonnes réponses déclarées :
- la bonne réponse est juste ;
- aucun distracteur n'est juste aussi (pas de question à deux bonnes réponses) ;
- pour un trèfle ☘, toutes les bonnes réponses et elles seules.
Puis un test de mutation : pour chaque question, chaque distracteur est déclaré « bonne réponse » à la place de la
vraie (réponse faussée exprès) ; le vérificateur doit refuser chacun de ces mutants.

Usage : python verifier_calculs.py [pack.json]      (code de sortie 0 si tout passe)
        python verifier_calculs.py --fausser e2-02    (démontre la détection sur une question faussée)
"""
from __future__ import annotations

import copy
import json
import math
import re
import sys
from itertools import combinations
from pathlib import Path

import sympy as sp
from sympy.parsing.sympy_parser import (implicit_multiplication_application, parse_expr,
                                        standard_transformations)

ICI = Path(__file__).resolve().parent
x, n, A, b, h = sp.symbols("x n A b h", real=True)
LOCAUX = {"x": x, "n": n, "A": A, "b": b, "h": h, "pi": sp.pi, "sqrt": sp.sqrt, "Rational": sp.Rational, "oo": sp.oo}
TRANSFO = standard_transformations + (implicit_multiplication_application,)
R = sp.Rational

# --------------------------------------------------------------------------- lecture des options
UNITES = r"(cm³|cm²|m²|m³|km/h|mg|min|km|ha|ans|€|cm|L|h|s|t|m|J)"


def nettoyer(texte: str) -> str:
    s = re.sub(r"<[^>]+>", "", texte).replace("\u00a0", " ").replace("$", "").replace("−", "-")
    s = re.sub(r"\\[,;!]", " ", s).replace(r"\ ", " ")
    s = s.replace("{,}", ".").replace(r"\dfrac", r"\frac")
    s = re.sub(r"(\d),(\d)", r"\1.\2", s)
    s = re.sub(r"(\d) (?=\d{3}\b)", r"\1", s)          # séparateur de milliers « 3 800 »
    return re.sub(r"\s+", " ", s).strip()


def vers_sympy(texte: str) -> sp.Expr:
    """Écriture affichée → expression sympy exacte."""
    s = nettoyer(texte)
    s = re.sub(r"^environ\s+", "", s)
    s = re.sub(r"^[a-zA-Z](\([a-z]\))?\s*=\s*", "", s)   # « y = », « x = », « h = »
    s = re.sub(r"\s*" + UNITES + r"\s*$", "", s)
    s = s.replace("%", "/100").replace(r"\left", "").replace(r"\right", "")
    for _ in range(4):
        s = re.sub(r"\\sqrt\{([^{}]*)\}", r" sqrt(\1)", s)
        s = re.sub(r"\\frac\{([^{}]*)\}\{([^{}]*)\}", r"((\1)/(\2))", s)
    s = s.replace(r"\times", "*").replace(r"\div", "/").replace(r"\cdot", "*").replace(r"\pi", " pi ")
    s = re.sub(r"\^\{([^{}]*)\}", r"**(\1)", s)
    s = re.sub(r"\^(\w)", r"**\1", s)
    s = re.sub(r"(\d+\.\d+)", r"Rational('\1')", s)
    if re.search(r"[\\{}]", s):
        raise ValueError(f"illisible : {texte!r} → {s!r}")
    return parse_expr(s, local_dict=dict(LOCAUX), transformations=TRANSFO)


def egal(a, c) -> bool:
    return sp.simplify(sp.nsimplify(a) - sp.nsimplify(c)) == 0


def point(texte: str):
    m = re.match(r"\(\s*(.+?)\s*;\s*(.+?)\s*\)$", nettoyer(texte))
    return vers_sympy(m.group(1)), vers_sympy(m.group(2))


def parties(texte: str) -> set:
    """« a et b », « a seulement », « aucune solution » → ensemble de valeurs."""
    s = nettoyer(texte)
    if "aucune" in s:
        return set()
    s = s.replace("seulement", "")
    return {sp.nsimplify(vers_sympy(p)) for p in s.split(" et ")}


def liste(texte: str) -> list:
    return [sp.nsimplify(vers_sympy(p)) for p in nettoyer(texte).split(";")]


# --- conditions sur x (inéquations, intervalles) : comparées à la vérité sur une grille de rationnels
GRILLE = [R(k, 4) for k in range(-80, 81)] + [R(-1000), R(1000)]


def condition(texte: str):
    s = nettoyer(texte).replace(r"+\infty", "oo").replace(r"-\infty", "-oo")
    s = s.replace(r"\geq", ">=").replace(r"\leq", "<=").replace(r"\cup", "∪")
    if s.startswith(("[", "]")):                      # réunion d'intervalles
        morceaux = []
        for it in s.split("∪"):
            m = re.match(r"\s*([\[\]])\s*(.+?)\s*;\s*(.+?)\s*([\[\]])\s*$", it)
            a, c = vers_sympy(m.group(2)), vers_sympy(m.group(3))
            morceaux.append((a, m.group(1) == "[", c, m.group(4) == "]"))

        def dans(v):
            return any((v > a or (fa and v == a)) and (v < c or (fc and v == c)) for a, fa, c, fc in morceaux)
        return dans
    bouts = re.split(r"(<=|>=|<|>)", s)
    termes, ops = bouts[0::2], bouts[1::2]

    def vrai(v):
        vals = [v if tt.strip() == "x" else vers_sympy(tt) for tt in termes]
        return all(sp.sympify(f"({a}) {op} ({c})") for a, op, c in zip(vals, ops, vals[1:]))
    return vrai


def meme_ensemble(verite):
    return lambda o: all(bool(condition(o)(v)) == bool(verite(v)) for v in GRILLE)


# --- évolutions en pourcentage
def coefficient(texte: str):
    s = nettoyer(texte)
    if "ne change pas" in s:
        return R(1)
    p = sp.nsimplify(R(re.search(r"(\d+(?:\.\d+)?)\s*%", s).group(1)) / 100)
    if "baisse" in s or s.lstrip().startswith("-"):
        return 1 - p
    if "augment" in s or "hausse" in s or s.lstrip().startswith("+"):
        return 1 + p
    raise ValueError(texte)


def coefficient_phrase(texte: str):
    """« multiplier par 1,25 », « passer de 80 à 100 », « ajouter le quart de la valeur »."""
    s = nettoyer(texte)
    if m := re.match(r"multiplier par (.+)$", s):
        return sp.nsimplify(vers_sympy(m.group(1)))
    if m := re.match(r"passer de (.+) à (.+)$", s):
        return sp.nsimplify(vers_sympy(m.group(2)) / vers_sympy(m.group(1)))
    fractions = {"la moitié": R(1, 2), "le tiers": R(1, 3), "le quart": R(1, 4)}
    if m := re.match(r"ajouter (la moitié|le tiers|le quart) de la valeur$", s):
        return 1 + fractions[m.group(1)]
    raise ValueError(texte)


def comparaison(o):
    a, op, c = re.split(r"\s*([<>=])\s*", nettoyer(o))
    a, c = vers_sympy(a), vers_sympy(c)
    return {"<": a < c, ">": a > c, "=": sp.Eq(a, c)}[op] == True  # noqa: E712


# --------------------------------------------------------------------------- types de tests
def val(attendu):
    return lambda o: egal(vers_sympy(o), attendu)


def pred(f):
    return lambda o: bool(f(sp.nsimplify(vers_sympy(o))))


def expr(f):
    return lambda o: egal(vers_sympy(o), f)


def ensemble(sols):
    return lambda o: parties(o) == {sp.nsimplify(s) for s in sols}


def scientifique(attendu):
    def test(o):
        m = re.match(r"\s*(-?[\d.]+)\s*\\times\s*10\^\{(-?\d+)\}", nettoyer(o))
        return m is not None and 1 <= abs(R(m.group(1))) < 10 and egal(vers_sympy(o), attendu)
    return test


def ordre_grandeur(v):
    return lambda o: abs(math.log10(float(vers_sympy(o))) - math.log10(v)) < 0.5


def premier_entier(condition_n, maxi=10_000):
    return next(k for k in range(maxi) if condition_n(k))


# --------------------------------------------------------------------------- outils de calcul
def mediane(serie):
    s, k = sorted(serie), len(serie)
    return R(s[k // 2]) if k % 2 else R(s[k // 2 - 1] + s[k // 2], 2)


def moyenne(serie):
    return R(sum(serie), len(serie))


def arithmetique(suite):
    return len({suite[i + 1] - suite[i] for i in range(len(suite) - 1)}) == 1


def geometrique(suite):
    return all(v != 0 for v in suite) and len({R(suite[i + 1], 1) / suite[i] for i in range(len(suite) - 1)}) == 1


# Tableau du test de dépistage : (ligne, colonne) → effectif
TEST = {("M", "T"): 45, ("M", "N"): 5, ("S", "T"): 95, ("S", "N"): 855}
# Tableau sport / sommeil : S = sport en club (ligne), D = dort 8 h ou plus (colonne)
SPORT = {("S", "D"): 120, ("S", "d"): 80, ("s", "D"): 60, ("s", "d"): 140}
TRANSPORT = {("près", "vélo"): 60, ("près", "bus"): 40, ("loin", "vélo"): 20, ("loin", "bus"): 80}


def eff(tab, ligne=None, col=None):
    return sum(k for (a, c), k in tab.items() if ligne in (None, a) and col in (None, c))


def proba_sport(o):
    """« P_S(D) = … », « P(S \\cap D) = … », « P(D) = … » recalculés sur le tableau sport/sommeil."""
    gauche, droite = nettoyer(o).split("=")
    annonce, gauche = vers_sympy(droite), gauche.strip()
    lignes = {"S"}

    def effectif(ev):
        return eff(SPORT, ligne=ev) if ev in lignes else eff(SPORT, col=ev)
    if m := re.match(r"P_(\w)\((\w)\)$", gauche):
        sachant, ev = m.groups()
        inter = eff(SPORT, *((sachant, ev) if sachant in lignes else (ev, sachant)))
        return egal(annonce, R(inter, effectif(sachant)))
    if m := re.match(r"P\((\w) \\cap (\w)\)$", gauche):
        return egal(annonce, R(eff(SPORT, m.group(1), m.group(2)), eff(SPORT)))
    if m := re.match(r"P\((\w)\)$", gauche):
        return egal(annonce, R(effectif(m.group(1)), eff(SPORT)))
    raise ValueError(o)


TAB_F = {-1: 4, 0: 1, 1: 0, 2: 1, 3: 4}
TEMPERATURES = {6: 4, 9: 8, 12: 13, 15: 15, 18: 11, 21: 7}


def heures(o):
    return {int(k) for k in re.findall(r"(\d+) h", nettoyer(o))} == {k for k, t in TEMPERATURES.items() if t >= 11}


# Fonction de g3-02 : croissante de (0, 5) à (3, 9), décroissante jusqu'à (8, 1), continue.
MORCEAUX_G32 = [((0, 5), (3, 9)), ((3, 9), (8, 1))]


def nb_solutions(morceaux, k):
    """Nombre de solutions de f(x) = k pour une fonction continue strictement monotone par morceaux."""
    sols = set()
    for (xa, ya), (xb, yb) in morceaux:
        if min(ya, yb) <= k <= max(ya, yb):
            sols.add(xa + R(k - ya, yb - ya) * (xb - xa))
    return len(sols)


def affirmation_g32(o):
    s = nettoyer(o)
    valeurs = [y for morceau in MORCEAUX_G32 for (_, y) in morceau]
    if m := re.match(r"le maximum de f est (.+)$", s):
        return egal(vers_sympy(m.group(1)), max(valeurs))
    if m := re.match(r"le minimum de f est (.+)$", s):
        return egal(vers_sympy(m.group(1)), min(valeurs))
    if m := re.match(r"l'équation f\(x\) = (.+) a deux solutions$", s):
        return nb_solutions(MORCEAUX_G32, sp.nsimplify(vers_sympy(m.group(1)))) == 2
    if re.match(r"f\(x\) > 0 pour tout x de \[0 ; 8\]$", s):
        return min(valeurs) > 0
    raise ValueError(o)


BOITE = {"min": 2, "Q1": 5, "med": 8, "Q3": 12, "max": 20}


def affirmation_boite(o):
    s = nettoyer(o)
    if m := re.match(r"au moins (la moitié|(\d+) %) des élèves mettent (\d+) min ou moins$", s):
        pct = 50 if m.group(1) == "la moitié" else int(m.group(2))
        return {25: BOITE["Q1"], 50: BOITE["med"], 75: BOITE["Q3"]}[pct] <= int(m.group(3))
    if m := re.match(r"l'écart interquartile vaut (\d+) min$", s):
        return int(m.group(1)) == BOITE["Q3"] - BOITE["Q1"]
    if m := re.match(r"l'étendue vaut (\d+) min$", s):
        return int(m.group(1)) == BOITE["max"] - BOITE["min"]
    raise ValueError(o)


def affirmation_foret(o):
    s = nettoyer(o)
    coefs = [R(9, 10), R(11, 10)]
    if m := re.match(r"après (\d) ans? : (\d+) ha$", s):
        k = int(m.group(1))
        return 2000 * sp.prod(coefs[:k]) == int(m.group(2))
    if m := re.match(r"sur les 2 ans : (.+)$", s):
        return coefficient(m.group(1)) == sp.prod(coefs)
    raise ValueError(o)


# Situations de l2-02 : terme de rang k (k = 0, 1, 2, …), recalculé à partir de la phrase.
SITUATIONS = {
    "salaire qui augmente de 50 €": lambda k: 1500 + 50 * k,
    "intérêts simples de 3 %": lambda k: 1000 + 1000 * R(3, 100) * k,
    "gagne 4 carreaux": lambda k: 5 + 4 * k,
    "augmente de 2 % par an": lambda k: 1000 * R(102, 100) ** k,
    "intérêts composés de 3 %": lambda k: 1000 * R(103, 100) ** k,
}


def situation_lineaire(o):
    s = nettoyer(o)
    cles = [c for c in SITUATIONS if c in s]
    if len(cles) != 1:
        raise ValueError(o)
    return arithmetique([SITUATIONS[cles[0]](k) for k in range(6)])


def parabole_q02(o):
    f = -x ** 2 + 4
    a = sp.Poly(f, x).LC()
    xs = sp.solve(sp.diff(f, x), x)[0]
    m = re.match(r"tournée vers le (bas|haut), sommet (\(.+\))$", nettoyer(o))
    sens = "haut" if a > 0 else "bas"
    return m.group(1) == sens and point(m.group(2)) == (xs, f.subs(x, xs))


F_Q23 = (x - 1) * (x - 5)


def affirmation_q23(o):
    s = nettoyer(o)
    sommet = sp.solve(sp.diff(F_Q23, x), x)[0]
    if m := re.match(r"les racines de f sont (.+)$", s):
        return parties(m.group(1)) == set(sp.solve(F_Q23, x))
    if m := re.match(r"l'axe de symétrie a pour équation x = (.+)$", s):
        return egal(vers_sympy(m.group(1)), sommet)
    if m := re.match(r"le minimum de f est (.+)$", s):
        return sp.Poly(F_Q23, x).LC() > 0 and egal(vers_sympy(m.group(1)), F_Q23.subs(x, sommet))
    if m := re.match(r"f\((.+)\) = (.+)$", s):
        return egal(F_Q23.subs(x, vers_sympy(m.group(1))), vers_sympy(m.group(2)))
    if re.match(r"f\(x\) > 0 pour tout x entre 1 et 5$", s):
        return all(F_Q23.subs(x, R(k, 10)) > 0 for k in range(11, 50))
    raise ValueError(o)


def u_x34(k):
    return 200 * R(3, 2) ** k


def affirmation_x34(o):
    s = nettoyer(o)
    if m := re.match(r"u\((\d+)\) = (.+)$", s):
        return egal(u_x34(int(m.group(1))), vers_sympy(m.group(2)))
    if s == "la suite u est croissante":
        return all(u_x34(k + 1) > u_x34(k) for k in range(20))
    if m := re.match(r"le nombre d'abeilles augmente de (\d+) % chaque semaine$", s):
        return all(u_x34(k + 1) / u_x34(k) == 1 + R(int(m.group(1)), 100) for k in range(20))
    if m := re.match(r"le nombre d'abeilles augmente de (\d+) chaque semaine$", s):
        return all(u_x34(k + 1) - u_x34(k) == int(m.group(1)) for k in range(20))
    raise ValueError(o)


def premier_km_moins_cher(o):
    s = nettoyer(o)
    k = next((k for k in range(1000) if 4 + R(3, 2) * k < 1 + 2 * k), None)
    return (k is None) if s == "jamais" else (k is not None and egal(vers_sympy(s), k))


def droite_par(p1, p2):
    m = R(p2[1] - p1[1], p2[0] - p1[0])
    return m * x + p1[1] - m * p1[0]


def isoler_h(o):
    """Option « h = … » : on remplace A par b·h/2 et on doit retrouver h."""
    return egal(vers_sympy(o).subs(A, b * h / 2), h)


NUAGE = [(1, 2), (2, 5), (4, 6), (5, 11)]
SOMMEIL = [(R(13, 2), 4), (R(15, 2), 10), (R(17, 2), 6)]   # (centre de classe, effectif)

# --------------------------------------------------------------------------- un test par question
TESTS = {
    # Pourcentages et évolutions
    "e0-01": val(1 + R(8, 100)),
    "e0-02": val(1 - R(15, 100)),
    "e0-03": val(800 * R(25, 100)),
    "e0-04": val(R(6, 40)),
    "e0-05": lambda o: coefficient(o) == R(7, 10),
    "e1-01": lambda o: coefficient(o) == R(60, 50),
    "e1-02": val(R(1250, 1000)),
    "e1-03": val(4000 * (1 - R(5, 100))),
    "e1-04": lambda o: coefficient_phrase(o) == R(125, 100),
    "e2-01": pred(lambda v: v * (1 - R(20, 100)) == 1200),
    "e2-02": lambda o: coefficient(o) == R(11, 10) ** 2,
    "e2-03": lambda o: coefficient(o) * R(1, 2) == 1,
    "e2-04": lambda o: coefficient(o) == R(8, 10) * R(12, 10),
    "e2-05": val(R(40, 100) * R(1, 2)),
    "e3-01": val(20 * R(105, 100) * R(95, 100)),
    "e3-02": affirmation_foret,
    "e3-03": lambda o: coefficient(o) * R(16, 10) == 1,
    # Calcul et mesures
    "n0-01": val(sp.Integer(10) ** 3 * sp.Integer(10) ** -5),
    "n0-02": scientifique(R(47, 100000)),
    "n0-03": val(R(2, 3) + R(1, 6)),
    "n0-04": val(4 * R(5, 2)),
    "n1-01": ordre_grandeur(49 * 2050),
    "n1-02": comparaison,
    "n1-03": val(128 * 1000 / 4),
    "n1-04": val(10 * sp.cos(sp.pi / 3)),
    "n2-01": val(R(3 * 10 ** 8, 6 * 10 ** 2)),
    "n2-02": val(sp.sqrt(5 ** 2 - 3 ** 2)),
    "n2-03": val(R(1, 4)),
    "n3-01": val(R(15, 10) * 10 ** 8 / (3 * 10 ** 5)),
    "n3-02": val(10 * 4 * R(3, 2) * 1000),
    "n3-03": ordre_grandeur(70 * 60 * 24),
    "n3-04": val(6 * R(250, 100) * R(18, 10)),
    # Calcul algébrique
    "a0-01": expr(3 * (2 * x - 5)),
    "a0-02": ensemble(sp.solve((x - 4) * (2 * x + 6), x)),
    "a0-03": expr(5 * x ** 2 - 15 * x),
    "a1-01": expr(-(3 - x)),
    "a1-02": expr((x + 4) ** 2),
    "a1-03": ensemble(sp.solve(x ** 2 - 49, x)),
    "a1-04": val(80 * R(5, 2)),
    "a2-01": pred(lambda v: 3 * v - 2 == v + 8),
    "a2-02": meme_ensemble(lambda v: -2 * v + 6 > 0),
    "a2-03": meme_ensemble(lambda v: -4 * v + 1 >= 9),
    "a2-04": isoler_h,
    "a2-05": meme_ensemble(lambda v: (v - 2) * (v + 5) < 0),
    "a3-01": val(max(k for k in range(100) if 20 + 8 * k <= 100)),
    "a3-02": pred(lambda v: (v + 5) + (3 * v + 5) == 38),
    # Graphiques et droites
    "g0-01": val(3),
    "g0-02": lambda o: (lambda p: egal(-p[0] + 5, p[1]))(point(o)),
    "g0-03": ensemble([k for k, fk in TAB_F.items() if fk == 1]),
    "g1-01": val(max(2, 9, -1)),
    "g1-02": val(R(9 - 3, 4 - 1)),
    "g1-03": heures,
    "g1-04": expr(-3 * x + 2),
    "g1-05": meme_ensemble(lambda v: -4 <= v <= 4 and -1 < v < 3),
    "g2-01": expr(droite_par((0, -1), (2, 3))),
    "g3-01": lambda o: point(o) == (lambda s: (s, 2 * s - 1))(sp.solve(2 * x - 1 - (-x + 8), x)[0]),
    "g3-02": affirmation_g32,
    # Statistiques
    "s0-01": val(mediane([8, 11, 15, 9, 17])),
    "s0-02": val(R(90, 360)),
    "s1-01": val(20 - 12),
    "s1-02": val(R(eff(TRANSPORT, "près", "bus"), eff(TRANSPORT, col="bus"))),
    "s1-03": lambda o: point(o) == (moyenne([p[0] for p in NUAGE]), moyenne([p[1] for p in NUAGE])),
    "s1-04": affirmation_boite,
    "s2-01": val(R(10 * 18 + 30 * 17, 10 * 40)),
    "s2-02": pred(lambda v: -R(1, 2) * v + 40 == 30),
    "s3-01": val(15 * (2028 - 2020) + 200),
    "s3-02": val(sum(c * k for c, k in SOMMEIL) / sum(k for _, k in SOMMEIL)),
    "s3-03": val(5 * 16 - 4 * 15),
    "s3-04": expr(6 * x + (50 - 6 * 4)),
    # Probabilités
    "p0-01": val(1 - R(28, 100)),
    "p0-02": val(R(len([k for k in range(1, 7) if k % 3 == 0]), 6)),
    "p0-03": val(R(eff(TEST, "M", "T"), eff(TEST))),
    "p1-01": val(R(eff(TEST, "M", "T"), eff(TEST, ligne="M"))),
    "p1-02": val(R(3, 10) * R(5, 10)),
    "p1-03": val(R(1, 2) ** 2),
    "p2-01": val(R(eff(TEST, "M", "T"), eff(TEST, col="T"))),
    "p2-02": val(R(6, 10) * R(7, 10) + R(4, 10) * R(4, 10)),
    "p2-03": val(R(8, 10) ** 3),
    "p2-04": proba_sport,
    "p3-01": val(1 - R(1, 2) ** 3),
    "p3-02": val(R(eff(SPORT, ligne="S") * eff(SPORT, col="D"), eff(SPORT))),
    "p3-03": val(R(2, 100) * R(9, 10) + R(98, 100) * R(5, 100)),
    "p3-04": val(R(2, 100) * R(9, 10) / (R(2, 100) * R(9, 10) + R(98, 100) * R(5, 100))),
    # Modèles linéaires
    "l0-01": val(12 + 4 * 5),
    "l0-02": lambda o: arithmetique(liste(o)),
    "l0-03": expr(30 + 9 * n),
    "l1-01": val(50 - 10 * 4),
    "l1-02": val(R(18, 10) * 10),
    "l1-03": val(premier_entier(lambda k: 120 + 15 * k > 300)),
    "l2-01": val(R(23 - 11, 6 - 2)),
    "l2-02": situation_lineaire,
    "l3-01": premier_km_moins_cher,
    "l3-02": val(R(32, 10) - 20 * R(15, 10) / 100),
    # Modèles quadratiques
    "q0-01": ensemble(sp.solve(2 * (x - 1) * (x + 3), x)),
    "q0-02": parabole_q02,
    "q1-01": val(sum(sp.solve(sp.Eq(x ** 2 - 6 * x + 5, 5), x)) / 2),
    "q2-01": meme_ensemble(lambda v: -(v - 2) * (v - 6) > 0),
    "q2-02": expr((lambda s: s[sp.Symbol("a")] * x ** 2 + s[sp.Symbol("c")])(
        sp.solve([sp.Symbol("c") - 3, sp.Symbol("a") + sp.Symbol("c") - 5], [sp.Symbol("a"), sp.Symbol("c")]))),
    "q2-03": affirmation_q23,
    "q3-01": val(max((-5 * x ** 2 + 20 * x).subs(x, t) for t in [0, 4] + sp.solve(sp.diff(-5 * x ** 2 + 20 * x, x), x))),
    "q3-02": val(sp.solve(sp.diff(x * (40 - x), x), x)[0]),
    "q3-03": val((lambda f: f.subs(x, sp.solve(sp.diff(f, x), x)[0]))(-R(1, 8) * x * (x - 16))),
    # Modèles exponentiels
    "x0-01": val(3 * 2 ** 4),
    "x0-02": lambda o: geometrique(liste(o)),
    "x0-03": val(sp.Integer(3) ** R(1, 2) * sp.Integer(3) ** R(3, 2)),
    "x0-04": val(sp.Integer(8) ** R(1, 3)),
    "x1-01": val(500 * 2 ** 4),
    "x1-02": val(50 * R(8, 10) ** 2),
    "x2-01": lambda o: coefficient(o) ** 2 == R(121, 100),
    "x2-02": ordre_grandeur(2 ** 20),
    "x2-03": val(R(1, 2) ** 3),
    "x3-01": val(premier_entier(lambda k: 500 * 2 ** k > 10000)),
    "x3-02": lambda o: abs(float(vers_sympy(o)) - 2 ** -0.5) < 0.005,
    "x3-03": val(1000 * R(105, 100) ** 2),
    "x3-04": affirmation_x34,
    "x3-05": lambda o: coefficient(o) ** 2 == R(81, 100),
}


# --------------------------------------------------------------------------- contrôle d'une question
def controler(q) -> str | None:
    """None si la question est juste ; sinon la raison de l'échec."""
    test = TESTS.get(q["id"])
    if test is None:
        return "aucun test écrit"
    try:
        bonnes = {q["options"].index(rep) for rep in q["reponses"]}
    except ValueError:
        return "une réponse déclarée n'est pas dans les options"
    try:
        justes = {i for i, o in enumerate(q["options"]) if test(o)}
    except Exception as e:  # option illisible = échec
        return f"option illisible ({e})"
    if justes != bonnes:
        return f"options justes selon le calcul {sorted(justes)}, déclarées {sorted(bonnes)}"
    if not q["multi"] and len(justes) != 1:
        return f"choix unique mais {len(justes)} option(s) juste(s)"
    if q["multi"] and len(justes) < 2:
        return "trèfle avec moins de 2 bonnes réponses"
    if not q["multi"]:
        try:
            vals = [vers_sympy(o) for o in q["options"]]
        except Exception:
            vals = None
        if vals and all(not v.free_symbols for v in vals):
            for (i, a), (j, c) in combinations(enumerate(vals), 2):
                if egal(a, c):
                    return f"options {i + 1} et {j + 1} ont la même valeur"
    return None


def mutants(q):
    """Réponses faussées exprès : chaque distracteur pris pour bonne réponse."""
    fausses = [o for o in q["options"] if o not in q["reponses"]]
    for f in fausses:
        m = copy.deepcopy(q)
        m["reponses"] = [f] if not q["multi"] else q["reponses"][1:] + [f]
        yield m


def main(argv: list[str]) -> int:
    chemin = ICI / "pack.json"
    fausser = None
    if "--fausser" in argv:
        fausser = argv[argv.index("--fausser") + 1]
    elif len(argv) > 1:
        chemin = Path(argv[1])
    pack = json.loads(chemin.read_text(encoding="utf-8"))
    questions = pack["questions"]
    if fausser:
        q = next(q for q in questions if q["id"] == fausser)
        faux = next(o for o in q["options"] if o not in q["reponses"])
        print(f"Question {fausser} faussée exprès : réponse déclarée {q['reponses']} → [{faux!r}]")
        q["reponses"] = [faux]

    erreurs, ok = [], 0
    ids = {q["id"] for q in questions}
    for inutile in sorted(TESTS.keys() - ids):
        erreurs.append(f"{inutile} : test sans question")
    for q in questions:
        raison = controler(q)
        if raison:
            erreurs.append(f"{q['id']} : {raison} — {q['enonce'][:90]}")
        else:
            ok += 1
    print(f"Questions vérifiées par calcul exact : {ok}/{len(questions)} (aucune question sans calcul)")

    if not fausser and not erreurs:
        total = detectes = 0
        survivants = []
        for q in questions:
            for m in mutants(q):
                total += 1
                if controler(m):
                    detectes += 1
                else:
                    survivants.append(f"{q['id']} : réponse faussée {m['reponses']} non détectée")
        print(f"Test de mutation : {detectes}/{total} réponses faussées exprès détectées")
        erreurs += survivants

    if erreurs:
        print(f"\nÉCHECS ({len(erreurs)}) :")
        for e in erreurs:
            print("  ✗ " + e)
        return 1
    print("\nRésultat : OK — chaque bonne réponse est juste, aucun distracteur n'est juste, "
          "et toute réponse faussée est détectée.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
