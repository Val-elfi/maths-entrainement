"""Vérifie chaque réponse du pack « Algèbre linéaire pour l'info » par calcul exact (sympy).

Principe (même méthode que les packs « Automatismes de Première » et « Probas-stats pour l'info ») : pour
chaque question, un test indépendant, écrit ici à partir de l'énoncé (les données sont ressaisies, pas lues
dans pack.json), est appliqué à CHAQUE option, lue telle qu'elle s'affiche dans pack.json. L'ensemble des
options qui passent le test doit être exactement l'ensemble des bonnes réponses :
- la bonne réponse est juste ;
- aucun distracteur n'est juste aussi ;
- pour un trèfle ☘, toutes les bonnes réponses et elles seules.
Les options sont relues depuis leur LaTeX : nombres, fractions, racines, matrices (pmatrix, avec un facteur
devant), vecteurs (a, b, c), familles, ensembles « 2 et 5 », « a = 2 ou a = -2 », équations, mots binaires.
Les calculs sont exacts (sympy.Matrix : produits, inverses, rangs, déterminants, noyaux, valeurs propres ;
énumérations sur F2). Les affirmations (trèfles et options rédigées) sont associées une à une à un calcul qui
dit si elles sont vraies : identité vérifiée sur des matrices SYMBOLIQUES génériques, contre-exemple explicite,
ou propriété testée sur toutes les matrices ou familles d'une grille de petits entiers.
Puis un test de mutation : chaque distracteur est déclaré « bonne réponse » à la place de la vraie ;
le vérificateur doit refuser chacun de ces mutants.

Usage : python verifier_calculs.py [pack.json]      (code de sortie 0 si tout passe)
        python verifier_calculs.py --fausser d1-01    (démontre la détection sur une question faussée)
"""
from __future__ import annotations

import copy
import itertools
import json
import re
import sys
from fractions import Fraction as Fr
from itertools import combinations, product
from pathlib import Path

import sympy as sp
from sympy.parsing.sympy_parser import (implicit_multiplication_application, parse_expr,
                                        standard_transformations)

ICI = Path(__file__).resolve().parent
R = sp.Rational
M = sp.Matrix
I2, I3 = sp.eye(2), sp.eye(3)
x_, y_, z_, t_, w_ = sp.symbols("x y z t w")
n_, a_, m_, lam_ = sp.symbols("n a m lam")
LOCAUX = {"x": x_, "y": y_, "z": z_, "t": t_, "n": n_, "a": a_, "m": m_, "lam": lam_, "pi": sp.pi,
          "sqrt": sp.sqrt, "I": sp.I, "oo": sp.oo}
TRANSFO = standard_transformations + (implicit_multiplication_application,)


# --------------------------------------------------------------------------- lecture des options
def nettoyer(texte: str) -> str:
    s = re.sub(r"<[^>]+>", "", texte).replace("$", "").replace("−", "-").replace("\u00a0", " ")
    s = s.replace("\\\\", " ⏎ ")                      # fin de ligne de matrice, protégée
    s = re.sub(r"\\[,;!]", " ", s).replace(r"\ ", " ")
    s = s.replace("{,}", ".").replace(r"\dfrac", r"\frac")
    s = s.replace(r"\big", "").replace(r"\left", "").replace(r"\right", "")
    s = re.sub(r"(\d),(\d)", r"\1.\2", s)                 # 0,14 → 0.14 (les vecteurs ont « , » + espace)
    return re.sub(r"\s+", " ", s).strip()


def vers_sympy(texte: str) -> sp.Expr:
    """Écriture affichée d'un nombre ou d'une expression → expression sympy exacte."""
    s = nettoyer(texte)
    s = re.sub(r"^\\?[a-zA-Z]+\s*=\s*", "", s)              # « m = », « \lambda = »
    s = s.replace(r"+\infty", "oo").replace(r"\infty", "oo")
    for _ in range(4):
        s = re.sub(r"\\sqrt\{([^{}]*)\}", r" sqrt(\1)", s)
        s = re.sub(r"\\frac\{([^{}]*)\}\{([^{}]*)\}", r"((\1)/(\2))", s)
    for latex, nom in ((r"\lambda", " lam "), (r"\pi", " pi "), (r"\times", "*"), (r"\cdot", "*")):
        s = s.replace(latex, nom)
    s = re.sub(r"\^\{([^{}]*)\}", r"**(\1)", s)
    s = re.sub(r"\^(\w)", r"**\1", s)
    s = re.sub(r"(?<![\w.])i(?![\w])", " I ", s)            # i complexe
    s = re.sub(r"(\d+\.\d+)", r"Rational('\1')", s)
    if re.search(r"[\\{}]", s):
        raise ValueError(f"illisible : {texte!r} → {s!r}")
    return parse_expr(s, local_dict=dict(LOCAUX), transformations=TRANSFO)


def decouper_virgules(s: str) -> list[str]:
    """Découpe « a, b, c » aux virgules de premier niveau (hors {} et ())."""
    morceaux, prof, cour = [], 0, ""
    for c in s:
        if c in "{(":
            prof += 1
        elif c in "})":
            prof -= 1
        if c == "," and prof == 0:
            morceaux.append(cour)
            cour = ""
        else:
            cour += c
    return [p.strip() for p in morceaux + [cour]]


def lire(texte: str):
    """Option → nombre sympy, ou Matrix (pmatrix, avec facteur éventuel), ou vecteur colonne pour (a, b, c)."""
    s = nettoyer(texte)
    if r"\begin{pmatrix}" in s:
        mo = re.fullmatch(r"(.*?)\\begin\{pmatrix\}(.*)\\end\{pmatrix\}", s)
        facteur = vers_sympy(mo.group(1)) if mo.group(1).strip() else 1
        lignes = mo.group(2).split("⏎")
        return facteur * M([[vers_sympy(c) for c in l.split("&")] for l in lignes])
    if s.startswith("(") and s.endswith(")") and "," in s:
        return M([vers_sympy(c) for c in decouper_virgules(s[1:-1])])
    return vers_sympy(s)


def famille(texte: str) -> list[sp.Matrix]:
    """« ((1, -1, 1), (0, 0, 1)) » → liste de vecteurs colonnes."""
    s = nettoyer(texte)
    return [M([vers_sympy(c) for c in decouper_virgules(g)]) for g in re.findall(r"\(([^()]*)\)", s)]


