"""Vérifie chaque réponse du pack « Seconde — automatismes et fonctions » par calcul exact (sympy, fractions).

Principe : pour chaque question, un test indépendant, écrit ici à partir de l'énoncé, est appliqué à
CHAQUE option, lue telle qu'elle s'affiche dans pack.json (LaTeX léger → expression sympy ; phrases →
petit modèle formel : table de vérité, implication testée sur une grille, etc.). L'ensemble des options
qui passent le test doit être exactement l'ensemble des bonnes réponses déclarées :
- la bonne réponse est juste ;
- aucun distracteur n'est juste aussi (pas de question à deux bonnes réponses) ;
- pour un trèfle ☘, toutes les bonnes réponses et elles seules.
Les programmes Python des énoncés sont extraits de pack.json et EXÉCUTÉS (ce qui est affiché est testé).
Puis un test de mutation : pour chaque question, chaque distracteur est déclaré « bonne réponse » à la
place de la vraie (réponse faussée exprès) ; le vérificateur doit refuser chacun de ces mutants.

Usage : python verifier_calculs.py [pack.json]      (code de sortie 0 si tout passe)
        python verifier_calculs.py --fausser p1-02    (démontre la détection sur une question faussée)
"""
from __future__ import annotations

import contextlib
import copy
import html
import io
import json
import random
import re
import sys
from itertools import combinations, product
from math import gcd
from pathlib import Path

import sympy as sp
from sympy.parsing.sympy_parser import (implicit_multiplication_application, parse_expr,
                                        standard_transformations)

ICI = Path(__file__).resolve().parent
x, y, t, d, v, T, g, n, a, k, p = sp.symbols("x y t d v T g n a k p", real=True)
LOCAUX = {"x": x, "y": y, "t": t, "d": d, "v": v, "T": T, "g": g, "n": n, "a": a, "k": k, "p": p,
          "pi": sp.pi, "sqrt": sp.sqrt, "Abs": sp.Abs, "Rational": sp.Rational, "oo": sp.oo}
TRANSFO = standard_transformations + (implicit_multiplication_application,)
R = sp.Rational

# --------------------------------------------------------------------------- lecture des options
UNITES = r"(m/s|°F|°C|cm²|cm³|m²|cm|min|€|Go|L|h|m)"


def nettoyer(texte: str) -> str:
    s = html.unescape(re.sub(r"<[^>]+>", "", texte)).replace("$", "").replace("−", "-").replace("\u00a0", " ")
    s = re.sub(r"\\[,;!]", " ", s).replace(r"\ ", " ")
    s = s.replace("{,}", ".").replace(r"\dfrac", r"\frac")
    s = re.sub(r"(\d),(\d)", r"\1.\2", s)
    s = re.sub(r"(\d) (?=\d{3}\b)", r"\1", s)          # séparateur de milliers « 72 000 »
    return re.sub(r"\s+", " ", s).strip()


def vers_sympy(texte: str) -> sp.Expr:
    """Écriture affichée → expression sympy exacte."""
    s = nettoyer(texte)
    s = re.sub(r"^[a-zA-Z](\([a-z]\))?\s*=\s*", "", s)   # « x = », « y = », « k = »
    s = re.sub(r"\s*" + UNITES + r"\s*$", "", s)
    s = s.replace("%", "/100").replace(r"\left", "").replace(r"\right", "").replace(r"\pi", " pi ")
    s = re.sub(r"\|([^|]*)\|", r" Abs(\1)", s)
    for _ in range(4):
        s = re.sub(r"\\sqrt\{([^{}]*)\}", r" sqrt(\1)", s)
        s = re.sub(r"\\frac\{([^{}]*)\}\{([^{}]*)\}", r"((\1)/(\2))", s)
    s = s.replace(r"\times", "*").replace(r"\div", "/").replace(r"\cdot", "*")
    s = re.sub(r"\^\{([^{}]*)\}", r"**(\1)", s)
    s = re.sub(r"\^(\w)", r"**\1", s)
    s = re.sub(r"(\d+\.\d+)", r"Rational('\1')", s)
    if re.search(r"[\\{}]", s):
        raise ValueError(f"illisible : {texte!r} → {s!r}")
    return parse_expr(s, local_dict=dict(LOCAUX), transformations=TRANSFO)


