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


def proteger_formules(s: str) -> str:
    """Échappe <, > et & à l'intérieur des formules seulement.

    Le texte autour reste du HTML. Sans ça, « $a<b$ » casserait la page
    (le navigateur lirait « <b » comme une balise).
    """
    morceaux = []
    for seg in decouper(s):
        if seg.maths:
            d = "$$" if seg.affiche else "$"
            morceaux.append(d + html.escape(seg.texte, quote=False) + d)
        else:
            morceaux.append(seg.texte)
    return "".join(morceaux)


def hors_formules(s: str) -> str:
    """Le texte sans ses formules (pour chercher des balises HTML)."""
    return " ".join(seg.texte for seg in decouper(s) if not seg.maths)


def longueur_visible(s: str) -> int:
    """Longueur approximative à l'écran : sans balises, sans commandes LaTeX."""
    sans_balises = re.sub(r"<[^>]+>", "", s)
    sans_cmd = _COMMANDE.sub("x", sans_balises)
    sans_sym = re.sub(r"[${}^_\\]", "", sans_cmd)
    return len(_ESPACES.sub(" ", sans_sym).strip())


def normaliser(s: str) -> str:
    """Forme canonique pour détecter les doublons (casse, espaces, accents)."""
    s = re.sub(r"<[^>]+>", "", s)
    s = unicodedata.normalize("NFKD", s)
    s = "".join(c for c in s if not unicodedata.combining(c))
    s = re.sub(r"\\[,;:! ]", "", s)  # petites espaces LaTeX
    return _ESPACES.sub("", s).casefold()


def slug(s: str) -> str:
    s = unicodedata.normalize("NFKD", s)
    s = "".join(c for c in s if not unicodedata.combining(c)).lower()
    s = re.sub(r"[^a-z0-9]+", "-", s).strip("-")
    return s[:40] or "pack"