def ensemble(texte: str) -> set:
    """« $2$ et $5$ », « $a = 2$ ou $a = -2$ », « $\\lambda = 1$ seulement » → ensemble de valeurs."""
    s = texte.replace("seulement", "")
    return {sp.nsimplify(vers_sympy(p)) for p in re.split(r"\s(?:et|ou)\s", s) if p.strip("$ \u00a0")}


def egal(a, b) -> bool:
    if isinstance(a, sp.MatrixBase) or isinstance(b, sp.MatrixBase):
        if not (isinstance(a, sp.MatrixBase) and isinstance(b, sp.MatrixBase)) or a.shape != b.shape:
            return False
        return all(sp.simplify(u - v) == 0 for u, v in zip(a, b))
    return sp.simplify(sp.nsimplify(a) - sp.nsimplify(b)) == 0


def cle(texte: str) -> str:
    """Clé d'une affirmation : texte affiché, espaces normalisées."""
    return re.sub(r"\s+", " ", texte.replace("\u00a0", " ").replace(r"\dfrac", r"\frac")).strip()


# --------------------------------------------------------------------------- types de tests
def val(attendu):
    return lambda o: egal(lire(o), attendu)


def pred(f):
    return lambda o: bool(f(lire(o)))


def ens(attendu):
    att = {sp.nsimplify(v) for v in attendu}
    return lambda o: (lambda e: len(e) == len(att) and all(any(egal(u, v) for v in att) for u in e))(ensemble(o))


def affirm(table: dict):
    """Chaque option (texte affiché) est associée à un booléen calculé. Option inconnue = échec."""
    t = {cle(k): bool(v) for k, v in table.items()}
    return lambda o: t[cle(o)]


def taille(forme):
    """Options « $2 \\times 4$ » (ou « non défini » si forme est None)."""
    def test(o):
        mo = re.fullmatch(r"(\d+) \\times (\d+)", nettoyer(o))
        return (forme is None) if mo is None else (int(mo.group(1)), int(mo.group(2))) == forme
    return test


def base_de(espace_noyau: sp.Matrix):
    """Option = famille : base de ker(espace_noyau) (vecteurs dans le noyau, libres, en bon nombre)."""
    dim = len(espace_noyau.nullspace())
    def test(o):
        f = famille(o)
        return (len(f) == dim and all((espace_noyau * u).is_zero_matrix for u in f)
                and M.hstack(*f).rank() == dim)
    return test


def bits(attendu: str):
    return lambda o: nettoyer(o) == attendu


# --------------------------------------------------------------------------- outils d'algèbre
def generique(n: int, nom: str) -> sp.Matrix:
    return M(n, n, lambda i, j: sp.Symbol(f"{nom}{i}{j}"))


GA2, GB2, GC2 = generique(2, "a"), generique(2, "b"), generique(2, "c")
GA3, GB3 = generique(3, "a"), generique(3, "b")


def nul(expr) -> bool:
    """Identité vérifiée symboliquement (matrice ou scalaire)."""
    if isinstance(expr, sp.MatrixBase):
        return all(sp.expand(sp.simplify(e)) == 0 for e in expr)
    return sp.expand(sp.simplify(expr)) == 0


def grille2(valeurs=(-1, 0, 1, 2)):
    return [M(2, 2, list(c)) for c in product(valeurs, repeat=4)]


GRILLE2 = grille2()


def nb_solutions(aug: sp.Matrix):
    """0, 1 ou oo pour la matrice augmentée (A | b) (sur Q)."""
    A, b = aug[:, :-1], aug[:, -1]
    if A.rank() < aug.rank():
        return 0
    return 1 if A.rank() == A.shape[1] else sp.oo


def augmentee(equations, inconnues):
    A, b = sp.linear_eq_to_matrix(equations, inconnues)
    return A.row_join(b)


def solution_unique(equations, inconnues):
    sol = sp.solve(equations, inconnues, dict=True)
    assert len(sol) == 1 and len(sol[0]) == len(inconnues)
    return M([sol[0][v] for v in inconnues])


def sous_espace(appartient, dim: int, valeurs=range(-2, 3)) -> bool:
    """Contient 0 et stable par combinaison linéaire, testé sur une grille de points de R^dim."""
    if not appartient([0] * dim):
        return False
    pts = [p for p in product(valeurs, repeat=dim) if appartient(list(p))]
    for u, v in product(pts, repeat=2):
        for l in (Fr(-1), Fr(2), Fr(1, 2)):
            if not appartient([l * a + b for a, b in zip(u, v)]):
                return False
    return True


def sous_espace_mat(appartient) -> bool:
    """Même chose pour des parties de M_2(R) (grille 2×2 à coefficients dans {-1, 0, 1})."""
    if not appartient(sp.zeros(2, 2)):
        return False
    pts = [A for A in grille2((-1, 0, 1)) if appartient(A)]
    for A, B in product(pts, repeat=2):
        for l in (-1, 2, R(1, 2)):
            if not appartient(l * A + B):
                return False
    return True


def lin_fonction(texte: str) -> bool:
    """« f(x, y) = (…) » : vrai si l'application est linéaire (vérification symbolique)."""
    s = nettoyer(texte).split("=", 1)[1].strip()
    comp = [vers_sympy(c) for c in decouper_virgules(s[1:-1])]
    u1, u2, v1, v2, al, be = sp.symbols("u1 u2 v1 v2 al be")
    f = lambda p, q: [c.subs({x_: p, y_: q}, simultaneous=True) for c in comp]
    gauche = f(al * u1 + be * v1, al * u2 + be * v2)
    droite = [al * a + be * b for a, b in zip(f(u1, u2), f(v1, v2))]
    return all(sp.expand(g - d) == 0 for g, d in zip(gauche, droite))


def propre(A, valeur=None):
    """Option = vecteur propre (non nul) de A, pour une valeur propre donnée si précisée."""
    def test(u):
        if u.is_zero_matrix:
            return False
        Au = A * u
        if valeur is not None:
            return (Au - valeur * u).is_zero_matrix
        return M.hstack(u, Au).rank() == 1
    return test


def rot(theta):
    return M([[sp.cos(theta), -sp.sin(theta)], [sp.sin(theta), sp.cos(theta)]])


def homogene(images):
    """Matrice 3×3 de l'application affine (x, y) ↦ images, en coordonnées homogènes."""
    hx, hy = sp.symbols("hx hy")
    ex = [sp.sympify(e).subs({x_: hx, y_: hy}) for e in images]
    lin = M(ex).jacobian([hx, hy])
    tr = M(ex).subs({hx: 0, hy: 0})
    return lin.row_join(tr).col_join(M([[0, 0, 1]]))


