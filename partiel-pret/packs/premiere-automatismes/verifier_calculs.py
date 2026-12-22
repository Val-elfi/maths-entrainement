"""Vérifie chaque réponse du pack « Automatismes de Première » par calcul exact (sympy, fractions exactes).

Principe : pour chaque question, un test indépendant, écrit ici à partir de l'énoncé, est appliqué à
CHAQUE option, lue telle qu'elle s'affiche dans pack.json (LaTeX léger → expression sympy). L'ensemble
des options qui passent le test doit être exactement l'ensemble des bonnes réponses déclarées :
- la bonne réponse est juste ;
- aucun distracteur n'est juste aussi (pas de question à deux bonnes réponses) ;
- pour un trèfle ☘, toutes les bonnes réponses et elles seules.
Puis un test de mutation : pour chaque question, chaque distracteur est déclaré « bonne réponse » à la
place de la vraie (réponse faussée exprès) ; le vérificateur doit refuser chacun de ces mutants.

Usage : python verifier_calculs.py [pack.json]      (code de sortie 0 si tout passe)
        python verifier_calculs.py --fausser v1-01    (démontre la détection sur une question faussée)
"""
from __future__ import annotations

import copy
import json
import math
import re
import sys
from fractions import Fraction
from itertools import combinations
from pathlib import Path

import sympy as sp
from sympy.parsing.sympy_parser import (implicit_multiplication_application, parse_expr,
                                        standard_transformations)

ICI = Path(__file__).resolve().parent
x, y, t, V, r, h = sp.symbols("x y t V r h", real=True)
LOCAUX = {"x": x, "y": y, "t": t, "V": V, "r": r, "h": h, "pi": sp.pi, "exp": sp.exp, "sqrt": sp.sqrt,
          "Rational": sp.Rational, "oo": sp.oo}
TRANSFO = standard_transformations + (implicit_multiplication_application,)
R = sp.Rational

# --------------------------------------------------------------------------- lecture des options
UNITES = r"(cm³|cm²|m/s|km/h|min|€|cm|L|h)"


def nettoyer(texte: str) -> str:
    s = re.sub(r"<[^>]+>", "", texte).replace("$", "").replace("−", "-")
    s = re.sub(r"\\[,;!]", " ", s).replace(r"\ ", " ")
    s = s.replace("{,}", ".").replace(r"\dfrac", r"\frac")
    s = re.sub(r"(\d),(\d)", r"\1.\2", s)
    s = re.sub(r"(\d) (?=\d{3}\b)", r"\1", s)          # séparateur de milliers « 5 020 »
    return re.sub(r"\s+", " ", s).strip()


def vers_sympy(texte: str) -> sp.Expr:
    """Écriture affichée → expression sympy exacte."""
    s = nettoyer(texte)
    s = re.sub(r"^[a-zA-Z](\([a-z]\))?\s*=\s*", "", s)   # « f(x) = », « x = », « h = »
    s = re.sub(r"\s*" + UNITES + r"\s*$", "", s)
    s = s.replace("%", "/100").replace(r"\left", "").replace(r"\right", "")
    for _ in range(4):
        s = re.sub(r"\\sqrt\{([^{}]*)\}", r" sqrt(\1)", s)
        s = re.sub(r"(?<![A-Za-z\\])e\^\{([^{}]*)\}", r" exp(\1)", s)
        s = re.sub(r"\\frac\{([^{}]*)\}\{([^{}]*)\}", r"((\1)/(\2))", s)
    s = re.sub(r"(?<![A-Za-z\\])e\^(\w)", r" exp(\1)", s)
    s = s.replace(r"\times", "*").replace(r"\div", "/").replace(r"\cdot", "*").replace(r"\pi", " pi ")
    s = re.sub(r"\^\{([^{}]*)\}", r"**(\1)", s)
    s = re.sub(r"\^(\w)", r"**\1", s)
    s = re.sub(r"(\d+\.\d+)", r"Rational('\1')", s)
    if re.search(r"[\\{}]", s):
        raise ValueError(f"illisible : {texte!r} → {s!r}")
    return parse_expr(s, local_dict=dict(LOCAUX), transformations=TRANSFO)


def egal(a, b) -> bool:
    return sp.simplify(sp.nsimplify(a) - sp.nsimplify(b)) == 0


def nombres(texte: str) -> list[sp.Expr]:
    return [R(m) for m in re.findall(r"-?\d+(?:\.\d+)?", nettoyer(texte))]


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


