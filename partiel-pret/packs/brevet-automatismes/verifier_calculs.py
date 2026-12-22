"""Vérifie chaque réponse du pack « Brevet 2027 — Automatismes » en Python (fractions exactes).

Principe : pour chaque question, un test indépendant (écrit ici, à partir de l'énoncé) est appliqué
à CHAQUE option, lue telle qu'elle s'affiche dans pack.json. L'ensemble des options qui passent le
test doit être exactement l'ensemble des bonnes réponses déclarées :
- la bonne réponse est juste ;
- aucun distracteur n'est juste aussi (pas de question à deux bonnes réponses).
Les questions de vocabulaire (sans calcul) sont listées « à relire » avec leur justification.

Usage : python verifier_calculs.py   (code de sortie 0 si tout passe)
"""
from __future__ import annotations

import json
import math
import re
import sys
from fractions import Fraction as F
from itertools import combinations
from pathlib import Path

PACK = json.loads((Path(__file__).resolve().parent / "pack.json").read_text(encoding="utf-8"))

# --------------------------------------------------------------------------- lecture des options
UNITES = r"(km/h|cm³|cm²|m²|m³|dm³|cm|mm|km|m|L|h|min|€|°)"
POINTS_X = [F(-3), F(2), F(5, 7), F(11)]  # identité de polynômes : 4 points suffisent jusqu'au degré 3


def nettoyer(t: str) -> str:
    t = re.sub(r"<[^>]+>", "", t).replace("$", "").replace("−", "-")
    t = re.sub(r"\\[,;! ]", "", t)
    t = t.replace("{,}", ".")
    t = t.replace(r"\dfrac", r"\frac")
    t = re.sub(r"(\d),(\d)", r"\1.\2", t)
    t = re.sub(r"(\d) (?=\d{3}\b)", r"\1", t)       # séparateur de milliers « 1 200 »
    return t.strip()


def vers_python(t: str) -> str:
    """Écriture affichée (LaTeX léger) → expression Python sur des Fraction."""
    t = nettoyer(t)
    t = re.sub(r"^f\(x\)\s*=\s*", "", t)
    t = re.sub(r"^x\s*=\s*", "", t)
    t = re.sub(r"\s*" + UNITES + r"\s*$", "", t)
    t = t.replace("%", "/100")
    t = t.replace(r"\left", "").replace(r"\right", "")
    for _ in range(3):
        t = re.sub(r"\\frac\{([^{}]*)\}\{([^{}]*)\}", r"((\1)/(\2))", t)
    t = re.sub(r"\\sqrt\{([^{}]*)\}", r"racine(\1)", t)
    t = t.replace(r"\times", "*").replace(r"\div", "/").replace(r"\cdot", "*").replace(r"\pi", "pi")
    t = re.sub(r"\^\{([^{}]*)\}", r"**(\1)", t)
    t = re.sub(r"\^(\d)", r"**\1", t)
    t = re.sub(r"(\d+(?:\.\d+)?)", r"F('\1')", t)
    t = re.sub(r"(\))\s*(?=[x(p]|F\(|racine)", r"\1*", t)  # multiplications sous-entendues
    t = re.sub(r"x\s*(?=[(xp]|F\()", "x*", t)
    if re.search(r"[A-Za-wyz\\]", re.sub(r"F\('|racine|pi", "", t)):
        raise ValueError(f"illisible : {t!r}")
    return t


def racine(a):
    r = math.isqrt(int(a)) if F(a).denominator == 1 and a >= 0 else None
    return F(r) if r is not None and r * r == a else math.sqrt(a)


def evaluer(t: str, x=None):
    return eval(vers_python(t), {"__builtins__": {}}, {"F": F, "x": x, "pi": math.pi, "racine": racine})


def nombre(t: str):
    return evaluer(t)


def egaux(a, b) -> bool:
    if isinstance(a, F) and isinstance(b, F):
        return a == b
    return abs(float(a) - float(b)) < 1e-9


def nombres(t: str) -> list[F]:
    """Tous les nombres d'un texte (relatifs, décimaux) : « $3$ et $-1$ » → [3, -1]."""
    return [F(s) for s in re.findall(r"-?\d+(?:\.\d+)?", nettoyer(t))]


# --------------------------------------------------------------------------- types de tests
def val(attendu, unites=None):
    """L'option vaut `attendu` (unités converties si `unites` = {unité: facteur})."""
    def test(o):
        if unites:
            u = re.search(UNITES + r"\s*$", nettoyer(o)).group(1)
            return egaux(nombre(o) * unites[u], attendu)
        return egaux(nombre(o), attendu)
    return test


def pred(f):
    return lambda o: bool(f(nombre(o)))