def mod2(A):
    return A.applyfunc(lambda c: c % 2)


def derivation(deg: int) -> sp.Matrix:
    """Matrice de P ↦ P' dans la base (1, X, …, X^deg), calculée avec sp.diff."""
    X = sp.Symbol("X")
    base = [X ** k for k in range(deg + 1)]
    cols = [sp.Poly(sp.diff(p, X), X) if sp.diff(p, X) != 0 else None for p in base]
    return M(deg + 1, deg + 1, lambda i, j: (cols[j].coeff_monomial(X ** i) if cols[j] is not None else 0))


def stationnaire_ligne(P):
    v = (P.T - sp.eye(P.shape[0])).nullspace()
    assert len(v) == 1
    return (v[0] / sum(v[0])).T


def colonne_normalisee(Mm):
    v = (Mm - sp.eye(Mm.shape[0])).nullspace()
    assert len(v) == 1
    return v[0] / sum(v[0])


# --------------------------------------------------------------------------- données (ressaisies)
P_MK = M([[R(9, 10), R(1, 10)], [R(1, 2), R(1, 2)]])
SYS3 = [x_ + y_ + z_ - 6, 2 * x_ + 3 * y_ + z_ - 11, x_ - y_ + 2 * z_ - 5]
A_RANG2 = M([[1, 2, 1], [2, 4, 2], [1, 2, 0]])
M_WEB = M([[0, 0, 1], [R(1, 2), 0, 0], [R(1, 2), 1, 0]])      # 1→2, 1→3, 2→3, 3→1 (colonne = page de départ)
A_MC = M([[0, 1], [1, 1], [2, 1]])
Y_MC = M([1, 3, 4])
H_HAM = M(3, 7, lambda i, j: ((j + 1) >> (2 - i)) & 1)          # colonne j = j en binaire, poids fort en haut
R90, SX, SDIAG = rot(sp.pi / 2), M([[1, 0], [0, -1]]), M([[0, 1], [1, 0]])


# --------------------------------------------------------------------------- tests du niveau 0
def t_r0_02():
    inv = lambda A: A.det() != 0
    equiv = lambda p: all(bool(p(A)) == inv(A) for A in GRILLE2)
    return {
        r"$\operatorname{rg} A = n$": equiv(lambda A: A.rank() == 2),
        r"$\det A \neq 0$": equiv(lambda A: A.det() != 0),
        r"$AX = 0$ n'a que la solution $X = 0$": equiv(lambda A: A.nullspace() == []),
        r"aucun coefficient de $A$ n'est nul": equiv(lambda A: all(c != 0 for c in A)),
        r"$\det A = 1$": equiv(lambda A: A.det() == 1),
    }


def t_e0_01():
    return {
        r"$\{(x, y) : y = 3x\}$": sous_espace(lambda p: p[1] == 3 * p[0], 2),
        r"$\{(x, y) : x + y = 0\}$": sous_espace(lambda p: p[0] + p[1] == 0, 2),
        r"$\{(x, y) : y = 3x + 1\}$": sous_espace(lambda p: p[1] == 3 * p[0] + 1, 2),
        r"$\{(x, y) : x \geq 0\}$": sous_espace(lambda p: p[0] >= 0, 2),
        r"$\{(x, y) : xy = 0\}$": sous_espace(lambda p: p[0] * p[1] == 0, 2),
    }


def t_f0_01():
    rg = M([[1, 2], [2, 4]]).rank()
    return {"liée": rg < 2, "libre": rg == 2, r"une base de $\mathbb{R}^2$": rg == 2,
            r"génératrice de $\mathbb{R}^2$": rg == 2}


def t_f0_02():
    rg_generique = M(3, 4, lambda i, j: sp.Symbol(f"g{i}{j}")).rank()
    contre = M.hstack(*[M([1, 0, 0])] * 4)
    return {"toujours liée": rg_generique < 4, "toujours libre": contre.rank() == 4,
            r"toujours génératrice de $\mathbb{R}^3$": contre.rank() == 3,
            r"toujours une base de $\mathbb{R}^3$": contre.rank() == 3 and contre.shape[1] == 3}


def t_f0_03():
    rg = M([[1, 1, 1], [0, 1, 1], [0, 0, 1]]).rank()
    return {r"une base de $\mathbb{R}^3$": rg == 3, "liée": rg < 3,
            "libre mais pas génératrice": rg == 3 and rg < 3, "génératrice mais pas libre": rg == 3 and rg < 3}


# --------------------------------------------------------------------------- tests du niveau 1
def t_s1_01():
    nb = nb_solutions(augmentee([x_ + 2 * y_ - 3, 2 * x_ + 4 * y_ - 6], [x_, y_]))
    return {"une infinité": nb == sp.oo, "aucune": nb == 0, "une seule": nb == 1, "exactement deux": nb == 2}


def t_s1_02():
    aug = augmentee(SYS3, [x_, y_, z_])
    ligne = aug[1, :] - 2 * aug[0, :]
    def test(o):
        g, d = nettoyer(o).split("=")
        g = vers_sympy(g)
        return list(ligne) == [g.coeff(x_), g.coeff(y_), g.coeff(z_), vers_sympy(d)]
    return test


def t_s1_03():
    eqs = [x_ - y_ + z_ - 1, y_ - 2 * z_]
    A, b = sp.linear_eq_to_matrix(eqs, [x_, y_, z_])
    dim_ker = len(A.nullspace())
    def test(o):
        s = nettoyer(o)
        tup = re.search(r"\(([^()]*)\)", s).group(1)
        X = M([vers_sympy(c) for c in decouper_virgules(tup)])
        if not (A * X - b).applyfunc(sp.expand).is_zero_matrix:
            return False
        d = X.diff(t_)
        return dim_ker == (0 if d.is_zero_matrix else 1) and (A * d).is_zero_matrix
    return test


def t_m1_02():
    A, B, C = GA2, GB2, GC2
    return {
        r"$(A + B)^T = A^T + B^T$": nul((A + B).T - (A.T + B.T)),
        r"$(AB)^T = B^T A^T$": nul((A * B).T - B.T * A.T),
        r"$A(B + C) = AB + AC$": nul(A * (B + C) - (A * B + A * C)),
        r"$AB = BA$": nul(A * B - B * A),
        r"$(A + B)^2 = A^2 + 2AB + B^2$": nul((A + B) ** 2 - (A ** 2 + 2 * A * B + B ** 2)),
    }


