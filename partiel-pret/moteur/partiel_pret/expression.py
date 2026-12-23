"""Petites expressions de fonctions pour les courbes des figures (« x^2 - 1 », « 2sin(x) », « sqrt(x+1) »).

Analyse descendante écrite à la main : AUCUN eval, aucun nom Python. Seuls existent la variable x, les
nombres (virgule ou point), pi (ou π) et e, les opérateurs + - * / ^ (× · − acceptés), les parenthèses,
la multiplication implicite (« 2x », « 3(x+1) », « (x-1)(x+2) ») et les fonctions de LISTE_BLANCHE.
Longueur, nombre de lexèmes et profondeur sont bornés ; toute erreur de calcul (division par 0, racine
d'un négatif, débordement) donne None : la courbe est simplement interrompue en ce point.
"""

from __future__ import annotations

import math
import re
from collections.abc import Callable

LONGUEUR_MAX = 120
LEXEMES_MAX = 80
PROFONDEUR_MAX = 30

LISTE_BLANCHE: dict[str, Callable[[float], float]] = {
    "sqrt": math.sqrt, "racine": math.sqrt, "abs": abs, "exp": math.exp, "ln": math.log,
    "log": math.log10, "sin": math.sin, "cos": math.cos, "tan": math.tan,
}
CONSTANTES = {"pi": math.pi, "e": math.e}
_UNICODE = str.maketrans({"−": "-", "×": "*", "·": "*", "π": " pi ", "²": "^2", "³": "^3"})
_LEXEME = re.compile(r"\s*(?:(\d+(?:[.,]\d+)?)|([a-z]+)|(\S))")


class ExpressionInvalide(ValueError):
    pass


def _lexemes(source: str) -> list[tuple[str, object]]:
    out: list[tuple[str, object]] = []
    for m in _LEXEME.finditer(source):
        nombre, nom, signe = m.groups()
        if nombre is not None:
            out.append(("n", float(nombre.replace(",", "."))))
        elif nom is not None:
            if nom == "x":
                out.append(("x", None))
            elif nom in CONSTANTES:
                out.append(("n", CONSTANTES[nom]))
            elif nom in LISTE_BLANCHE:
                out.append(("f", nom))
            else:
                permis = ", ".join(sorted(LISTE_BLANCHE))
                raise ExpressionInvalide(f"« {nom} » inconnu (permis : x, pi, e, {permis} ; écrire 2*x*pi plutôt que 2xpi)")
        elif signe is not None:
            if signe not in "+-*/^()":
                raise ExpressionInvalide(f"caractère « {signe} » interdit (permis : chiffres, x, + - * / ^ et parenthèses)")
            out.append((signe, None))
    return out


class _Analyseur:
    def __init__(self, lex: list[tuple[str, object]]):
        self.lex, self.i, self.prof = lex, 0, 0

    def voir(self) -> str | None:
        return self.lex[self.i][0] if self.i < len(self.lex) else None

    def prendre(self) -> tuple[str, object]:
        t = self.lex[self.i]
        self.i += 1
        return t

    def _descendre(self) -> None:
        self.prof += 1
        if self.prof > PROFONDEUR_MAX:
            raise ExpressionInvalide("expression trop imbriquée")

    def somme(self):
        self._descendre()
        a = self.produit()
        while self.voir() in ("+", "-"):
            op = self.prendre()[0]
            a = (op, a, self.produit())
        self.prof -= 1
        return a

    def produit(self):
        a = self.unaire()
        while True:
            t = self.voir()
            if t in ("*", "/"):
                self.prendre()
                a = (t, a, self.unaire())
            elif t in ("n", "x", "f", "("):  # multiplication implicite : 2x, 3(x+1), x sin(x)
                a = ("*", a, self.puissance())
            else:
                return a

    def unaire(self):
        if self.voir() in ("+", "-"):
            op = self.prendre()[0]
            self._descendre()
            v = self.unaire()
            self.prof -= 1
            return ("neg", v) if op == "-" else v
        return self.puissance()

    def puissance(self):
        base = self.atome()
        if self.voir() == "^":
            self.prendre()
            self._descendre()
            exposant = self.unaire()  # à droite d'abord : 2^3^2 = 2^9 ; 2^-1 permis
            self.prof -= 1
            return ("^", base, exposant)
        return base

    def atome(self):
        t = self.voir()
        if t is None:
            raise ExpressionInvalide("expression incomplète")
        genre, valeur = self.prendre()
        if genre == "n":
            return ("n", valeur)
        if genre == "x":
            return ("x",)
        if genre == "f":
            if self.voir() != "(":
                raise ExpressionInvalide(f"parenthèse attendue après « {valeur} » : {valeur}(x)")
            return ("f", valeur, self.parentheses())
        if genre == "(":
            self.i -= 1
            return self.parentheses()
        raise ExpressionInvalide(f"« {genre} » mal placé")

    def parentheses(self):
        self.prendre()
        v = self.somme()
        if self.voir() != ")":
            raise ExpressionInvalide("parenthèse non fermée")
        self.prendre()
        return v


def analyser(source: str):
    """Arbre de l'expression ; lève ExpressionInvalide (message en français)."""
    if not isinstance(source, str) or not source.strip():
        raise ExpressionInvalide("expression vide")
    if len(source) > LONGUEUR_MAX:
        raise ExpressionInvalide(f"expression trop longue ({len(source)} caractères, {LONGUEUR_MAX} au plus)")
    lex = _lexemes(source.lower().translate(_UNICODE))
    if len(lex) > LEXEMES_MAX:
        raise ExpressionInvalide(f"expression trop longue ({len(lex)} éléments, {LEXEMES_MAX} au plus)")
    a = _Analyseur(lex)
    arbre = a.somme()
    if a.voir() is not None:
        raise ExpressionInvalide(f"« {a.voir()} » en trop")
    return arbre


def evaluer(arbre, x: float) -> float | None:
    """Valeur en x, ou None si elle n'existe pas (ou n'est pas un nombre fini)."""
    try:
        v = _eval(arbre, x)
    except (ValueError, ZeroDivisionError, OverflowError, TypeError):
        return None
    return v if isinstance(v, float) and math.isfinite(v) else None


def _eval(a, x: float) -> float:
    genre = a[0]
    if genre == "n":
        return float(a[1])
    if genre == "x":
        return float(x)
    if genre == "neg":
        return -_eval(a[1], x)
    if genre == "f":
        return float(LISTE_BLANCHE[a[1]](_eval(a[2], x)))
    g, d = _eval(a[1], x), _eval(a[2], x)
    if genre == "+":
        return g + d
    if genre == "-":
        return g - d
    if genre == "*":
        return g * d
    if genre == "/":
        return g / d
    return math.pow(g, d)  # « ^ » : ValueError pour (-8)^(1/3), jamais de nombre complexe
