"""Générateurs d'exercices de calcul mental.

Règle de conception : la réponse est TOUJOURS calculée par le code, jamais écrite à la main.
Chaque problème porte, quand c'est possible, une expression Python indépendante (`expr`)
que les tests réévaluent pour vérifier la réponse.
"""
from __future__ import annotations

import calendar
import datetime as dt
import math
import random
import re
import unicodedata
from dataclasses import dataclass
from fractions import Fraction
from typing import Callable, Dict, List, Optional, Union

Answer = Union[int, float, str, bool]


@dataclass
class Problem:
    module: str
    level: int
    question: str
    answer: Answer
    kind: str = "num"  # "num" | "bool" | "text"
    tol_rel: float = 0.0
    tol_abs: float = 0.0
    expr: Optional[str] = None
    explain: str = ""


@dataclass
class Module:
    name: str
    title: str
    levels: int
    gen: Callable[[random.Random, int], Problem]
    blurb: str


MODULES: Dict[str, Module] = {}


def register(name: str, title: str, blurb: str = "", levels: int = 5):
    def deco(fn):
        MODULES[name] = Module(name, title, levels, fn, blurb)
        return fn

    return deco


# --------------------------------------------------------------------------- formatage / lecture


def sci(x: float, sig: int = 3) -> str:
    """Notation scientifique lisible : 6,3 × 10^6."""
    if x == 0:
        return "0"
    e = math.floor(math.log10(abs(x)))
    m = round(x / 10 ** e, sig - 1)
    if abs(m) >= 10:
        m /= 10
        e += 1
    ms = f"{m:.{sig - 1}f}".rstrip("0").rstrip(".").replace(".", ",")
    return f"{ms} × 10^{e}"


def fmt(x) -> str:
    """Nombre lisible à la française (espace pour les milliers, virgule décimale)."""
    if isinstance(x, bool):
        return "oui" if x else "non"
    if isinstance(x, str):
        return x
    if float(x).is_integer() and abs(x) < 1e15:
        return f"{int(x):,}".replace(",", " ")
    if abs(x) >= 1e12 or (x != 0 and abs(x) < 1e-4):
        return sci(x)
    s = f"{x:,.6f}".rstrip("0").rstrip(".")
    return s.replace(",", " ").replace(".", ",")


