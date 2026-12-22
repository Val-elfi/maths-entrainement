"""Vérifie chaque réponse du pack « Probas-stats pour l'info » par calcul (exact quand c'est possible).

Principe (même méthode que le pack « Automatismes de Première ») : pour chaque question, un test
indépendant, écrit ici à partir de l'énoncé, est appliqué à CHAQUE option, lue telle qu'elle s'affiche dans
pack.json. L'ensemble des options qui passent le test doit être exactement l'ensemble des bonnes réponses :
- la bonne réponse est juste ;
- aucun distracteur n'est juste aussi ;
- pour un trèfle ☘, toutes les bonnes réponses et elles seules.
Les valeurs sont recalculées par énumération (itertools), fractions exactes, sympy (sympy.stats, intégrales,
sommes) et, pour les quantiles et la fonction de répartition des lois normale, de Student et du khi-deux,
par scipy : une option arrondie doit alors coïncider avec la valeur exacte au nombre de décimales demandé.
Les affirmations (trèfles) sont associées une à une à un calcul qui dit si elles sont vraies.
Puis un test de mutation : chaque distracteur est déclaré « bonne réponse » à la place de la vraie ;
le vérificateur doit refuser chacun de ces mutants.

Usage : python verifier_calculs.py [pack.json]      (code de sortie 0 si tout passe)
        python verifier_calculs.py --fausser c1-03    (démontre la détection sur une question faussée)
"""
from __future__ import annotations

import copy
import json
import math
import random
import re
import statistics
import sys
from fractions import Fraction as Fr
from itertools import combinations, permutations, product
from pathlib import Path

import sympy as sp
import sympy.stats as st
from scipy import stats as sst
from sympy.parsing.sympy_parser import (implicit_multiplication_application, parse_expr,
                                        standard_transformations)

ICI = Path(__file__).resolve().parent
R = sp.Rational
n_, sig, lam, th = sp.symbols("n sigma lam theta", positive=True)
X_, Z_, a_, b_, x_ = sp.symbols("X Z a b x", real=True)
F_, PHI = sp.Function("F"), sp.Function("Phi")
LOCAUX = {"n": n_, "sigma": sig, "lam": lam, "theta": th, "X": X_, "a": a_, "b": b_, "x": x_, "F": F_,
          "Phi": PHI, "pi": sp.pi, "exp": sp.exp, "sqrt": sp.sqrt, "log": sp.log, "binomial": sp.binomial,
          "Rational": sp.Rational, "oo": sp.oo}
TRANSFO = standard_transformations + (implicit_multiplication_application,)


# --------------------------------------------------------------------------- lecture des options
def nettoyer(texte: str) -> str:
    s = re.sub(r"<[^>]+>", "", texte).replace("$", "").replace("−", "-").replace("\u00a0", " ")
    s = re.sub(r"\\[,;!]", " ", s).replace(r"\ ", " ")
    s = s.replace("{,}", ".").replace(r"\dfrac", r"\frac")
    s = re.sub(r"(\d),(\d)", r"\1.\2", s)
    s = re.sub(r"(\d) (?=\d{3}\b)", r"\1", s)          # séparateur de milliers « 2 401 »
    return re.sub(r"\s+", " ", s).strip()


UNITES = r"(ms|s²|s|h|jours?|Mo/s)"


def vers_sympy(texte: str) -> sp.Expr:
    """Écriture affichée → expression sympy exacte."""
    s = nettoyer(texte)
    s = re.sub(r"^[a-zA-Z]\s*=\s*", "", s)               # « c = », « p = »
    s = re.sub(r"\s*" + UNITES + r"\s*$", "", s)
    s = s.replace("%", "/100").replace(r"\left", "").replace(r"\right", "")
    s = s.replace(r"+\infty", "oo").replace(r"\infty", "oo")
    for _ in range(4):
        s = re.sub(r"\\sqrt\{([^{}]*)\}", r" sqrt(\1)", s)
        s = re.sub(r"(?<![A-Za-z\\])e\^\{([^{}]*)\}", r" exp(\1)", s)
        s = re.sub(r"\\frac\{([^{}]*)\}\{([^{}]*)\}", r"((\1)/(\2))", s)
        s = re.sub(r"\\binom\{([^{}]*)\}\{([^{}]*)\}", r" binomial(\1, \2)", s)
    s = re.sub(r"(?<![A-Za-z\\])e\^(\w)", r" exp(\1)", s)
    for latex, nom in ((r"\Phi", " Phi"), (r"\ln", " log"), (r"\sigma", " sigma "), (r"\lambda", " lam "),
                       (r"\theta", " theta "), (r"\pi", " pi "), (r"\times", "*"), (r"\div", "/"), (r"\cdot", "*")):
        s = s.replace(latex, nom)
    s = re.sub(r"\^\{([^{}]*)\}", r"**(\1)", s)
    s = re.sub(r"\^(\w)", r"**\1", s)
    s = re.sub(r"(\d+\.\d+)", r"Rational('\1')", s)
    if re.search(r"[\\{}]", s):
        raise ValueError(f"illisible : {texte!r} → {s!r}")
    return parse_expr(s, local_dict=dict(LOCAUX), transformations=TRANSFO)


