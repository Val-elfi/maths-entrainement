"""Vérifie chaque réponse du pack « Bac spé maths Tle » par calcul (exact quand c'est possible).

Même méthode que les packs « Automatismes de Première » et « Probas-stats pour l'info » : pour chaque question,
un test indépendant, écrit ici à partir de l'énoncé, est appliqué à CHAQUE option, lue telle qu'elle s'affiche
dans pack.json. L'ensemble des options qui passent le test doit être exactement l'ensemble des bonnes réponses :
- la bonne réponse est juste ;
- aucun distracteur n'est juste aussi ;
- pour un trèfle ☘, toutes les bonnes réponses et elles seules.
Outils : sympy (limites, dérivées, primitives, intégrales, solveset, rsolve, sympy.stats), fractions exactes,
énumération (itertools). Les affirmations générales (« toujours vraies ») sont testées sur une famille d'exemples
qui vérifient les hypothèses : une affirmation fausse doit échouer sur au moins un exemple.
Puis un test de mutation : chaque distracteur est déclaré « bonne réponse » à la place de la vraie ;
le vérificateur doit refuser chacun de ces mutants.

Usage : python verifier_calculs.py [pack.json]      (code de sortie 0 si tout passe)
        python verifier_calculs.py --fausser in1-01   (démontre la détection sur une question faussée)
"""
from __future__ import annotations

import copy
import json
import math
import re
import sys
from fractions import Fraction as Fr
from itertools import combinations, permutations, product
from pathlib import Path

import sympy as sp
import sympy.stats as st
from sympy.parsing.sympy_parser import (implicit_multiplication_application, parse_expr,
                                        standard_transformations)

ICI = Path(__file__).resolve().parent
R = sp.Rational
x, t, C = sp.symbols("x t C", real=True)
n = sp.symbols("n", integer=True, nonnegative=True)
X3 = sp.symbols("x y z", real=True)
LOCAUX = {"x": x, "t": t, "C": C, "n": n, "y": X3[1], "z": X3[2], "e": sp.E, "E": sp.E, "pi": sp.pi,
          "exp": sp.exp, "sqrt": sp.sqrt, "log": sp.log, "cos": sp.cos, "sin": sp.sin, "Rational": sp.Rational,
          "oo": sp.oo}
TRANSFO = standard_transformations + (implicit_multiplication_application,)


# --------------------------------------------------------------------------- lecture des options
def nettoyer(texte: str) -> str:
    s = re.sub(r"<[^>]+>", "", texte).replace("$", "").replace("−", "-").replace("\u00a0", " ")
    s = re.sub(r"\\[,;!]", " ", s).replace(r"\ ", " ")
    s = s.replace("{,}", ".").replace(r"\dfrac", r"\frac").replace(r"\left", "").replace(r"\right", "")
    s = re.sub(r"(\d),(\d)", r"\1.\2", s)
    s = re.sub(r"(\d) (?=\d{3}\b)", r"\1", s)          # séparateur de milliers « 10 000 »
    return re.sub(r"\s+", " ", s).strip()


def vers_sympy(texte: str) -> sp.Expr:
    """Écriture affichée (nombre, expression en x, n ou t) → expression sympy exacte."""
    s = nettoyer(texte)
    s = re.sub(r"^x \\mapsto ", "", s)
    s = re.sub(r", C \\in \\mathbb\{R\}$", "", s)
    s = re.sub(r"^[a-zA-Z] = ", "", s)                   # « x = 1 »
    s = s.replace(r"+\infty", "oo").replace(r"-\infty", "-oo").replace(r"\infty", "oo")
    for _ in range(4):
        s = re.sub(r"\\sqrt\{([^{}]*)\}", r" sqrt(\1)", s)
        s = re.sub(r"(?<![A-Za-z\\])e\^\{([^{}]*)\}", r" exp(\1)", s)
        s = re.sub(r"\\frac\{([^{}]*)\}\{([^{}]*)\}", r"((\1)/(\2))", s)
        s = re.sub(r"\\binom\{([^{}]*)\}\{([^{}]*)\}", r" binomial(\1, \2)", s)
    s = re.sub(r"(?<![A-Za-z\\])e\^(\w)", r" exp(\1)", s)
    for latex, nom in ((r"\ln", " log"), (r"\cos", " cos"), (r"\sin", " sin"), (r"\pi", " pi "),
                       (r"\times", "*"), (r"\cdot", "*")):
        s = s.replace(latex, nom)
    s = re.sub(r"\^\{([^{}]*)\}", r"**(\1)", s)
    s = re.sub(r"\^(\w)", r"**\1", s)
    s = re.sub(r"(\d+\.\d+)", r"Rational('\1')", s)
    if re.search(r"[\\{};]", s):
        raise ValueError(f"illisible : {texte!r} → {s!r}")
    loc = dict(LOCAUX)
    loc["binomial"] = sp.binomial
    return parse_expr(s, local_dict=loc, transformations=TRANSFO)


def egal(a, b) -> bool:
    a, b = sp.sympify(a), sp.sympify(b)
    if a.has(sp.oo, -sp.oo, sp.zoo) or b.has(sp.oo, -sp.oo, sp.zoo):
        return a == b
    return sp.simplify(a - b) == 0


def cle(texte: str) -> str:
    return re.sub(r"\s+", " ", texte.replace("\u00a0", " ").replace(r"\dfrac", r"\frac")).strip()


def uplet(texte: str):
    """« (2 ; -3 ; 5) » → tuple sympy ; None si ce n'est pas un triplet."""
    m = re.fullmatch(r"\((.+)\)", nettoyer(texte))
    if not m or ";" not in m.group(1):
        return None
    return tuple(vers_sympy(c) for c in m.group(1).split(";"))