def expr(f):
    """L'option est une expression en x identique à f (comparée en 4 points)."""
    return lambda o: all(egaux(evaluer(o, x), f(x)) for x in POINTS_X)


def fonction(cond):
    """L'option « f(x) = … » vérifie la condition cond(f)."""
    return lambda o: bool(cond(lambda x: evaluer(o, F(x))))


def scientifique(attendu):
    def test(o):
        m = re.match(r"\s*(-?[\d.]+)\s*\\times\s*10\^\{(-?\d+)\}", nettoyer(o))
        return m is not None and 1 <= abs(F(m.group(1))) < 10 and nombre(o) == attendu
    return test


def irreductible(attendu):
    def test(o):
        a, b = nombres(o)
        return F(a, b) == attendu and math.gcd(int(a), int(b)) == 1
    return test


def ensemble(solutions):
    """Option de la forme « a et b » ou « a seulement » : même ensemble que les vraies solutions."""
    return lambda o: set(nombres(o)) == set(solutions)


def remplacer(valeurs):
    """Lettres de longueurs (AB, BC…) remplacées par des nombres, puis calcul."""
    def lire(o):
        t = o
        for nom, v in valeurs.items():
            t = t.replace(nom, str(v))
        return nombre(t)
    return lire


def manuel(raison):
    return ("manuel", raison)


# --------------------------------------------------------------------------- outils de calcul
def premier(n):
    n = int(n)
    return n > 1 and all(n % d for d in range(2, math.isqrt(n) + 1))


def moyenne(s):
    return F(sum(s), len(s))