def egal(a, b) -> bool:
    return sp.simplify(sp.nsimplify(a) - sp.nsimplify(b)) == 0


def cle(texte: str) -> str:
    """Clé d'une affirmation : texte affiché, espaces normalisées."""
    return re.sub(r"\s+", " ", texte.replace("\u00a0", " ").replace(r"\dfrac", r"\frac")).strip()


def intervalle(texte: str):
    m = re.match(r"\[\s*(.+?)\s*;\s*(.+?)\s*\]$", nettoyer(texte))
    return R(m.group(1)), R(m.group(2))


# --------------------------------------------------------------------------- types de tests
def val(attendu):
    return lambda o: egal(vers_sympy(o), attendu)


def approx(exact: float, d: int):
    """Option numérique arrondie à d décimales : écart à la valeur exacte ≤ une demi-unité du dernier rang."""
    def test(o):
        v = vers_sympy(o)
        if v.free_symbols:
            return False
        return abs(float(v) - float(exact)) <= 0.5 * 10 ** (-d) + 1e-12
    return test


def expr(attendue):
    return lambda o: egal(vers_sympy(o), attendue)


def affirm(table: dict):
    """Chaque option (texte affiché) est associée à un booléen calculé. Option inconnue = échec."""
    t = {cle(k): bool(v) for k, v in table.items()}
    return lambda o: t[cle(o)]


def decision(pval: float):
    """Options « rejet / non-rejet de H_0 au niveau a % » et « p-valeur ≈ v »."""
    def test(o):
        s = nettoyer(o)
        if m := re.fullmatch(r"p-valeur ≈ ([\d.]+)", s):
            d = len(m.group(1).split(".")[1])
            return round(float(pval), d) == float(m.group(1))
        m = re.fullmatch(r"(non-)?rejet de H_0 au niveau (\d+) %", s)
        rejet = float(pval) <= int(m.group(2)) / 100
        return rejet != bool(m.group(1))
    return test


def intervalle_proche(bas, haut, tol):
    def test(o):
        u, v = intervalle(o)
        return abs(float(u) - float(bas)) <= tol and abs(float(v) - float(haut)) <= tol
    return test


# --- lois écrites \mathcal{B}(n ; p), \mathcal{P}(λ), \mathcal{G}(p) : comparées par leur loi (k = 0..K)
def loi_option(o):
    m = re.fullmatch(r"\\mathcal\{([BPG])\}\((.+)\)", nettoyer(o))
    nom, params = m.group(1), [vers_sympy(p) for p in m.group(2).split(";")]
    if nom == "B":
        nn, p = params
        if not (nn.is_integer and 0 <= p <= 1):
            return None
        return lambda k: math.comb(int(nn), k) * float(p) ** k * (1 - float(p)) ** (int(nn) - k) if k <= nn else 0.0
    if nom == "P":
        (lm,) = params
        return lambda k: math.exp(-float(lm) + k * math.log(float(lm)) - math.lgamma(k + 1))
    (p,) = params
    return lambda k: (1 - float(p)) ** (k - 1) * float(p) if k >= 1 else 0.0


def meme_loi(pmf_exacte, K=40, tol=1e-9):
    def test(o):
        f = loi_option(o)
        return f is not None and all(abs(f(k) - pmf_exacte(k)) <= tol for k in range(K + 1))
    return test