def ensemble_intervalle(texte: str):
    """« [2 ; +\\infty[ », « ]\\frac{1}{2} ; 1] », « \\mathbb{R} » → ensemble sympy."""
    s = nettoyer(texte)
    if s == r"\mathbb{R}":
        return sp.S.Reals
    m = re.fullmatch(r"([\[\]])(.+?) ; (.+?)([\[\]])", s)
    a, b = vers_sympy(m.group(2)), vers_sympy(m.group(3))
    return sp.Interval(a, b, left_open=m.group(1) == "]", right_open=m.group(4) == "[")


def ensemble_valeurs(texte: str):
    """« \\{-1 ; 3\\} », « -\\frac{\\pi}{3} et \\frac{\\pi}{3} », « x = 0 et x = \\ln 2 », « en x = 0 seulement »,
    « nulle part » → FiniteSet."""
    s = nettoyer(texte)
    if s == "nulle part":
        return sp.FiniteSet()
    s = re.sub(r"^en ", "", s).replace(" seulement", "").replace(" et en ", " et ")
    m = re.fullmatch(r"\\\{(.+)\\\}", s)
    morceaux = m.group(1).split(";") if m else s.split(" et ")
    return sp.FiniteSet(*[vers_sympy(c.strip()) for c in morceaux])


# --------------------------------------------------------------------------- types de tests
def val(attendu):
    """Option numérique ou expression égale à la valeur attendue (un triplet ou un texte : faux)."""
    def test(o):
        if uplet(o) is not None:
            return False
        return egal(vers_sympy(o), attendu)
    return test


def val_ou_texte(attendu, existe=True):
    """Valeur d'une limite ; une option en mots (« pas de limite », « forme indéterminée », « on ne peut rien
    conclure ») est juste seulement si la limite n'existe pas (existe=False)."""
    def test(o):
        if re.search(r"[a-zé]{4,}", nettoyer(o).replace("infty", "")):
            return not existe
        return existe and egal(vers_sympy(o), attendu)
    return test


def approx(exact, d=None):
    """Option arrondie à d décimales (déduites de l'écriture) : écart ≤ une demi-unité du dernier rang."""
    def test(o):
        s = nettoyer(o)
        dd = d if d is not None else (len(s.split(".")[1]) if "." in s else 0)
        return abs(float(vers_sympy(o)) - float(exact)) <= 0.5 * 10 ** (-dd) + 1e-12
    return test


def derivee(f):
    return lambda o: egal(vers_sympy(o), sp.diff(f, x))


def primitive(f, cond=None):
    """Option F avec F' = f (et F(a) = b si cond = (a, b))."""
    def test(o):
        F = vers_sympy(o)
        ok = sp.simplify(sp.diff(F, x) - f) == 0
        return ok and (cond is None or egal(F.subs(x, cond[0]), cond[1]))
    return test


def edo_generale(second_membre, var=x):
    """Option « x ↦ … C … » = solution générale de y' = second_membre(y, var) : vérifie l'équation pour TOUT C
    (C symbolique) et dépend vraiment de C en 0 (la famille atteint toute condition initiale)."""
    def test(o):
        y = vers_sympy(o)
        if C not in y.free_symbols:
            return False
        ok = sp.simplify(sp.diff(y, var) - second_membre(y, var)) == 0
        return ok and sp.diff(y.subs(var, 0), C) != 0
    return test


def edo_cauchy(second_membre, y0, var=x):
    def test(o):
        y = vers_sympy(o)
        y = y.subs(t, var) if var == x else y
        return sp.simplify(sp.diff(y, var) - second_membre(y, var)) == 0 and egal(y.subs(var, 0), y0)
    return test


def lim(expr, var, point, sens="+-"):
    return sp.limit(expr, var, point, sens) if sens != "+-" else sp.limit(expr, var, point)


def affirm_sub(table: dict):
    """Chaque option doit contenir exactement une des clés (texte normalisé) ; sa valeur (booléen ou fonction
    sans argument) dit si l'affirmation est vraie."""
    t_ = {cle(k): v for k, v in table.items()}

    def test(o):
        c = cle(o)
        cles = [k for k in t_ if k == c] or [k for k in t_ if k in c]
        cles = [k for k in cles if not any(k != j and k in j for j in cles)]   # la clé la plus précise
        if len(cles) != 1:
            raise ValueError(f"option non reconnue ou ambiguë : {o!r} → {cles}")
        v = t_[cles[0]]
        return bool(v() if callable(v) else v)
    return test


def toujours(exemples, propriete):
    """Vrai si la propriété est vraie sur chaque exemple de la famille."""
    return lambda: all(propriete(e) for e in exemples)


def ensemble(attendu, lecteur):
    return lambda o: lecteur(o) == attendu


def triplet(attendu):
    def test(o):
        u = uplet(o)
        return u is not None and all(egal(a, b) for a, b in zip(u, attendu))
    return test


# --------------------------------------------------------------------------- outils
def suite_rec(u0, f, N):
    u = [u0]
    for _ in range(N):
        u.append(f(u[-1]))
    return u


def formule_suite(valeurs):
    """Option u_n = expression en n, comparée aux termes calculés."""
    def test(o):
        e = vers_sympy(o)
        return all(egal(e.subs(n, k), v) for k, v in enumerate(valeurs))
    return test


def nb_racines_reelles(p):
    return len(sp.real_roots(sp.Poly(p, x)))


def signe_change(f2, a):
    """f2 change de signe en a (tests de part et d'autre)."""
    h = R(1, 1000)
    return (f2.subs(x, a - h) * f2.subs(x, a + h)) < 0


def inflexions(f):
    f2 = sp.simplify(sp.diff(f, x, 2))
    zeros = sp.solveset(sp.numer(sp.together(f2)), x, sp.S.Reals)
    return sp.FiniteSet(*[a for a in zeros if signe_change(f2, a)])