def t_f1_03():
    vecteurs = [M(p) for p in product((-1, 0, 1), repeat=2)]
    familles = [list(f) for k in (1, 2, 3) for f in product(vecteurs, repeat=k)]
    rg = lambda f: M.hstack(*f).rank()
    libre = lambda f: rg(f) == len(f)
    gen = lambda f: rg(f) == 2
    base = lambda f: libre(f) and gen(f)
    pour_tout = lambda p: all(p(f) for f in familles)
    return {
        r"toute famille libre de $E$ a au plus $n$ vecteurs": pour_tout(lambda f: not libre(f) or len(f) <= 2),
        r"toute famille génératrice de $E$ a au moins $n$ vecteurs": pour_tout(lambda f: not gen(f) or len(f) >= 2),
        r"une famille libre de $n$ vecteurs de $E$ est une base": pour_tout(lambda f: not (libre(f) and len(f) == 2) or base(f)),
        r"toute famille de $n$ vecteurs de $E$ est une base": pour_tout(lambda f: len(f) != 2 or base(f)),
        "toute famille génératrice de $E$ est libre": pour_tout(lambda f: not gen(f) or libre(f)),
    }


def t_a1_02():
    A = M([[1, 1, 0], [0, 1, 1]])
    rg = A.rank()
    return {r"$f$ est surjective": rg == 2, r"$\dim \ker f = 1$": len(A.nullspace()) == 1,
            r"$f$ est injective": A.nullspace() == [], r"$\operatorname{rg} f = 3$": rg == 3,
            r"$\operatorname{Im} f$ est une droite": rg == 1}


def t_a1_03():
    A = sp.diag(1, 1, 1, 0)                       # un endomorphisme de R^4 avec dim ker = 1
    assert len(A.nullspace()) == 1
    rg, bij = A.rank(), A.det() != 0
    return {r"$\operatorname{rg} f = 3$ et $f$ n'est pas bijective": rg == 3 and not bij,
            r"$\operatorname{rg} f = 1$ et $f$ n'est pas bijective": rg == 1 and not bij,
            r"$\operatorname{rg} f = 3$ et $f$ est bijective": rg == 3 and bij,
            r"$\operatorname{rg} f = 5$ et $f$ est surjective": rg == 5 and rg == 4}


def t_b1_02():
    P = M([[1, 0], [2, 1]])                        # B' = ((1, 2), (0, 1))
    Xp = M([1, 1])                                 # (1, 3) = (1, 2) + (0, 1)
    X = M([1, 3])
    return {r"$X = PX'$": X == P * Xp, r"$X' = PX$": Xp == P * X,
            r"$X = P^T X'$": X == P.T * Xp, r"$X = P^{-1} X'$": X == P.inv() * Xp}


def t_p1_03():
    reels = lambda A: [l for l in sp.Poly(A.charpoly(lam_).as_expr(), lam_).all_roots() if l.is_real]
    diag = lambda A: A.is_diagonalizable(reals_only=True)
    def base_propre(A):
        vecs = [v for l, _, vs in A.eigenvects() if l.is_real for v in vs]
        return len(vecs) >= 2 and M.hstack(*vecs).rank() == 2
    tous = GRILLE2
    return {
        r"si $A$ a $n$ valeurs propres réelles distinctes, elle est diagonalisable":
            all(diag(A) for A in tous if len(set(reels(A))) == 2),
        r"$A$ est diagonalisable si et seulement s'il existe une base de $\mathbb{R}^n$ formée de vecteurs propres de $A$":
            all(diag(A) == base_propre(A) for A in tous),
        r"toute matrice réelle $2 \times 2$ est diagonalisable sur $\mathbb{R}$": all(diag(A) for A in tous),
        r"si $0$ est valeur propre de $A$, alors $A$ n'est pas diagonalisable": all(not diag(A) for A in tous if A.det() == 0),
        "toute matrice diagonalisable est inversible": all(A.det() != 0 for A in tous if diag(A)),
    }


# --------------------------------------------------------------------------- tests du niveau 2
def t_s2_02():
    mauvais = {mm for mm in range(-5, 6) if nb_solutions(augmentee([x_ + y_ - 1, x_ + mm * y_ - 2], [x_, y_])) == 0}
    det_nul = set(sp.solve(M([[1, 1], [1, m_]]).det(), m_))
    assert mauvais <= det_nul                       # hors des racines du déterminant : solution unique
    def test(o):
        if "aucune valeur" in o:
            return not mauvais
        return ensemble(o) == mauvais
    return test


def t_s2_03():
    aug = augmentee([x_ + y_ + z_ - 1, x_ - y_ + 3 * z_ - 3], [x_, y_, z_])
    compatible = nb_solutions(aug) != 0
    dim = 3 - aug[:, :-1].rank()
    return {"une droite": compatible and dim == 1, "un plan": compatible and dim == 2,
            "un point": compatible and dim == 0, "l'ensemble vide": not compatible}


def t_m2_03():
    A, B = M([[1, 1], [0, 1]]), M([[1, 0], [1, 1]])
    cible = (A * B).inv()
    return {r"$B^{-1} A^{-1}$": cible == B.inv() * A.inv(), r"$A^{-1} B^{-1}$": cible == A.inv() * B.inv(),
            r"$A^{-1} + B^{-1}$": cible == A.inv() + B.inv(), r"$BA$": cible == B * A}


def t_r2_01():
    rg = lambda mm: M([[1, 1, 1], [1, 2, 3], [1, 3, mm]]).rank()
    autres = [mm for mm in range(-10, 21) if mm != 5]
    return {
        r"3 si $m \neq 5$, 2 si $m = 5$": all(rg(mm) == 3 for mm in autres) and rg(5) == 2,
        r"3 pour tout $m$": all(rg(mm) == 3 for mm in autres + [5]),
        r"3 si $m \neq 5$, 1 si $m = 5$": all(rg(mm) == 3 for mm in autres) and rg(5) == 1,
        r"2 si $m \neq 5$, 3 si $m = 5$": all(rg(mm) == 2 for mm in autres) and rg(5) == 3,
    }