def egal(u, w) -> bool:
    return sp.simplify(sp.nsimplify(u) - sp.nsimplify(w)) == 0


def point(texte: str):
    m = re.match(r"\(\s*(.+?)\s*;\s*(.+?)\s*\)$", nettoyer(texte))
    return vers_sympy(m.group(1)), vers_sympy(m.group(2))


def parties(texte: str) -> set:
    """« a et b », « a seulement », « aucune solution » → ensemble de valeurs."""
    s = nettoyer(texte)
    if "aucune" in s:
        return set()
    s = s.replace("seulement", "")
    return {sp.nsimplify(vers_sympy(q)) for q in s.split(" et ")}


# --- ensembles de réels (intervalles, inégalités) comparés à la vérité sur une grille de rationnels
GRILLE = [R(k_, 4) for k_ in range(-80, 81)] + [R(-1000), R(1000)]


def relation(texte: str, var=x):
    """« x \\geq 0 », « 0 \\leq g \\leq 18 », « |T - 25| \\leq 1.5 », « x^2 = 9 » → prédicat sur un nombre."""
    s = nettoyer(texte).replace(r"\geq", ">=").replace(r"\leq", "<=")
    bouts = re.split(r"(<=|>=|<|>|=)", s)
    termes, ops = bouts[0::2], bouts[1::2]
    exprs = [vers_sympy(tt) for tt in termes]

    def vrai(val):
        vals = [e.subs(var, val) for e in exprs]
        if any(not w.is_finite or not w.is_real for w in vals):
            return False
        return all({"<": u < w, ">": u > w, "<=": u <= w, ">=": u >= w, "=": sp.Eq(u, w)}[op] == True  # noqa: E712
                   for u, op, w in zip(vals, ops, vals[1:]))
    return vrai


def condition(texte: str):
    s = nettoyer(texte).replace(r"+\infty", "oo").replace(r"-\infty", "-oo").replace(r"\cup", "∪")
    if "tous les réels" in s:
        return lambda val: True
    if s.startswith(("[", "]")):                      # réunion d'intervalles
        morceaux = []
        for it in s.split("∪"):
            m = re.match(r"\s*([\[\]])\s*(.+?)\s*;\s*(.+?)\s*([\[\]])\s*$", it)
            u, w = vers_sympy(m.group(2)), vers_sympy(m.group(3))
            morceaux.append((u, m.group(1) == "[", w, m.group(4) == "]"))
        return lambda val: any((val > u or (fu and val == u)) and (val < w or (fw and val == w))
                               for u, fu, w, fw in morceaux)
    return relation(texte)


def meme_ensemble(verite, grille=GRILLE):
    return lambda o: all(bool(condition(o)(val)) == bool(verite(val)) for val in grille)


def coefficient(texte: str):
    s = nettoyer(texte)
    if "ne change pas" in s:
        return R(1)
    q = R(re.search(r"(\d+(?:\.\d+)?)\s*%", s).group(1)) / 100
    if "baisse" in s or s.startswith("-"):
        return 1 - q
    if "augment" in s or "hausse" in s or s.startswith("+"):
        return 1 + q
    raise ValueError(texte)


# --------------------------------------------------------------------------- types de tests
def val(attendu):
    return lambda o: egal(vers_sympy(o), attendu)


def pred(f):
    return lambda o: bool(f(sp.nsimplify(vers_sympy(o))))


def expr(f):
    return lambda o: egal(vers_sympy(o), f)


def ensemble(sols):
    return lambda o: parties(o) == {sp.nsimplify(s_) for s_ in sols}


def scientifique(attendu):
    def test(o):
        m = re.match(r"\s*(-?[\d.]+)\s*\\times\s*10\^\{(-?\d+)\}", nettoyer(o))
        return m is not None and 1 <= abs(R(m.group(1))) < 10 and egal(vers_sympy(o), attendu)
    return test


def table_de_sens(sens: dict):
    """Options en phrases : chaque phrase est traduite à la main en un calcul (lambda sans argument)."""
    def test(o):
        cle = nettoyer(o)
        if cle not in sens:
            raise ValueError(f"phrase sans traduction : {cle!r}")
        return bool(sens[cle]())
    return test