def ensemble_ou_f2(f, signe):
    """Ensemble (réel) où f'' ≥ 0 (signe=+1) ou ≤ 0 (signe=-1)."""
    f2 = sp.diff(f, x, 2)
    return sp.solveset(signe * f2 >= 0, x, sp.S.Reals)


def convexite(f):
    """Option « f est convexe|concave sur I » → vrai si f'' ≥ 0 (resp. ≤ 0) sur I."""
    def test(o):
        s = nettoyer(o)
        m = re.fullmatch(r"f est (convexe|concave) sur (.+)", s)
        I = ensemble_intervalle(m.group(2))
        zone = ensemble_ou_f2(f, 1 if m.group(1) == "convexe" else -1)
        return I.is_subset(zone)
    return test


def inegalite_partout(domaine):
    """Option « A ≥ B » ou « A ≤ B » en x : vraie pour tout x du domaine (grille fine + valeurs exactes)."""
    def test(o):
        s = nettoyer(o)
        m = re.fullmatch(r"(.+?) \\(geq|leq) (.+)", s)
        a, b = vers_sympy(m.group(1)), vers_sympy(m.group(3))
        d = a - b if m.group(2) == "geq" else b - a
        f = sp.lambdify(x, d, "math")
        lo, hi = domaine
        pts = [lo + (hi - lo) * k / 20000 for k in range(1, 20000)] + [1.0, 0.0, 2.0, 0.5]
        pts = [p for p in pts if lo < p < hi]
        return all(f(p) >= -1e-12 for p in pts)
    return test


def plan_par(nv, A):
    """Équations de plan : option « ax + by + cz + d = 0 » égale (à un facteur près) au plan de normale nv passant par A."""
    def test(o):
        s = nettoyer(o)
        g, d = s.split("=")
        e = vers_sympy(g) - vers_sympy(d)
        coeffs = [sp.diff(e, v) for v in X3]
        k = None
        for c, w in zip(coeffs, nv):
            if w != 0:
                k = c / w
                break
        if k == 0 or any(not egal(c, k * w) for c, w in zip(coeffs, nv)):
            return False
        return egal(e.subs(dict(zip(X3, A))), 0)
    return test


def representation(texte: str):
    """« x = 2 + t ; y = -3t ; z = -1 + 2t » → (point en t = 0, vecteur directeur)."""
    s = nettoyer(texte)
    parts = dict(re.findall(r"([xyz]) = ([^;]+)", s))
    exprs = [vers_sympy(parts[v].strip()) for v in "xyz"]
    return [e.subs(t, 0) for e in exprs], [sp.diff(e, t) for e in exprs]


def colineaires(u, v):
    return all(sp.simplify(c) == 0 for c in sp.Matrix(u).cross(sp.Matrix(v)))


def meme_droite(A, u):
    def test(o):
        P, w = representation(o)
        if all(c == 0 for c in w) or not colineaires(w, u):
            return False
        return colineaires([p - a for p, a in zip(P, A)], u)
    return test


def position_droites(A, u, B, v):
    if colineaires(u, v):
        return "confondues" if colineaires([b - a for a, b in zip(A, B)], u) else "parallèles"
    s_, t_ = sp.symbols("s_ t_")
    sol = sp.solve([A[i] + t_ * u[i] - B[i] - s_ * v[i] for i in range(3)], [s_, t_], dict=True)
    return "sécantes" if sol else "non coplanaires"


def projete_plan(M, nv, d):
    k = sp.symbols("k_")
    H = [M[i] + k * nv[i] for i in range(3)]
    ks = sp.solve(sum(nv[i] * H[i] for i in range(3)) + d, k)[0]
    return tuple(sp.simplify(h.subs(k, ks)) for h in H)


def aire_entre(f, g, a, b):
    """Aire entre deux courbes qui ne se croisent pas sur [a ; b] (vérifié) : intégrale de |f - g|."""
    haut = sp.solveset(f - g < 0, x, sp.Interval(a, b)) == sp.S.EmptySet
    bas = sp.solveset(f - g > 0, x, sp.Interval(a, b)) == sp.S.EmptySet
    assert haut or bas
    return sp.integrate(f - g if haut else g - f, (x, a, b))


def pmf_binom(N, p):
    return [math.comb(N, k) * p ** k * (1 - p) ** (N - k) for k in range(N + 1)]


# --------------------------------------------------------------------------- données de questions
# co0-01 : fonctions continues sur [0 ; 2] avec f(0) = -1 et f(2) = 3
def lineaire_par_morceaux(points):
    def f(v):
        for (a, fa), (b, fb) in zip(points, points[1:]):
            if a <= v <= b:
                return fa + (fb - fa) * (v - a) / (b - a)
        raise ValueError
    return f


CO0 = [lambda v: 2 * v - 1, lambda v: v * v - 1,
       lineaire_par_morceaux([(Fr(0), Fr(-1)), (Fr(1, 2), Fr(1)), (Fr(1), Fr(-1)), (Fr(2), Fr(3))])]
GRILLE02 = [Fr(k, 200) for k in range(401)]


def nb_zeros(f, grille):
    """Nombre de zéros d'une fonction continue (changements de signe ou zéros exacts sur une grille fine)."""
    vals = [f(v) for v in grille]
    z = sum(1 for v in vals if v == 0)
    z += sum(1 for a, b in zip(vals, vals[1:]) if a * b < 0)
    return z


# su1-03 : suites croissantes majorées par 5
SU13 = [4 - R(1) / (n + 1), 5 - R(1) / (n + 1), 0 - R(3) / (n + 1), 5 - R(1, 2) ** n, 5 - R(10) / (n + 1)]
for _u in SU13:
    assert all(_u.subs(n, k) <= _u.subs(n, k + 1) <= 5 for k in range(30))