def mediane(s):
    s = sorted(s)
    n = len(s)
    return F(s[n // 2]) if n % 2 else F(s[n // 2 - 1] + s[n // 2], 2)


def evolution(o):
    """« baisse de 1 % » → 0,99 ; « augmente de 1 % » → 1,01 ; « ne change pas » → 1."""
    if "ne change pas" in o:
        return F(1)
    p = nombres(o)[0] / 100
    return 1 - p if "baisse" in o else 1 + p


def proportionnel(o):
    paires = [tuple(F(v) for v in re.findall(r"\d+", p)) for p in o.split(";")]
    return len({b / a for a, b in paires}) == 1


def rectangle(o):
    a, b, c = sorted(nombres(o))
    return a * a + b * b == c * c


def croissant(o):
    v = [nombre(p) for p in nettoyer(o).split("<")]
    return v == sorted(v) and len(set(v)) == len(v)


def couple_x5(o):
    g, d = o.split(" et ")
    return nombres(g)[-1] == 5 ** 2 and nombres(d)[-1] == 2 * 5


SERIE_S21 = [3, 5, 5, 8, 9]


def affirmation_s21(o):
    v = nombres(o)[0]
    if "moyenne" in o:
        return v == moyenne(SERIE_S21)
    if "médiane" in o:
        return v == mediane(SERIE_S21)
    if "étendue" in o:
        return v == max(SERIE_S21) - min(SERIE_S21)
    raise ValueError(o)


POINTS_G = [(-1, 4), (0, 2), (3, 2), (5, 0)]


def isocele_base(sommet):
    return F(180 - sommet, 2)


# --------------------------------------------------------------------------- un test par question
pi = math.pi
TESTS = {
    # Niveau 0
    "n0-01": val(F(3, 4)),
    "n0-02": val(F(2, 3)),
    "n0-03": pred(premier),
    "n0-04": pred(lambda v: v % 9 == 0),
    "n0-05": val(F(-3) + 8),
    "p0-01": val(F(10) ** 3),
    "p0-02": scientifique(F(45000)),
    "p0-03": val(F(7) * 7),
    "l0-01": expr(lambda x: 3 * x),
    "l0-02": val(2 * 4 + 5),
    "l0-03": expr(lambda x: 4 * x + 3 * x),
    "l0-04": expr(lambda x: 3 * (x + 2)),
    "r0-01": val(F(6, 3) * 5),
    "r0-02": val(F(10, 100) * 70),
    "r0-03": proportionnel,
    "r0-04": val(F(25, 100)),
    "e0-01": pred(lambda v: v + 7 == 12),
    "e0-02": pred(lambda v: 4 * v == 20),
    "e0-03": pred(lambda v: 2 * v - 1 == 5),
    "g0-01": lambda o: nombres(o) == [-2, 3],
    "g0-02": manuel("vocabulaire : l'hypoténuse est le côté opposé à l'angle droit"),
    "g0-03": val(F("2.5") * 100),
    "g0-04": val(6 * 4),
    "g0-05": manuel("définition : une translation fait glisser sans tourner ni déformer"),
    "s0-01": val(moyenne([4, 8, 12])),
    "s0-02": val(F(1, 6)),
    "s0-03": val(mediane([3, 7, 9, 12, 15])),
    "f0-01": val(2 * 3 + 1),
    "f0-02": manuel("vocabulaire : f(2) = 5 signifie que l'image de 2 est 5"),
    "f0-03": fonction(lambda f: f(0) == 0 and f(2) == 2 * f(1) and f(3) == 3 * f(1)),
    # Niveau 1
    "n1-01": irreductible(F(12, 18)),
    "n1-02": croissant,
    "n1-03": val(F(1, 2)),
    "n1-04": val(F(-4) * -5),
    "n1-05": pred(lambda v: v % 3 == 0),
    "p1-01": val(F(1, 100)),
    "p1-02": val(F(10) ** 7),
    "p1-03": val(F("0.0003")),
    "l1-01": expr(lambda x: 2 * (x + 3)),
    "l1-02": expr(lambda x: 5 * x + 15),
    "l1-03": couple_x5,
    "l1-04": expr(lambda x: (x + 3) * 2),
    "r1-01": val(1 + F(20, 100)),
    "r1-02": val(1 - F(30, 100)),
    "r1-03": manuel("seul le prix des pommes vaut toujours 2 × la masse ; taxi affine, âge/taille non, aire ∝ côté²"),
    "r1-04": val(F(20, 100) * 45),
    "e1-01": manuel("méthode : x − 4 = 9 ⇔ x = 9 + 4 (on ajoute 4) ; vérifié : 13 − 4 = 9"),
    "e1-02": ensemble([x for x in range(-10, 11) if (x - 2) * (x + 5) == 0]),
    "e1-03": ensemble([x for x in range(-20, 21) if x * x == 16]),
    "g1-01": rectangle,
    "g1-02": manuel("propriété : droites parallèles ⇒ angles alternes-internes de même mesure"),
    "g1-03": lambda o: egaux(remplacer({"AB": 3, "AC": 4, "BC": 5})(o), F(3, 5)),  # A(0;0) B(3;0) C(0;4) : cos B = 3/5
    "g1-04": lambda o: "multipliée" in o and nombres(o)[0] == F(2 * 2, 1 * 1),
    "g1-05": manuel("définition : la rotation fait tourner autour d'un point"),
    "s1-01": val(F(3, 3 + 5)),
    "s1-02": manuel("définition : une probabilité est entre 0 et 1"),
    "s1-03": val(F(22, 50)),
    "f1-01": val(-2 * 0 + 5),
    "f1-02": manuel("propriété : f(x) = ax donne f(0) = 0, droite passant par l'origine"),
    "f1-03": fonction(lambda f: f(0) == 1 and f(1) == 4),
    # Niveau 2
    "n2-01": val(F(1, 3) + F(1, 4)),
    "n2-02": val(F(2, 3) * F(5, 7)),
    "n2-03": val(1 / F(2, 5)),
    "n2-04": val(F(3, 4) * 20),
    "n2-05": val(5 - 3 * 2),
    "p2-01": val(F(10) ** 5 / F(10) ** 2),
    "p2-02": val((F(10) ** 2) ** 3),
    "p2-03": val(3000),
    "l2-01": expr(lambda x: (x + 3) * (x + 2)),
    "l2-02": expr(lambda x: (x - 4) ** 2),
    "l2-03": expr(lambda x: x ** 2 - 9),
    "l2-04": expr(lambda x: 5 * x - (2 * x - 3)),
    "r2-01": val(40 * (1 - F(25, 100))),
    "r2-02": val(F(60 - 50, 50)),
    "r2-03": val(F(150, 2)),
    "r2-04": val(F(3 * 1000, 100), unites={"m": 1, "km": 1000}),  # en mètres
    "e2-01": pred(lambda v: 3 * v + 5 == 20),
    "e2-02": pred(lambda v: 7 - 2 * v == 1),
    "e2-03": pred(lambda v: 5 * v - 2 == 3 * v + 6),
    "g2-01": val(racine(6 ** 2 + 8 ** 2)),
    "g2-02": val(racine(13 ** 2 - 5 ** 2)),
    "g2-03": val(F(9) * F(2, 6)),
    "g2-04": val(2 * 3 * 5),
    "g2-05": val(3 * 100 * 100),
    "s2-01": affirmation_s21,
    "s2-02": val(mediane([2, 5, 7, 14])),
    "s2-03": val(F(sum(1 for a in "PF" for b in "PF" if a == b == "P"), 4)),
    "f2-01": val(F(9 - 5, 3 - 1)),
    "f2-02": pred(lambda v: any(x == v and y == 2 for x, y in POINTS_G)),
    "f2-03": pred(lambda v: 2 * v + 3 == 11),
    # Niveau 3
    "n3-01": val(F(5, 6) - F(1, 3)),
    "n3-02": val(F(3, 4) / F(1, 2)),
    "n3-03": val(F(-7) - F(-3)),
    "n3-04": val(1 + F(2, 5)),
    "n3-05": val(F("0.2") * F("0.3")),
    "p3-01": val(-(F(5) ** 2)),
    "p3-02": val(3 * F(10) ** 4 * 2 * F(10) ** -1),
    "p3-03": scientifique(F("0.052")),
    "l3-01": expr(lambda x: (2 * x - 1) * (x + 3)),
    "l3-02": expr(lambda x: x ** 2 + 6 * x),
    "l3-03": val(3 * F(-2) ** 2),
    "l3-04": val((F(-3) * 4 - 6) / 2),
    "r3-01": lambda o: evolution(o) == F(110, 100) * F(90, 100),
    "r3-02": val(F(15, 100) * 60),
    "r3-03": val(60 / F(120, 100)),
    "r3-04": val(1 + F(15, 60)),
    "e3-01": pred(lambda v: v / 3 == 4),
    "e3-02": pred(lambda v: 2 * (v - 3) == 10),
    "e3-03": ensemble([F(x, 2) for x in range(-20, 21) if (2 * F(x, 2) - 6) * (F(x, 2) + 1) == 0]),
    "g3-01": val(10 * F("0.6")),
    "g3-02": val(isocele_base(40)),
    "g3-03": val(F("1.2") * 1000),
    "g3-04": val(pi * 3 ** 2),
    "g3-05": val(F(1, 2) ** 3),
    "s3-01": val(F(10, 25)),
    "s3-02": val(F(10 * 1 + 16 * 2, 1 + 2)),
    "s3-03": val(F(6, 4 + 6)),
    "f3-01": val(F(-2) ** 2 - 3),
    "f3-02": val(F(10, 4) * 6),
    "f3-03": fonction(lambda f: [f(0), f(1), f(2)] == [3, 5, 7]),
}


# --------------------------------------------------------------------------- contrôles transverses
def controle_valeurs_distinctes(q) -> str | None:
    """Pour une question à choix unique dont toutes les options sont des nombres : valeurs toutes différentes."""
    if q["multi"] or q["id"] == "r2-04":  # trèfle : valeurs égales voulues ; r2-04 : unités différentes (m, km)
        return None
    try:
        v = [nombre(o) for o in q["options"]]
    except Exception:
        return None
    if any(isinstance(a, bool) for a in v):  # comparaisons « a < b < c »
        return None
    for (i, a), (j, b) in combinations(enumerate(v), 2):
        if egaux(a, b) and q["id"] not in ("p0-02", "p3-03", "n1-01"):  # écritures égales voulues (forme exigée)
            return f"options {i + 1} et {j + 1} ont la même valeur"
    return None


def main() -> int:
    erreurs, manuels, ok = [], [], 0
    questions = PACK["questions"]
    ids = {q["id"] for q in questions}
    for manque in sorted(ids - TESTS.keys()):
        erreurs.append(f"{manque} : aucun test écrit")
    for inutile in sorted(TESTS.keys() - ids):
        erreurs.append(f"{inutile} : test sans question")
    for q in questions:
        t = TESTS.get(q["id"])
        if t is None:
            continue
        if isinstance(t, tuple):
            manuels.append(f"{q['id']} : {t[1]}")
            continue
        bonnes = {q["options"].index(r) for r in q["reponses"]}
        try:
            justes = {i for i, o in enumerate(q["options"]) if t(o)}
        except Exception as e:  # option illisible = échec
            erreurs.append(f"{q['id']} : option illisible ({e})")
            continue
        if justes != bonnes:
            erreurs.append(f"{q['id']} : options justes selon le calcul {sorted(justes)}, déclarées {sorted(bonnes)} "
                           f"— {q['enonce']}")
            continue
        if not q["multi"] and len(justes) != 1:
            erreurs.append(f"{q['id']} : choix unique mais {len(justes)} option(s) juste(s)")
            continue
        if q["multi"] and len(justes) < 2:
            erreurs.append(f"{q['id']} : trèfle avec moins de 2 bonnes réponses")
            continue
        d = controle_valeurs_distinctes(q)
        if d:
            erreurs.append(f"{q['id']} : {d}")
            continue
        ok += 1
    print(f"Questions vérifiées par calcul : {ok}/{len(questions)}")
    print(f"Questions sans calcul (à relire, justification écrite) : {len(manuels)}")
    for m in manuels:
        print("  - " + m)
    if erreurs:
        print(f"\nÉCHECS ({len(erreurs)}) :")
        for e in erreurs:
            print("  ✗ " + e)
        return 1
    print("\nRésultat : OK — chaque bonne réponse est juste et aucun distracteur n'est juste.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