# --------------------------------------------------------------------------- outils de calcul
def mediane(serie):
    s_, m = sorted(serie), len(serie)
    return R(s_[m // 2]) if m % 2 else R(s_[m // 2 - 1] + s_[m // 2], 2)


def programme(q) -> str:
    """Le plus long bloc de lignes <code>…</code> consécutives de l'énoncé, en texte Python."""
    blocs, courant, reste = [], [], q["enonce"]
    for m in re.finditer(r"<code>(.*?)</code>(<br>)?", reste):
        courant.append(html.unescape(m.group(1)).replace("\u00a0", " "))
        if not m.group(2) or not reste[m.end():].startswith("<code>"):
            blocs.append(courant)
            courant = []
    return "\n".join(max(blocs, key=len))


def executer(q, appel=None):
    """Exécute le programme de l'énoncé ; renvoie (variables, texte affiché, valeur de l'appel)."""
    env: dict = {}
    sortie = io.StringIO()
    with contextlib.redirect_stdout(sortie):
        exec(programme(q), env)  # noqa: S102  (code écrit par nous, affiché dans la page)
        res = eval(appel, env) if appel else None  # noqa: S307
    return env, sortie.getvalue().strip(), res


QUESTIONS_PAR_ID: dict = {}


def py_affiche():
    """Test : l'option est ce que le programme affiche."""
    def test(o, q=None):
        return egal(vers_sympy(o), sp.nsimplify(executer(q)[1]))
    test.avec_question = True
    return test


def py_variable(nom):
    def test(o, q=None):
        return egal(vers_sympy(o), sp.nsimplify(executer(q)[0][nom]))
    test.avec_question = True
    return test


def py_appel(appel):
    def test(o, q=None):
        return egal(vers_sympy(o), sp.nsimplify(executer(q, appel)[2]))
    test.avec_question = True
    return test


def py_appel_exact(appel):
    """L'option doit être écrite exactement comme Python écrit le résultat (12.0 n'est pas 12)."""
    def test(o, q=None):
        return nettoyer(o) == repr(executer(q, appel)[2])
    test.avec_question = True
    return test


def py_type(o, q=None):
    types = {"un flottant": float, "un entier": int, "une chaîne de caractères": str, "un booléen": bool}
    env = executer(q)[0]
    return type(env["x"]) is types[nettoyer(o)]


py_type.avec_question = True


def py_experience(o, q=None):
    """Simule l'appel avec 5 graines ; chaque phrase donne une prédiction calculée à part."""
    for graine in range(5):
        random.seed(graine)
        env = executer(q)[0]
        random.seed(graine)
        res = env["experience"]()
        random.seed(graine)
        tirages = [random.randint(1, 6) for _ in range(100)]
        nb6 = tirages.count(6)
        predictions = {
            "la fréquence des 6 sur 100 lancers": R(nb6, 100),
            "la probabilité exacte d'obtenir 6": R(1, 6),
            "le nombre de 6 obtenus sur 100 lancers": nb6,
            "le nombre de lancers faits avant le premier 6": tirages.index(6) if 6 in tirages else 100,
        }
        if not egal(sp.nsimplify(res), predictions[nettoyer(o)]):
            return False
    return True


py_experience.avec_question = True


# k0-01 : table de vérité. P = « Léa a 15 ans », Q = « Léa joue au foot ».
ATOMES = {"Léa a 15 ans": lambda P, Q: P, "Léa n'a pas 15 ans": lambda P, Q: not P,
          "Léa joue au foot": lambda P, Q: Q, "Léa ne joue pas au foot": lambda P, Q: not Q}


def negation_k01(o):
    s = nettoyer(o)
    for mot, op in ((" ou ", any), (" et ", all)):
        if mot in s:
            parts = s.split(mot)
            break
    else:
        parts, op = [s], all
    f = [ATOMES[q_] for q_ in parts]
    return all(op(h(P, Q) for h in f) == (not (P and Q)) for P, Q in product([True, False], repeat=2))


# k2-01 : réciproque. M = « multiple de 6 », P = « pair ».
def reciproque_k21(o):
    s = nettoyer(o)
    m = re.match(r"« Si un entier (.+?), alors il (.+?) » : elle est (vraie|fausse)$", s)
    hyp, concl, annonce = m.groups()

    def atome(txt):
        neg = "n'est pas" in txt
        base = "M" if "multiple de 6" in txt else "P"
        return base, neg
    tests = {"M": lambda e: e % 6 == 0, "P": lambda e: e % 2 == 0}
    (bh, nh), (bc, nc) = atome(hyp), atome(concl)
    est_reciproque = (bh, nh, bc, nc) == ("P", False, "M", False)     # phrase de départ : M ⇒ P
    vraie = all((not (tests[bh](e) != nh)) or (tests[bc](e) != nc) for e in range(1, 200))
    return est_reciproque and (vraie == (annonce == "vraie"))


# k3-01 : implications sur une grille de réels.
def implication_k31(o):
    s = nettoyer(o)
    m = re.match(r"Si (.+), alors (.+)$", s)
    h, c = relation(m.group(1)), relation(m.group(2))
    grille = GRILLE + [R(-4), R(-3), R(3), R(4)]
    return all((not h(val)) or c(val) for val in grille)


# r0-02 : sens de variation lu dans la phrase, contrôlé sur des points de chaque intervalle.
def variations_carre(o):
    for morceau in nettoyer(o).split(", puis "):
        m = re.match(r"(dé)?croissante sur (.+)$", morceau)
        dedans = condition(m.group(2))
        pts = [val for val in GRILLE[:-2] if dedans(val)]
        f = [val ** 2 for val in pts]
        ok = all(u >= w for u, w in zip(f, f[1:])) if m.group(1) else all(u <= w for u, w in zip(f, f[1:]))
        if not ok:
            return False
    return True


def non_definie_en_0(o):
    e = vers_sympy(nettoyer(o).split(r"\mapsto")[-1])
    return not e.subs(x, 0).is_finite


def domaine_f23(o):
    s = nettoyer(o)
    if "privé de" in s:
        interdit = vers_sympy(s.split("privé de")[-1])
        dedans = lambda val: val != interdit   # noqa: E731
    else:
        dedans = condition(o)
    return all(dedans(val) == (val != 5) for val in GRILLE)


def irreductible(attendu):
    def test(o):
        m = re.match(r"\\frac\{(\d+)\}\{(\d+)\}$", nettoyer(o))
        return m is not None and gcd(int(m.group(1)), int(m.group(2))) == 1 and egal(vers_sympy(o), attendu)
    return test


def comparaison_carre(o):
    s = nettoyer(o)
    if "comparer" in s:
        return False                                  # on PEUT comparer : il suffit de calculer
    s = re.sub(r"f\(([^()]*)\)", r"((\1)**2)", s)
    gauche, op, droite = re.split(r"\s*([<>=])\s*", s)
    u, w = parse_expr(gauche), parse_expr(droite)
    return {"<": u < w, ">": u > w, "=": sp.Eq(u, w)}[op] == True  # noqa: E712


def operations_p23(o):
    s = nettoyer(o)
    regles = [
        (r"multiplier le prix par ([\d.]+), puis diviser par ([\d.]+)$", lambda m: p * R(m[1]) / R(m[2])),
        (r"multiplier le prix par ([\d.]+)$", lambda m: p * R(m[1])),
        (r"ajouter au prix la moitié du prix$", lambda m: p + p / 2),
        (r"ajouter ([\d.]+) € au prix$", lambda m: p + R(m[1])),
    ]
    for motif, f in regles:
        if m := re.match(motif, s):
            return egal(f(m), R(3, 2) * p)
    raise ValueError(o)


def odd_toujours(o):
    e = vers_sympy(o)
    return all(int(e.subs(n, m)) % 2 == 1 for m in range(-21, 22, 2))


def ordre_r31(o):
    vals = [vers_sympy(q_).subs(a, R(7, 10)) for q_ in nettoyer(o).split("<")]
    return all(sp.N(u) < sp.N(w) for u, w in zip(vals, vals[1:]))


# Tableau du club (b3-02) : S = Seconde (ligne), C = en club (colonne).
CLUB = {(True, True): 30, (True, False): 90, (False, True): 50, (False, False): 30}


def eff(S=None, C=None):
    return sum(m for (s_, c_), m in CLUB.items() if S in (None, s_) and C in (None, c_))


def proba_club(o):
    gauche, droite = nettoyer(o).split("=")
    annonce = vers_sympy(droite)
    gauche = gauche.strip()
    if m := re.match(r"P_(\w)\((\w)\)$", gauche):
        sachant, ev = m.groups()
        cond = {sachant: True}
        num = eff(**{**cond, ev: True})
        return egal(annonce, R(num, eff(**cond)))
    if m := re.match(r"P\((\w) \\cap (\w)\)$", gauche):
        return egal(annonce, R(eff(**{m.group(1): True, m.group(2): True}), eff()))
    m = re.match(r"P\((\w)\)$", gauche)
    return egal(annonce, R(eff(**{m.group(1): True}), eff()))


def racines_f21():
    """Courbe sans saut, monotone par morceaux, passant par les valeurs du tableau : une racine par
    morceau où 0 est strictement entre les deux valeurs extrêmes."""
    pts = [(-2, 3), (1, -4), (6, 2)]
    return sum(1 for (_, u), (_, w) in zip(pts, pts[1:]) if min(u, w) < 0 < max(u, w))


# --- ajouts de la relecture tierce (géométrie, statistiques par classes)
def cos_g03(o):
    """Triangle témoin rectangle en A : A(0 ; 0), B(4 ; 0), C(0 ; 3). Cosinus de l'angle en B calculé
    par le produit scalaire (indépendant de la règle « adjacent / hypoténuse »)."""
    P = {"A": sp.Matrix([0, 0]), "B": sp.Matrix([4, 0]), "C": sp.Matrix([0, 3])}
    longueur = {a_ + b_: (P[a_] - P[b_]).norm() for a_ in P for b_ in P if a_ != b_}
    m = re.match(r"\\frac\{(\w\w)\}\{(\w\w)\}$", nettoyer(o))
    ba, bc = P["A"] - P["B"], P["C"] - P["B"]
    vrai_cos = ba.dot(bc) / (ba.norm() * bc.norm())
    return egal(longueur[m.group(1)] / longueur[m.group(2)], vrai_cos)


def thales_g11():
    """A(0 ; 0), B(5 ; 0), C(5 ; 10) : AB = 5, BC = 10. M(3 ; 0) ; N = intersection de (AC) et de la
    parallèle à (BC) passant par M. Renvoie MN."""
    A, B, C, M = sp.Point(0, 0), sp.Point(5, 0), sp.Point(5, 10), sp.Point(3, 0)
    assert A.distance(B) == 5 and B.distance(C) == 10
    N = sp.Line(A, C).intersection(sp.Line(B, C).parallel_line(M))[0]
    return M.distance(N)


BOITES = {"A": dict(min=4, q1=8, med=11, q3=13, max=18), "B": dict(min=6, q1=10, med=11, q3=12, max=15)}
ECRAN = [((0, 2), 14), ((2, 4), 10), ((4, 6), 12), ((6, 8), 4)]


def classe_mediane_s13(o):
    total, cumul = sum(e for _, e in ECRAN), 0
    for (u, w), e in ECRAN:
        if cumul < total / 2 + 1 <= cumul + e or cumul < total / 2 <= cumul + e:   # 20e et 21e valeurs
            bonne = (u, w)
            break
        cumul += e
    m = re.match(r"\[(\d+) ; (\d+)\[$", nettoyer(o))
    return (int(m.group(1)), int(m.group(2))) == bonne


def mediane_classes_s23():
    """Interpolation linéaire sur le polygone des effectifs cumulés, à l'effectif cumulé 20."""
    cible, cumul = R(sum(e for _, e in ECRAN), 2), 0
    for (u, w), e in ECRAN:
        if cumul + e >= cible:
            return u + (cible - cumul) / e * (w - u)
        cumul += e


def rectangle(a_, b_, c_):
    a_, b_, c_ = sorted((a_, b_, c_))
    return a_ ** 2 + b_ ** 2 == c_ ** 2


# --------------------------------------------------------------------------- un test par question
TESTS = {
    # Niveau 0
    "n0-01": val(sp.Integer(3) ** 2 * sp.Integer(3) ** 5),
    "n0-02": val(R(72000, 3600)),
    "n0-03": val(R(1, 4)),
    "l0-01": expr(-(x - 4)),
    "l0-02": expr((x + 3) ** 2),
    "l0-03": expr(4 * x ** 2 + 12 * x),
    "e0-01": pred(lambda w: 4 * w + 7 == 19),
    "e0-02": pred(lambda w: -2 <= w < 3),
    "e0-03": val(abs(3 - (-5))),
    "p0-01": val(1 - R(15, 100)),
    "p0-02": val(R(30, 100) * 80),
    "p0-03": lambda o: egal(coefficient(o), R(9, 10)),
    "f0-01": val((2 * x ** 2 - 1).subs(x, 3)),
    "f0-02": table_de_sens({   # seul fait connu : f(4) = 9
        "9 est l'image de 4 par f": lambda: {4: 9}.get(4) == 9,
        "4 est l'image de 9 par f": lambda: {4: 9}.get(9) == 4,
        "9 est un antécédent de 4 par f": lambda: {4: 9}.get(9) == 4,
        "le point de coordonnées (9 ; 4) est sur la courbe de f": lambda: {4: 9}.get(9) == 4,
    }),
    "f0-03": val(max(1, 5, -2)),
    "r0-01": non_definie_en_0,
    "r0-02": variations_carre,
    "r0-03": meme_ensemble(lambda w: w >= 0),
    "v0-01": lambda o: point(o) == (4 - 1, 6 - 2),
    "v0-02": lambda o: point(o) == (R(-2 + 4, 2), R(5 + 1, 2)),
    "v0-03": lambda o: (lambda e: egal(sp.diff(e, x), 2) and not egal(e, 2 * x + 5))(vers_sympy(o)),
    "s0-01": val(mediane([7, 16, 10, 9, 13, 12])),
    "s0-02": val(R(14, 40)),
    "b0-01": val(R(len([f for f in range(1, 7) if f % 3 == 0]), 6)),
    "b0-02": val(1 - R(3, 10)),
    "a0-01": py_variable("a"),
    "a0-02": py_type,
    "k0-01": negation_k01,
    # Niveau 1
    "n1-01": val(sp.sqrt(9 + 16)),
    "n1-02": val(sp.sqrt(12)),
    "n1-03": irreductible(R(42, 56)),
    "l1-01": expr((2 * x - 5) * (2 * x + 5)),
    "l1-02": expr(x ** 2 - 36),
    "l1-03": lambda o: egal(vers_sympy(o).subs(v, d / t), t),
    "e1-01": meme_ensemble(lambda w: -2 * w + 6 > 0),
    "e1-02": meme_ensemble(lambda w: abs(w - 4) <= 1),
    "e1-03": meme_ensemble(lambda w: -1 < w <= 4),
    "p1-01": lambda o: egal(coefficient(o), R(23, 20)),
    "p1-02": val(R(42) / R(7, 10)),
    "p1-03": val(R(18) / R(6, 10)),
    "f1-01": lambda o: (lambda q_: egal(q_[0] ** 2 - 3 * q_[0], q_[1]))(point(o)),
    "f1-02": pred(lambda w: {-4: 3, -2: 0, 0: -1, 2: 0, 4: 5}.get(int(w) if w.is_integer else None) == 0),
    "f1-03": meme_ensemble(lambda w: -3 <= w <= 5 and 2 * w - 2 >= 0),
    "r1-01": comparaison_carre,
    "r1-02": pred(lambda w: w != 0 and 1 / w == 4),
    "r1-03": ensemble(sp.solve(x ** 3 + 8, x)),
    "v1-01": lambda o: point(o) == (2 + 2 * (-3), -1 + 2 * 4),
    "v1-02": val(sp.sqrt(3 ** 2 + (-4) ** 2)),
    "v1-03": val(R(11 - 3, 3 - 1)),
    "s1-01": val(R(2 * 12 + 1 * 15 + 3 * 9, 2 + 1 + 3)),
    "s1-02": val(R(15, 60)),
    "b1-01": val(R(4, 10) * R(5, 10)),
    "b1-02": val(1 - (R(1, 10) + R(3, 10) + R(4, 10))),
    "a1-01": py_affiche(),
    "a1-02": py_appel("prix(12)"),
    "k1-01": pred(lambda w: not (w ** 2 >= w)),
    # Niveau 2
    "n2-01": val(R(2, 3) - R(3, 4) * R(2, 9)),
    "n2-02": val(sp.sqrt(50) - sp.sqrt(18)),
    "n2-03": pred(lambda w: w.is_integer and 18 % int(w) == 0),
    "l2-01": expr((x - 3) ** 2 - (x + 1) * (x - 1)),
    "l2-02": expr((x + 2) ** 2 - 9),
    "l2-03": expr(1 / x + 1 / (x + 1)),
    "e2-01": pred(lambda w: 3 * (w - 2) == 5 * w + 4),
    "e2-02": meme_ensemble(lambda w: 5 - 2 * w <= 3 * w + 20),
    "e2-03": ensemble(sp.solve((2 * x + 6) * (5 - x), x)),
    "p2-01": lambda o: egal(coefficient(o), R(12, 10) * R(8, 10)),
    "p2-02": lambda o: egal((1 - R(20, 100)) * (1 + vers_sympy(o)), 1),
    "p2-03": operations_p23,
    "f2-01": val(racines_f21()),
    "f2-02": meme_ensemble(lambda w: (w - 2) * (w + 3) < 0),
    "f2-03": domaine_f23,
    "r2-01": meme_ensemble(lambda w: w ** 2 <= 9),
    "r2-02": val(max(1 / sp.Integer(w) for w in range(2, 6))),   # 1/x décroissante : max en x = 2
    "r2-03": ensemble(sp.solve(sp.Abs(x) - 5, x)),
    "v2-01": lambda o: (lambda q_: egal(2 * q_[1] - (-3) * q_[0], 0))(point(o)),
    "v2-02": val(sp.sqrt((5 - (-1)) ** 2 + (-6 - 2) ** 2)),
    "v2-03": expr(R(7 - 1, 4 - 2) * x + (1 - R(7 - 1, 4 - 2) * 2)),
    "s2-01": val(R(18, 10) * 20 + 32),
    "s2-02": val(R(4 * 12 + 17, 5)),
    "b2-01": val(R(18, 50)),
    "b2-02": val((1 - R(6, 10)) * R(5, 10)),
    "a2-01": py_affiche(),
    "a2-02": py_appel_exact("moyenne(3, 6, 9)"),
    "k2-01": reciproque_k21,
    # Niveau 3
    "n3-01": val(sp.Integer(5) ** 3 * sp.Integer(5) ** -5 / sp.Integer(5) ** -4),
    "n3-02": scientifique(2 * sp.Integer(10) ** 12 / (4 * sp.Integer(10) ** 6)),
    "n3-03": odd_toujours,
    "l3-01": expr((2 * x + 1) ** 2 - (x + 3) ** 2),
    "l3-02": lambda o: egal(3 * x + 2 * vers_sympy(o), 12),
    "l3-03": pred(lambda w: w != -3 and (2 * w - 1) / (w + 3) == 1),
    "e3-01": lambda o: all(relation(o, T)(val_) == (abs(val_ - 25) <= R(3, 2))
                           for val_ in [R(k_, 4) for k_ in range(-200, 201)]),
    "e3-02": meme_ensemble(lambda w: -2 <= w <= 5 and 3 < w <= 8),
    "e3-03": lambda o: all(relation(o, g)(w) == (6 + R(1, 2) * w <= 15) for w in GRILLE if w >= 0),
    "p3-01": val(R(25, 100) * R(40, 100)),
    "p3-02": lambda o: egal(coefficient(o), R(11, 10) * R(12, 10)),
    "p3-03": val(450 / R(75, 100) ** 2),
    "f3-01": val(sp.maximum(x * (20 - x), x, sp.Interval(0, 20))),
    "f3-02": meme_ensemble(lambda w: w != -1 and (w - 4) / (w + 1) >= 0),
    "f3-03": ensemble(sp.solve(x ** 2 - (2 * x + 3), x)),
    "r3-01": ordre_r31,
    "r3-02": meme_ensemble(lambda w: w >= 0 and sp.sqrt(w) < 3),
    "r3-03": meme_ensemble(lambda w: w != 0 and 1 / w > 2),
    "v3-01": pred(lambda w: 2 * w - (-6) * (-3) == 0),
    "v3-02": lambda o: (lambda q_: egal(2 * q_[0] - 1, q_[1]) and egal(-q_[0] + 5, q_[1]))(point(o)),
    "v3-03": pred(lambda w: 2 * (w - 2) - 3 * (7 - 1) == 0),
    "s3-01": val(R(6 * 5 + 10 * 15 + 4 * 25, 20)),
    "s3-02": table_de_sens({   # Ambre : moyenne 15, écart type 2 ; Bilal : moyenne 15, écart type 6
        "Les scores d'Ambre sont plus réguliers que ceux de Bilal": lambda: 2 < 6,
        "Bilal marque plus qu'Ambre en moyenne": lambda: 15 > 15,
        "Les scores des deux joueurs sont aussi réguliers": lambda: 2 == 6,
        "Les scores de Bilal sont plus réguliers, car son écart type est plus grand": lambda: 6 < 2,
    }),
    "b3-01": val(R(45, 45 + 95)),
    "b3-02": proba_club,
    "a3-01": py_experience,
    "a3-02": py_appel("plus_grand_multiple(50)"),
    "k3-01": implication_k31,
    # Ajouts de la relecture tierce
    "g0-01": val(sp.sqrt(5 ** 2 + 12 ** 2)),
    "g0-02": val(sp.pi * 3 ** 2),
    "g0-03": cos_g03,
    "g1-01": val(thales_g11()),
    "g1-02": table_de_sens({
        "Les deux classes ont la même médiane": lambda: BOITES["A"]["med"] == BOITES["B"]["med"],
        "L'écart interquartile de la classe A est 5": lambda: BOITES["A"]["q3"] - BOITES["A"]["q1"] == 5,
        "Au moins la moitié des élèves de B ont 11 ou plus": lambda: BOITES["B"]["med"] >= 11,
        "L'étendue des notes de B est 15": lambda: BOITES["B"]["max"] - BOITES["B"]["min"] == 15,
        "Les notes de A sont plus regroupées que celles de B":
            lambda: BOITES["A"]["q3"] - BOITES["A"]["q1"] < BOITES["B"]["q3"] - BOITES["B"]["q1"],
        "L'écart interquartile de la classe B est 9": lambda: BOITES["B"]["q3"] - BOITES["B"]["q1"] == 9,
    }),
    "s1-03": classe_mediane_s13,
    "g2-01": val(5 * sp.cos(sp.pi / 3)),
    "g2-02": val(R(50 * 30 * 40, 1000)),          # 1 L = 1 000 cm³
    "s2-03": val(mediane_classes_s23()),
    "s3-03": lambda o: (lambda w: abs(w - R(80 * 5, 2 + 5 + 3)) < R(1, 2))(vers_sympy(o)),
    "g3-01": table_de_sens({
        "non, car 6^2 + 8^2 \\neq 11^2": lambda: not rectangle(6, 8, 11) and 6 ** 2 + 8 ** 2 != 11 ** 2,
        "oui, car 6^2 + 8^2 = 10^2": lambda: rectangle(6, 8, 11),
        "oui, car 6 + 8 > 11": lambda: rectangle(6, 8, 11),
        "on ne peut pas savoir sans mesurer un angle": lambda: False,   # les trois longueurs suffisent
    }),
    "g3-02": lambda o: (egal(vers_sympy(o), R(600, 30) * R(360, 30))
                        and egal(vers_sympy(o), R(6) * R(36, 10) / (R(3, 10) ** 2))),
}

# Écritures de même valeur voulues (la forme est ce qui est demandé).
VALEURS_EGALES_VOULUES = {"n1-03"}


def appliquer(test, o, q):
    return test(o, q) if getattr(test, "avec_question", False) else test(o)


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
        justes = {i for i, o in enumerate(q["options"]) if appliquer(test, o, q)}
    except Exception as e:  # option illisible = échec
        return f"option illisible ({type(e).__name__} : {e})"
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
        if vals and all(not w.free_symbols for w in vals):
            for (i, u), (j, w) in combinations(enumerate(vals), 2):
                if egal(u, w):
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
            erreurs.append(f"{q['id']} : {raison} — {nettoyer(q['enonce'])[:90]}")
        else:
            ok += 1
    print(f"Questions vérifiées par calcul exact : {ok}/{len(questions)}")
    print("Questions sans calcul (à relire) : 0")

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