# de1-03 : fonctions convexes de tangente y = 2x + 1 en 0
DE13 = [sp.exp(2 * x), 1 + 2 * x + x ** 2, 1 + 2 * x + x ** 4]
for _f in DE13:
    assert _f.subs(x, 0) == 1 and sp.diff(_f, x).subs(x, 0) == 2
    assert sp.solveset(sp.diff(_f, x, 2) < 0, x, sp.S.Reals) == sp.S.EmptySet
GRILLE = [k / 100 for k in range(-500, 501)]

# ln0-01 : couples (a, b) strictement positifs
COUPLES = [(R(1), R(1)), (sp.E, sp.E), (R(2), R(3)), (R(1, 2), R(5)), (R(7), R(7, 3))]

# in3-03 : fonctions continues sur [0 ; 2] avec 1 ≤ f ≤ 3
IN33 = [sp.Integer(1), sp.Integer(3), 2 + sp.sin(5 * x), 1 + x]
for _f in IN33:
    assert all(1 <= _f.subs(x, R(k, 50)).evalf() <= 3 for k in range(101))
INT_IN33 = [sp.integrate(_f, (x, 0, 2)) for _f in IN33]

# co3-01 : fonctions strictement croissantes, g(0) = -2, g(4) = 6
CO31 = [lambda v: 2 * v - 2, lambda v: v * v / 2 - 2,
        lambda v: -2 + 8 * (math.exp(float(v)) - 1) / (math.exp(4) - 1)]
GRILLE04 = [Fr(k, 100) for k in range(401)]


def nb_sol_co31(g):
    return nb_zeros(lambda v: g(v) - 7, GRILLE04)


# bi3-03 : lois binomiales B(N ; p)
BI33 = [(N, p) for N in range(2, 9) for p in (Fr(1, 10), Fr(1, 3), Fr(1, 2), Fr(7, 10))]


def bi33_nmoinsx(N, p):
    a, b = pmf_binom(N, p), pmf_binom(N, 1 - p)
    return all(a[N - k] == b[k] for k in range(N + 1))


# lg3-01 : X = 3 ± √2 (espérance 3, variance 2) ; M_n via le nombre B ~ B(n ; 1/2) de « + »
def moyenne_lg31(N):
    B = st.Binomial(f"B{N}", N, R(1, 2))
    return 3 + sp.sqrt(2) * (2 * B - N) / N


# --------------------------------------------------------------------------- les tests, question par question
f_li03 = 3 + 1 / (x - 2)


def asymptote(f):
    def verif(o):
        s = nettoyer(o)
        m = re.search(r"([xy]) = (.+)$", s)
        a = vers_sympy(m.group(2))
        if m.group(1) == "x":
            return any(sp.limit(f, x, a, d) in (sp.oo, -sp.oo) for d in "+-")
        return sp.limit(f, x, sp.oo) == a or sp.limit(f, x, -sp.oo) == a
    return verif


def gendarmes(bas, haut):
    """Limite commune des deux bornes (théorème des gendarmes), sinon None."""
    lb, lh = sp.limit(bas, n, sp.oo), sp.limit(haut, n, sp.oo)
    assert all(bas.subs(n, k) <= haut.subs(n, k) for k in range(50))
    return lb if lb == lh else None


def u_heron(N):
    return suite_rec(Fr(1), lambda u: (u + 4 / u) / 2, N)


def point_fixe_positif(eq, approx_):
    """Solution > 0 de eq(ℓ) = 0, cohérente avec un terme lointain de la suite (approx_)."""
    l_ = sp.symbols("l_", positive=True)
    sols = [s for s in sp.solve(eq(l_), l_)]
    sol = [s for s in sols if abs(float(s) - float(approx_)) < 1e-6]
    assert len(sol) == 1, (sols, approx_)
    return sol[0]


L_HERON = point_fixe_positif(lambda l_: l_ - (l_ + 4 / l_) / 2, u_heron(12)[-1])
L_SU31 = point_fixe_positif(lambda l_: l_ - sp.sqrt(2 + l_), suite_rec(1.0, lambda u: math.sqrt(2 + u), 80)[-1])

u_su22 = sp.Function("u")
SU22 = sp.rsolve(u_su22(n + 1) - u_su22(n) / 2 - 3, u_su22(n), {u_su22(0): 0})
SU33 = sp.rsolve(u_su22(n + 1) - u_su22(n) / 2 - 1, u_su22(n), {u_su22(0): 5})


def seuil(cond, debut=0):
    k = debut
    while not cond(k):
        k += 1
    return k


def mini_n(cond):
    """Option = plus petit entier vérifiant cond."""
    return val(seuil(cond))


def bi21(o):
    m = re.fullmatch(r"n = (\d+) et p = (.+)", nettoyer(o))
    N, p = int(m.group(1)), vers_sympy(m.group(2))
    return N * p == 6 and N * p * (1 - p) == R(42, 10)


def lg21(nn):
    return R(1) / (nn * R(1, 100)) <= R(5, 100)


def in22(o):
    s = nettoyer(o)
    I = sp.log(2) - R(1, 2)
    assert egal(sp.integrate(x ** 2 / (1 + x), (x, 0, 1)), I)
    morceaux = re.split(r" \\leq ", s)
    vals = [I if m_ == "I" else vers_sympy(m_) for m_ in morceaux]
    return all(float(a) <= float(b) for a, b in zip(vals, vals[1:]))