def loi_proche(pmf_exacte, K=60, tv_max=0.01):
    """Distance en variation totale < tv_max (approximation)."""
    def test(o):
        f = loi_option(o)
        return f is not None and 0.5 * sum(abs(f(k) - pmf_exacte(k)) for k in range(K + 1)) < tv_max
    return test


# --------------------------------------------------------------------------- outils de calcul
def proba(evenement, omega):
    """Probabilité d'un événement sur un univers fini équiprobable (énumération)."""
    omega = list(omega)
    return Fr(sum(1 for w in omega if evenement(w)), len(omega))


def fiabilite(r, marche):
    """Système de composants indépendants de fiabilités r ; marche(état) → bool. Énumération des 2^k états."""
    tot = Fr(0)
    for etat in product((0, 1), repeat=len(r)):
        p = Fr(1)
        for e, ri in zip(etat, r):
            p *= ri if e else 1 - ri
        if marche(etat):
            tot += p
    return tot


def quantile_bas(serie, q):
    s = sorted(serie)
    return next(v for v in s if sum(1 for w in s if w <= v) >= q * len(s))


def moindres_carres(points):
    xs, ys = [Fr(p[0]) for p in points], [Fr(p[1]) for p in points]
    mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
    cov = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / len(xs)
    vx = sum((x - mx) ** 2 for x in xs) / len(xs)
    return cov / vx, my - cov / vx * mx


def pearson(points):
    xs, ys = [Fr(p[0]) for p in points], [Fr(p[1]) for p in points]
    mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
    sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    return sp.Rational(sxy) / sp.sqrt(sum((x - mx) ** 2 for x in xs) * sum((y - my) ** 2 for y in ys))


def phi_arg(attendu):
    def test(o):
        m = re.fullmatch(r"\\Phi\((.+)\)", nettoyer(o))
        return m is not None and egal(vers_sympy(m.group(1)), attendu)
    return test


def binom_pmf(nn, p):
    return lambda k: math.comb(nn, k) * p ** k * (1 - p) ** (nn - k) if 0 <= k <= nn else 0.0


def convolution(*pmfs, K=60):
    res = [1.0] + [0.0] * K
    for f in pmfs:
        res = [sum(res[i] * f(k - i) for i in range(k + 1)) for k in range(K + 1)]
    return lambda k: res[k] if k <= K else 0.0


def poisson_pmf(lm):
    return lambda k: math.exp(-lm) * lm ** k / math.factorial(k)


Z = st.Normal("Z", 0, 1)
SERIE10 = [3, 4, 4, 5, 6, 7, 9, 12, 20, 55]
SERIE10B = [3, 4, 4, 5, 6, 7, 9, 12, 20, 550]


def change(indicateur):
    return indicateur(SERIE10) != indicateur(SERIE10B)


# --------------------------------------------------------------------------- niveau 0
Xb = st.Binomial("Xb", 10, R(3, 10))
L0_01 = convolution(*[binom_pmf(1, 0.1)] * 20)
Xv = st.FiniteRV("Xv", {0: R(1, 2), 1: R(3, 10), 2: R(1, 5)})
k0_04 = lambda o: egal(sp.integrate(vers_sympy(o) * x_, (x_, 0, 2)), 1)
k0_05 = lambda o: egal(vers_sympy(o).subs(X_, 100 + 15 * Z_), Z_)


def t0_01(o):
    e = vers_sympy(o)
    for k in (2, 3, 5):
        xs = [st.Normal(f"T{k}_{i}", 0, sig) for i in range(k)]
        if not egal(e.subs(n_, k), st.variance(sum(xs) / k)):
            return False
    return True


# Égalités « toujours vraies » : testées sur 200 espaces de probabilité tirés au hasard ; réunion et
# contraire recalculés atome par atome (A∩B, A∩B̄, Ā∩B, Ā∩B̄), pas par la formule testée.
def toujours_atomes(relation, essais=200):
    rnd = random.Random(2)
    for _ in range(essais):
        w = [Fr(rnd.randint(0, 9)) for _ in range(4)]
        if sum(w) == 0:
            continue
        ab, abn, anb, anbn = (v / sum(w) for v in w)
        if ab + anb == 0 or ab + abn == 0:
            continue
        if not relation(ab, abn, anb, anbn):
            return False
    return True


