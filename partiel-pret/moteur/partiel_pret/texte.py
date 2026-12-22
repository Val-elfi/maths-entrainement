"""Outils de texte partagés : segments LaTeX, échappement, longueur visible, slug.

Convention des champs texte d'un pack : du HTML léger (<b>, <code>…) dans lequel
les formules sont entre $…$ (en ligne) ou $$…$$ (centrées). Un dollar littéral
s'écrit \\$ (mais mieux vaut écrire « dollars »).
"""

from __future__ import annotations

import html
import re
import unicodedata
from dataclasses import dataclass

_DOLLAR = re.compile(r"(?<!\\)\$")
_COMMANDE = re.compile(r"\\[A-Za-z]+")
_ESPACES = re.compile(r"\s+")


@dataclass(frozen=True)
class Segment:
    """Morceau d'un texte : soit du texte ordinaire, soit une formule."""

    texte: str
    maths: bool
    affiche: bool = False  # True pour $$…$$


def compter_dollars(s: str) -> int:
    """Nombre de $ non échappés."""
    return len(_DOLLAR.findall(s))


def decouper(s: str) -> list[Segment]:
    """Découpe en segments texte / maths. Un $ orphelin final reste du texte."""
    segments: list[Segment] = []
    i = 0
    tampon: list[str] = []
    n = len(s)
    while i < n:
        c = s[i]
        if c == "\\" and i + 1 < n and s[i + 1] == "$":
            tampon.append("\\$")
            i += 2
            continue
        if c == "$":
            affiche = s.startswith("$$", i)
            delim = "$$" if affiche else "$"
            fin = _chercher_fin(s, i + len(delim), delim)
            if fin < 0:  # pas de fermeture : on laisse en texte
                tampon.append(s[i:])
                break
            if tampon:
                segments.append(Segment("".join(tampon), False))
                tampon = []
            segments.append(Segment(s[i + len(delim):fin], True, affiche))
            i = fin + len(delim)
            continue
        tampon.append(c)
        i += 1
    if tampon:
        segments.append(Segment("".join(tampon), False))
    return segments


def _chercher_fin(s: str, debut: int, delim: str) -> int:
    i = debut
    while True:
        j = s.find(delim, i)
        if j < 0:
            return -1
        if j > 0 and s[j - 1] == "\\":
            i = j + 1
            continue
        return j


def formules(s: str) -> list[str]:
    return [seg.texte for seg in decouper(s) if seg.maths]


def accolades_equilibrees(formule: str) -> bool:
    """Vérifie { } dans une formule (en ignorant \\{ et \\})."""
    niveau = 0
    i = 0
    while i < len(formule):
        c = formule[i]
        if c == "\\":
            i += 2
            continue
        if c == "{":
            niveau += 1
        elif c == "}":
            niveau -= 1
            if niveau < 0:
                return False
        i += 1
    return niveau == 0


def formule_html(seg: Segment) -> str:
    """Une formule prête pour la page : délimiteurs gardés, <, > et & échappés.

    Sans ça, « $a<b$ » casserait la page (le navigateur lirait « <b » comme une balise).
    Seul endroit où une formule est écrite dans la page (surete.py et markdown.py l'appellent).
    """
    d = "$$" if seg.affiche else "$"
    return d + html.escape(seg.texte, quote=False) + d


# Ponctuation autour d'une formule en ligne : collée à la formule pour qu'un « ? », un « ; » ou un « » » ne passe
# jamais seul au début d'une ligne, ni un « « » ou une « ( » seul à la fin (sur mobile, Chromium coupe avant et
# après chaque bloc KaTeX, même contre une espace insécable).
_PONCT_APRES = re.compile(r"([ \u00a0\u202f]?)([?!;:.,)\]»%…]+)")
_OUVRANT_AVANT = re.compile(r"([«(\[])([ \u00a0\u202f]?)$")
CLASSE_COLLEE = "pp-nb"  # CSS du gabarit : nowrap autour, normal dans .katex, dernier .base en inline
CLASSE_OUVRANT = "pp-ouv"  # en plus quand un « ou une ( précède : premier .base en inline


def ponctuation_collee(t: str) -> tuple[str, int]:
    """Ponctuation au début de `t` (texte qui suit une formule) : (texte à coller, nb de caractères pris).

    Une espace ordinaire devant devient insécable (fine devant ? ! ; , normale devant : » %).
    ("", 0) si `t` ne commence pas par une ponctuation."""
    m = _PONCT_APRES.match(t)
    if not m:
        return "", 0
    espace, ponct = m.groups()
    if espace == " ":
        espace = "\u202f" if ponct[0] in "?!;" else "\u00a0"
    return espace + ponct, m.end()