def li32(o):
    s = nettoyer(o)
    bas, haut = (x - 1) / x, (x + 1) / x
    lb, lh = sp.limit(bas, x, sp.oo), sp.limit(haut, x, sp.oo)
    if "conclure" in s:
        return lb != lh                    # on ne conclut pas seulement si les bornes ont des limites différentes
    v = vers_sympy(s.split("=")[-1].strip())
    return lb == lh and egal(v, lb)


def ve12(o):
    u, v, w = sp.Matrix([1, 0, 1]), sp.Matrix([0, 1, 1]), sp.Matrix([1, 1, 2])
    base = sp.Matrix.hstack(u, v, w).det() != 0
    s = cle(o)
    if s.startswith("non, car $\\vec{w} = \\vec{u} + \\vec{v}$"):
        return (not base) and w == u + v
    if "colinéaires" in s and s.startswith("non"):
        return (not base) and colineaires(list(u), list(v))
    if s.startswith("oui, car aucun des trois n'est colinéaire"):
        return base
    if s.startswith("oui, car aucun des trois n'est nul"):
        return base
    raise ValueError(o)


def ve21(o):
    return nettoyer(o) == position_droites([1, 0, 0], [1, 1, 0], [0, 0, 2], [0, 1, 1])


def re32(o):
    nv, d = (1, 1, -1), -1
    plan = lambda P: sum(a * b for a, b in zip(nv, P)) + d
    s = cle(o)
    if "appartient" in s:
        P = uplet(re.search(r"\$(\(.+?\))\$", s).group(1))
        return plan(P) == 0
    if "normal" in s:
        return colineaires(list(uplet(re.search(r"\$(\(.+?\))\$", s).group(1))), list(nv))
    if "contenue" in s:
        P, w = representation(s.split("droite ")[1].split(" (")[0])
        expr = plan([P[i] + t * w[i] for i in range(3)])
        return sp.expand(expr) == 0
    if "sécant" in s:
        e = vers_sympy(re.search(r"\$(.+) = 0\$", s).group(1))
        n2 = [sp.diff(e, v) for v in X3]
        return not colineaires(n2, list(nv))
    raise ValueError(o)


def de13_aff():
    return {
        r"$f(x) \geq 2x + 1$": toujours(DE13, lambda f: all(f.subs(x, g) - 2 * g - 1 >= 0 for g in GRILLE[::10])),
        r"$f'(0) = 2$": toujours(DE13, lambda f: sp.diff(f, x).subs(x, 0) == 2),
        r"$f(0) = 1$": toujours(DE13, lambda f: f.subs(x, 0) == 1),
        r"$f'$ est décroissante": toujours(DE13, lambda f: sp.solveset(sp.diff(f, x, 2) > 0, x, sp.S.Reals) == sp.S.EmptySet),
        r"$f(x) \leq 2x + 1$": toujours(DE13, lambda f: all(f.subs(x, g) - 2 * g - 1 <= 0 for g in GRILLE[::10])),
    }


def ln01_aff():
    def tous(rel):
        return toujours(COUPLES, lambda ab: egal(*rel(*ab)))
    return {
        r"$\ln(ab) = \ln a + \ln b$": tous(lambda a, b: (sp.log(a * b), sp.log(a) + sp.log(b))),
        r"$\ln\left(\frac{a}{b}\right) = \ln a - \ln b$": tous(lambda a, b: (sp.log(a / b), sp.log(a) - sp.log(b))),
        r"$\ln\sqrt{a} = \frac{1}{2}\ln a$": tous(lambda a, b: (sp.log(sp.sqrt(a)), sp.log(a) / 2)),
        r"$\ln(a + b) = \ln a \times \ln b$": tous(lambda a, b: (sp.log(a + b), sp.log(a) * sp.log(b))),
        r"$\ln\left(\frac{a}{b}\right) = \frac{\ln a}{\ln b}$": lambda: all(
            sp.log(b) != 0 and egal(sp.log(a / b), sp.log(a) / sp.log(b)) for a, b in COUPLES),
    }


def su13_aff():
    L = [sp.limit(u, n, sp.oo) for u in SU13]
    return {
        r"$(u_n)$ converge": lambda: all(l_.is_finite for l_ in L),
        r"$\ell \leq 5$": lambda: all(l_ <= 5 for l_ in L),
        r"$u_n \leq \ell$ pour tout $n$": lambda: all(u.subs(n, k) <= l_ for u, l_ in zip(SU13, L) for k in range(60)),
        r"$(u_n)$ converge vers 5": lambda: all(l_ == 5 for l_ in L),
        r"tend vers $+\infty$": lambda: all(l_ == sp.oo for l_ in L),
    }


def dn12_aff():
    cas = [(N, k) for N in range(1, 10) for k in range(N)]
    return {
        r"\binom{n}{n - k}": lambda: all(math.comb(N, k) == math.comb(N, N - k) for N, k in cas),
        r"\binom{n + 1}{k + 1}": lambda: all(math.comb(N, k) + math.comb(N, k + 1) == math.comb(N + 1, k + 1) for N, k in cas),
        r"= 2^n": lambda: all(sum(math.comb(N, j) for j in range(N + 1)) == len(list(product((0, 1), repeat=N))) == 2 ** N for N, _ in cas),
        r"\binom{n}{2} = n(n - 1)": lambda: all(math.comb(N, 2) == N * (N - 1) for N, _ in cas if N >= 2),
        r"= n!": lambda: all(sum(math.comb(N, j) for j in range(N + 1)) == math.factorial(N) for N, _ in cas),
    }


def su33_aff():
    u = SU33
    return {
        r"décroissante": lambda: all(u.subs(n, k + 1) < u.subs(n, k) for k in range(60)) and sp.simplify(u.subs(n, n + 1) - u).is_negative,
        r"$u_n \geq 2$": lambda: all(u.subs(n, k) >= 2 for k in range(60)) and sp.limit(u, n, sp.oo) == 2,
        r"converge vers 2": lambda: sp.limit(u, n, sp.oo) == 2,
        r"converge vers 0": lambda: sp.limit(u, n, sp.oo) == 0,
        r"5 \times 0{,}5^n + 1": lambda: all(u.subs(n, k) == 5 * R(1, 2) ** k + 1 for k in range(6)),
    }