C0_03 = {
    r"$P(A \cap B) = P(B)\,P(A \mid B)$": toujours_atomes(lambda ab, abn, anb, anbn: ab == (ab + anb) * (ab / (ab + anb))),
    r"$P(\overline{A}) = 1 - P(A)$": toujours_atomes(lambda ab, abn, anb, anbn: anb + anbn == 1 - (ab + abn)),
    r"$P(A \cup B) = P(A) + P(B) - P(A \cap B)$": toujours_atomes(lambda ab, abn, anb, anbn: ab + abn + anb == (ab + abn) + (ab + anb) - ab),
    r"$P(A \cup B) = P(A) + P(B)$": toujours_atomes(lambda ab, abn, anb, anbn: ab + abn + anb == (ab + abn) + (ab + anb)),
    r"$P(A \mid B) = P(B \mid A)$": toujours_atomes(lambda ab, abn, anb, anbn: ab / (ab + anb) == ab / (ab + abn)),
}

# --------------------------------------------------------------------------- niveau 1
PA, PB, PAB = R(1, 2), R(2, 5), R(1, 5)
C1_02 = {
    r"$A$ et $B$ sont indépendants": PAB == PA * PB,
    r"$P(A \mid B) = 0{,}5$": PAB / PB == R(1, 2),
    r"$P(A \cup B) = 0{,}7$": PA + PB - PAB == R(7, 10),
    r"$A$ et $B$ sont incompatibles": PAB == 0,
    r"$P(A \cup B) = 0{,}9$": PA + PB - PAB == R(9, 10),
}
Xv1 = st.FiniteRV("Xv1", {0: R(1, 4), 1: R(1, 2), 2: R(1, 4)})
_A, _B, _C = st.Normal("A1", 0, sp.sqrt(2)), st.Normal("B1", 0, sp.sqrt(2)), st.Normal("C1", 0, sp.sqrt(2))
XC, YC = _A + _C, _B + _C       # V = 4 chacune, Cov = V(C) = 2
assert st.variance(XC) == 4 and st.covariance(XC, YC) == 2
B50 = st.Binomial("B50", 50, R(1, 10))


def affirm_va(Xs):
    def test(o):
        s = nettoyer(o)
        g, d = [p.strip() for p in s.split("=", 1)] if s.count("=") == 1 else (None, None)
        if g is None:
            m = re.fullmatch(r"P\(X = (\d+)\) = (.+)", s)
            return egal(st.P(sp.Eq(Xs, int(m.group(1)))), vers_sympy(m.group(2)))
        v = vers_sympy(d)
        return egal({"E(X)": st.E(Xs), "V(X)": st.variance(Xs), r"\sigma(X)": st.std(Xs)}[g], v)
    return test


def k1_04(o):
    e = vers_sympy(o)
    Fexp = sp.Lambda(x_, 1 - sp.exp(-x_))
    for (u, v) in ((R(1, 2), 3), (1, 2), (0, 5)):
        vraie = sp.integrate(sp.exp(-x_), (x_, u, v))
        if not egal(e.subs({a_: u, b_: v}).replace(F_, Fexp), vraie):
            return False
    return True


def s1_02(o):
    ind = {"la moyenne": statistics.mean, "l'étendue": lambda s: max(s) - min(s), "l'écart-type": statistics.pstdev,
           "la médiane": statistics.median, "le premier quartile": lambda s: quantile_bas(s, Fr(1, 4))}
    return change(ind[cle(o)])


# --------------------------------------------------------------------------- niveau 2
BITS = list(product((0, 1), repeat=2))
EA = lambda w: w[0] == 1
EB = lambda w: (w[0] ^ w[1]) == 1
C2_02 = {
    r"$P(B) = \frac{1}{2}$": proba(EB, BITS) == Fr(1, 2),
    r"$P(A \cap B) = \frac{1}{4}$": proba(lambda w: EA(w) and EB(w), BITS) == Fr(1, 4),
    r"$A$ et $B$ sont indépendants": proba(lambda w: EA(w) and EB(w), BITS) == proba(EA, BITS) * proba(EB, BITS),
    r"$A$ et $B$ sont incompatibles": proba(lambda w: EA(w) and EB(w), BITS) == 0,
    r"$P(B \mid A) = 1$": proba(lambda w: EA(w) and EB(w), BITS) / proba(EA, BITS) == 1,
}
p_ = sp.symbols("p", positive=True)


def v2_02(o):
    v = vers_sympy(o)
    crit = sp.solve(sp.diff(p_ * (1 - p_), p_), p_)
    return any(egal(v, c) for c in crit) and egal(v, sp.Rational(1, 2))