def t_d2_02():
    l = sp.Symbol("l")
    def toujours(f):
        return all(nul(f(A, B, n)) for A, B, n in ((GA2, GB2, 2), (GA3, GB3, 3)))
    return {
        r"$\det(AB) = \det(BA)$": toujours(lambda A, B, n: (A * B).det() - (B * A).det()),
        r"$\det(A^T) = \det A$": toujours(lambda A, B, n: A.T.det() - A.det()),
        r"$\det(A + B) = \det A + \det B$": toujours(lambda A, B, n: (A + B).det() - A.det() - B.det()),
        r"$\det(\lambda A) = \lambda \det A$": toujours(lambda A, B, n: (l * A).det() - l * A.det()),
        r"$\det(-A) = -\det A$": toujours(lambda A, B, n: (-A).det() + A.det()),
    }


def t_a2_02():
    A = A_RANG2
    dans_im = lambda u: A.row_join(M(u)).rank() == A.rank()
    return {r"$\operatorname{Im} f$ est un plan": A.rank() == 2, r"$(1, 2, 1) \in \operatorname{Im} f$": dans_im([1, 2, 1]),
            r"$(0, 0, 1) \in \operatorname{Im} f$": dans_im([0, 0, 1]), r"$f$ est injective": A.nullspace() == [],
            r"$(1, 0, 0) \in \operatorname{Im} f$": dans_im([1, 0, 0])}


def t_a2_03():
    D = derivation(3)
    attendu = (len(D.nullspace()), D.rank())
    def test(o):
        nbs = re.findall(r"= (\d+)", nettoyer(o))
        return (int(nbs[0]), int(nbs[1])) == attendu
    return test


def t_p2_03():
    A = M([[2, 1], [0, 2]])
    vp = A.eigenvals()
    return {r"2 est la seule valeur propre de $A$": set(vp) == {2},
            r"le sous-espace propre associé à 2 est une droite": len((A - 2 * I2).nullspace()) == 1,
            r"$A$ est inversible": A.det() != 0,
            r"$A$ est diagonalisable": A.is_diagonalizable(),
            r"$(0, 1)$ est un vecteur propre de $A$": propre(A)(M([0, 1]))}


def t_q2_01():
    sol = (A_MC.T * A_MC).solve(A_MC.T * Y_MC)
    def test(o):
        vals = [vers_sympy(p) for p in re.split(r"\s+et\s+", o)]
        return egal(vals[0], sol[0]) and egal(vals[1], sol[1])
    return test


# --------------------------------------------------------------------------- tests du niveau 3
def t_s3_01():
    sols = [p for p in product((0, 1), repeat=3) if (p[0] + p[1]) % 2 == 1 and (p[1] + p[2]) % 2 == 1]
    def test(o):
        return (len(sols) == sp.oo) if "infinité" in o else egal(vers_sympy(o), len(sols))
    return test


def t_s3_02():
    nb = lambda mm, bb: nb_solutions(augmentee([x_ + y_ + z_ - 1, x_ + 2 * y_ + 3 * z_ - 2, x_ + 3 * y_ + mm * z_ - bb],
                                               [x_, y_, z_]))
    ms, bs = range(-3, 9), range(-3, 7)
    return {
        r"si $m \neq 5$, il a une seule solution quel que soit $b$": all(nb(mm, bb) == 1 for mm in ms for bb in bs if mm != 5),
        r"si $m = 5$ et $b = 3$, il a une infinité de solutions": nb(5, 3) == sp.oo,
        r"si $m = 5$ et $b \neq 3$, il n'a aucune solution": all(nb(5, bb) == 0 for bb in bs if bb != 3),
        r"si $m = 5$, il n'a aucune solution quel que soit $b$": all(nb(5, bb) == 0 for bb in bs),
        r"si $b = 3$, il a une infinité de solutions quel que soit $m$": all(nb(mm, 3) == sp.oo for mm in ms),
    }


def t_s3_03():
    eqs = [2 * x_ + y_ - z_ - 1, 4 * x_ + 2 * y_ + z_ - 8, x_ - y_ + z_ - 2]
    nb = nb_solutions(augmentee(eqs, [x_, y_, z_]))
    def test(o):
        if "aucune" in o:
            return nb == 0
        if "infinité" in o:
            return nb == sp.oo
        return nb == 1 and egal(lire(o), solution_unique(eqs, [x_, y_, z_]))
    return test


def t_m3_02():
    A, B = GA2, GB2
    inversible_et_idempotente = [X for X in grille2((-2, -1, 0, 1, 2)) if X * X == X and X.det() != 0]
    paires_ab_i = [(X, X.inv()) for X in GRILLE2 if X.det() != 0]
    contre_ab = (M([[1, 0], [0, 0]]), M([[0, 0], [0, 1]]))
    contre_a2 = M([[0, 1], [0, 0]])
    return {
        r"si $AB = I_n$, alors $BA = I_n$": all(Y * X == I2 for X, Y in paires_ab_i)
            and len(sp.solve(list(GA2 * GB2 - I2), list(GB2), dict=True)) == 1,
        r"$\operatorname{tr}(AB) = \operatorname{tr}(BA)$": nul((A * B).trace() - (B * A).trace()),
        r"si $A^2 = A$ et $A$ est inversible, alors $A = I_n$": inversible_et_idempotente == [I2],
        r"si $AB = 0$, alors $A = 0$ ou $B = 0$": not ((contre_ab[0] * contre_ab[1]).is_zero_matrix
                                                         and not contre_ab[0].is_zero_matrix and not contre_ab[1].is_zero_matrix),
        r"si $A^2 = 0$, alors $A = 0$": not ((contre_a2 ** 2).is_zero_matrix and not contre_a2.is_zero_matrix),
    }


def t_r3_01():
    exemples = [M([[1, 0], [0, 1], [1, 1], [2, -1], [0, 3]]) * M([[1, 2, 0], [0, 1, 1]]),
                M([[1, 1], [2, 0], [0, 0], [1, -1], [3, 1]]) * M([[1, 0, 1], [1, 1, 0]])]
    assert all(A.shape == (5, 3) and A.rank() == 2 for A in exemples)
    rangs = {(A.T * A).rank() for A in exemples}
    assert len(rangs) == 1
    return val(rangs.pop())


def t_r3_02():
    exemples = [(M([1, 2, 0, -1]), M([0, 3, 1, 1])), (M([1, 1, 1]), M([2, 0, -1])), (M([0, 5]), M([1, 0]))]
    def test(o):
        e = vers_sympy(o)
        return all(egal(e.subs(n_, u.shape[0]), (u * v.T).rank()) for u, v in exemples)
    return test