# --- conditions sur x (inéquations, intervalles) : comparées à la vérité sur une grille de rationnels
GRILLE = [R(k, 4) for k in range(-80, 81)] + [R(-1000), R(1000)]


def condition(texte: str):
    s = nettoyer(texte).replace(r"+\infty", "oo").replace(r"-\infty", "-oo")
    s = s.replace(r"\geq", ">=").replace(r"\leq", "<=").replace(r"\in", "∈").replace(r"\cup", "∪")
    s = re.sub(r"^x\s*∈\s*", "", s)
    if s.startswith(("[", "]")):                      # réunion d'intervalles
        morceaux = []
        for it in s.split("∪"):
            m = re.match(r"\s*([\[\]])\s*(.+?)\s*;\s*(.+?)\s*([\[\]])\s*$", it)
            a, b = vers_sympy(m.group(2)), vers_sympy(m.group(3))
            morceaux.append((a, m.group(1) == "[", b, m.group(4) == "]"))

        def dans(v):
            return any((v > a or (fa and v == a)) and (v < b or (fb and v == b)) for a, fa, b, fb in morceaux)
        return dans
    alternatives = [p.strip() for p in s.split(" ou ")]
    tests = []
    for p in alternatives:
        bouts = re.split(r"(<=|>=|<|>)", p)
        termes, ops = bouts[0::2], bouts[1::2]
        tests.append((termes, ops))

    def vrai(v):
        for termes, ops in tests:
            vals = [v if tt.strip() == "x" else vers_sympy(tt) for tt in termes]
            if all(sp.sympify(f"({a}) {op} ({b})") for a, op, b in zip(vals, ops, vals[1:])):
                return True
        return False
    return vrai


def meme_ensemble(verite):
    return lambda o: all(bool(condition(o)(v)) == bool(verite(v)) for v in GRILLE)


# --- évolutions en pourcentage
def coefficient(texte: str, signe_defaut=1):
    s = nettoyer(texte)
    if "ne change pas" in s or s.startswith("0 %"):
        return R(1)
    p = R(re.search(r"(\d+(?:\.\d+)?)\s*%", s).group(1)) / 100
    if "baisse" in s or s.startswith("-"):
        return 1 - p
    if "augment" in s or s.startswith("+"):
        return 1 + p
    return 1 + signe_defaut * p


def comparaison(o):
    s = nettoyer(o)
    a, op, b = re.split(r"\s*([<>=])\s*", s)
    a, b = vers_sympy(a), vers_sympy(b)
    return {"<": a < b, ">": a > b, "=": sp.Eq(a, b)}[op] == True  # noqa: E712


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


def manuel(raison):
    return ("manuel", raison)