def _strip_accents(s: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn")


_NUM = r"[-+]?\d+(?:\.\d+)?"


def parse_number(text: str) -> Optional[float]:
    """Accepte 12,5 ; 12.5 ; 12,5 % ; 6e7 ; 6x10^7 ; 6*10^7 ; 10^-3 ; 5/12."""
    t = unicodedata.normalize("NFKC", text).strip().lower()
    t = t.replace("−", "-").replace("–", "-").replace("×", "x").replace("·", "x").replace("*", "x")
    t = re.sub(r"\s+", "", t).replace(",", ".")
    t = t.rstrip("%")
    m = re.fullmatch(rf"({_NUM})(?:e|x10\^)([-+]?\d+)", t)
    if m:
        try:
            return float(m.group(1)) * 10.0 ** int(m.group(2))
        except (OverflowError, ValueError):
            return None
    m = re.fullmatch(r"10\^([-+]?\d+)", t)
    if m:
        try:
            return 10.0 ** int(m.group(1))
        except OverflowError:
            return None
    m = re.fullmatch(rf"({_NUM})/({_NUM})", t)
    if m:
        den = float(m.group(2))
        return float(m.group(1)) / den if den != 0 else None
    if re.fullmatch(_NUM, t):
        return float(t)
    return None


def parse_bool(text: str) -> Optional[bool]:
    t = _strip_accents(text).strip().lower()
    if t in {"o", "oui", "y", "yes", "vrai", "true", "1", "v"}:
        return True
    if t in {"n", "non", "no", "faux", "false", "0", "f"}:
        return False
    return None


# 0 = dimanche (convention de l'algorithme Doomsday), lundi = 1 …
WEEKDAYS0 = ["dimanche", "lundi", "mardi", "mercredi", "jeudi", "vendredi", "samedi"]


def accepted_weekdays(name: str) -> set:
    i = WEEKDAYS0.index(name)
    iso = 7 if i == 0 else i  # lundi=1 … dimanche=7
    return {name, name[:3], str(iso)}


def check(p: Problem, text: str) -> bool:
    """Vrai si la réponse saisie est correcte (avec la tolérance du problème)."""
    text = text.strip()
    if not text:
        return False
    if p.kind == "bool":
        v = parse_bool(text)
        return v is not None and v == p.answer
    if p.kind == "text":
        return _strip_accents(text).lower() in accepted_weekdays(str(p.answer))
    val = parse_number(text)
    if val is None:
        return False
    ans = float(p.answer)
    if p.tol_rel == 0 and p.tol_abs == 0:
        return abs(val - ans) <= 1e-9 * max(1.0, abs(ans))
    return abs(val - ans) <= max(p.tol_abs, p.tol_rel * abs(ans)) + 1e-12


def _mk(module: str, level: int, question: str, answer: Answer, expr: Optional[str] = None,
        explain: str = "", **kw) -> Problem:
    return Problem(module, level, question, answer, expr=expr, explain=explain, **kw)


# --------------------------------------------------------------------------- additions / soustractions


@register("complement", "Compléments (10, 100, 1000…)", "Ce qui manque pour atteindre une borne ronde.")
def g_complement(rng, level):
    if level == 1:
        n, x = 10, rng.randint(1, 9)
    elif level == 2:
        n, x = 100, rng.randint(1, 99)
    elif level == 3:
        n, x = 1000, rng.randint(1, 999)
    elif level == 4:
        n, x = 10000, rng.randint(1, 9999)
    else:
        n = rng.choice([200, 250, 500, 1200, 1500, 2500, 3000, 7000])
        x = n - rng.randint(1, min(999, n - 1))
    how = ("Complète chaque chiffre à 9, sauf le dernier à 10." if n in (10, 100, 1000, 10000)
           else "Compte depuis le nombre jusqu'à la borne ronde.")
    return _mk("complement", level, f"{fmt(x)} + ? = {fmt(n)}", n - x, f"{n}-{x}", how)


@register("add", "Additions", "Total courant, de gauche à droite.")
def g_add(rng, level):
    if level == 1:
        terms = [rng.randint(10, 99), rng.randint(10, 99)]
    elif level == 2:
        while True:
            a, b = rng.randint(10, 99), rng.randint(10, 99)
            if a % 10 + b % 10 >= 10:
                break
        terms = [a, b]
    elif level == 3:
        terms = [rng.randint(100, 999), rng.randint(100, 999)]
    elif level == 4:
        terms = [rng.randint(100, 999) for _ in range(3)]
    else:
        terms = [rng.randint(1000, 9999), rng.randint(1000, 9999)]
    return _mk("add", level, " + ".join(fmt(t) for t in terms) + " = ?", sum(terms), "+".join(map(str, terms)),
               "Additionne les centaines, puis les dizaines, puis les unités, avec un total courant.")


@register("sub", "Soustractions", "Compensation et compléments.")
def g_sub(rng, level):
    if level == 1:
        a = rng.randint(20, 99)
        b = rng.randint(10, a - 1)
    elif level == 2:
        while True:
            a, b = rng.randint(21, 99), rng.randint(11, 98)
            if a > b and a % 10 < b % 10:
                break
    elif level == 3:
        a = rng.randint(200, 999)
        b = rng.randint(100, a - 1)
    elif level == 4:
        a, b = rng.randint(1000, 9999), rng.randint(100, 999)
    else:
        while True:
            a, b = rng.randint(1000, 9999), rng.randint(1000, 9999)
            if a > b and a % 10 < b % 10:
                break
    return _mk("sub", level, f"{fmt(a)} − {fmt(b)} = ?", a - b, f"{a}-{b}",
               "Compense (arrondis b au rond le plus proche) ou compte vers le haut depuis b.")


@register("double_half", "Doubler / moitié (×4, ×8, ÷4…)", "Chaînes de doublements et de moitiés.")
def g_double_half(rng, level):
    if level == 1:
        x = rng.randint(12, 99)
        q, ans, e = f"2 × {x}", 2 * x, f"2*{x}"
    elif level == 2:
        x = rng.randint(100, 999)
        q, ans, e = f"2 × {x}", 2 * x, f"2*{x}"
    elif level == 3:
        x = 2 * rng.randint(50, 499)
        q, ans, e = f"{x} ÷ 2", x // 2, f"{x}/2"
    elif level == 4:
        if rng.random() < 0.5:
            x = rng.randint(12, 99)
            q, ans, e = f"{x} × 4", 4 * x, f"{x}*4"
        else:
            x = 4 * rng.randint(10, 250)
            q, ans, e = f"{x} ÷ 4", x // 4, f"{x}/4"
    else:
        if rng.random() < 0.5:
            x = rng.randint(12, 99)
            q, ans, e = f"{x} × 8", 8 * x, f"{x}*8"
        else:
            x = 8 * rng.randint(10, 125)
            q, ans, e = f"{x} ÷ 8", x // 8, f"{x}/8"
    return _mk("double_half", level, q + " = ?", ans, e,
               "×4 = doubler deux fois ; ÷4 = deux moitiés ; ×8 = trois doublements.")


# --------------------------------------------------------------------------- les faits


@register("tables", "Tables de multiplication", "Les faits : récupérés, pas calculés.")
def g_tables(rng, level):
    if level == 1:
        a, b = rng.randint(2, 5), rng.randint(2, 5)
    elif level == 2:
        a, b = rng.randint(2, 9), rng.randint(2, 9)
    elif level == 3:
        a, b = rng.randint(6, 12), rng.randint(2, 12)
    elif level == 4:
        a, b = rng.randint(11, 19), rng.randint(3, 9)
    else:
        a, b = rng.randint(11, 19), rng.randint(11, 19)
    return _mk("tables", level, f"{a} × {b} = ?", a * b, f"{a}*{b}", "Si > 1 s : ajoute ce fait à la pile lente (cartes).")


@register("squares", "Carrés", "n² par (a±d)² autour d'un multiple de 10.")
def g_squares(rng, level):
    lo, hi = {1: (2, 12), 2: (13, 20), 3: (21, 30), 4: (31, 50), 5: (51, 99)}[level]
    n = rng.randint(lo, hi)
    a = round(n / 10) * 10
    d = n - a
    expl = f"{n}² = ({a}{d:+d})² = {a * a} {2 * a * d:+d} + {d * d}" if d else f"{n}² = {n * n}"
    return _mk("squares", level, f"{n}² = ?", n * n, f"{n}**2", expl)


@register("cubes_pow", "Cubes et puissances", "Ancre : 2^10 = 1024 ≈ 10³.")
def g_cubes_pow(rng, level):
    if level == 1:
        n = rng.randint(2, 6)
        q, e, ans = f"{n}³", f"{n}**3", n ** 3
    elif level == 2:
        n = rng.randint(2, 10)
        q, e, ans = f"{n}³", f"{n}**3", n ** 3
    elif level == 3:
        if rng.random() < 0.7:
            k = rng.randint(1, 10)
            q, e, ans = f"2^{k}", f"2**{k}", 2 ** k
        else:
            k = rng.randint(1, 5)
            q, e, ans = f"3^{k}", f"3**{k}", 3 ** k
    elif level == 4:
        k = rng.randint(11, 16)
        q, e, ans = f"2^{k}", f"2**{k}", 2 ** k
    else:
        b, k = rng.choice([(3, 6), (3, 7), (3, 8), (3, 9), (5, 4), (5, 5), (5, 6),
                           (4, 5), (4, 6), (4, 7), (4, 8)])
        q, e, ans = f"{b}^{k}", f"{b}**{k}", b ** k
    return _mk("cubes_pow", level, q + " = ?", ans, e, "Ancre : 2^10 = 1024. 2^(10+k) = 1024 × 2^k.")


def _terminating(fr: Fraction) -> bool:
    d = fr.denominator
    for p in (2, 5):
        while d % p == 0:
            d //= p
    return d == 1


@register("frac_dec_pct", "Fractions ↔ décimaux ↔ %", "Ancres : 1/8 = 0,125 ; 1/3 ≈ 0,333…")
def g_frac(rng, level):
    if level == 1:
        d, mode = rng.choice([2, 4, 5, 10]), "dec"
    elif level == 2:
        d, mode = rng.choice([8, 20, 25, 50]), rng.choice(["dec", "pct"])
    elif level == 3:
        d, mode = rng.choice([3, 6, 9]), rng.choice(["dec", "pct"])
    elif level == 4:
        d, mode = rng.choice([7, 11, 12, 13]), rng.choice(["dec", "pct"])
    else:
        d, mode = rng.choice([6, 7, 9, 11, 12, 15, 16]), "pct"
    while True:
        n = 1 if level == 5 else rng.randint(1, d - 1)
        if math.gcd(n, d) == 1:
            break
    fr = Fraction(n, d) * (100 if mode == "pct" else 1)
    unit = "en %" if mode == "pct" else "en décimal"
    tol = 0.0 if _terminating(fr) else 0.01
    return _mk("frac_dec_pct", level, f"{n}/{d} {unit}{' (±1 %)' if tol else ''} = ?", float(fr),
               f"{n}/{d}" + ("*100" if mode == "pct" else ""),
               "Ancres : 1/8 = 0,125 ; 1/3 ≈ 0,3333 ; 1/6 ≈ 0,1667 ; 1/7 ≈ 0,1429 ; 1/9 ≈ 0,1111.", tol_rel=tol)


_RULES = {2: "dernier chiffre pair", 3: "somme des chiffres multiple de 3",
          4: "deux derniers chiffres multiples de 4", 5: "finit par 0 ou 5",
          6: "pair ET somme des chiffres multiple de 3", 8: "trois derniers chiffres multiples de 8",
          9: "somme des chiffres multiple de 9", 10: "finit par 0",
          11: "somme alternée des chiffres multiple de 11"}


@register("div_crit", "Critères de divisibilité", "2, 3, 4, 5, 6, 8, 9, 10, 11.")
def g_div_crit(rng, level):
    ks = {1: [2, 5, 10], 2: [3, 9], 3: [4, 6], 4: [8, 11], 5: [3, 4, 6, 8, 9, 11]}[level]
    k = rng.choice(ks)
    nd = {1: 3, 2: 4, 3: 4, 4: 5, 5: 6}[level]
    n = rng.randint(10 ** (nd - 1), 10 ** nd - 1)
    n -= n % k
    if n < 10 ** (nd - 1):
        n += k
    if rng.random() < 0.5:
        n += rng.randint(1, k - 1)
    return _mk("div_crit", level, f"{n} est-il divisible par {k} ? (o/n)", n % k == 0, kind="bool",
               expr=f"{n}%{k}==0", explain=f"Critère de {k} : {_RULES[k]}.")


# --------------------------------------------------------------------------- multiplications


@register("mul_2x1", "2 chiffres × 1 chiffre", "Décompose le grand nombre, dizaines d'abord.", levels=3)
def g_mul_2x1(rng, level):
    if level == 1:
        a, b = rng.randint(12, 39), rng.randint(2, 5)
    elif level == 2:
        a, b = rng.randint(12, 99), rng.randint(2, 9)
    else:
        a, b = rng.randint(50, 99), rng.randint(6, 9)
    t, u = a // 10 * 10, a % 10
    return _mk("mul_2x1", level, f"{a} × {b} = ?", a * b, f"{a}*{b}", f"{a}×{b} = {t}×{b} + {u}×{b} = {t * b} + {u * b}")


@register("mul_3x1", "3-4 chiffres × 1 chiffre", "Centaines d'abord, puis le reste.", levels=4)
def g_mul_3x1(rng, level):
    if level == 1:
        a, b = rng.randint(100, 299), rng.randint(2, 5)
    elif level == 2:
        a, b = rng.randint(100, 499), rng.randint(2, 9)
    elif level == 3:
        a, b = rng.randint(100, 999), rng.randint(6, 9)
    else:
        a, b = rng.randint(1000, 4999), rng.randint(2, 9)
    h, r = a // 100 * 100, a % 100
    return _mk("mul_3x1", level, f"{fmt(a)} × {b} = ?", a * b, f"{a}*{b}", f"{a}×{b} = {h}×{b} + {r}×{b} = {h * b} + {r * b}")


@register("mul_11", "× 11", "ab × 11 = a | a+b | b (retenue à gauche).", levels=4)
def g_mul_11(rng, level):
    if level == 1:
        while True:
            n = rng.randint(10, 99)
            if n // 10 + n % 10 < 10:
                break
    elif level == 2:
        n = rng.randint(10, 99)
    elif level == 3:
        n = rng.randint(100, 999)
    else:
        n = rng.randint(1000, 9999)
    return _mk("mul_11", level, f"{fmt(n)} × 11 = ?", n * 11, f"{n}*11", f"{n}×11 = {n}×10 + {n} = {n * 10} + {n}")


@register("mul_special", "× 5, × 25, × 50, × 125", "×5 = ×10÷2 ; ×25 = ×100÷4 ; ×125 = ×1000÷8.", levels=4)
def g_mul_special(rng, level):
    if level == 1:
        n, k = 2 * rng.randint(6, 49), 5
    elif level == 2:
        n, k = rng.randint(12, 399), 5
    elif level == 3:
        n, k = 4 * rng.randint(3, 24), 25
    else:
        k = rng.choice([25, 50, 125])
        if k == 125:
            n = 8 * rng.randint(2, 40)
        elif k == 25:
            n = rng.randint(12, 399)
        else:
            n = rng.randint(12, 99)
    expl = {5: f"{n}×5 = {n * 10} ÷ 2", 25: f"{n}×25 = {n * 100} ÷ 4",
            50: f"{n}×50 = {n * 100} ÷ 2", 125: f"{n}×125 = {n * 1000} ÷ 8"}[k]
    return _mk("mul_special", level, f"{n} × {k} = ?", n * k, f"{n}*{k}", expl)


@register("mul_9s", "× 9, × 99, × 999, × 15, × 19, × 21", "Passe par une puissance de 10 ou par 20.", levels=4)
def g_mul_9s(rng, level):
    if level == 1:
        n, k = rng.randint(12, 99), 9
    elif level == 2:
        n, k = rng.randint(12, 99), 99
    elif level == 3:
        n, k = rng.randint(12, 99), 999
    else:
        k = rng.choice([15, 19, 21, 99])
        n = rng.randint(100, 999) if k == 99 else rng.randint(12, 99)
    expl = {9: f"{n}×9 = {n * 10} − {n}", 99: f"{n}×99 = {n * 100} − {n}", 999: f"{n}×999 = {n * 1000} − {n}",
            15: f"{n}×15 = {n * 10} + {n * 5}", 19: f"{n}×19 = {n * 20} − {n}", 21: f"{n}×21 = {n * 20} + {n}"}[k]
    return _mk("mul_9s", level, f"{n} × {k} = ?", n * k, f"{n}*{k}", expl)


@register("mul_2x2", "2 chiffres × 2 chiffres", "Distribution gauche→droite ; facteurs ; bases proches.")
def g_mul_2x2(rng, level):
    if level == 1:
        a, b = rng.randint(11, 19), rng.randint(11, 19)
    elif level == 2:
        a, b = rng.randint(12, 49), rng.randint(11, 29)
    elif level == 3:
        a, b = rng.randint(12, 69), rng.randint(12, 69)
    elif level == 4:
        a, b = rng.randint(21, 99), rng.randint(21, 99)
    else:
        a, b = rng.randint(31, 99), rng.randint(31, 99)
    t, u = b // 10 * 10, b % 10
    expl = f"{a}×{b} = {a}×{t} + {a}×{u} = {a * t} + {a * u}" if u else f"{a}×{b} = {a}×{t}"
    return _mk("mul_2x2", level, f"{a} × {b} = ?", a * b, f"{a}*{b}", expl)


@register("mul_3x2", "3 chiffres × 2 chiffres", "Décompose le petit facteur ; garde le total courant.", levels=4)
def g_mul_3x2(rng, level):
    if level == 1:
        a, b = rng.randint(100, 299), rng.randint(11, 19)
    elif level == 2:
        a, b = rng.randint(100, 499), rng.randint(12, 49)
    elif level == 3:
        a, b = rng.randint(100, 999), rng.randint(12, 99)
    else:
        a, b = rng.randint(100, 999), rng.randint(21, 99)
    t, u = b // 10 * 10, b % 10
    expl = f"{a}×{b} = {a}×{t} + {a}×{u} = {a * t} + {a * u}" if u else f"{a}×{b} = {a}×{t}"
    return _mk("mul_3x2", level, f"{a} × {b} = ?", a * b, f"{a}*{b}", expl)


@register("near_base", "Produits près d'une base (50, 100, 1000)", "(b+x)(b+y) = b(b+x+y) + xy.")
def g_near_base(rng, level):
    if level == 1:
        a, b, base = rng.randint(91, 99), rng.randint(91, 99), 100
    elif level == 2:
        a, b, base = rng.randint(101, 109), rng.randint(101, 109), 100
    elif level == 3:
        a, b, base = rng.randint(91, 99), rng.randint(101, 109), 100
    elif level == 4:
        a, b, base = rng.randint(46, 54), rng.randint(46, 54), 50
    else:
        a, b, base = rng.randint(990, 1010), rng.randint(990, 1010), 1000
    da, db = a - base, b - base
    return _mk("near_base", level, f"{a} × {b} = ?", a * b, f"{a}*{b}",
               f"base {base}, écarts {da:+d} et {db:+d} : {base}×({a}{db:+d}) {da * db:+d} = {base * (a + db)} {da * db:+d}")


@register("diff_squares", "(a+b)(a−b) = a²−b²", "Deux facteurs symétriques autour d'un centre.")
def g_diff_squares(rng, level):
    if level == 1:
        c, d = rng.choice(range(20, 100, 10)), rng.randint(1, 5)
    elif level == 2:
        c, d = rng.randint(15, 95), rng.randint(1, 5)
    elif level == 3:
        c, d = rng.randint(15, 95), rng.randint(1, 9)
    elif level == 4:
        c, d = rng.choice(range(100, 501, 10)), rng.randint(1, 9)
    else:
        c, d = rng.randint(101, 299), rng.randint(1, 12)
    a, b = c - d, c + d
    return _mk("diff_squares", level, f"{a} × {b} = ?", a * b, f"{a}*{b}", f"{a}×{b} = {c}² − {d}² = {c * c} − {d * d}")


@register("square_5", "Carrés spéciaux (finissant par 5, (a±d)²)", "n5² = n(n+1) puis 25.")
def g_square_5(rng, level):
    if level <= 3:
        n = {1: 10 * rng.randint(1, 9) + 5,
             2: 100 + 10 * rng.randint(0, 9) + 5,
             3: 100 * rng.randint(2, 4) + 10 * rng.randint(0, 9) + 5}[level]
        k = n // 10
        return _mk("square_5", level, f"{n}² = ?", n * n, f"{n}**2", f"{n}² : {k}×{k + 1} = {k * (k + 1)}, puis 25 → {n * n}")
    if level == 4:
        a, d = 10 * rng.randint(3, 20), rng.choice([-2, -1, 1, 2])
    else:
        a, d = rng.choice([10 * rng.randint(3, 20), 50 * rng.randint(1, 4)]), rng.choice([-4, -3, 3, 4])
    n = a + d
    return _mk("square_5", level, f"{n}² = ?", n * n, f"{n}**2", f"({a}{d:+d})² = {a * a} {2 * a * d:+d} + {d * d}")


# --------------------------------------------------------------------------- division, vérification


@register("div", "Divisions", "Décompose le dividende ; exacte puis approchée.")
def g_div(rng, level):
    if level == 5:
        d = rng.randint(3, 19)
        while True:
            a = rng.randint(100, 9999)
            if a % d:
                break
        return _mk("div", level, f"{fmt(a)} ÷ {d} (±1 %) = ?", a / d, f"{a}/{d}",
                   "Arrondis le dividende à un multiple facile de d, puis corrige.", tol_rel=0.01)
    if level == 1:
        d, q = rng.randint(2, 9), rng.randint(12, 99)
    elif level == 2:
        d, q = rng.randint(2, 9), rng.randint(20, 110)
    elif level == 3:
        d, q = rng.randint(11, 19), rng.randint(6, 50)
    else:
        d, q = rng.randint(12, 99), rng.randint(6, 99)
    a = d * q
    return _mk("div", level, f"{fmt(a)} ÷ {d} = ?", q, f"{a}/{d}", f"Décompose {a} en morceaux faciles à diviser par {d}.")


def _perturb(rng: random.Random, x: int) -> int:
    s = str(x)
    for _ in range(40):
        kind = rng.choice(["digit", "swap", "shift", "off1"])
        y = x
        if kind == "digit" and len(s) >= 2:
            i = rng.randrange(len(s))
            nd = (int(s[i]) + rng.choice([-3, -2, -1, 1, 2, 3])) % 10
            if i == 0 and nd == 0:
                continue
            y = int(s[:i] + str(nd) + s[i + 1:])
        elif kind == "swap" and len(s) >= 2:
            i = rng.randrange(len(s) - 1)
            if s[i] == s[i + 1]:
                continue
            t = list(s)
            t[i], t[i + 1] = t[i + 1], t[i]
            if t[0] == "0":
                continue
            y = int("".join(t))
        elif kind == "shift":
            y = x + rng.choice([-100, -10, 10, 100])
        else:
            y = x + rng.choice([-1, 1])
        if y != x and y > 0:
            return y
    return x + 10


@register("mod9_check", "Vrai ou faux ? (dernier chiffre, ordre de grandeur, preuve par 9)", "Valider sans recalculer.")
def g_mod9(rng, level):
    if level == 1:
        a, b = rng.randint(12, 99), rng.randint(3, 9)
        true, op = a * b, f"{a} × {b}"
    elif level == 2:
        a, b = rng.randint(12, 99), rng.randint(12, 99)
        true, op = a * b, f"{a} × {b}"
    elif level == 3:
        a, b = rng.randint(100, 999), rng.randint(12, 99)
        true, op = a * b, f"{a} × {b}"
    elif level == 4:
        xs = [rng.randint(100, 999) for _ in range(3)]
        true, op = sum(xs), " + ".join(map(str, xs))
    else:
        a, b = rng.randint(100, 999), rng.randint(100, 999)
        true, op = a * b, f"{a} × {b}"
    is_true = rng.random() < 0.5
    claimed = true if is_true else _perturb(rng, true)
    expr_op = op.replace("×", "*")
    return _mk("mod9_check", level, f"{op} = {fmt(claimed)} ? (o/n)", claimed == true, kind="bool",
               expr=f"({expr_op})=={claimed}",
               explain=f"Vrai résultat : {fmt(true)}. Tests : ordre de grandeur, dernier chiffre, somme des chiffres modulo 9.")


# --------------------------------------------------------------------------- pourcentages


@register("pct", "Pourcentages", "10 %, 5 %, 1 % ; x % de y = y % de x.", levels=4)
def g_pct(rng, level):
    while True:
        if level == 1:
            p, y = rng.choice([10, 50, 25]), 20 * rng.randint(2, 20)
        elif level == 2:
            p, y = rng.choice([5, 15, 20, 30, 75, 1]), 20 * rng.randint(2, 25)
        elif level == 3:
            p = rng.randint(2, 98)
            y = rng.choice([10, 20, 40, 50, 60, 80, 100, 120, 150, 200, 250, 300, 400, 500])
        else:
            p = rng.choice([12.5, 7.5, 2.5, 17.5, 37.5, 62.5, 8, 12, 18, 35, 45])
            y = rng.choice([40, 80, 120, 160, 200, 240, 400, 800])
        v = Fraction(str(p)) * y / 100
        if (v * 100).denominator == 1:
            break
    return _mk("pct", level, f"{fmt(p)} % de {y} = ?", float(v), f"{p}*{y}/100",
               f"1 % de {y} = {fmt(y / 100)} ; ×{fmt(p)}. Ou inverse : {y} % de {fmt(p)}.")


@register("pct_change", "Variations en %, TVA", "Hausse de 20 % = ×1,2 ; baisse de 20 % = ×0,8.")
def g_pct_change(rng, level):
    if level == 1:
        x, s = 10 * rng.randint(3, 30), rng.choice([1, -1])
        ans = x * (110 if s > 0 else 90) // 100
        q = f"{x} {'augmenté' if s > 0 else 'diminué'} de 10 % = ?"
        e, expl = f"{x}*{110 if s > 0 else 90}/100", "10 % = on décale la virgule d'un cran."
    elif level == 2:
        x, s = 4 * rng.randint(5, 50), rng.choice([1, -1])
        ans = x * (125 if s > 0 else 75) // 100
        q = f"{x} {'augmenté' if s > 0 else 'diminué'} de 25 % = ?"
        e, expl = f"{x}*{125 if s > 0 else 75}/100", "25 % = un quart."
    elif level == 3:
        p, s = rng.choice([5, 15, 20, 50]), rng.choice([1, -1])
        x = 20 * rng.randint(2, 30)
        ans = x * (100 + s * p) // 100
        q = f"{x} {'augmenté' if s > 0 else 'diminué'} de {p} % = ?"
        e, expl = f"{x}*{100 + s * p}/100", f"Facteur multiplicatif : ×{(100 + s * p) / 100:g}."
    elif level == 4:
        x = 5 * rng.randint(4, 60)
        ans = x * 6 // 5
        q = f"Prix HT {x} € : prix TTC avec TVA 20 % = ?"
        e, expl = f"{x}*6/5", "TTC = HT × 1,2 = HT + HT/5."
    else:
        if rng.random() < 0.5:
            ttc = 6 * rng.randint(10, 80)
            ans = ttc * 5 // 6
            q = f"Prix TTC {ttc} € (TVA 20 %) : prix HT = ?"
            e, expl = f"{ttc}*5/6", "HT = TTC ÷ 1,2 = TTC × 5/6."
        else:
            p2 = 4 * rng.randint(10, 80)
            ans = p2 * 5 // 4
            q = f"Après une baisse de 20 % le prix est {p2} €. Prix initial = ?"
            e, expl = f"{p2}*5/4", "Prix initial = prix final ÷ 0,8 = ×5/4."
    return _mk("pct_change", level, q, ans, e, expl)


# --------------------------------------------------------------------------- estimation


@register("round_est", "Estimation de produits (±5 %)", "Arrondis un facteur vers le haut, l'autre vers le bas.")
def g_round_est(rng, level):
    ranges = {1: ((12, 99), (3, 9)), 2: ((12, 99), (12, 99)), 3: ((100, 999), (12, 99)),
              4: ((100, 999), (100, 999)), 5: ((1000, 9999), (100, 999))}
    (a0, a1), (b0, b1) = ranges[level]
    a, b = rng.randint(a0, a1), rng.randint(b0, b1)
    return _mk("round_est", level, f"Estime {fmt(a)} × {fmt(b)} (±5 %)", a * b, f"{a}*{b}",
               "Arrondis un facteur vers le haut et l'autre vers le bas pour compenser.", tol_rel=0.05)


@register("sqrt_est", "Racines carrées / cubiques approchées", "√n ≈ k + (n − k²)/(2k+1).")
def g_sqrt(rng, level):
    def nonsquare(lo, hi):
        while True:
            n = rng.randint(lo, hi)
            if math.isqrt(n) ** 2 != n:
                return n

    if level == 1:
        k = rng.randint(2, 20)
        return _mk("sqrt_est", level, f"√{k * k} = ?", k, f"{k * k}**0.5", "Carré parfait.")
    if level == 4:
        k = rng.randint(2, 10)
        return _mk("sqrt_est", level, f"∛{k ** 3} = ?", k, f"{k ** 3}**(1/3)", "Cube parfait.")
    n = nonsquare(*{2: (2, 200), 3: (201, 10000), 5: (10001, 1000000)}[level])
    k = math.isqrt(n)
    return _mk("sqrt_est", level, f"√{fmt(n)} (±2 %) = ?", math.sqrt(n), f"{n}**0.5",
               f"{k}² = {k * k} ; √{n} ≈ {k} + {n - k * k}/{2 * k + 1}", tol_rel=0.02)


@register("rule72", "Règle de 72 et croissance", "Temps de doublement ≈ 72 / taux (%).")
def g_rule72(rng, level):
    if level == 1:
        r = rng.choice([2, 3, 4, 6, 8, 9, 12])
        return _mk("rule72", level, f"À {r} % par an, en combien d'années double-t-on (±10 %) ?",
                   math.log(2) / math.log(1 + r / 100), f"math.log(2)/math.log(1+{r}/100)", f"72/{r} = {72 / r:g}", tol_rel=0.10)
    if level == 2:
        r = rng.choice([3, 4, 6, 8, 9, 12])
        return _mk("rule72", level, f"À {r} % par an, en combien d'années ×4 (±10 %) ?",
                   math.log(4) / math.log(1 + r / 100), f"math.log(4)/math.log(1+{r}/100)", f"Deux doublements : 2 × 72/{r} = {144 / r:g}", tol_rel=0.10)
    if level == 3:
        r = rng.choice([2, 3, 4, 5, 6, 8, 10])
        return _mk("rule72", level, f"À {r} % par an, en combien d'années ×3 (±10 %) ?",
                   math.log(3) / math.log(1 + r / 100), f"math.log(3)/math.log(1+{r}/100)", f"Triplement ≈ 110/{r} = {110 / r:g}", tol_rel=0.10)
    if level == 4:
        n = rng.choice([6, 8, 9, 12, 18])
        return _mk("rule72", level, f"Quel taux annuel (en %) pour doubler en {n} ans (±10 %) ?",
                   (2 ** (1 / n) - 1) * 100, f"(2**(1/{n})-1)*100", f"72/{n} = {72 / n:g} %", tol_rel=0.10)
    r, n = rng.choice([2, 3, 4, 5, 6, 7, 8]), rng.choice([5, 8, 10, 12, 15, 20])
    return _mk("rule72", level, f"Facteur de croissance de {r} %/an pendant {n} ans (±3 %) ? (ex. 1,63)",
               (1 + r / 100) ** n, f"(1+{r}/100)**{n}", "(1+r)^n ≈ 1 + nr + n(n−1)r²/2, puis ajuste.", tol_rel=0.03)


@register("log_est", "Logarithmes mentaux", "log10(2) ≈ 0,301 ; log10(3) ≈ 0,477 ; log10(7) ≈ 0,845.")
def g_log(rng, level):
    if level == 1:
        k = rng.randint(-3, 6)
        return _mk("log_est", level, f"log10(10^{k}) = ?", k, f"math.log10(10**({k}))", "Le logarithme décimal d'une puissance de 10 est son exposant.")
    if level == 5:
        x = rng.choice([2, 3, 5, 6, 7, 10, 20, 50, 100])
        return _mk("log_est", level, f"ln({x}) (±0,03) = ?", math.log(x), f"math.log({x})",
                   "ln 2 ≈ 0,693 ; ln 10 ≈ 2,303 ; ln x = 2,303 × log10 x.", tol_abs=0.03)
    pool = {2: [2, 4, 5, 8], 3: [3, 6, 9], 4: [7, 12, 14, 15, 18, 21, 24, 27, 28, 35, 36, 42, 49]}[level]
    a, k = rng.choice(pool), rng.randint(0, 5)
    x = a * 10 ** k
    tol = 0.01 if level < 4 else 0.02
    return _mk("log_est", level, f"log10({fmt(x)}) (±{str(tol).replace('.', ',')}) = ?", math.log10(x), f"math.log10({x})",
               "Factorise : log10(a×b) = log10 a + log10 b ; puis ajoute l'exposant.", tol_abs=tol)


@register("sci_units", "Unités et notation scientifique", "Chaîne de conversions ; coefficients × exposants.")
def g_sci_units(rng, level):
    if level == 1:
        kind = rng.choice(["h_min", "d_h", "min_h", "h_s"])
        if kind == "h_min":
            x = rng.choice([1.5, 2.5, 3.5, 0.75, 1.25, 2.25, 4.5])
            q, ans, e = f"{fmt(x)} h en minutes", x * 60, f"{x}*60"
        elif kind == "d_h":
            x = rng.choice([1.5, 2.5, 3, 4, 0.5, 2])
            q, ans, e = f"{fmt(x)} jours en heures", x * 24, f"{x}*24"
        elif kind == "min_h":
            x = rng.choice([30, 45, 90, 150, 210, 270, 360])
            q, ans, e = f"{x} min en heures", x / 60, f"{x}/60"
        else:
            x = rng.choice([1, 2, 3, 0.5, 1.5, 0.25])
            q, ans, e = f"{fmt(x)} h en secondes", x * 3600, f"{x}*3600"
        return _mk("sci_units", level, q + " = ?", ans, e, "Chaîne d'unités : multiplie ou divise par 60 / 24.")
    if level == 2:
        if rng.random() < 0.5:
            v = rng.choice([18, 36, 54, 72, 90, 108, 126, 144])
            return _mk("sci_units", level, f"{v} km/h en m/s = ?", float(Fraction(v * 10, 36)), f"{v}*10/36", "m/s = km/h ÷ 3,6.")
        v = rng.choice([5, 10, 15, 20, 25, 30, 35, 40])
        return _mk("sci_units", level, f"{v} m/s en km/h = ?", float(Fraction(v * 36, 10)), f"{v}*36/10", "km/h = m/s × 3,6.")
    if level == 3:
        a, b, p, r = rng.randint(2, 9), rng.randint(2, 9), rng.randint(1, 8), rng.randint(1, 8)
        return _mk("sci_units", level, f"({a} × 10^{p}) × ({b} × 10^{r}) = ?  (ex. 6e7 accepté)", float(a * b * 10 ** (p + r)),
                   f"{a}*10**{p}*{b}*10**{r}", f"{a}×{b} = {a * b} ; exposants : {p}+{r} = {p + r}.")
    if level == 4:
        a, b, p = rng.randint(2, 9), rng.choice([2, 3, 4, 5, 6, 8]), rng.randint(2, 9)
        r = rng.randint(-4, p)
        return _mk("sci_units", level, f"({a * b} × 10^{p}) ÷ ({b} × 10^{r}) = ?  (ex. 6e7 accepté)", float(a * 10 ** (p - r)),
                   f"({a * b}*10**{p})/({b}*10**({r}))", f"Coefficients : {a * b}/{b} = {a} ; exposants : {p}−({r}) = {p - r}.")
    kind = rng.choice(["g_cm3", "L_m3", "mL_L", "km2_m2", "cm3_L"])
    if kind == "g_cm3":
        x = rng.choice(["0.8", "1", "1.2", "2.7", "7.8", "11.3"])
        return _mk("sci_units", level, f"{x.replace('.', ',')} g/cm³ en kg/m³ = ?", float(Fraction(x) * 1000), f"{x}*1000", "1 g/cm³ = 1000 kg/m³.")
    if kind == "L_m3":
        x = rng.choice([5, 25, 250, 1500, 40])
        return _mk("sci_units", level, f"{x} L en m³ = ?", x / 1000, f"{x}/1000", "1 m³ = 1000 L.")
    if kind == "mL_L":
        x = rng.choice([250, 75, 500, 1200, 330])
        return _mk("sci_units", level, f"{x} mL en L = ?", x / 1000, f"{x}/1000", "1 L = 1000 mL.")
    if kind == "km2_m2":
        x = rng.choice([2, 0.5, 3.5, 12, 0.04])
        return _mk("sci_units", level, f"{fmt(x)} km² en m² = ?", float(Fraction(str(x)) * 10 ** 6), f"{x}*10**6", "1 km² = 10^6 m².")
    x = rng.choice([500, 2500, 750, 125, 40000])
    return _mk("sci_units", level, f"{x} cm³ en L = ?", x / 1000, f"{x}/1000", "1 L = 1000 cm³.")


@register("orders", "Ordres de grandeur (hypothèses données)", "Chaîne de facteurs ; notation scientifique acceptée (ex. 6e7).")
def g_orders(rng, level):
    if level == 1:
        d = rng.choice([10, 30, 100, 365, 1000])
        q, val, e = f"Combien de secondes dans {d} jours ? (±10 %)", d * 86400, f"{d}*86400"
    elif level == 2:
        y, litres = rng.choice([1, 2, 5, 10, 30, 80]), rng.choice([1.5, 2, 2.5, 3])
        q, val, e = f"Litres d'eau bus en {y} an(s) à {fmt(litres)} L/jour ? (±10 %)", 365 * y * litres, f"365*{y}*{litres}"
    elif level == 3:
        y, rate = rng.choice([1, 5, 10, 80]), rng.choice([12, 14, 16])
        q, val, e = f"Respirations en {y} an(s) à {rate}/min ? (±10 %)", rate * 60 * 24 * 365 * y, f"{rate}*60*24*365*{y}"
    elif level == 4:
        y, bpm = rng.choice([10, 50, 80]), rng.choice([60, 70, 80])
        q, val, e = f"Battements de cœur en {y} ans à {bpm} bpm ? (±10 %)", bpm * 60 * 24 * 365 * y, f"{bpm}*60*24*365*{y}"
    else:
        y, pages, words = rng.choice([1, 5, 10]), rng.choice([10, 20, 30, 50]), rng.choice([250, 300, 350])
        q, val, e = (f"Mots lus en {y} an(s) à {pages} pages/jour de {words} mots ? (±10 %)",
                     pages * words * 365 * y, f"{pages}*{words}*365*{y}")
    return _mk("orders", level, q, float(val), e, "Écris chaque facteur en notation scientifique, multiplie les coefficients, additionne les exposants.", tol_rel=0.10)


# --------------------------------------------------------------------------- charge mentale


@register("chain", "Chaînes d'opérations", "Garde seulement le total courant ; regroupe les ronds.")
def g_chain(rng, level):
    n_terms, lo, hi = {1: (4, 10, 60), 2: (5, 10, 60), 3: (6, 10, 99), 4: (6, 100, 400), 5: (8, 10, 400)}[level]
    total = rng.randint(lo, hi)
    parts, expr = [fmt(total)], str(total)
    for _ in range(n_terms - 1):
        x = rng.randint(lo, hi)
        if rng.random() < 0.5 or total - x < 0:
            total += x
            parts.append(f"+ {x}")
            expr += f"+{x}"
        else:
            total -= x
            parts.append(f"− {x}")
            expr += f"-{x}"
    return _mk("chain", level, " ".join(parts) + " = ?", total, expr, "Dis le total courant à voix haute à chaque étape.")


@register("counting", "Dénombrement et probabilités simples", "Produit des choix ; complément pour « au moins un ».")
def g_counting(rng, level):
    if level == 1:
        n = rng.randint(5, 20)
        return _mk("counting", level, f"Poignées de main entre {n} personnes (chacune avec chacune) ?", n * (n - 1) // 2,
                   f"{n}*({n}-1)//2", "C(n,2) = n(n−1)/2.")
    if level == 2:
        if rng.random() < 0.5:
            n = rng.randint(3, 7)
            return _mk("counting", level, f"Façons d'ordonner {n} personnes dans une file ?", math.factorial(n), f"math.factorial({n})", f"{n}! = {n} × {n - 1} × … × 1.")
        n = rng.randint(3, 10)
        return _mk("counting", level, f"Combien de sous-ensembles (vide compris) pour un ensemble à {n} éléments ?", 2 ** n, f"2**{n}", "Chaque élément est dedans ou dehors : 2^n.")
    if level == 3:
        n = rng.randint(5, 9)
        if rng.random() < 0.5:
            return _mk("counting", level, f"Podiums possibles (1er, 2e, 3e) avec {n} concurrents ?", n * (n - 1) * (n - 2), f"{n}*({n}-1)*({n}-2)", "n(n−1)(n−2).")
        return _mk("counting", level, f"Comités de 3 personnes parmi {n} ?", math.comb(n, 3), f"math.comb({n},3)", "C(n,3) = n(n−1)(n−2)/6.")
    if level == 4:
        k = rng.randint(2, 4)
        if rng.random() < 0.5:
            return _mk("counting", level, f"P(au moins un 6 en {k} lancers de dé), en % (±1) ?", 100 * (1 - (5 / 6) ** k),
                       f"100*(1-(5/6)**{k})", "1 − P(aucun 6) = 1 − (5/6)^k.", tol_abs=1.0)
        k = rng.randint(2, 5)
        return _mk("counting", level, f"P(au moins une face en {k} lancers de pièce), en % (±1) ?", 100 * (1 - 0.5 ** k),
                   f"100*(1-0.5**{k})", "1 − (1/2)^k.", tol_abs=1.0)
    k = rng.choice([4, 5, 6])
    j = rng.randint(1, k - 1)
    return _mk("counting", level, f"P(exactement {j} face(s) en {k} lancers de pièce), en % (±0,5) ?", 100 * math.comb(k, j) / 2 ** k,
               f"100*math.comb({k},{j})/2**{k}", f"C({k},{j}) / 2^{k}.", tol_abs=0.5)


@register("stats_mental", "Moyennes, médianes, écart-type", "Somme puis division ; tri mental ; écarts à la moyenne.")
def g_stats(rng, level):
    if level == 1:
        while True:
            xs = [rng.randint(10, 60) for _ in range(3)]
            if sum(xs) % 3 == 0:
                break
        return _mk("stats_mental", level, f"Moyenne de {', '.join(map(str, xs))} ?", sum(xs) // 3, f"({'+'.join(map(str, xs))})/3", "Somme puis ÷ 3.")
    if level == 2:
        while True:
            xs = [rng.randint(10, 99) for _ in range(5)]
            if sum(xs) % 5 == 0:
                break
        return _mk("stats_mental", level, f"Moyenne de {', '.join(map(str, xs))} ?", sum(xs) // 5, f"({'+'.join(map(str, xs))})/5", "Somme puis ÷ 5 (ou écarts à une valeur centrale).")
    if level == 3:
        ws = rng.choice([[2, 3, 5], [1, 4, 5], [3, 3, 4], [2, 2, 6], [1, 2, 3, 4]])
        vs = [rng.randint(5, 40) for _ in ws]
        tot = sum(w * v for w, v in zip(ws, vs))
        desc = ", ".join(f"{v} (poids {w})" for v, w in zip(vs, ws))
        return _mk("stats_mental", level, f"Moyenne pondérée de {desc} ? (poids sommant à 10)", tot / 10,
                   "(" + "+".join(f"{w}*{v}" for w, v in zip(ws, vs)) + ")/10", "Σ(poids × valeur) ÷ 10.")
    if level == 4:
        xs = rng.sample(range(10, 100), 7)
        return _mk("stats_mental", level, f"Médiane de {', '.join(map(str, xs))} ?", sorted(xs)[3], f"sorted([{','.join(map(str, xs))}])[3]", "Trie mentalement, prends le 4e.")
    m = rng.randint(10, 50)
    offs = rng.choice([[-4, -2, 0, 2, 4], [-3, -1, 0, 1, 3], [-6, -3, 0, 3, 6], [-5, -1, 0, 1, 5], [-2, -2, 0, 2, 2]])
    xs = [m + o for o in offs]
    rng.shuffle(xs)
    sd = math.sqrt(sum((x - m) ** 2 for x in xs) / 5)
    return _mk("stats_mental", level, f"Écart-type (population, ±5 %) de {', '.join(map(str, xs))} ?", sd,
               f"math.sqrt(sum((x-{m})**2 for x in [{','.join(map(str, xs))}])/5)",
               f"Moyenne = {m} ; carrés des écarts, moyenne, racine.", tol_rel=0.05)


@register("compound", "Intérêts composés et inflation", "(1+r)^n ≈ 1 + nr + n(n−1)r²/2.")
def g_compound(rng, level):
    if level == 1:
        cap, r, n = rng.choice([1000, 2000, 5000]), rng.choice([2, 3, 4, 5, 6]), rng.randint(2, 5)
        return _mk("compound", level, f"Intérêts simples de {cap} € à {r} % pendant {n} ans ?", cap * r * n // 100, f"{cap}*{r}*{n}/100", "capital × taux × durée.")
    if level == 2:
        cap = rng.choice([100, 500, 1000, 2000])
        return _mk("compound", level, f"{cap} € à 10 % composé pendant 2 ans = ?", cap * 121 // 100, f"{cap}*1.1**2", "1,1² = 1,21.")
    if level == 3:
        cap = rng.choice([1000, 2000, 5000])
        return _mk("compound", level, f"{cap} € à 5 % composé pendant 3 ans (±1 %) ?", cap * 1.05 ** 3, f"{cap}*1.05**3", "1,05³ ≈ 1 + 0,15 + 0,0075.", tol_rel=0.01)
    if level == 4:
        r, n = rng.choice([(6, 5), (4, 8), (8, 6), (3, 10)])
        return _mk("compound", level, f"1000 € à {r} % composé pendant {n} ans (±2 %) ?", 1000 * (1 + r / 100) ** n, f"1000*(1+{r}/100)**{n}",
                   "(1+r)^n ≈ 1 + nr + n(n−1)r²/2.", tol_rel=0.02)
    infl, n = rng.choice([(2, 10), (3, 10), (4, 5), (5, 10)])
    return _mk("compound", level, f"Inflation de {infl} %/an pendant {n} ans : perte de pouvoir d'achat en % (±2 points) ?",
               100 * (1 - 1 / (1 + infl / 100) ** n), f"100*(1-1/(1+{infl}/100)**{n})", "1 − 1/(1+i)^n.", tol_abs=2.0)


@register("rates", "Vitesses, débits, taux", "d = v·t ; moyenne harmonique ; travail en commun.")
def g_rates(rng, level):
    if level == 1:
        while True:
            v, m = rng.choice([30, 45, 60, 90, 120]), rng.choice(range(10, 151, 5))
            if (v * m) % 60 == 0:
                break
        d = v * m // 60
        return _mk("rates", level, f"Un train à {v} km/h parcourt {d} km. Durée en minutes ?", m, f"{d}/{v}*60", "t = d / v (en h), ×60.")
    if level == 2:
        if rng.random() < 0.5:
            pace = rng.choice([3, 4, 5, 6, 10, 12])
            return _mk("rates", level, f"Allure de {pace} min/km : vitesse en km/h ?", 60 // pace, f"60/{pace}", "60 ÷ allure.")
        v = rng.choice([6, 10, 12, 15, 20])
        return _mk("rates", level, f"Vitesse de {v} km/h : allure en min/km ?", 60 / v, f"60/{v}", "60 ÷ vitesse.")
    if level == 3:
        k = 5 * rng.randint(1, 6)
        a, b = 3 * k, 2 * k
        return _mk("rates", level, f"Aller à {a} km/h, retour à {b} km/h (même distance). Vitesse moyenne ?", 2 * a * b // (a + b), f"2*{a}*{b}/({a}+{b})",
                   "Moyenne harmonique 2ab/(a+b), pas la moyenne arithmétique.")
    if level == 4:
        if rng.random() < 0.5:
            r = rng.choice([12, 15, 18, 20, 25, 30, 35, 40, 45, 50])
            return _mk("rates", level, f"{r} €/h à 2 000 h/an : combien par an ?", r * 2000, f"{r}*2000", "×2000 (≈ 40 h × 50 semaines).")
        r = rng.choice([2, 3, 4, 5, 6, 8, 10])
        return _mk("rates", level, f"{r} €/jour : combien sur 365 jours ?", r * 365, f"{r}*365", "×365 = ×300 + ×65.")
    x, y = rng.choice([(6, 3), (12, 4), (10, 15), (20, 30), (12, 6), (15, 10), (30, 20), (12, 12)])
    return _mk("rates", level, f"A fait un travail en {x} h, B en {y} h. Ensemble ? (en h)", x * y / (x + y), f"{x}*{y}/({x}+{y})", "1/(1/x + 1/y) = xy/(x+y).")


# --------------------------------------------------------------------------- calendrier (Doomsday)

_ANCHOR = {1: 0, 2: 5, 3: 3, 0: 2}  # (siècle mod 4) → jour (0 = dimanche) : 1700 dim, 1800 ven, 1900 mer, 2000 mar


def is_leap(y: int) -> bool:
    return y % 4 == 0 and (y % 100 != 0 or y % 400 == 0)


def doomsday_of_year(y: int) -> int:
    c, yy = divmod(y, 100)
    a, b = divmod(yy, 12)
    return (_ANCHOR[c % 4] + a + b + b // 4) % 7


def month_doomsday(y: int, m: int) -> int:
    leap = is_leap(y)
    return {1: 4 if leap else 3, 2: 29 if leap else 28, 3: 14, 4: 4, 5: 9, 6: 6,
            7: 11, 8: 8, 9: 5, 10: 10, 11: 7, 12: 12}[m]


def weekday_doomsday(y: int, m: int, d: int) -> int:
    """0 = dimanche … 6 = samedi, par l'algorithme Doomsday de Conway."""
    return (doomsday_of_year(y) + d - month_doomsday(y, m)) % 7


def doomsday_explain(y: int, m: int, d: int) -> str:
    c, yy = divmod(y, 100)
    a, b = divmod(yy, 12)
    anchor = _ANCHOR[c % 4]
    dd = doomsday_of_year(y)
    md = month_doomsday(y, m)
    wd = weekday_doomsday(y, m, d)
    return (f"ancre {c * 100} = {WEEKDAYS0[anchor]} ; {yy} = {a}×12 + {b} → {a}+{b}+{b // 4} = {a + b + b // 4} ; "
            f"doomsday {y} = {WEEKDAYS0[dd]} ; le {md}/{m:02d} en est un → le {d}/{m:02d} = {WEEKDAYS0[wd]}")


@register("doomsday", "Jour de la semaine d'une date (Doomsday)", "Ancre du siècle + année + jour repère du mois.")
def g_doomsday(rng, level):
    lo, hi = {1: (2024, 2030), 2: (2000, 2099), 3: (1900, 2099), 4: (1800, 2199), 5: (1600, 2399)}[level]
    y = rng.randint(lo, hi)
    m = rng.randint(1, 12)
    d = rng.randint(1, calendar.monthrange(y, m)[1])
    wd = weekday_doomsday(y, m, d)
    return _mk("doomsday", level, f"Quel jour de la semaine : {d:02d}/{m:02d}/{y} ?", WEEKDAYS0[wd], kind="text",
               expr=f"{y},{m},{d}", explain=doomsday_explain(y, m, d))


# --------------------------------------------------------------------------- accès commun


def make_problem(name: str, level: int, rng: random.Random) -> Problem:
    mod = MODULES[name]
    level = max(1, min(mod.levels, level))
    return mod.gen(rng, level)


# Test parallèle : mêmes catégories, mêmes niveaux, nombres différents (graine = identifiant du formulaire).
TEST_BLUEPRINT = [
    ("add", 3, 2), ("sub", 3, 2),
    ("mul_2x1", 2, 2), ("mul_3x1", 2, 2),
    ("mul_2x2", 3, 4),
    ("pct", 3, 2), ("pct_change", 3, 2),
    ("squares", 3, 1), ("diff_squares", 3, 1), ("near_base", 2, 1), ("round_est", 2, 1),
]


def make_test_form(form_id: str) -> List[Problem]:
    rng = random.Random(f"entrainement-test-{form_id}")
    out: List[Problem] = []
    for name, level, n in TEST_BLUEPRINT:
        for _ in range(n):
            out.append(make_problem(name, level, rng))
    rng.shuffle(out)
    return out