def derangements(m):
    d = [1, 0]
    for k in range(2, m + 1):
        d.append((k - 1) * (d[-1] + d[-2]))
    return d


_D = derangements(10)
V2_03 = sum(Fr(k * math.comb(10, k) * _D[10 - k], math.factorial(10)) for k in range(11))
NX, NY = st.Normal("NX", 1, 1), st.Normal("NY", 2, 1)
V2_04 = {
    r"$\mathrm{Cov}(X, Y) = 0$": st.covariance(NX, NY) == 0,
    r"$V(X + Y) = 2$": st.variance(NX + NY) == 2,
    r"$V(X - Y) = 2$": st.variance(NX - NY) == 2,
    r"$V(X - Y) = 0$": st.variance(NX - NY) == 0,
    r"$V(2X) = 2$": st.variance(2 * NX) == 2,
}
G02 = st.Geometric("G02", R(1, 5))
kk = sp.symbols("k", integer=True, positive=True)
L2_04 = sp.summation((kk - 4) * R(1, 5) * R(4, 5) ** (kk - 1), (kk, 5, sp.oo)) / st.P(G02 > 4)
mm = sp.symbols("m", positive=True)
Tm = sp.symbols("t", positive=True)
K2_04 = sp.integrate(sp.exp(-R(1, 100) * Tm) * sp.exp(-R(3, 100) * Tm), (Tm, 0, sp.oo))   # E(min) = ∫ P(min > t) dt


def k2_03(o):
    v = vers_sympy(o)
    Xe = st.Exponential("Xe", lam)
    return egal(st.cdf(Xe)(v), R(1, 2))


def t2_02():
    n = 1
    while Fr(1, 4) / (n * Fr(5, 100) ** 2) > Fr(5, 100):
        n += 1
    return n


S2_A, S2_B = moindres_carres([(0, 1), (1, 3), (2, 4), (3, 8)])


def e2_02(o):
    e = vers_sympy(o)
    for k in (2, 3, 4):
        tot = Fr(0)
        for w in product((0, 1), repeat=k):     # Bernoulli(1/2) : σ² = 1/4
            m = Fr(sum(w), k)
            tot += sum((Fr(v) - m) ** 2 for v in w) / k
        if not egal(e.subs({n_: k, sig: R(1, 2)}), sp.Rational(tot / 2 ** k)):
            return False
    return True


Z_AB = 0.03 / math.sqrt(0.115 * 0.885 * (1 / 1000 + 1 / 1000))

# --------------------------------------------------------------------------- niveau 3
D3_01 = 1 - math.prod((365 - i) / 365 for i in range(23))
SERV = ["ok"] * 7 + ["def"] * 3
PUCES = ["ok"] * 16 + ["def"] * 4
C3_01 = 0.02 * 0.95 ** 2 / (0.02 * 0.95 ** 2 + 0.98 * 0.01 ** 2)
C3_02 = (R(2, 10) * R(5, 100)) / (R(5, 10) * R(1, 100) + R(3, 10) * R(2, 100) + R(2, 10) * R(5, 100))
VUES = {("A", "clic"): 50, ("A", "non"): 950, ("B", "clic"): 80, ("B", "non"): 920}


def eff(version=None, issue=None):
    return sum(v for (a, b), v in VUES.items() if version in (None, a) and issue in (None, b))