def ouverture_collee(t: str) -> tuple[str, int]:
    """« ou ( à la fin de `t` (texte qui précède une formule) : (texte à coller, nb de caractères pris)."""
    m = _OUVRANT_AVANT.search(t)
    if not m:
        return "", 0
    ouvrant, espace = m.groups()
    if espace == " ":
        espace = "\u00a0"
    return ouvrant + espace, len(m.group(0))


def formule_collee(seg: Segment, ponct_html: str, ouv_html: str = "") -> str:
    """Formule + ponctuation qui l'entoure, dans un <span class="pp-nb"> (formule en ligne seulement)."""
    if seg.affiche or not (ponct_html or ouv_html):
        return ouv_html + formule_html(seg) + ponct_html
    classe = CLASSE_COLLEE + (" " + CLASSE_OUVRANT if ouv_html else "")
    return f'<span class="{classe}">{ouv_html}{formule_html(seg)}{ponct_html}</span>'


def hors_formules(s: str) -> str:
    """Le texte sans ses formules (pour chercher des balises HTML)."""
    return " ".join(seg.texte for seg in decouper(s) if not seg.maths)


def longueur_visible(s: str) -> int:
    """Longueur approximative à l'écran : sans balises, sans commandes LaTeX."""
    sans_balises = re.sub(r"<[^>]+>", "", s)
    sans_cmd = _COMMANDE.sub("x", sans_balises)
    sans_sym = re.sub(r"[${}^_\\]", "", sans_cmd)
    return len(_ESPACES.sub(" ", sans_sym).strip())


_TAILLES = re.compile(r"\\(?:left|right|[bB]igg?[lrm]?)(?![A-Za-z])(?:\s*\.)?")
_ALIAS = {"dfrac": "\\frac", "tfrac": "\\frac", "leq": "\\le", "geq": "\\ge", "neq": "\\ne",
          "leqslant": "\\le", "geqslant": "\\ge", "rightarrow": "\\to", "lbrace": "\\{", "rbrace": "\\}",
          "vert": "|", "lvert": "|", "rvert": "|"}
# Jetons LaTeX : commande (\frac), symbole échappé (\{, \,), ou un caractère.
_JETON = re.compile(r"\\[A-Za-z]+|\\.|.", re.S)
_BLANCS = {"\\,", "\\;", "\\:", "\\!", "\\ ", "\\quad", "\\qquad", "~", "\\displaystyle", "\\textstyle"}


def normaliser_formule(f: str) -> str:
    """Forme canonique d'une formule, pour chercher les doublons (jamais affichée) :
    $x^{2}$ = $x^2$, $\\frac12$ = $\\frac{1}{2}$ = $\\dfrac{1}{2}$, $\\left( a \\right)$ = $(a)$,
    $a\\,b$ = $a b$ = $ab$, $\\leq$ = $\\le$, $\\sqrt{x}$ = $\\sqrt x$."""
    f = _TAILLES.sub("", f)
    jetons = [_ALIAS.get(j[1:], j) if j[:1] == "\\" else j for j in _JETON.findall(f)]
    jetons = [j for j in jetons if not j.isspace() and j not in _BLANCS]
    change = True
    while change:  # accolades autour d'un seul jeton : x^{2} → x^2, {{x}} → x
        change, sortie, k = False, [], 0
        while k < len(jetons):
            if jetons[k] == "{" and k + 2 < len(jetons) and jetons[k + 2] == "}" and jetons[k + 1] not in "{}":
                sortie.append(jetons[k + 1])
                k, change = k + 3, True
            else:
                sortie.append(jetons[k])
                k += 1
        jetons = sortie
    return "".join(jetons)


def _normaliser_texte(s: str) -> str:
    s = unicodedata.normalize("NFKD", re.sub(r"<[^>]+>", "", s))
    s = "".join(c for c in s if not unicodedata.combining(c))
    return re.sub(r"\\[,;:! ]", "", s).casefold()  # petites espaces LaTeX


def normaliser(s: str) -> str:
    """Forme canonique pour détecter les doublons : texte sans casse, accents, balises ni espaces ;
    formules par normaliser_formule (la casse y compte : $X$ ≠ $x$, $\\Delta$ ≠ $\\delta$) ;
    les $ sont transparents (« $2$ » = « 2 »)."""
    s = "".join(normaliser_formule(seg.texte) if seg.maths else _normaliser_texte(seg.texte) for seg in decouper(s))
    return _ESPACES.sub("", s)


def slug(s: str) -> str:
    s = unicodedata.normalize("NFKD", s)
    s = "".join(c for c in s if not unicodedata.combining(c)).lower()
    s = re.sub(r"[^a-z0-9]+", "-", s).strip("-")
    return s[:40] or "pack"