def in33_aff():
    return {
        r"$2 \leq": lambda: all(2 <= I.evalf() <= 6 for I in INT_IN33),
        r"valeur moyenne": lambda: all(1 <= (I / 2).evalf() <= 3 for I in INT_IN33),
        r"\geq 0$": lambda: all(I.evalf() >= 0 for I in INT_IN33),
        r"= 4$": lambda: all(egal(I, 4) for I in INT_IN33),
        r"$1 \leq": lambda: all(1 <= I.evalf() <= 3 for I in INT_IN33),
    }


def bi33_aff():
    return {
        r"P(X = n) = p^n": lambda: all(pmf_binom(N, p)[N] == p ** N for N, p in BI33),
        r"V(X) \leq \frac{n}{4}": lambda: all(N * p * (1 - p) <= Fr(N, 4) for N, p in BI33),
        r"$n - X$ suit": lambda: all(bi33_nmoinsx(N, p) for N, p in BI33),
        r"P(X \leq 1)": lambda: all(sum(pmf_binom(N, p)[:2]) == (1 - p) ** N + p * (1 - p) ** (N - 1) for N, p in BI33),
        r"E(X^2)": lambda: all(sum(k * k * q for k, q in enumerate(pmf_binom(N, p))) == (N * p) ** 2 for N, p in BI33),
    }


def lg31_aff():
    Ms = {N: moyenne_lg31(N) for N in range(1, 6)}
    d_ = sp.symbols("d_", positive=True)
    return {
        r"$E(M_n) = 3$": lambda: all(egal(st.E(M), 3) for M in Ms.values()),
        r"V(M_n) = \frac{2}{n}": lambda: all(egal(st.variance(M), R(2, N)) for N, M in Ms.items()),
        r"\to 0$ quand": lambda: sp.limit(2 / (n * d_ ** 2), n, sp.oo) == 0
        and all(st.P(abs(M - 3) >= 1).evalf() <= (2 / (N * 1)) + 1e-12 for N, M in Ms.items()),
        r"$V(M_n) = 2$": lambda: all(egal(st.variance(M), 2) for M in Ms.values()),
        r"$M_n = 3$ dès que": lambda: st.P(sp.Eq(moyenne_lg31(101), 3)) == 1,
    }


def re11(o):
    return meme_droite([2, 0, -1], [1, -3, 2])(o)


def tr11(o):
    return ensemble_valeurs(o) == sp.solveset(sp.cos(x) - R(1, 2), x, sp.Interval(-sp.pi, sp.pi))


# so : variables concrètes
XA = st.FiniteRV("XA", {3: R(1, 2), 5: R(1, 2)})            # E = 4
YA = st.FiniteRV("YA", {-2: R(1, 2), 0: R(1, 2)})           # E = -1
XV = sp.sqrt(2) * st.FiniteRV("XV", {-1: R(1, 2), 1: R(1, 2)})   # V = 2
YV = sp.sqrt(3) * st.FiniteRV("YV", {-1: R(1, 2), 1: R(1, 2)})   # V = 3
DE1, DE2 = st.Die("D1", 6), st.Die("D2", 6)
B25 = st.Binomial("B25", 25, R(1, 2))                        # X = ±10 : S = 10(2B - 25)
B36 = st.Binomial("B36", 36, R(1, 2))                        # X ∈ {-1 ; 5} : S = -36 + 6B
X1 = st.FiniteRV("X1", {-1: R(1, 2), 1: R(1, 2)})            # V = 1
Y4 = 2 * st.FiniteRV("Y4", {-1: R(1, 2), 1: R(1, 2)})        # V = 4
assert egal(st.variance(DE1), R(35, 12))
assert egal(st.E(-1 + 6 * st.FiniteRV("T", {0: R(1, 2), 1: R(1, 2)})), 2)

Xb10 = st.Binomial("Xb10", 10, R(1, 10))
Xb52 = st.Binomial("Xb52", 52, R(9, 10))
Xb100 = st.Binomial("Xb100", 100, R(1, 2))
Xb10b = st.Binomial("Xb10b", 10, R(35, 100))