C3_03 = {
    r"$P(\text{clic} \mid B) = 0{,}08$": Fr(eff("B", "clic"), eff("B")) == Fr(8, 100),
    r"$P(B \mid \text{clic}) = \frac{8}{13}$": Fr(eff("B", "clic"), eff(issue="clic")) == Fr(8, 13),
    r"$P(\text{clic}) = 0{,}065$": Fr(eff(issue="clic"), eff()) == Fr(65, 1000),
    r"$P(\text{clic} \cap B) = 0{,}08$": Fr(eff("B", "clic"), eff()) == Fr(8, 100),
    r"$P(\text{clic}) = 0{,}13$": Fr(eff(issue="clic"), eff()) == Fr(13, 100),
}
Xd = st.FiniteRV("Xd", {1: R(1, 3), 2: R(1, 3), 4: R(1, 3)})
N2 = st.Normal("N2", 0, 2)
XU = st.FiniteRV("XU", {-1: R(1, 3), 0: R(1, 3), 1: R(1, 3)})
YU = XU ** 2
V3_04 = {
    r"$\mathrm{Cov}(X, Y) = 0$": st.covariance(XU, YU) == 0,
    r"$E(XY) = E(X)\,E(Y)$": st.E(XU * YU) == st.E(XU) * st.E(YU),
    r"$V(X + Y) = V(X) + V(Y)$": sp.simplify(st.variance(XU + YU) - st.variance(XU) - st.variance(YU)) == 0,
    r"$X$ et $Y$ sont indépendantes": all(
        st.P(sp.And(sp.Eq(XU, u), sp.Eq(YU, v))) == st.P(sp.Eq(XU, u)) * st.P(sp.Eq(YU, v))
        for u in (-1, 0, 1) for v in (0, 1)),
    r"$P(Y = 0 \mid X = 0) = P(Y = 0)$": st.P(sp.Eq(YU, 0), sp.Eq(XU, 0)) == st.P(sp.Eq(YU, 0)),
}


def amincissement(lm, q, K=30, N=200):
    """Loi du nombre d'erreurs : somme sur n de P(N = n) × P(Binomiale(n, q) = k) (troncature à N)."""
    pn = [math.exp(-lm + n * math.log(lm) - math.lgamma(n + 1)) for n in range(N)]
    return lambda k: sum(pn[n] * math.comb(n, k) * q ** k * (1 - q) ** (n - k) for n in range(k, N)) if k <= K else 0.0


n_k3 = sp.symbols("n", positive=True, integer=True)
E3_02 = sp.simplify(sp.integrate(x_ * n_k3 * x_ ** (n_k3 - 1) / th ** n_k3, (x_, 0, th), conds="none"))


def e3_02(o):
    e = vers_sympy(o)
    return all(egal(e.subs(n_, k), E3_02.subs(n_k3, k)) for k in (1, 2, 3, 7))


def e3_01():
    n = 1
    while Fr(196, 100) ** 2 / (4 * n) > Fr(2, 100) ** 2:
        n += 1
    return n


OBS = [90, 100, 110]
CHI = sum(Fr((o - 100) ** 2, 100) for o in OBS)
S3_03 = {
    "A convertit mieux que B sur ordinateur": Fr(81, 87) > Fr(234, 270),
    "A convertit mieux que B sur mobile": Fr(192, 263) > Fr(55, 80),
    "B convertit mieux que A au total": Fr(81 + 192, 87 + 263) < Fr(234 + 55, 270 + 80),
    "A convertit mieux que B au total": Fr(81 + 192, 87 + 263) > Fr(234 + 55, 270 + 80),
    "A et B ont le même taux au total": Fr(81 + 192, 87 + 263) == Fr(234 + 55, 270 + 80),
}
S3_02 = statistics.pvariance([Fr(-20) / 1000 + Fr(1, 10), Fr(20) / 1000 + Fr(1, 10)])   # série de variance 400 ms²
assert statistics.pvariance([-20, 20]) == 400
PI4 = math.pi / 4