# --------------------------------------------------------------------------- outils de calcul
def mediane(serie):
    s, n = sorted(serie), len(serie)
    return R(s[n // 2]) if n % 2 else R(s[n // 2 - 1] + s[n // 2], 2)


def quartile1(serie):
    """Définition du lycée : plus petite valeur telle qu'au moins 25 % des valeurs lui sont ≤."""
    s = sorted(serie)
    return next(v for v in s if sum(1 for w in s if w <= v) >= R(len(s), 4))


def esperance(loi):
    return sum(R(v) * p for v, p in loi)


ELEVES = {("F", "D"): 60, ("F", "E"): 40, ("G", "D"): 75, ("G", "E"): 25}
CLUB = {("F", "C"): 20, ("F", "L"): 60, ("G", "C"): 30, ("G", "L"): 90}


def eff(tab, ligne=None, col=None):
    return sum(n for (a, b), n in tab.items() if (ligne in (None, a)) and (col in (None, b)))


def proba_club(o):
    """« P_F(C) = … », « P(F \\cap C) = … » lus dans l'option et recalculés sur le tableau du club."""
    s = nettoyer(o)
    gauche, droite = s.split("=")
    annonce = vers_sympy(droite)
    m = re.match(r"P_(\w)\((\w)\)", gauche.strip())
    if m:
        sachant, ev = m.groups()
        lignes = {"F", "G"}
        num = eff(CLUB, *((sachant, ev) if sachant in lignes else (ev, sachant)))
        den = eff(CLUB, ligne=sachant) if sachant in lignes else eff(CLUB, col=sachant)
        return egal(annonce, R(num, den))
    m = re.match(r"P\((\w) \\cap (\w)\)", gauche.strip())
    return egal(annonce, R(eff(CLUB, m.group(1), m.group(2)), eff(CLUB)))


F_F33 = -x ** 2 + 4


def affirmation_f33(o):
    s = nettoyer(o)
    if m := re.match(r"f\((.+)\) = (.+)$", s):
        return egal(F_F33.subs(x, vers_sympy(m.group(1))), vers_sympy(m.group(2)))
    if m := re.match(r"l'image de (.+) est (.+)$", s):
        return egal(F_F33.subs(x, vers_sympy(m.group(1))), vers_sympy(m.group(2)))
    if m := re.match(r"(.+) est un antécédent de (.+)$", s):
        return egal(F_F33.subs(x, vers_sympy(m.group(1))), vers_sympy(m.group(2)))
    if m := re.match(r"(.+) a deux antécédents$", s):
        return len(sp.solve(sp.Eq(F_F33, vers_sympy(m.group(1))), x)) == 2
    raise ValueError(o)


def affirmation_v33(o):
    s = nettoyer(o)
    if "multiplié par" in s:
        return egal(vers_sympy(s.split("par")[-1]), R(50, 40))
    if "revenir" in s:
        return egal(50 * coefficient(s.split(",")[-1]), 40)
    return egal(coefficient(s), R(50, 40))


def discriminant_d21(o):
    a, b, c = 2, -3, 5
    delta = b * b - 4 * a * c
    nb = 2 if delta > 0 else (1 if delta == 0 else 0)
    mots = {"aucune": 0, "une": 1, "deux": 2}
    annonce_nb = mots[nettoyer(o).split()[0].rstrip(",")]
    annonce_delta = vers_sympy(nettoyer(o).split("=")[-1])
    return annonce_nb == nb and egal(annonce_delta, delta)


def isoler(variable, egalite_resolue):
    """Option « h = … » : on remplace dans la relation de départ et on doit retrouver la variable."""
    return lambda o: egal(vers_sympy(o).subs(egalite_resolue), variable)


def droite(m, p):
    return expr(m * x + p)


def ordre_grandeur(v):
    return lambda o: abs(math.log10(float(vers_sympy(o))) - math.log10(v)) < 0.5


def tangente(f, a):
    return expr(sp.diff(f, x).subs(x, a) * (x - a) + f.subs(x, a))


# --------------------------------------------------------------------------- un test par question
TESTS = {
    # Niveau 0
    "v0-01": val(1 + R(5, 100)),
    "v0-02": val(1 - R(20, 100)),
    "v0-03": lambda o: egal(coefficient(o), R(13, 10)),
    "v0-04": val(R(15, 100) * 200),
    "n0-01": val(R(3, 8)),
    "n0-02": val(sp.Integer(2) ** 3 * sp.Integer(2) ** 4),
    "n0-03": val(R(4, 10)),
    "n0-04": val(R(15, 10) * 60),
    "l0-01": expr(2 * (x - 3)),
    "l0-02": expr(x ** 2 + 5 * x),
    "l0-03": ensemble(sp.solve((x - 2) * (x + 7), x)),
    "l0-04": pred(lambda v: 5 * v - 3 == 12),
    "f0-01": val((x ** 2 - 4 * x).subs(x, 3)),
    "f0-02": val(-2),
    "f0-03": lambda o: (lambda p: egal(3 * p[0] - 1, p[1]))(point(o)),
    "f0-04": val((4 * x - 7).subs(x, 0)),
    "s0-01": val(R(12 + 15 + 9 + 14, 4)),
    "s0-02": val(mediane([7, 2, 9, 4, 5])),
    "s0-03": val(R(12, 30)),
    "p0-01": val(1 - R(35, 100)),
    "p0-02": val(R(5, 3 + 5 + 2)),
    "p0-03": pred(lambda v: 0 <= v <= 1),
    "g0-01": val(sp.sqrt(5 ** 2 + 12 ** 2)),
    "u0-01": val(4 + 3 * 3),
    "u0-02": val(5 * 2 ** 3),
    "d0-01": val(3 ** 2 - 4 * 1 * (-4)),
    "r0-01": expr(sp.diff(x ** 3, x)),
    "r0-02": expr(sp.diff(5 * x - 2, x)),
    "x0-01": val(sp.exp(3) * sp.exp(4)),
    "t0-01": val(sp.cos(sp.pi)),
    # Niveau 1
    "v1-01": lambda o: egal(coefficient(o), R(92, 80)),
    "v1-02": val(R(50) / R(125, 100)),
    "v1-03": lambda o: egal(vers_sympy(nettoyer(o).split("par")[-1]), 1 - R(4, 100)),
    "v1-04": lambda o: egal(coefficient(o), R(11, 10) ** 2),
    "n1-01": comparaison,
    "n1-02": val(R(2, 3) + R(1, 6)),
    "n1-03": val(R(10) ** 5 * R(10) ** -2 / R(10) ** 4),
    "n1-04": val(R(125, 1000)),
    "l1-01": expr((x - 2) ** 2),
    "l1-02": expr(x ** 2 - 25),
    "l1-03": ensemble(sp.solve(x ** 2 - 49, x)),
    "l1-04": meme_ensemble(lambda v: 3 * v - 6 >= 0),
    "l1-05": isoler(h, {V: sp.pi * r ** 2 * h}),
    "f1-01": val(R(12 - 3, 4 - 1)),
    "f1-02": droite(2, -1),
    "f1-03": lambda o: nombres(o) == [4, 1],   # croissante puis décroissante : max = f(1) = 4 (> f(-3), f(5))
    "f1-04": meme_ensemble(lambda v: v ** 2 < 4),
    "s1-01": val(mediane([2, 4, 4, 5, 7, 8, 10, 12])),
    "s1-02": val(quartile1([2, 3, 5, 6, 8, 9, 11, 12, 15, 20])),
    "p1-01": val(R(eff(ELEVES, "F", "D"), eff(ELEVES))),
    "p1-02": val(R(4, 10) * R(5, 10)),
    "g1-01": val(R(4, 8)),                     # cos B = AB / BC
    "u1-01": val(sp.expand((7 - 2 * (x + 1)) - (7 - 2 * x))),
    "u1-02": val(3 * (3 * 2 - 1) - 1),
    "d1-01": expr(x ** 2 - 5 * x + 6),
    "d1-02": meme_ensemble(lambda v: (v - 1) * (v - 5) < 0),
    "r1-01": expr(sp.diff(1 / x, x)),
    "r1-02": lambda o: egal(sp.diff(vers_sympy(o), x), 2 * x),
    "k1-01": val(2 * 4 + 3 * (-1)),
    "a1-01": val(esperance([(-1, R(5, 10)), (2, R(3, 10)), (5, R(2, 10))])),
    # Niveau 2
    "v2-01": lambda o: egal(coefficient(o), R(8, 10) * R(12, 10)),
    "v2-02": lambda o: egal(coefficient(o), 1 / R(125, 100)),
    "v2-03": val(R(102, 100) ** 3),
    "n2-01": val(R(2, 3) / R(4, 9)),
    "n2-02": scientifique(3 * R(10) ** 4 * 5 * R(10) ** -7),
    "n2-03": ordre_grandeur(0.0198 * 5020),
    "n2-04": val(R(72 * 1000, 3600)),
    "l2-01": expr((2 * x - 1) * (x + 4)),
    "l2-02": expr(9 * x ** 2 - 12 * x + 4),
    "l2-04": expr(-(3 - x) - (2 * x + 1)),
    "l2-05": pred(lambda v: v != 0 and R(6) / v == 3),
    "f2-01": droite(R(-4 - 4, 3 - (-1)), 4 - R(-4 - 4, 3 - (-1)) * (-1)),
    "f2-02": lambda o: (lambda p: egal(p[0] ** 2 - 2 * p[0], p[1]))(point(o)),
    "f2-03": meme_ensemble(lambda v: 0 <= v <= 3 and 4 * v - 8 >= 0),   # affine : f(0) = -8, f(2) = 0, f(3) = 4
    "f2-04": ensemble(sp.solve(2 * x ** 2 - 3 - 5, x)),
    "s2-01": val(R(8 * 1 + 14 * 3 + 11 * 2, 1 + 3 + 2)),
    "s2-02": val(21 - 12),
    "s2-03": val(R(72, 360)),
    "p2-01": val(R(eff(ELEVES, "F", "D"), eff(ELEVES, ligne="F"))),
    "p2-02": val(R(3, 10) * R(6, 10) + R(7, 10) * R(2, 10)),
    "p2-03": val(R(12, 100) / R(4, 10)),
    "g2-01": val(R(1, 3) * sp.pi * 3 ** 2 * 4),
    "d2-01": discriminant_d21,
    "d2-02": pred(lambda v: v ** 2 - 7 * v + 10 == 0),
    "d2-03": expr(x ** 2 + 6 * x + 1),
    "r2-01": expr(sp.diff(3 * x ** 2 - 5 * x + 2, x)),
    "r2-02": tangente(x ** 2, 1),
    "x2-01": expr(sp.exp(2 * x) * sp.exp(-x)),
    "u2-01": val(sum(range(1, 21))),
    "a2-01": val(esperance([(8, R(1, 10)), (-2, R(9, 10))])),
    # Niveau 3
    "v3-01": lambda o: egal(R(8, 10) * coefficient(o), 1),
    "v3-02": val(R(60) / R(12, 10)),
    "v3-03": affirmation_v33,
    "n3-01": val(1 / (1 + R(1, 2))),
    "n3-02": val(R(2) ** 10 * R(4) ** -3),
    "n3-03": comparaison,
    "l3-01": expr((x + 1) * (2 * x - 3) - (x + 1) * (x + 5)),
    "l3-02": expr((x - 3) ** 2 - (x + 3) ** 2),
    "l3-03": isoler(x, {y: (2 * x + 1) / 3}),
    "l3-04": meme_ensemble(lambda v: (2 - v) * (v + 3) >= 0),
    "l3-05": ensemble(sp.solve(x ** 2 + 9, x)),          # solve sur les réels : liste vide
    "l3-06": meme_ensemble(lambda v: 2 * v - 5 < 7 * v + 10),
    "f3-01": val(5 - (-3) * 2),
    "f3-02": lambda o: (lambda p: egal(2 * p[0] + 1, p[1]) and egal(-p[0] + 7, p[1]))(point(o)),
    "f3-03": affirmation_f33,
    "s3-01": val(R(5 * 12 + 18, 6)),
    "s3-02": val(R(5 * 4 + 15 * 6, 4 + 6)),
    "p3-01": val(R(3, 10) * R(4, 10)),
    "p3-02": val(R(5, 10) * R(4, 10)),
    "p3-03": val(R(3, 10) * R(6, 10) / (R(3, 10) * R(6, 10) + R(7, 10) * R(2, 10))),
    "p3-04": proba_club,
    "d3-01": pred(lambda v: 2 * v ** 2 - 5 * v + 2 == 0 and v != 2),
    "d3-02": lambda o: point(o) == (lambda f: (lambda a: (a, f.subs(x, a)))(sp.solve(sp.diff(f, x), x)[0]))((x - 1) ** 2 + 3),
    "r3-01": expr(sp.diff((2 * x + 1) * (x - 3), x)),
    "r3-02": expr(sp.diff(sp.exp(-3 * t), t)),
    "r3-03": val(5 + (-1) * R(1, 10)),
    "x3-01": pred(lambda v: sp.exp(2 * v) == sp.exp(v + 3)),
    "t3-01": val(sp.cos(2 * sp.pi / 3)),
    "k3-01": val(2 * 3 * sp.cos(sp.pi / 3)),
    "a3-01": val(esperance([(100, R(3, 10)), (0, R(7, 10))]) - esperance([(10, R(3, 10)), (0, R(7, 10))]) ** 2),
}

# Écritures de même valeur voulues (la forme est ce qui est demandé).
VALEURS_EGALES_VOULUES = {"n2-02"}


# --------------------------------------------------------------------------- contrôle d'une question
def controler(q) -> str | None:
    """None si la question est juste ; sinon la raison de l'échec."""
    test = TESTS.get(q["id"])
    if test is None:
        return "aucun test écrit"
    if isinstance(test, tuple):
        return None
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
    if not q["multi"] and q["id"] not in VALEURS_EGALES_VOULUES:
        try:
            vals = [vers_sympy(o) for o in q["options"]]
        except Exception:
            vals = None
        if vals and all(not v.free_symbols for v in vals):
            for (i, a), (j, b) in combinations(enumerate(vals), 2):
                if egal(a, b):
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

    erreurs, manuels, ok = [], [], 0
    ids = {q["id"] for q in questions}
    for inutile in sorted(TESTS.keys() - ids):
        erreurs.append(f"{inutile} : test sans question")
    for q in questions:
        if isinstance(TESTS.get(q["id"]), tuple):
            manuels.append(f"{q['id']} : {TESTS[q['id']][1]}")
            continue
        raison = controler(q)
        if raison:
            erreurs.append(f"{q['id']} : {raison} — {q['enonce'][:90]}")
        else:
            ok += 1
    print(f"Questions vérifiées par calcul exact : {ok}/{len(questions)}")
    print(f"Questions sans calcul (à relire) : {len(manuels)}")
    for m in manuels:
        print("  - " + m)

    if not fausser and not erreurs:
        total = detectes = 0
        survivants = []
        for q in questions:
            if isinstance(TESTS.get(q["id"]), tuple):
                continue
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