TESTS = {
    # ---- niveau 0
    "su0-01": val(sp.limit(5 * R(4, 5) ** n, n, sp.oo)),
    "su0-02": val(sp.limit(R(102, 100) ** n, n, sp.oo)),
    "su0-03": val(sp.limit((3 * n + 1) / (n + 2), n, sp.oo)),
    "li0-01": val(sp.limit((2 * x ** 2 - x) / (x ** 2 + 3), x, sp.oo)),
    "li0-02": val_ou_texte(sp.limit(x ** 3 - 5 * x ** 2, x, -sp.oo)),
    "li0-03": asymptote(f_li03),
    "co0-01": affirm_sub({
        "au moins une solution": toujours(CO0, lambda f: nb_zeros(f, GRILLE02) >= 1),
        "exactement une solution": toujours(CO0, lambda f: nb_zeros(f, GRILLE02) == 1),
        "$f(1) = 1$": toujours(CO0, lambda f: f(Fr(1)) == 1),
        "croissante": toujours(CO0, lambda f: all(f(a) <= f(b) for a, b in zip(GRILLE02, GRILLE02[1:]))),
    }),
    "de0-01": derivee(sp.exp(3 * x + 1)),
    "de0-02": derivee((2 * x - 1) ** 5),
    "de0-03": ensemble(sp.solveset(x - 2 >= 0, x, sp.S.Reals), ensemble_intervalle),   # f''(x) = x - 2 ≥ 0
    "ln0-01": affirm_sub(ln01_aff()),
    "ln0-02": val(list(sp.solveset(sp.log(x) - 2, x, sp.Interval.open(0, sp.oo)))[0]),
    "ln0-03": derivee(sp.log(3 * x + 1)),
    "tr0-01": derivee(sp.cos(2 * x)),
    "pr0-01": primitive(3 * x ** 2 + 2 * x),
    "pr0-02": edo_generale(lambda y, v: 3 * y),
    "pr0-03": primitive(sp.exp(2 * x)),
    "in0-01": val(sp.integrate(3 * x ** 2 + 1, (x, 0, 2))),
    "in0-02": val(sp.integrate(x ** 2, (x, 0, 3)) / 3),
    "dn0-01": val(sum(1 for _ in product(range(10), repeat=4))),
    "dn0-02": val(sum(1 for _ in combinations(range(7), 2))),
    "dn0-03": val(sum(1 for k in range(6) for _ in combinations(range(5), k))),
    "bi0-01": val(st.E(st.Binomial("Xb20", 20, R(15, 100)))),
    "bi0-02": val(st.P(sp.Eq(st.Binomial("Xb5", 5, R(1, 5)), 0))),
    "so0-01": val(st.E(2 * XA + 3 * YA)),
    "so0-02": val(st.variance(XV - YV)),
    "lg0-01": val(R(25) / 10 ** 2),
    "ve0-01": triplet((3 - 1, -1 - 2, 4 - (-1))),
    "or0-01": val(sp.Matrix([1, -2, 3]).dot(sp.Matrix([4, 1, -1]))),
    "re0-01": plan_par((2, 1, -3), (1, -1, 2)),
    # ---- niveau 1
    "su1-01": formule_suite(suite_rec(0, lambda u: 2 * u + 1, 15)),
    "su1-02": val_ou_texte(gendarmes(-1 / (n + 1), 1 / (n + 1))),     # -1/(n+1) ≤ u_n ≤ 1/(n+1)
    "su1-03": affirm_sub(su13_aff()),
    "li1-01": val_ou_texte(sp.limit(x * sp.exp(-x), x, sp.oo)),
    "li1-02": val(sp.limit((x + 1) / (1 - x), x, 1, "+")),
    "co1-01": val(nb_racines_reelles(x ** 3 + x - 1)),
    "co1-02": lambda o: ensemble_intervalle(o).contains(sp.real_roots(sp.Poly(x ** 3 + x - 1, x))[0]) == sp.true,
    "de1-01": derivee(sp.sqrt(x ** 2 + 1)),
    "de1-02": lambda o: sp.FiniteSet(vers_sympy(o)) == inflexions(x ** 3 - 3 * x ** 2 + 1),
    "de1-03": affirm_sub(de13_aff()),
    "ln1-01": ensemble(sp.solveset(sp.log(2 * x - 1) <= 0, x, sp.Interval.open(R(1, 2), sp.oo)), ensemble_intervalle),
    "ln1-02": val(sp.log(sp.E ** 3) + sp.log(1 / sp.E)),
    "ln1-03": val(sp.limit(x * sp.log(x), x, 0, "+")),
    "tr1-01": tr11,
    "pr1-01": edo_generale(lambda y, v: -2 * y + 6),
    "pr1-02": primitive(2 * x / (x ** 2 + 1)),
    "in1-01": val(sp.integrate(x * sp.exp(x), (x, 0, 1))),
    "in1-02": val(sp.integrate(sp.Piecewise((2, x <= 1), (R(3, 2), True)), (x, 1, 3))),
    "in1-03": val(aire_entre(x, x ** 2, 0, 1)),
    "dn1-01": val(len(set(permutations("PAPAYE")))),
    "dn1-02": affirm_sub(dn12_aff()),
    "bi1-01": val(st.P(Xb10 >= 1)),
    "bi1-02": val(Fr(sum(1 for w in product("PF", repeat=4) if w.count("P") == 2), 2 ** 4)),
    "so1-01": val(st.variance(DE1 + DE2)),
    "so1-02": val(sp.sqrt(st.variance(10 * (2 * B25 - 25) / 25))),
    "lg1-01": val(R(4) / (100 * R(1, 4))),
    "ve1-01": val(sp.solve(sp.Matrix([2, -4, 6]).cross(sp.Matrix([-1, sp.Symbol("a"), -3]))[0], sp.Symbol("a"))[0]),
    "ve1-02": ve12,
    "or1-01": val(sp.Matrix([2, -1, 2]).norm()),
    "re1-01": re11,
    # ---- niveau 2
    "su2-01": mini_n(lambda k: 1000 * Fr(9, 10) ** k < 1),
    "su2-02": val(sp.limit(SU22, n, sp.oo)),
    "su2-03": lambda o: egal(vers_sympy(o), (n + 1) / (n + 2) - n / (n + 1)),
    "li2-01": val(sp.limit(sp.sqrt(x ** 2 + x) - x, x, sp.oo)),
    "li2-02": val(sp.limit((3 * sp.exp(x) + x) / (sp.exp(x) + 2), x, sp.oo)),
    "co2-01": val(L_HERON),
    "co2-02": val(nb_racines_reelles(x ** 3 - 3 * x + 1)),
    "de2-01": val(sp.maximum(x * sp.exp(-x), x, sp.S.Reals)),
    "de2-02": convexite(x ** 4 - 6 * x ** 2),
    "de2-03": inegalite_partout((-10.0, 10.0)),
    "ln2-01": ensemble(sp.solveset(sp.exp(2 * x) - 3 * sp.exp(x) + 2, x, sp.S.Reals), ensemble_valeurs),
    "ln2-02": ensemble(sp.solveset(sp.log(x) + sp.log(x - 2) - sp.log(3), x, sp.Interval.open(2, sp.oo)), ensemble_valeurs),
    "ln2-03": val(sp.maximum(sp.log(x) / x, x, sp.Interval.open(0, sp.oo))),
    "tr2-01": val(sp.integrate(sp.sin(x), (x, 0, sp.pi))),
    "pr2-01": edo_cauchy(lambda y, v: R(1, 2) * y - 2, 1),
    "pr2-02": primitive(1 / x, cond=(1, 2)),
    "pr2-03": edo_cauchy(lambda y, v: -R(1, 10) * (y - 20), 80),
    "in2-01": val(sp.integrate(sp.log(x), (x, 1, sp.E))),
    "in2-02": in22,
    "dn2-01": val(sum(1 for g in combinations(range(11), 4) if sum(1 for e in g if e < 6) == 2)),   # 0..5 = filles
    "dn2-02": val(sum(1 for m in combinations(range(10), 3) if any(c < 4 for c in m))),
    "bi2-01": bi21,
    "bi2-02": mini_n(lambda k: 1 - Fr(9, 10) ** k >= Fr(99, 100)),
    "so2-01": val_ou_texte(sp.Rational(sum(sum(p) for p in permutations(range(1, 11), 3)),
                                       sum(1 for _ in permutations(range(1, 11), 3)))),
    "lg2-01": mini_n(lambda k: k > 0 and lg21(k)),
    "lg2-02": val((R(1, 1000) * R(1, 6) * R(5, 6)) / R(5, 100) ** 2),
    "ve2-01": ve21,
    "or2-01": val(sp.acos(sp.Matrix([1, 1, 0]).dot(sp.Matrix([1, 0, 1])) / (sp.sqrt(2) * sp.sqrt(2)))),
    "or2-02": lambda o: (lambda w: w is not None and sp.Matrix(w).dot(sp.Matrix([-1, 2, 0])) == 0
                         and sp.Matrix(w).dot(sp.Matrix([-1, 0, 3])) == 0)(uplet(o)),
    "re2-01": triplet((lambda ts: (1 + ts, 2 - ts, 3 * ts))(sp.solve((1 + t) + (2 - t) + 3 * t - 9, t)[0])),
    # ---- niveau 3
    "su3-01": val(L_SU31),
    "su3-02": val(sp.limit(n ** 10 / R(11, 10) ** n, n, sp.oo)),
    "su3-03": affirm_sub(su33_aff()),
    "li3-01": val(sp.limit((sp.exp(x) - 1) / x, x, 0)),
    "li3-02": li32,
    "co3-01": lambda o: (lambda nbs: (len(set(nbs)) > 1) if "savoir" in o else (len(set(nbs)) == 1 and egal(vers_sympy(o), nbs[0])))(
        [nb_sol_co31(g) for g in CO31]),
    "de3-01": ensemble(inflexions(sp.log(x ** 2 + 1)), ensemble_valeurs),
    "de3-02": lambda o: egal(vers_sympy(o), sp.diff(sp.exp(-x ** 2), x, 2)),
    "ln3-01": val(sp.limit(sp.log(x) ** 2 / x, x, sp.oo)),
    "ln3-02": inegalite_partout((0.0, 50.0)),
    "tr3-01": val(sp.maximum(x + 2 * sp.cos(x), x, sp.Interval(0, sp.pi))),
    "pr3-01": edo_generale(lambda y, v: 2 * y - 4 * v),
    "pr3-02": primitive(x * sp.exp(x ** 2)),
    "in3-01": lambda o: all(egal(vers_sympy(o).subs(n, k),
                                 sp.integrate(x ** k / (1 + x), (x, 0, 1)) + sp.integrate(x ** (k + 1) / (1 + x), (x, 0, 1)))
                            for k in range(6)),
    "in3-02": val(sp.integrate(x * sp.sin(x), (x, 0, sp.pi))),
    "in3-03": affirm_sub(in33_aff()),
    "dn3-01": val(sum(1 for w in product("DH", repeat=7) if w.count("D") == 4)),
    "dn3-02": val(sum(1 for p in combinations(range(1, 11), 4) if 1 in p)),
    "bi3-01": approx(st.P(sp.Eq(Xb100, 50))),
    "bi3-02": lambda o: (lambda v: v.is_integer and v == max(range(11), key=lambda k: st.density(Xb10b)(k)))(vers_sympy(o)),
    "bi3-03": affirm_sub(bi33_aff()),
    "bi3-04": approx(st.P(Xb52 >= 51)),
    "so3-01": val(sp.sqrt(st.variance(-36 + 6 * B36))),
    "so3-02": val(st.variance(2 * X1 + Y4)),
    "lg3-01": affirm_sub(lg31_aff()),
    "lg3-02": approx(st.P(abs(Xb100 - 50) >= 10)),
    "ve3-01": val(sp.solve(list(sp.Matrix([1, 2, 2]).cross(sp.Matrix([3, 6, sp.Symbol("m") - 3]))), sp.Symbol("m"))[sp.Symbol("m")]),
    "or3-01": triplet(projete_plan((1, 2, 5), (1, 2, 2), -6)),
    "re3-01": val((lambda H: sp.sqrt(sum((a - b) ** 2 for a, b in zip(H, (1, 2, 3)))))(projete_plan((1, 2, 3), (2, -1, 2), 3))),
    "re3-02": re32,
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
        return f"option illisible ({type(e).__name__}: {e})"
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
        if vals and all(isinstance(v, sp.Expr) and not v.free_symbols for v in vals):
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
    print(f"Questions vérifiées par calcul : {ok}/{len(questions)} (aucune question « à relire » sans calcul)")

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