def t_d3_03():
    S = M(3, 3, lambda i, j: 0 if i == j else (sp.Symbol(f"s{i}{j}") if i < j else -sp.Symbol(f"s{j}{i}")))
    assert S.T == -S
    d = sp.expand(S.det())
    return {"0": d == 0, "1": d == 1, "-1": d == -1, "impossible à dire sans ses coefficients": d.free_symbols != set()}


def t_e3_01():
    u0, u1 = sp.symbols("u0 u1")
    termes = [u0, u1]
    for _ in range(8):
        termes.append(termes[-1] + 2 * termes[-2])
    dim = M(termes).jacobian([u0, u1]).rank()      # (u0, u1) ↦ suite : injective, et toute solution est atteinte
    def test(o):
        return (dim == sp.oo) if "infinie" in o else egal(vers_sympy(o), dim)
    return test


def t_e3_02():
    F, G = M([[1, 1, 1]]), M([[1, -1, 2]])
    inter = F.col_join(G)
    assert len(inter.nullspace()) == 1
    def test(o):
        u = lire(re.search(r"\$([^$]*)\$", o).group(1))
        return not u.is_zero_matrix and (inter * u).is_zero_matrix
    return test


def t_f3_01():
    X = sp.Symbol("X")
    a, b, c = sp.symbols("ca cb cc")
    sol = sp.solve(sp.Poly(a + b * (X - 1) + c * (X - 1) ** 2 - X ** 2, X).all_coeffs(), [a, b, c])
    return val(M([sol[a], sol[b], sol[c]]))


def t_f3_02():
    n = 4
    S = M(n, n, lambda i, j: sp.Symbol(f"q{i}{j}"))
    variables = list(S)
    contraintes = [e for e in (S - S.T) if e != 0]
    rang = sp.linear_eq_to_matrix(contraintes, variables)[0].rank()
    return val(len(variables) - rang)


def t_f3_03():
    X = sp.Symbol("X")
    fonctions = [sp.cos(X) ** 2, sp.sin(X) ** 2, sp.Integer(1)]
    points = [0, sp.pi / 2, sp.pi / 3, sp.pi / 4, sp.pi / 6]
    rg = M([[f.subs(X, p) for f in fonctions] for p in points]).rank()
    relation = sp.simplify(fonctions[0] + fonctions[1] - fonctions[2]) == 0
    assert relation == (rg < 3)
    return {"liée, et elle engendre un espace de dimension 2": rg < 3 and rg == 2,
            "libre, car aucune n'est multiple d'une autre": rg == 3,
            "liée, et elle engendre un espace de dimension 1": rg < 3 and rg == 1,
            "libre, et elle engendre un espace de dimension 3": rg == 3}


def t_a3_02():
    A = M([[1, -1], [1, -1]])
    assert (A * A).is_zero_matrix
    im, ker = A.columnspace(), A.nullspace()
    meme = M.hstack(*im, *ker).rank() == len(im) == len(ker)
    return {r"$\operatorname{Im} f = \ker f$": meme, r"$\operatorname{rg} f = 1$": A.rank() == 1,
            r"$A + I_2$ est inversible": (A + I2).det() != 0, r"$f$ est l'application nulle": A.is_zero_matrix,
            r"$f$ est injective": ker == []}


def t_a3_03():
    exemples = [(M([[1, 0, 0, 1], [0, 1, 0, 2], [0, 0, 1, 3]]), M([[1, 1, 0], [0, 1, 1]])),
                (M([[2, 1, 0, 0], [1, 1, 1, 0], [0, 0, 1, 1]]), M([[1, 0, 2], [3, 1, 0]]))]
    assert all(f.rank() == 3 and g.rank() == 2 for f, g in exemples)
    rangs = {(g * f).rank() for f, g in exemples}
    assert len(rangs) == 1
    return val(rangs.pop())


def t_b3_01():
    P = M([[1, 0], [2, 1]])
    A = M([[1, 2], [0, 3]])
    B = P.inv() * A * P
    GP = generique(2, "p")
    GB = GP.inv() * GA2 * GP
    rangs_invariants = all((Pk.inv() * Ak * Pk).rank() == Ak.rank()
                           for Ak in GRILLE2[::7] for Pk in (P, M([[1, 1], [0, 1]]), M([[0, 1], [1, 0]])))
    return {"la diagonale": [A[0, 0], A[1, 1]] != [B[0, 0], B[1, 1]],
            "la trace": not nul(GB.trace() - GA2.trace()),
            "le déterminant": not nul(GB.det() - GA2.det()),
            "le rang": not rangs_invariants}


def t_b3_02():
    E = [M(2, 2, lambda i, j: 1 if (i, j) == pos else 0) for pos in ((0, 0), (0, 1), (1, 0), (1, 1))]
    coord = lambda X: M([X[0, 0], X[0, 1], X[1, 0], X[1, 1]])
    return val(M.hstack(*[coord(e.T) for e in E]))


def t_p3_01():
    reelles = {l for l in sp.roots(R90.charpoly(lam_).as_expr(), lam_) if l.is_real}
    return {"aucune": reelles == set(), r"$1$ et $-1$": reelles == {1, -1}, r"$0$": reelles == {0},
            r"$i$ et $-i$": reelles == {sp.I, -sp.I}}


def t_p3_02():
    diag = lambda aa: M([[1, aa, 0], [0, 1, 0], [0, 0, 2]]).is_diagonalizable()
    valeurs = range(-5, 6)
    ok = {aa for aa in valeurs if diag(aa)}
    return {r"seulement pour $a = 0$": ok == {0}, r"pour tout réel $a$": ok == set(valeurs),
            r"pour aucun réel $a$": ok == set(), r"seulement pour $a \neq 0$": ok == set(valeurs) - {0}}


def t_g3_01():
    compo = SX * SDIAG
    return {r"la rotation d'angle $-\frac{\pi}{2}$": compo == rot(-sp.pi / 2),
            r"la rotation d'angle $\frac{\pi}{2}$": compo == rot(sp.pi / 2),
            r"la symétrie par rapport à la droite $y = -x$": compo == M([[0, -1], [-1, 0]]),
            "l'identité": compo == I2}


def t_k3_01():
    r = sp.symbols("r1:4")
    rv = M(r)
    d = R(1, 2)
    sol = sp.solve(list(rv - ((1 - d) / 3 * M([1, 1, 1]) + d * M_WEB * rv)), r, dict=True)[0]
    v = M([sol[s] for s in r])
    assert sum(v) == 1
    return val(v)