# --------------------------------------------------------------------------- un test par question
TESTS = {
    # Niveau 0
    "d0-01": val(R(1, len(list(product((0, 1), repeat=8))))),
    "d0-02": val(len(list(combinations(range(10), 3)))),
    "d0-03": val(sp.Integer(26) ** 4),
    "d0-04": val(len(list(permutations(range(6))))),
    "c0-01": val(R(1, 2) * R(2, 5)),
    "c0-02": val(R(12, 100) / R(3, 10)),
    "c0-03": affirm(C0_03),
    "c0-04": val(R(3, 10) + R(5, 10) - 0),
    "v0-01": val(st.E(Xv)),
    "v0-02": val(2 * 3 + 5),
    "v0-03": val(3 ** 2 * 4),
    "v0-04": val(sp.sqrt(9)),
    "l0-01": meme_loi(L0_01, K=20),
    "l0-02": val(st.E(Xb)),
    "l0-03": val(st.variance(st.Poisson("P4", 4))),
    "l0-04": val(st.E(st.Geometric("G5", R(1, 5)))),
    "k0-01": val(st.P(sp.And(st.Uniform("U10", 0, 10) >= 2, st.Uniform("U10", 0, 10) <= 5))),
    "k0-02": val(st.E(st.Exponential("E2", 2))),
    "k0-03": val(st.P(Z <= 0)),
    "k0-04": k0_04,
    "k0-05": k0_05,
    "t0-01": t0_01,
    "t0-02": val(12),
    "s0-01": val(statistics.median([12, 15, 11, 40, 12])),
    "s0-02": val(sp.Rational(statistics.mean([Fr(2), Fr(3), Fr(4), Fr(11)]))),
    "s0-03": val(sp.Rational(statistics.pvariance([Fr(1), Fr(3), Fr(5)]))),
    "e0-01": val(R(100, 400)),
    "e0-02": val(sp.Rational(statistics.variance([Fr(2), Fr(4), Fr(6), Fr(8)]))),
    "h0-01": approx(2 * sst.norm.sf(sst.norm.ppf(0.975)), 2),
    "h0-02": decision(Fr(3, 100)),
    # Niveau 1
    "d1-01": val(proba(lambda w: w[0] == w[1], product(range(10), repeat=2))),
    "d1-02": val(len(set(permutations("ARBRE")))),
    "d1-03": val(sum(1 for w in product((0, 1), repeat=8) if sum(w) == 3)),
    "c1-01": val(R(7, 10) * R(1, 100) + R(3, 10) * R(5, 100)),
    "c1-02": affirm(C1_02),
    "c1-03": val(R(1, 5) * R(9, 10) / (R(1, 5) * R(9, 10) + R(4, 5) * R(5, 100))),
    "c1-04": val(fiabilite([Fr(9, 10), Fr(8, 10)], all)),
    "c1-05": val(fiabilite([Fr(9, 10), Fr(8, 10)], any)),
    "v1-01": val(st.variance(Xv1)),
    "v1-02": val(100 * R(2, 100)),
    "v1-03": val(st.variance(st.Normal("N4", 0, 2) - st.Normal("N9", 0, 3))),
    "v1-04": val(st.variance(XC + YC)),
    "l1-01": val(st.P(sp.Eq(st.Binomial("B4", 4, R(1, 2)), 2))),
    "l1-02": val(st.P(sp.Eq(st.Poisson("P2", 2), 0))),
    "l1-03": val(st.P(sp.Eq(st.Geometric("G4", R(1, 4)), 3))),
    "l1-04": affirm_va(B50),
    "l1-05": loi_proche(binom_pmf(1000, 0.002)),
    "k1-01": val(st.P(st.Exponential("E02", R(1, 5)) > 5)),
    "k1-02": expr(sp.simplify(st.P(st.Exponential("El", lam) > 110) / st.P(st.Exponential("El", lam) > 100))),
    "k1-03": phi_arg((58 - 50) / sp.sqrt(16)),
    "k1-04": k1_04,
    "t1-01": val(R(4, 4 ** 2)),
    # somme de 100 durées indépendantes d'écart-type 1/2 : même variance qu'une somme de 100 Bernoulli(1/2) ± 1/2
    "t1-02": val(st.std(st.Binomial("S100", 100, R(1, 2)))),
    "s1-01": val(quantile_bas(SERIE10, Fr(9, 10))),
    "s1-02": s1_02,
    "s1-03": val(pearson([(1, 5), (2, 3), (3, 1)])),
    "e1-01": intervalle_proche(200 - R(196, 100) * 30 / 10, 200 + R(196, 100) * 30 / 10, 1e-9),
    "e1-02": val(sp.solve(sp.Eq(1 / sp.sqrt(mm), R(1, 2)), mm)[0]),
    "h1-01": approx(sst.norm.ppf(0.95), 3),
    "h1-02": val(1 - R(8, 10)),
    # Niveau 2
    "d2-01": val(proba(lambda w: len(set(w)) == 3, product(range(10), repeat=3))),
    "d2-02": val(sum(R(1, 100) for _ in combinations(range(20), 2))),
    "d2-03": val(proba(lambda w: len(set(w)) < 4, product(range(10), repeat=4))),
    "c2-01": val(R(1, 100) * R(99, 100) / (R(1, 100) * R(99, 100) + R(99, 100) * R(2, 100))),
    "c2-02": affirm(C2_02),
    "c2-03": val(fiabilite([Fr(9, 10), Fr(8, 10), Fr(8, 10)], lambda e: e[0] and (e[1] or e[2]))),
    "c2-04": val(fiabilite([Fr(1, 10)] * 5, any)),
    "v2-01": val(st.E(st.FiniteRV("T21", {1: R(9, 10), 100: R(1, 10)}))),
    "v2-02": v2_02,
    "v2-03": val(sp.Rational(V2_03)),
    "v2-04": affirm(V2_04),
    "l2-01": val(st.P(st.Binomial("B3", 3, R(1, 5)) <= 1)),
    "l2-02": meme_loi(convolution(poisson_pmf(3), poisson_pmf(5)), K=40),
    "l2-03": val(st.P(st.Poisson("P1", 1) >= 2)),
    "l2-04": val(sp.simplify(L2_04)),
    "k2-01": approx(500 + 100 * sst.norm.ppf(0.975), 0),
    "k2-02": approx(sst.norm.cdf(2) - sst.norm.cdf(-2), 2),
    "k2-03": k2_03,
    "k2-04": val(K2_04),
    "t2-01": approx(sst.norm.cdf(210, loc=200, scale=math.sqrt(100 * 0.25)), 3),
    "t2-02": val(t2_02()),
    "s2-01": val(sp.Rational(S2_A)),
    "s2-02": val(sp.Rational(S2_B)),
    "e2-01": intervalle_proche(0.2 - sst.norm.ppf(0.975) * math.sqrt(0.2 * 0.8 / 400),
                               0.2 + sst.norm.ppf(0.975) * math.sqrt(0.2 * 0.8 / 400), 0.0006),
    "e2-02": e2_02,
    "e2-03": approx(sst.t.ppf(0.975, 15), 3),
    "h2-01": approx(2 * sst.norm.sf(2), 4),
    "h2-02": approx(Z_AB, 2),
    "h2-03": val((3 - 1) * (4 - 1)),
    "h2-04": decision(2 * sst.norm.sf(2.3)),
    # Niveau 3
    "d3-01": approx(D3_01, 2),
    "d3-02": val(proba(lambda c: "def" not in c, combinations(SERV, 2))),
    "d3-03": val(proba(lambda c: "def" in c, combinations(PUCES, 3))),
    "c3-01": approx(C3_01, 3),
    "c3-02": val(C3_02),
    "c3-03": affirm(C3_03),
    "c3-04": val(fiabilite([Fr(9, 10)] * 3, lambda e: sum(e) >= 2)),
    "v3-01": val(st.E(4 / Xd)),
    "v3-02": val(st.variance(N2 + N2)),
    "v3-03": val(2 + 3 ** 2),
    "v3-04": affirm(V3_04),
    "l3-01": approx(0.999 ** 1000, 3),
    "l3-02": val(st.P(st.Geometric("G04", R(2, 5)) > 3)),
    "l3-03": meme_loi(amincissement(6, 1 / 3), K=25, tol=1e-9),
    "l3-04": val(st.std(st.Binomial("B100", 100, R(1, 2)))),
    "k3-01": approx(sst.norm.cdf(240, 200, 20) - sst.norm.cdf(180, 200, 20), 3),
    "k3-02": approx(sst.norm.sf(16, 10, 3), 3),
    # (st.P(X <= 1/lam) renvoie 0 à tort dans sympy 1.14 : on passe par la fonction de répartition)
    "k3-03": expr(sp.simplify(st.cdf(st.Exponential("Ek", lam))(st.E(st.Exponential("Ek", lam))))),
    "k3-04": val(sp.integrate(x_ * 2 * x_, (x_, 0, 1))),
    "k3-05": val(1 - (1 - sp.exp(-sp.Integer(100) / 50))),
    "t3-01": approx(sst.norm.cdf(4 / (16 / 8)) - sst.norm.cdf(-4 / (16 / 8)), 2),
    "t3-02": approx(4 * math.sqrt(PI4 * (1 - PI4) / 10_000), 3),
    "s3-01": val(sp.Rational(statistics.mean([Fr(30)] * 10 + [Fr(20)] * 40))),
    "s3-02": val(sp.Rational(S3_02)),
    "s3-03": affirm(S3_03),
    "e3-01": val(e3_01()),
    "e3-02": e3_02,
    "h3-01": val(sp.Rational(CHI)),
    "h3-02": decision(sst.chi2.sf(float(CHI), 2)),
    "h3-03": val((106 - 100) / (R(15) / sp.sqrt(25))),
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