def t_c3_01():
    y = M([int(c) for c in "1011000"])
    s = mod2(H_HAM * y)
    pos = int("".join(str(b) for b in s), 2)
    c = list(y)
    if pos:
        c[pos - 1] = 1 - c[pos - 1]
    assert mod2(H_HAM * M(c)).is_zero_matrix
    return bits("".join(str(b) for b in c))


def c1_01():
    mot = "101"
    return bits(mot + str(sum(int(b) for b in mot) % 2))


def q3_01():
    yv, u = M([1, 2, 3]), M([1, 1, 1])
    return val((yv.dot(u) / u.dot(u)) * u)


A_D03 = M([[2, 1, 0], [0, 1, 1], [1, 0, 1]])           # det 3 ; on prend des matrices de déterminant imposé
A_DET3 = M([[1, 2, 0], [0, 3, 1], [0, 0, 1]])
B_DETm2 = M([[-2, 1, 0], [0, 1, 0], [0, 4, 1]])
A_DET4 = M([[2, 1, 0], [0, 2, 1], [0, 0, 1]])
A_DET2 = M([[2, 1, 0], [0, 1, 0], [0, 0, 1]])
assert (A_DET3.det(), B_DETm2.det(), A_DET4.det(), A_DET2.det()) == (3, -2, 4, 2)


def d1_03():
    B = A_DET4.copy()
    B.row_swap(0, 1)
    B[2, :] = 3 * B[2, :]
    return val(B.det())


def d0_03():
    return val(sp.simplify((2 * GA3).det() / GA3.det()) * 5)


TESTS = {
    # Niveau 0
    "s0-01": val(solution_unique([x_ + y_ - 5, x_ - y_ - 1], [x_, y_])),
    "s0-02": val(augmentee([2 * x_ - y_ - 3, x_ + 4 * y_], [x_, y_])),
    "s0-03": val(solution_unique([x_ + 2 * y_ - z_ - 4, y_ + z_ - 3, 2 * z_ - 4], [x_, y_, z_])),
    "m0-01": val(M([[1, 2], [0, 1]]) * M([3, 4])),
    "m0-02": taille((sp.zeros(2, 3) * sp.zeros(3, 4)).shape),
    "m0-03": val(M([[1, 2, 3], [4, 5, 6]]).T),
    "m0-04": val(2 * M([[1, 0], [2, -1]]) - M([[3, 1], [0, 2]])),
    "m0-05": val(M([[2, 1], [5, 3]]).inv()),
    "r0-01": val(M([[1, 2, 3], [2, 4, 6], [0, 0, 1]]).rank()),
    "r0-02": affirm(t_r0_02()),
    "d0-01": val(M([[3, 1], [4, 2]]).det()),
    "d0-02": val(M([[2, 5, 7], [0, 3, 1], [0, 0, -1]]).det()),
    "d0-03": d0_03(),
    "d0-04": val((A_DET3 * B_DETm2).det()),
    "e0-01": affirm(t_e0_01()),
    "e0-02": val(len(sp.zeros(2, 3))),
    "f0-01": affirm(t_f0_01()),
    "f0-02": affirm(t_f0_02()),
    "f0-03": affirm(t_f0_03()),
    "a0-01": lin_fonction,
    "a0-02": pred(lambda u: not u.is_zero_matrix and (M([[1, -1], [2, -2]]) * u).is_zero_matrix),
    "a0-03": val(len(M([[1, 0, 0, 2, 1], [0, 1, 0, 1, 1], [0, 0, 1, 0, 3]]).nullspace())),
    "b0-01": val(M([x_ + 2 * y_, -x_ + 3 * y_]).jacobian([x_, y_])),
    "b0-02": taille(M([x_ + y_, y_ - z_]).jacobian([x_, y_, z_]).shape),
    "p0-01": ens(M([[3, 7], [0, -1]]).eigenvals().keys()),
    "p0-02": pred(propre(M([[2, 1], [1, 2]]))),
    "g0-01": val(rot(sp.pi / 2)),
    "g0-02": val(M([2 * x_, y_]).jacobian([x_, y_])),
    "k0-01": val(M([[R(1, 2), R(1, 2)]]) * P_MK),
    "c0-01": val(mod2(M([[1, 1, 0], [0, 1, 1], [1, 0, 1]]) * M([1, 1, 0]))),
    # Niveau 1
    "s1-01": affirm(t_s1_01()),
    "s1-02": t_s1_02(),
    "s1-03": t_s1_03(),
    "m1-01": val(M([[1, 2], [3, 4]]) * M([[0, 1], [1, 0]])),
    "m1-02": affirm(t_m1_02()),
    "m1-03": val(M([[4, 2], [3, 2]]).inv()),
    "m1-04": val(M([[1, 1], [0, 1]]) ** 5),
    "r1-01": val(M([[1, 2, 0, 1], [2, 4, 1, 3], [3, 6, 1, 4]]).rank()),
    "r1-02": ens(sp.solve(M([[1, a_], [a_, 4]]).det(), a_)),
    "d1-01": val(M([[1, 2, 0], [3, 1, 2], [0, 1, 1]]).det()),
    "d1-02": val((A_DET3.inv() * B_DETm2).det()),
    "d1-03": d1_03(),
    "e1-01": val(len(M([[1, 1, 1]]).nullspace())),
    "e1-02": affirm({
        "les matrices de trace nulle": sous_espace_mat(lambda A: A.trace() == 0),
        "les matrices inversibles": sous_espace_mat(lambda A: A.det() != 0),
        "les matrices de déterminant nul": sous_espace_mat(lambda A: A.det() == 0),
        "les matrices à coefficients positifs ou nuls": sous_espace_mat(lambda A: all(c >= 0 for c in A)),
    }),
    "f1-01": val(M([[1, 1], [1, -1]]).inv() * M([3, 1])),
    "f1-02": lambda o: M([[1, 3], [2, vers_sympy(o)]]).det() == 0,
    "f1-03": affirm(t_f1_03()),
    "a1-01": base_de(M([[1, 1, 0], [0, 1, 1]])),
    "a1-02": affirm(t_a1_02()),
    "a1-03": affirm(t_a1_03()),
    "b1-01": val(derivation(2)),
    "b1-02": affirm(t_b1_02()),
    "p1-01": ens(M([[4, 1], [2, 3]]).eigenvals().keys()),
    "p1-02": pred(propre(M([[4, 1], [2, 3]]), 5)),
    "p1-03": affirm(t_p1_03()),
    "g1-01": val(SX * R90),
    "g1-02": val(homogene([x_ + 3, y_ - 2])),
    "k1-01": val(stationnaire_ligne(P_MK)),
    "c1-01": c1_01(),
    "q1-01": val(A_MC.T * A_MC),
    # Niveau 2
    "s2-01": val(solution_unique(SYS3, [x_, y_, z_])),
    "s2-02": t_s2_02(),
    "s2-03": affirm(t_s2_03()),
    "m2-01": val(M([[1, 0, 0], [2, 1, 0], [0, 3, 1]]).inv()),
    "m2-02": val(M([[0, 1, 2], [0, 0, 3], [0, 0, 0]]) ** 2),
    "m2-03": affirm(t_m2_03()),
    "r2-01": affirm(t_r2_01()),
    "r2-02": val(M([[1, 0, 1, 0], [0, 1, 0, 1], [1, 1, 1, 1], [1, -1, 1, -1]]).rank()),
    "d2-01": val(M([[1, 2, 3], [4, 5, 6], [7, 8, 10]]).det()),
    "d2-02": affirm(t_d2_02()),
    "d2-03": val((3 * A_DET2.inv() * A_DET2.T).det()),
    "e2-01": val(M.hstack(M([1, 0, 1]), *M([[1, 1, 1]]).nullspace()).rank()),
    "e2-02": base_de(M([[1, 1, 0, 0], [0, 0, 1, -1]])),
    "f2-01": pred(lambda w: M.hstack(M([1, 1, 0]), M([0, 1, 1]), w).det() != 0),
    "f2-02": val(M([[1, 1, 0], [0, 1, 1], [1, 0, -1]]).rank()),
    "f2-03": val(M([[1, 1, 1], [0, 1, 1], [0, 0, 1]]).inv() * M([2, 3, 4])),
    "a2-01": base_de(A_RANG2),
    "a2-02": affirm(t_a2_02()),
    "a2-03": t_a2_03(),
    "b2-01": val(M([[1, 1], [-1, 0]]).inv() * M([[3, 1], [0, 2]]) * M([[1, 1], [-1, 0]])),
    "b2-02": val(M([[1, 1], [1, -1]]) * sp.diag(2, 0) * M([[1, 1], [1, -1]]).inv()),
    "p2-01": val(M([[1, 1], [1, -1]]).inv() * M([[1, 2], [2, 1]]) * M([[1, 1], [1, -1]])),
    "p2-02": val(M([[1, 2], [2, 1]]) ** 3),
    "p2-03": affirm(t_p2_03()),
    "g2-01": val(homogene([x_ + 2, y_]) * homogene([-y_, x_])),
    "g2-02": val(2 * abs(M([[3, 1], [2, 2]]).det())),
    "k2-01": val((P_MK ** 2)[0, 1]),
    "k2-02": val(colonne_normalisee(M_WEB)),
    "c2-01": val(sum(1 for xx in product((0, 1), repeat=5)
                     if mod2(M([[1, 1, 0, 0, 1], [0, 1, 1, 1, 0]]) * M(xx)).is_zero_matrix)),
    "q2-01": t_q2_01(),
    # Niveau 3
    "s3-01": t_s3_01(),
    "s3-02": affirm(t_s3_02()),
    "s3-03": t_s3_03(),
    "m3-01": val(M([[1, 1], [0, 0]]) ** 100),
    "m3-02": affirm(t_m3_02()),
    "m3-03": val(M([[1, 1, 0], [0, 1, 1], [0, 0, 1]]).inv()),
    "r3-01": t_r3_01(),
    "r3-02": t_r3_02(),
    "d3-01": val(M([[1, 1, 1, 1], [1, 2, 2, 2], [1, 2, 3, 3], [1, 2, 3, 4]]).det()),
    "d3-02": ens(sp.solve(M([[lam_, 1, 1], [1, lam_, 1], [1, 1, lam_]]).det(), lam_)),
    "d3-03": affirm(t_d3_03()),
    "e3-01": t_e3_01(),
    "e3-02": t_e3_02(),
    "f3-01": t_f3_01(),
    "f3-02": t_f3_02(),
    "f3-03": affirm(t_f3_03()),
    "a3-01": val(I3 - M([1, 1, 1]) * M([1, 1, 1]).T / 3),
    "a3-02": affirm(t_a3_02()),
    "a3-03": t_a3_03(),
    "b3-01": affirm(t_b3_01()),
    "b3-02": t_b3_02(),
    "p3-01": affirm(t_p3_01()),
    "p3-02": affirm(t_p3_02()),
    "p3-03": ens(sp.solve(lam_ ** 2 - 5 * lam_ + 6, lam_)),
    "p3-04": ens(M([[1, 1], [1, 0]]).eigenvals().keys()),
    "g3-01": affirm(t_g3_01()),
    "g3-02": val(sp.diag(rot(sp.pi / 2), 1)),
    "k3-01": t_k3_01(),
    "c3-01": t_c3_01(),
    "q3-01": q3_01(),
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
            vals = [comparable(o) for o in q["options"]]
        except Exception:
            vals = None
        if vals and all(v is not None for v in vals):
            for (i, a), (j, b) in combinations(enumerate(vals), 2):
                if egal(a, b):
                    return f"options {i + 1} et {j + 1} ont la même valeur"
    return None


def comparable(o):
    """Valeur d'une option pour repérer deux options égales (None : option rédigée, non comparable)."""
    if re.search(r"\s(?:et|ou)\s", o):
        valeurs = [sp.nsimplify(vers_sympy(p)) for p in re.split(r"\s(?:et|ou)\s", o.replace("seulement", ""))]
        return M(valeurs if "=" in o and " et " in o else sorted(set(valeurs), key=sp.default_sort_key))
    if re.fullmatch(r"\d+ \\times \d+", nettoyer(o)) or re.search(r"[A-Z]", nettoyer(o).replace("\\begin", "").replace("\\end", "")):
        return None
    v = lire(o)
    return v if isinstance(v, sp.MatrixBase) or not v.free_symbols else None


def mutants(q):
    """Réponses faussées exprès : chaque distracteur pris pour bonne réponse."""
    fausses = [o for o in q["options"] if o not in q["reponses"]]
    for f in fausses:
        mu = copy.deepcopy(q)
        mu["reponses"] = [f] if not q["multi"] else q["reponses"][1:] + [f]
        yield mu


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
            for mu in mutants(q):
                total += 1
                if controler(mu):
                    detectes += 1
                else:
                    survivants.append(f"{q['id']} : réponse faussée {mu['reponses']} non détectée")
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
