"""Figures déclaratives : le pack DÉCRIT (nombres, noms courts, texte alternatif), le moteur DESSINE (SVG).

Types : droite_graduee, repere, triangle, polygone, barres, histogramme, boite_moustaches (guide : FIGURES.md).
Aucun SVG ni aucune balise ne vient du pack : chaque élément et chaque attribut est écrit ici, les textes du
pack (noms, étiquettes, alt) passent par `surete.echapper`, la légende par `surete.nettoyer`. Les nombres sont
lus exactement (`Fraction` : « 1/3 », « 0,25 », 2.5), bornés (|v| ≤ 10⁶) et finis ; les courbes données par une
expression sont calculées par `expression.py` (liste blanche, pas d'eval). Le rendu est déterministe : même
figure → même SVG, au caractère près (coordonnées arrondies au dixième).

Accessibilité : `<svg role="img" aria-label="alt">` (alt OBLIGATOIRE, écrit par l'auteur), texte ≥ 13 px à
390 px (viewBox de 340 unités, police 14,5), couleurs par classes CSS du gabarit (currentColor et variables du
thème : clair, sombre, impression), et jamais la couleur seule : courbes en traits différents + nom, points
nommés, valeurs écrites au-dessus des barres.

`lire(fig)` → (modèle | None, problèmes) : partagé par le validateur et le générateur.
`html(fig)` → `<figure class="pp-fig">…</figure>` ou "" si la figure a une erreur.
"""

from __future__ import annotations

import itertools
import math
import re
from collections.abc import Iterator
from fractions import Fraction
from typing import Any

from . import expression
from .surete import analyser, echapper, nettoyer

ERREUR, ATTENTION = "erreur", "attention"  # mêmes valeurs que valider.py

TYPES = ("droite_graduee", "repere", "triangle", "polygone", "barres", "histogramme", "boite_moustaches")
COMMUNS = ("type", "alt", "legende", "id")  # id : figures d'une section du résumé ([[figure:id]])
CHAMPS = {
    "droite_graduee": ("min", "max", "pas", "etiquettes", "points"),
    "repere": ("x", "y", "pas_x", "pas_y", "quadrillage", "courbes", "points", "segments", "nom_x", "nom_y"),
    "triangle": ("sommets", "cotes", "longueurs", "angles_droits", "angles", "egaux"),
    "polygone": ("sommets", "longueurs", "angles_droits", "angles", "egaux"),
    "barres": ("categories", "titre_x", "titre_y"),
    "histogramme": ("classes", "titre_x", "titre_y"),
    "boite_moustaches": ("boites", "axe", "pas", "nom", "min", "q1", "mediane", "q3", "max"),
}
OBLIGATOIRES = {
    "droite_graduee": ("min", "max", "pas"), "repere": ("x", "y"), "triangle": ("sommets",),
    "polygone": ("sommets",), "barres": ("categories",), "histogramme": ("classes",), "boite_moustaches": (),
}

# Bornes (tailles, textes)
ALT_MAX = 400
LEGENDE_MAX = 200
NOM_MAX = 6          # nom d'un point, d'un sommet
ETIQUETTE_MAX = 24   # étiquette de graduation, nom de catégorie, nom de courbe, titre d'axe
NOMBRE_MAX = 10**6
GRADUATIONS_MAX = 60
POINTS_MAX = 20
COURBES_MAX = 4
POINTS_COURBE_MAX = 200
SEGMENTS_MAX = 20
CATEGORIES_MAX = 16
CLASSES_MAX = 15
BOITES_MAX = 3
SOMMETS_MAX = 8

# Dessin
W = 340              # largeur du viewBox (rendu : 100 % de la colonne, 460 px au plus)
POLICE = 14.5        # taille du texte en unités du viewBox (≥ 13 px dès que la figure fait ≥ 305 px de large)
CAR = 0.6 * POLICE   # largeur moyenne estimée d'un caractère
TIRETS = ("", "7 4", "2 3", "9 3 2 3")  # courbes 1 à 4 : trait plein, tirets, pointillés, mixte

_RENVOI = re.compile(r"\[\[figure:([A-Za-z0-9][\w-]*)\]\]")
_ID = re.compile(r"^[A-Za-z][\w-]*$")
_NOMBRE_TEXTE = re.compile(r"\s*([-−]?)\s*(\d{1,7})(?:[.,](\d{1,6}))?\s*(?:/\s*(\d{1,4}))?\s*")
_CONTROLE = re.compile(r"[\x00-\x1f\x7f\ue000\ue001]")


# ---------------------------------------------------------------- lecture (validation)

class _Lecteur:
    def __init__(self) -> None:
        self.pbs: list[tuple[str, str, str]] = []

    def err(self, code: str, message: str, gravite: str = ERREUR) -> None:
        if (gravite, code, message) not in self.pbs:
            self.pbs.append((gravite, code, message))

    def objet(self, v: Any, nom: str, champs: tuple, obligatoires: tuple = ()) -> dict | None:
        if not isinstance(v, dict):
            self.err("FIGURE_STRUCTURE", f"{nom} doit être un objet {{…}}.")
            return None
        for c in v:
            if c not in champs:
                self.err("FIGURE_STRUCTURE", f"{nom} : champ inconnu « {c} » (permis : {', '.join(champs)}).")
        for c in obligatoires:
            if c not in v:
                self.err("FIGURE_STRUCTURE", f"{nom} : champ obligatoire « {c} » absent.")
        return v

    def liste(self, v: Any, nom: str, mini: int, maxi: int) -> list | None:
        if not isinstance(v, list):
            self.err("FIGURE_STRUCTURE", f"{nom} doit être une liste […].")
            return None
        if not mini <= len(v) <= maxi:
            self.err("FIGURE_TAILLE", f"{nom} : {len(v)} élément(s), il en faut de {mini} à {maxi}.")
            return None
        return v

    def nombre(self, v: Any, nom: str) -> Fraction | None:
        f = None
        if isinstance(v, bool) or v is None:
            pass
        elif isinstance(v, int):
            f = Fraction(v)
        elif isinstance(v, float):
            if not math.isfinite(v):
                self.err("FIGURE_NOMBRE", f"{nom} : nombre non fini ({v}).")
                return None
            f = Fraction(repr(v))
        elif isinstance(v, str) and (m := _NOMBRE_TEXTE.fullmatch(v)):
            signe, entier, decimales, den = m.groups()
            f = Fraction(int(entier + (decimales or "")), 10 ** len(decimales or ""))
            if den is not None:
                if int(den) == 0:
                    self.err("FIGURE_NOMBRE", f"{nom} : division par zéro (« {v} »).")
                    return None
                f /= int(den)
            f = -f if signe else f
        if f is None:
            self.err("FIGURE_NOMBRE", f"{nom} : nombre attendu (3, -2.5, \"0,25\" ou \"1/3\"), reçu {str(v)[:30]!r}.")
            return None
        if abs(f) > NOMBRE_MAX or f.denominator > NOMBRE_MAX:
            self.err("FIGURE_NOMBRE", f"{nom} : nombre hors bornes ({float(f):g} ; |valeur| ≤ 1 000 000).")
            return None
        return f

    def couple(self, v: Any, nom: str) -> tuple[Fraction, Fraction] | None:
        if not isinstance(v, list) or len(v) != 2:
            self.err("FIGURE_STRUCTURE", f"{nom} doit être une paire [a, b].")
            return None
        a, b = self.nombre(v[0], f"{nom}[0]"), self.nombre(v[1], f"{nom}[1]")
        return None if a is None or b is None else (a, b)

    def texte(self, v: Any, nom: str, maxi: int, obligatoire: bool = True) -> str | None:
        if v is None and not obligatoire:
            return None
        if not isinstance(v, str) or not v.strip():
            self.err("FIGURE_TEXTE", f"{nom} : texte non vide attendu.")
            return None
        t = " ".join(v.split())
        if len(t) > maxi:
            self.err("FIGURE_TEXTE", f"{nom} : « {t[:30]}… » trop long ({len(t)} caractères, {maxi} au plus).")
        if "$" in t:
            self.err("FIGURE_TEXTE", f"{nom} : pas de formule $…$ dans une figure (écrire x², √2, π, 1/2 en texte).")
        if _CONTROLE.search(v):
            self.err("FIGURE_TEXTE", f"{nom} : caractère de contrôle interdit.")
        return t

    def booleen(self, v: Any, nom: str, defaut: bool) -> bool:
        if v is None:
            return defaut
        if not isinstance(v, bool):
            self.err("FIGURE_STRUCTURE", f"{nom} : true ou false attendu.")
            return defaut
        return v


def lire(fig: Any, nom: str = "figure") -> tuple[dict | None, list[tuple[str, str, str]]]:
    """Lit et contrôle une figure. Renvoie (modèle prêt à dessiner ou None, [(gravité, code, message)])."""
    L = _Lecteur()
    if not isinstance(fig, dict):
        L.err("FIGURE_STRUCTURE", f"{nom} doit être un objet {{\"type\": …, \"alt\": …}}.")
        return None, L.pbs
    t = fig.get("type")
    if t not in TYPES:
        L.err("FIGURE_STRUCTURE", f"{nom} : « type » doit être l'un de : {', '.join(TYPES)}.")
        return None, L.pbs
    L.objet(fig, nom, COMMUNS + CHAMPS[t], ("type", "alt") + OBLIGATOIRES[t])
    alt = fig.get("alt")
    if not isinstance(alt, str) or not alt.strip():
        L.err("FIGURE_ALT", f"{nom} : « alt » obligatoire et non vide : la figure décrite en une ou deux phrases "
                            "(ce qu'il faut voir pour répondre), pour qui ne la voit pas.")
        alt = None
    else:
        alt = L.texte(alt, f"{nom}, alt", ALT_MAX)
    legende = None
    if "legende" in fig:
        if not isinstance(fig["legende"], str) or not fig["legende"].strip():
            L.err("FIGURE_TEXTE", f"{nom}, legende : texte non vide attendu.")
        else:
            a = analyser(fig["legende"])  # balises refusées : signalées par controle_html (champs_affiches)
            if len(a.texte) > LEGENDE_MAX:
                L.err("FIGURE_TEXTE", f"{nom}, legende : trop longue ({len(a.texte)} caractères, {LEGENDE_MAX} au plus).")
            legende = fig["legende"]
    if "id" in fig and not identifiant_permis(fig["id"]):
        L.err("FIGURE_STRUCTURE", f"{nom} : « id » invalide (lettres, chiffres, tirets, 40 caractères au plus).")
    try:
        modele = _LECTURES[t](fig, L, nom)
    except (TypeError, KeyError, AttributeError, ValueError, ZeroDivisionError):  # défense : structure inattendue
        L.err("FIGURE_STRUCTURE", f"{nom} : structure illisible.")
        modele = None
    if any(g == ERREUR for g, _, _ in L.pbs) or modele is None or alt is None:
        return None, L.pbs
    modele.update(type=t, alt=alt, legende=legende)
    return modele, L.pbs


def textes(fig: Any) -> Iterator[tuple[str, str, str]]:
    """(nom, valeur, nature) de chaque texte affiché d'une figure (même structure invalide : on ne lit que les
    chaînes rangées là où on les attend). nature : « libelle » (échappé) ou « html » (légende, nettoyée)."""
    if not isinstance(fig, dict):
        return
    if isinstance(fig.get("alt"), str):
        yield "figure, alt", fig["alt"], "libelle"
    if isinstance(fig.get("legende"), str):
        yield "figure, legende", fig["legende"], "html"
    for c in ("nom_x", "nom_y", "titre_x", "titre_y", "nom"):
        if isinstance(fig.get(c), str):
            yield f"figure, {c}", fig[c], "libelle"
    for liste in ("points", "courbes", "sommets", "categories", "boites", "longueurs", "angles", "etiquettes"):
        for k, e in enumerate(fig.get(liste) if isinstance(fig.get(liste), list) else []):
            if isinstance(e, str) and liste in ("sommets", "etiquettes"):
                yield f"figure, {liste} {k + 1}", e, "libelle"
            if isinstance(e, dict):
                for c in ("nom", "texte"):
                    if isinstance(e.get(c), str):
                        yield f"figure, {liste} {k + 1}, {c}", e[c], "libelle"


# ---------------------------------------------------------------- nombres affichés

def fmt(f: Fraction) -> str:
    """Nombre en français : −3 ; 2,5 ; 1/3 (signe moins typographique, virgule décimale)."""
    signe = "−" if f < 0 else ""
    f = abs(f)
    if f.denominator == 1:
        return f"{signe}{f.numerator}"
    d = f.denominator
    for p in (2, 5):
        while d % p == 0:
            d //= p
    if d == 1:
        k = 0
        while (f * 10 ** k).denominator != 1:
            k += 1
        n = f.numerator * 10 ** k // f.denominator
        ent, dec = divmod(n, 10 ** k)
        return f"{signe}{ent},{str(dec).zfill(k)}"
    return f"{signe}{f.numerator}/{f.denominator}"


def pas_joli(etendue: float, cible: int = 6) -> Fraction:
    """Pas de graduation « rond » (1, 2, 5 × 10^k) donnant environ `cible` intervalles."""
    if etendue <= 0:
        return Fraction(1)
    brut = etendue / cible
    k = math.floor(math.log10(brut))
    for m in (1, 2, 5, 10):
        p = Fraction(m) * (Fraction(10) ** k)
        if p >= brut * 0.999:
            return p
    return Fraction(10) ** (k + 1)


def _graduations(a: Fraction, b: Fraction, pas: Fraction) -> list[Fraction]:
    debut = math.ceil(a / pas) * pas
    out = []
    v = debut
    while v <= b and len(out) <= GRADUATIONS_MAX + 1:
        out.append(v)
        v += pas
    return out


def _largeur(s: str) -> float:
    return len(s) * CAR


# ---------------------------------------------------------------- SVG (écrit ici seulement)

def _n(v: float) -> str:
    s = f"{v:.1f}"
    s = s.removesuffix(".0")
    return "0" if s == "-0" else s


def _texte(x: float, y: float, s: str, ancre: str = "middle", cls: str = "") -> str:
    c = f' class="{cls}"' if cls else ""
    a = "" if ancre == "start" else f' text-anchor="{ancre}"'
    return f'<text x="{_n(x)}" y="{_n(y)}"{a}{c}>{echapper(s)}</text>'


def _ligne(x1: float, y1: float, x2: float, y2: float, cls: str = "pp-t", tirets: str = "") -> str:
    t = f' stroke-dasharray="{tirets}"' if tirets else ""
    return f'<line x1="{_n(x1)}" y1="{_n(y1)}" x2="{_n(x2)}" y2="{_n(y2)}" class="{cls}"{t}/>'


def _chemin(pts: list[tuple[float, float]], cls: str, tirets: str = "", ferme: bool = False) -> str:
    d = "M" + " L".join(f"{_n(x)} {_n(y)}" for x, y in pts) + (" Z" if ferme else "")
    t = f' stroke-dasharray="{tirets}"' if tirets else ""
    return f'<path d="{d}" class="{cls}"{t}/>'


def _point(x: float, y: float) -> str:
    return f'<circle cx="{_n(x)}" cy="{_n(y)}" r="3.5" class="pp-pt"/>'


def _fleche(x: float, y: float, sens: str) -> str:
    """Pointe de flèche au bout d'un axe (sens : « d » droite, « h » haut)."""
    pts = [(x, y), (x - 8, y - 4), (x - 8, y + 4)] if sens == "d" else [(x, y), (x - 4, y + 8), (x + 4, y + 8)]
    return f'<polygon points="{" ".join(f"{_n(a)},{_n(b)}" for a, b in pts)}" class="pp-pl"/>'


def html(fig: Any) -> str:
    """`<figure class="pp-fig">` avec le SVG et la légende ; "" si la figure a une erreur (rien d'inventé)."""
    modele, _ = lire(fig)
    if modele is None:
        return ""
    hauteur, elements = _DESSINS[modele["type"]](modele)
    alt = echapper(modele["alt"])
    svg = (f'<svg viewBox="0 0 {W} {_n(hauteur)}" role="img" aria-label="{alt}" class="pp-{modele["type"]}">'
           f'<title>{alt}</title><g aria-hidden="true">{"".join(elements)}</g></svg>')
    legende = f"<figcaption>{nettoyer(modele['legende'])}</figcaption>" if modele["legende"] else ""
    return f'<figure class="pp-fig">{svg}{legende}</figure>'


# Balises et attributs que ce module peut écrire (les tests de sûreté vérifient qu'il n'y en a pas d'autres).
BALISES_SVG = frozenset({"figure", "figcaption", "svg", "title", "text", "line", "path", "circle", "rect",
                         "polygon", "g"})
ATTRIBUTS_SVG = frozenset({"viewbox", "role", "aria-label", "class", "x", "y", "x1", "y1", "x2", "y2", "d",
                           "cx", "cy", "r", "points", "width", "height", "text-anchor", "stroke-dasharray",
                           "aria-hidden"})


# ---------------------------------------------------------------- droite graduée

def _lire_droite(f: dict, L: _Lecteur, nom: str) -> dict | None:
    mn, mx, pas = (L.nombre(f.get(c), f"{nom}, {c}") for c in ("min", "max", "pas"))
    if None in (mn, mx, pas):
        return None
    if mx <= mn:
        L.err("FIGURE_BORNES", f"{nom} : « max » ({fmt(mx)}) doit dépasser « min » ({fmt(mn)}).")
        return None
    if pas <= 0:
        L.err("FIGURE_BORNES", f"{nom} : « pas » doit être positif.")
        return None
    if (mx - mn) / pas > GRADUATIONS_MAX:
        L.err("FIGURE_TAILLE", f"{nom} : {int((mx - mn) / pas)} graduations, {GRADUATIONS_MAX} au plus (agrandir le pas).")
        return None
    ticks = _graduations(mn, mx, pas)
    etiquettes: list[tuple[Fraction, str | None]] = []  # (abscisse, texte ou None = le nombre lui-même)
    e = f.get("etiquettes", "auto")
    if e == "aucune":
        pass
    elif e == "auto":
        entiers = [v for v in ticks if v.denominator == 1]
        choix = entiers if pas < 1 and len(entiers) >= 2 else ticks
        pas_px = (W - 50) / float(mx - mn) * float(choix[1] - choix[0]) if len(choix) > 1 else W
        larg = max(max(_largeur(x) for x in fmt(v).split("/")) for v in choix)
        k = max(1, math.ceil((larg + 6) / pas_px)) if pas_px > 0 else 1
        etiquettes = [(v, None) for v in choix[::k]]
    elif (liste := L.liste(e, f"{nom}, etiquettes", 0, GRADUATIONS_MAX + 1)) is not None:
        for k, item in enumerate(liste):
            ou = f"{nom}, etiquettes {k + 1}"
            if isinstance(item, dict):
                if L.objet(item, ou, ("x", "texte"), ("x", "texte")) is None:
                    continue
                x, t = L.nombre(item.get("x"), ou + ", x"), L.texte(item.get("texte"), ou + ", texte", ETIQUETTE_MAX)
            else:
                x, t = L.nombre(item, ou), None
            if x is not None and not mn <= x <= mx:
                L.err("FIGURE_BORNES", f"{ou} : {fmt(x)} hors de la droite [{fmt(mn)} ; {fmt(mx)}].")
            elif x is not None:
                etiquettes.append((x, t))
    else:
        L.err("FIGURE_STRUCTURE", f"{nom}, etiquettes : « auto », « aucune » ou une liste.")
    points = []
    if "points" in f and (liste := L.liste(f["points"], f"{nom}, points", 0, POINTS_MAX)) is not None:
        for k, p in enumerate(liste):
            ou = f"{nom}, points {k + 1}"
            if L.objet(p, ou, ("x", "nom"), ("x", "nom")) is None:
                continue
            x, n = L.nombre(p.get("x"), ou + ", x"), L.texte(p.get("nom"), ou + ", nom", NOM_MAX)
            if x is not None and not mn <= x <= mx:
                L.err("FIGURE_BORNES", f"{ou} : {fmt(x)} hors de la droite [{fmt(mn)} ; {fmt(mx)}].")
            elif x is not None and n is not None:
                points.append((x, n))
        if len({x for x, _ in points}) < len(points):
            L.err("FIGURE_BORNES", f"{nom}, points : deux points au même endroit (illisible).")
    return {"min": mn, "max": mx, "pas": pas, "ticks": ticks, "etiquettes": etiquettes, "points": points}


def _dessiner_droite(m: dict) -> tuple[float, list[str]]:
    x0, x1, Y = 22.0, W - 28.0, 40.0
    mn, mx = m["min"], m["max"]
    X = lambda v: x0 + (x1 - x0) * float((v - mn) / (mx - mn))
    out = [_ligne(x0 - 10, Y, W - 8, Y), _fleche(W - 6, Y, "d")]
    marquees = {v for v, _ in m["etiquettes"]}
    for v in m["ticks"]:
        h = 8 if v in marquees else 5
        out.append(_ligne(X(v), Y - h, X(v), Y + h))
    fraction = False
    for v, t in m["etiquettes"]:
        if t is None and "/" in (s := fmt(v)):
            fraction = True
            num, den = s.split("/")
            out += [_texte(X(v), Y + 25, num), _ligne(X(v) - _largeur(den) / 2 - 2, Y + 30, X(v) + _largeur(den) / 2 + 2, Y + 30),
                    _texte(X(v), Y + 45, den)]
        else:
            out.append(_texte(X(v), Y + 25, fmt(v) if t is None else t))
    for v, n in m["points"]:
        out += [_point(X(v), Y), _texte(X(v), Y - 13, n, cls="pp-nom")]
    return (Y + 56 if fraction else Y + 36), out


# ---------------------------------------------------------------- repère

def _lire_repere(f: dict, L: _Lecteur, nom: str) -> dict | None:
    fx, fy = L.couple(f.get("x"), f"{nom}, x"), L.couple(f.get("y"), f"{nom}, y")
    if fx is None or fy is None:
        return None
    if fx[1] <= fx[0] or fy[1] <= fy[0]:
        L.err("FIGURE_BORNES", f"{nom} : fenêtre vide (x et y : [min, max] avec min < max).")
        return None
    m: dict[str, Any] = {"x": fx, "y": fy}
    for c, (a, b) in (("pas_x", fx), ("pas_y", fy)):
        p = L.nombre(f[c], f"{nom}, {c}") if c in f else pas_joli(float(b - a), 8)
        if p is None:
            return None
        if p <= 0 or (b - a) / p > GRADUATIONS_MAX / 2:
            L.err("FIGURE_TAILLE", f"{nom}, {c} : pas positif donnant au plus {GRADUATIONS_MAX // 2} graduations.")
            return None
        m[c] = p
    m["quadrillage"] = L.booleen(f.get("quadrillage"), f"{nom}, quadrillage", True)
    m["nom_x"] = L.texte(f.get("nom_x"), f"{nom}, nom_x", NOM_MAX, obligatoire=False)
    m["nom_y"] = L.texte(f.get("nom_y"), f"{nom}, nom_y", NOM_MAX, obligatoire=False)
    dans = lambda x, y: fx[0] <= x <= fx[1] and fy[0] <= y <= fy[1]
    m["courbes"] = []
    if "courbes" in f and (liste := L.liste(f["courbes"], f"{nom}, courbes", 0, COURBES_MAX)) is not None:
        for k, c in enumerate(liste):
            ou = f"{nom}, courbe {k + 1}"
            if L.objet(c, ou, ("expression", "points", "de", "a", "nom")) is None:
                continue
            n = L.texte(c.get("nom"), ou + ", nom", ETIQUETTE_MAX, obligatoire=False)
            if ("expression" in c) == ("points" in c):
                L.err("FIGURE_STRUCTURE", f"{ou} : donner « expression » OU « points » (un seul des deux).")
                continue
            if "expression" in c:
                try:
                    arbre = expression.analyser(c["expression"])
                except expression.ExpressionInvalide as e:
                    L.err("FIGURE_EXPRESSION", f"{ou} : expression « {str(c['expression'])[:40]} » refusée : {e}.")
                    continue
                de = L.nombre(c["de"], ou + ", de") if "de" in c else fx[0]
                a = L.nombre(c["a"], ou + ", a") if "a" in c else fx[1]
                if de is None or a is None:
                    continue
                de, a = max(de, fx[0]), min(a, fx[1])
                if a <= de:
                    L.err("FIGURE_BORNES", f"{ou} : intervalle [de ; a] vide dans la fenêtre.")
                    continue
                pts = []
                for i in range(241):
                    x = float(de) + (float(a) - float(de)) * i / 240
                    pts.append((x, expression.evaluer(arbre, x)))
                if not any(y is not None and float(fy[0]) <= y <= float(fy[1]) for _, y in pts):
                    L.err("FIGURE_BORNES", f"{ou} : la courbe ne passe jamais dans la fenêtre (y entre {fmt(fy[0])} et {fmt(fy[1])}).")
                    continue
            else:
                if "de" in c or "a" in c:
                    L.err("FIGURE_STRUCTURE", f"{ou} : « de » et « a » vont avec « expression » seulement.")
                lp = L.liste(c["points"], ou + ", points", 2, POINTS_COURBE_MAX)
                if lp is None:
                    continue
                pts = [L.couple(p, f"{ou}, point {j + 1}") for j, p in enumerate(lp)]
                if None in pts:
                    continue
                pts = [(float(x), float(y)) for x, y in pts]
            m["courbes"].append({"pts": pts, "nom": n})
        if len(m["courbes"]) > 1 and any(c["nom"] is None for c in m["courbes"]):
            L.err("FIGURE_COURBE_SANS_NOM", f"{nom} : plusieurs courbes ; donner un « nom » à chacune (ex. « 𝒞f ») "
                  "pour qu'on les distingue autrement que par leur trait.", ATTENTION)
    m["points"] = []
    if "points" in f and (liste := L.liste(f["points"], f"{nom}, points", 0, POINTS_MAX)) is not None:
        for k, p in enumerate(liste):
            ou = f"{nom}, point {k + 1}"
            if L.objet(p, ou, ("x", "y", "nom"), ("x", "y")) is None:
                continue
            x, y = L.nombre(p.get("x"), ou + ", x"), L.nombre(p.get("y"), ou + ", y")
            n = L.texte(p.get("nom"), ou + ", nom", NOM_MAX, obligatoire=False)
            if x is None or y is None:
                continue
            if not dans(x, y):
                L.err("FIGURE_BORNES", f"{ou} : ({fmt(x)} ; {fmt(y)}) hors de la fenêtre.")
                continue
            m["points"].append((float(x), float(y), n))
    m["segments"] = []
    if "segments" in f and (liste := L.liste(f["segments"], f"{nom}, segments", 0, SEGMENTS_MAX)) is not None:
        for k, s in enumerate(liste):
            ou = f"{nom}, segment {k + 1}"
            if L.objet(s, ou, ("de", "a", "pointille"), ("de", "a")) is None:
                continue
            de, a = L.couple(s.get("de"), ou + ", de"), L.couple(s.get("a"), ou + ", a")
            pointille = L.booleen(s.get("pointille"), ou + ", pointille", False)
            if de is not None and a is not None:
                m["segments"].append(((float(de[0]), float(de[1])), (float(a[0]), float(a[1])), pointille))
    return m


def _couper(p: tuple[float, float], q: tuple[float, float], xa: float, xb: float, ya: float, yb: float):
    """Segment [p, q] coupé au rectangle (Liang-Barsky) ; None s'il est dehors."""
    t0, t1 = 0.0, 1.0
    dx, dy = q[0] - p[0], q[1] - p[1]
    for a, b in ((-dx, p[0] - xa), (dx, xb - p[0]), (-dy, p[1] - ya), (dy, yb - p[1])):
        if a == 0:
            if b < 0:
                return None
        else:
            t = b / a
            if a < 0:
                t0 = max(t0, t)
            else:
                t1 = min(t1, t)
    if t0 > t1:
        return None
    return (p[0] + t0 * dx, p[1] + t0 * dy), (p[0] + t1 * dx, p[1] + t1 * dy)


def _morceaux(pts: list[tuple[float, float | None]], xa: float, xb: float, ya: float, yb: float):
    """Lignes brisées visibles d'une courbe échantillonnée : coupée hors fenêtre, aux valeurs absentes et aux sauts
    (asymptote : deux points successifs hors fenêtre de part et d'autre)."""
    out: list[list[tuple[float, float]]] = []
    cour: list[tuple[float, float]] = []
    h = yb - ya
    for (x1, y1), (x2, y2) in itertools.pairwise(pts):
        if y1 is None or y2 is None or (abs(y2 - y1) > 4 * h and not (ya <= y1 <= yb or ya <= y2 <= yb)):
            if cour:
                out.append(cour)
            cour = []
            continue
        c = _couper((x1, y1), (x2, y2), xa, xb, ya, yb)
        if c is None:
            if cour:
                out.append(cour)
            cour = []
            continue
        a, b = c
        if not cour or abs(cour[-1][0] - a[0]) > 1e-9 or abs(cour[-1][1] - a[1]) > 1e-9:
            if cour:
                out.append(cour)
            cour = [a]
        cour.append(b)
    if cour:
        out.append(cour)
    return [m for m in out if len(m) >= 2]


def _halo(x: float, y: float, s: str, ancre: str = "middle", cls: str = "") -> str:
    return _texte(x, y, s, ancre, ("pp-h " + cls).strip())


def _boite(x: float, y: float, s: str, ancre: str) -> tuple[float, float, float, float]:
    """Rectangle approché d'un texte (x, y = point d'ancrage sur la ligne de base)."""
    w = _largeur(s) * 1.08  # texte gras
    x0 = x - w if ancre == "end" else x - w / 2 if ancre == "middle" else x
    return (x0, y - 11, x0 + w, y + 3)


def _chevauche(a: tuple, b: tuple) -> bool:
    return a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]


def _le_long(morceaux: list[list[tuple[float, float]]], t: float) -> tuple[float, float]:
    """Point situé à la fraction t de la longueur (à l'écran) des lignes brisées."""
    segs = [(p, q) for mo in morceaux for p, q in itertools.pairwise(mo)]
    total = sum(math.dist(p, q) for p, q in segs) or 1
    reste = t * total
    for p, q in segs:
        d = math.dist(p, q)
        if reste <= d and d > 0:
            return (p[0] + (q[0] - p[0]) * reste / d, p[1] + (q[1] - p[1]) * reste / d)
        reste -= d
    return segs[-1][1] if segs else morceaux[0][0]


def _dessiner_repere(m: dict) -> tuple[float, list[str]]:
    (xa, xb), (ya, yb) = m["x"], m["y"]
    fxa, fxb, fya, fyb = float(xa), float(xb), float(ya), float(yb)
    tx, ty = _graduations(xa, xb, m["pas_x"]), _graduations(ya, yb, m["pas_y"])
    ox = min(max(Fraction(0), xa), xb)  # abscisse de l'axe des ordonnées
    oy = min(max(Fraction(0), ya), yb)
    larg_y = max((_largeur(fmt(v)) for v in ty), default=0)
    ML = max(14.0, larg_y + 10) if ox == xa else 14.0
    MR, MT = 16.0, 16.0
    MB = 24.0 if oy == ya else 12.0
    Wp = W - ML - MR
    Hp = min(300.0, max(150.0, Wp * (fyb - fya) / (fxb - fxa)))  # orthonormé si possible
    X = lambda v: ML + Wp * (float(v) - fxa) / (fxb - fxa)
    Y = lambda v: MT + Hp * (fyb - float(v)) / (fyb - fya)
    out: list[str] = [f'<rect x="{_n(ML)}" y="{_n(MT)}" width="{_n(Wp)}" height="{_n(Hp)}" class="pp-cadre"/>']
    if m["quadrillage"]:
        out += [_ligne(X(v), MT, X(v), MT + Hp, "pp-q") for v in tx]
        out += [_ligne(ML, Y(v), ML + Wp, Y(v), "pp-q") for v in ty]
    X0, Y0 = X(ox), Y(oy)
    out += [_ligne(ML - 4, Y0, ML + Wp + 10, Y0), _fleche(ML + Wp + 12, Y0, "d"),
            _ligne(X0, MT + Hp + 4, X0, MT - 10), _fleche(X0, MT - 12, "h")]
    # Graduations et nombres (un sur k pour qu'ils ne se chevauchent pas ; 0 écrit une fois, à l'origine).
    px = Wp / max(1, len(tx) - 1) if len(tx) > 1 else Wp
    kx = max(1, math.ceil((max((_largeur(fmt(v)) for v in tx), default=0) + 6) / px))
    py = Hp / max(1, len(ty) - 1) if len(ty) > 1 else Hp
    ky = max(1, math.ceil(18 / py))
    for j, v in enumerate(tx):
        out.append(_ligne(X(v), Y0 - 3, X(v), Y0 + 3))
        if j % kx == 0 and not (v == 0 and ox == 0 and oy == 0):
            out.append(_halo(X(v), Y0 + 16, fmt(v)))
    for j, v in enumerate(ty):
        out.append(_ligne(X0 - 3, Y(v), X0 + 3, Y(v)))
        if j % ky == 0 and not (v == 0 and oy == 0 and ox == 0):
            out.append(_halo(X0 - 6, Y(v) + 5, fmt(v), "end"))
    if ox == 0 and oy == 0:
        out.append(_halo(X0 - 5, Y0 + 16, "0", "end"))
    if m["nom_x"]:
        out.append(_halo(ML + Wp + 6, Y0 - 9, m["nom_x"], "end", "pp-nom"))
    if m["nom_y"]:
        out.append(_halo(X0 + 9, MT - 2, m["nom_y"], "start", "pp-nom"))
    for (p, q, pointille) in m["segments"]:
        c = _couper(p, q, fxa, fxb, fya, fyb)
        if c:
            out.append(_ligne(X(c[0][0]), Y(c[0][1]), X(c[1][0]), Y(c[1][1]), "pp-seg", "5 4" if pointille else ""))
    # Obstacles pour les noms de courbes : points et noms des points (le nom d'une courbe ne cache jamais un point).
    boites: list[tuple[float, float, float, float]] = []
    noms_points = []
    for x, y, n in m["points"]:
        px, py = X(x), Y(y)
        boites.append((px - 5, py - 5, px + 5, py + 5))
        if n:
            ancre = "end" if px > ML + Wp - 30 else "start"
            tx = px + (-6 if ancre == "end" else 6)
            noms_points.append(_halo(tx, py - 7, n, ancre, "pp-nom"))
            boites.append(_boite(tx, py - 7, n, ancre))
    for k, c in enumerate(m["courbes"]):
        morceaux = _morceaux(c["pts"], fxa, fxb, fya, fyb)
        ecran = [[(X(x), Y(y)) for x, y in mo] for mo in morceaux]
        for mo in ecran:
            out.append(_chemin(mo, f"pp-c{k + 1}", TIRETS[k]))
        if c["nom"] and ecran:
            choix = None
            for t in (0.82, 0.7, 0.9, 0.6, 0.5, 0.4, 0.3, 0.2, 0.95, 0.1):
                sx, sy = _le_long(ecran, t)
                ancre = "end" if sx > ML + Wp / 2 else "start"
                sx += -6 if ancre == "end" else 6
                sy = min(max(sy - 8, MT + 14), MT + Hp - 4)
                b = _boite(sx, sy, c["nom"], ancre)
                dedans = b[0] >= ML - 2 and b[2] <= ML + Wp + 2
                if choix is None:
                    choix = (sx, sy, ancre, b)
                if dedans and not any(_chevauche(b, o) for o in boites):
                    choix = (sx, sy, ancre, b)
                    break
            sx, sy, ancre, b = choix
            boites.append(b)
            out.append(_halo(sx, sy, c["nom"], ancre, f"pp-nom pp-n{k + 1}"))
    for x, y, _ in m["points"]:
        out.append(_point(X(x), Y(y)))
    out += noms_points
    return MT + Hp + MB, out


# ---------------------------------------------------------------- triangle, polygone

def _nommer_cote(c: Any, noms: list[str]) -> tuple[int, int] | None:
    """« AB » ou ["A", "B"] → indices de deux sommets consécutifs, sinon None."""
    n = len(noms)
    paires = []
    if isinstance(c, list) and len(c) == 2 and all(isinstance(x, str) for x in c):
        paires = [(c[0], c[1])]
    elif isinstance(c, str):
        paires = [(c[:k], c[k:]) for k in range(1, len(c))]
    for a, b in paires:
        if a in noms and b in noms:
            i, j = noms.index(a), noms.index(b)
            if (i - j) % n in (1, n - 1):
                return (i, j)
    return None


def _lire_polygone(f: dict, L: _Lecteur, nom: str) -> dict | None:
    triangle = f.get("type") == "triangle"
    mini, maxi = (3, 3) if triangle else (3, SOMMETS_MAX)
    liste = L.liste(f.get("sommets"), f"{nom}, sommets", mini, maxi)
    if liste is None:
        return None
    noms, coords = [], []
    par_cotes = triangle and "cotes" in f
    for k, s in enumerate(liste):
        ou = f"{nom}, sommet {k + 1}"
        if par_cotes:
            noms.append(L.texte(s, ou, NOM_MAX))
            continue
        if L.objet(s, ou, ("nom", "x", "y"), ("nom", "x", "y")) is None:
            return None
        noms.append(L.texte(s.get("nom"), ou + ", nom", NOM_MAX))
        x, y = L.nombre(s.get("x"), ou + ", x"), L.nombre(s.get("y"), ou + ", y")
        if x is None or y is None:
            return None
        coords.append((float(x), float(y)))
    if None in noms:
        return None
    if len(set(noms)) < len(noms):
        L.err("FIGURE_GEOMETRIE", f"{nom} : deux sommets portent le même nom.")
        return None
    if par_cotes:
        lc = L.liste(f["cotes"], f"{nom}, cotes", 3, 3)
        if lc is None:
            return None
        c = [L.nombre(v, f"{nom}, cotes {k + 1}") for k, v in enumerate(lc)]
        if None in c:
            return None
        ab, bc, ca = (float(v) for v in c)
        if min(ab, bc, ca) <= 0 or ab + bc <= ca or bc + ca <= ab or ca + ab <= bc:
            L.err("FIGURE_GEOMETRIE", f"{nom} : longueurs {', '.join(fmt(v) for v in c)} impossibles "
                                      "(chaque côté doit être plus court que la somme des deux autres).")
            return None
        cx = (ab * ab + ca * ca - bc * bc) / (2 * ab)
        coords = [(0.0, 0.0), (ab, 0.0), (cx, math.sqrt(max(0.0, ca * ca - cx * cx)))]
    elif "cotes" in f:
        L.err("FIGURE_STRUCTURE", f"{nom} : « cotes » seulement pour un triangle.")
    aire = sum(x1 * y2 - x2 * y1 for (x1, y1), (x2, y2) in zip(coords, coords[1:] + coords[:1])) / 2
    xs, ys = [p[0] for p in coords], [p[1] for p in coords]
    diag = math.hypot(max(xs) - min(xs), max(ys) - min(ys))
    if diag == 0 or abs(aire) < 1e-3 * diag * diag:
        L.err("FIGURE_GEOMETRIE", f"{nom} : sommets alignés ou confondus (figure aplatie).")
        return None
    m: dict[str, Any] = {"noms": noms, "coords": coords, "longueurs": [], "droits": [], "angles": [], "egaux": []}
    if "longueurs" in f and (ll := L.liste(f["longueurs"], f"{nom}, longueurs", 0, SOMMETS_MAX)) is not None:
        for k, item in enumerate(ll):
            ou = f"{nom}, longueurs {k + 1}"
            if L.objet(item, ou, ("cote", "texte"), ("cote", "texte")) is None:
                continue
            cote, t = _nommer_cote(item.get("cote"), noms), L.texte(item.get("texte"), ou + ", texte", ETIQUETTE_MAX)
            if cote is None:
                L.err("FIGURE_GEOMETRIE", f"{ou} : côté « {item.get('cote')} » inconnu (deux sommets consécutifs, ex. « AB »).")
            elif t:
                m["longueurs"].append((cote, t))
    if "angles_droits" in f and (ld := L.liste(f["angles_droits"], f"{nom}, angles_droits", 0, SOMMETS_MAX)) is not None:
        for v in ld:
            if v not in noms:
                L.err("FIGURE_GEOMETRIE", f"{nom}, angles_droits : sommet « {str(v)[:10]} » inconnu.")
            else:
                m["droits"].append(noms.index(v))
    if "angles" in f and (la := L.liste(f["angles"], f"{nom}, angles", 0, SOMMETS_MAX)) is not None:
        for k, item in enumerate(la):
            ou = f"{nom}, angles {k + 1}"
            if L.objet(item, ou, ("sommet", "texte"), ("sommet",)) is None:
                continue
            t = L.texte(item.get("texte"), ou + ", texte", ETIQUETTE_MAX, obligatoire=False)
            if item.get("sommet") not in noms:
                L.err("FIGURE_GEOMETRIE", f"{ou} : sommet « {str(item.get('sommet'))[:10]} » inconnu.")
            else:
                m["angles"].append((noms.index(item["sommet"]), t))
    if "egaux" in f and (le := L.liste(f["egaux"], f"{nom}, egaux", 0, 3)) is not None:
        for k, groupe in enumerate(le):
            g = L.liste(groupe, f"{nom}, egaux {k + 1}", 2, SOMMETS_MAX)
            if g is None:
                continue
            cotes = [_nommer_cote(c, noms) for c in g]
            if None in cotes:
                L.err("FIGURE_GEOMETRIE", f"{nom}, egaux {k + 1} : côté inconnu (ex. [\"AB\", \"AC\"]).")
            else:
                m["egaux"].append(cotes)
    return m


def _dessiner_polygone(m: dict) -> tuple[float, list[str]]:
    M, HMAX = 34.0, 280.0
    xs, ys = [p[0] for p in m["coords"]], [p[1] for p in m["coords"]]
    bw, bh = max(xs) - min(xs), max(ys) - min(ys)
    s = min((W - 2 * M) / bw if bw else math.inf, (HMAX - 2 * M) / bh if bh else math.inf)
    H = bh * s + 2 * M
    dx = (W - bw * s) / 2
    P = [(dx + (x - min(xs)) * s, M + (max(ys) - y) * s) for x, y in m["coords"]]
    gx, gy = sum(p[0] for p in P) / len(P), sum(p[1] for p in P) / len(P)
    n = len(P)
    unit = lambda a, b: ((b[0] - a[0]) / (math.hypot(b[0] - a[0], b[1] - a[1]) or 1),
                         (b[1] - a[1]) / (math.hypot(b[0] - a[0], b[1] - a[1]) or 1))
    out = [_chemin(P, "pp-poly", ferme=True)]
    for i in m["droits"]:
        v, u1, u2 = P[i], unit(P[i], P[(i - 1) % n]), unit(P[i], P[(i + 1) % n])
        c = min(11.0, 0.3 * min(math.dist(P[i], P[(i - 1) % n]), math.dist(P[i], P[(i + 1) % n])))
        out.append(_chemin([(v[0] + c * u1[0], v[1] + c * u1[1]), (v[0] + c * (u1[0] + u2[0]), v[1] + c * (u1[1] + u2[1])),
                            (v[0] + c * u2[0], v[1] + c * u2[1])], "pp-mq"))
    for i, t in m["angles"]:
        v, u1, u2 = P[i], unit(P[i], P[(i - 1) % n]), unit(P[i], P[(i + 1) % n])
        r = min(20.0, 0.35 * min(math.dist(P[i], P[(i - 1) % n]), math.dist(P[i], P[(i + 1) % n])))
        a, b = (v[0] + r * u1[0], v[1] + r * u1[1]), (v[0] + r * u2[0], v[1] + r * u2[1])
        balayage = 1 if u1[0] * u2[1] - u1[1] * u2[0] > 0 else 0
        out.append(f'<path d="M{_n(a[0])} {_n(a[1])} A{_n(r)} {_n(r)} 0 0 {balayage} {_n(b[0])} {_n(b[1])}" class="pp-mq"/>')
        if t:
            bx, by = u1[0] + u2[0], u1[1] + u2[1]
            nb = math.hypot(bx, by) or 1
            out.append(_halo(v[0] + (r + 14) * bx / nb, v[1] + (r + 14) * by / nb + 5, t))
    for k, groupe in enumerate(m["egaux"]):
        for i, j in groupe:
            (x1, y1), (x2, y2) = P[i], P[j]
            ux, uy = unit(P[i], P[j])
            mx, my = (x1 + x2) / 2, (y1 + y2) / 2
            for t in range(k + 1):
                d = (t - k / 2) * 4
                cx, cy = mx + d * ux, my + d * uy
                out.append(_ligne(cx - 6 * uy, cy + 6 * ux, cx + 6 * uy, cy - 6 * ux, "pp-mq"))
    for (i, j), t in m["longueurs"]:
        (x1, y1), (x2, y2) = P[i], P[j]
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        nx, ny = -(y2 - y1), x2 - x1
        nn = math.hypot(nx, ny) or 1
        nx, ny = nx / nn, ny / nn
        if nx * (mx - gx) + ny * (my - gy) < 0:
            nx, ny = -nx, -ny
        ancre = "middle" if abs(nx) < 0.5 else ("start" if nx > 0 else "end")
        out.append(_halo(mx + 12 * nx, my + 12 * ny + 5, t, ancre))
    for (x, y), nom in zip(P, m["noms"]):
        ux, uy = unit((gx, gy), (x, y))
        out.append(_texte(x + 15 * ux, y + 15 * uy + 5, nom, cls="pp-nom"))
    return H, out


# ---------------------------------------------------------------- barres, histogramme

def _lire_titres(f: dict, L: _Lecteur, nom: str, m: dict) -> None:
    for c in ("titre_x", "titre_y"):
        m[c] = L.texte(f.get(c), f"{nom}, {c}", ETIQUETTE_MAX, obligatoire=False)


def _lire_barres(f: dict, L: _Lecteur, nom: str) -> dict | None:
    liste = L.liste(f.get("categories"), f"{nom}, categories", 1, CATEGORIES_MAX)
    if liste is None:
        return None
    cats = []
    for k, c in enumerate(liste):
        ou = f"{nom}, categorie {k + 1}"
        if L.objet(c, ou, ("nom", "valeur"), ("nom", "valeur")) is None:
            continue
        n, v = L.texte(c.get("nom"), ou + ", nom", ETIQUETTE_MAX), L.nombre(c.get("valeur"), ou + ", valeur")
        if v is not None and v < 0:
            L.err("FIGURE_BORNES", f"{ou} : valeur négative ({fmt(v)}).")
        elif n and v is not None:
            cats.append((n, v))
    m = {"categories": cats}
    _lire_titres(f, L, nom, m)
    return m


def _deux_lignes(s: str, larg: float) -> list[str] | None:
    if _largeur(s) <= larg:
        return [s]
    mots = s.split()
    for k in range(len(mots) - 1, 0, -1):
        a, b = " ".join(mots[:k]), " ".join(mots[k:])
        if _largeur(a) <= larg and _largeur(b) <= larg:
            return [a, b]
    return None


def _axe_valeurs(vmax: Fraction) -> tuple[Fraction, list[Fraction]]:
    pas = pas_joli(float(vmax) or 1, 5)
    haut = math.ceil((vmax or 1) / pas) * pas
    return haut, _graduations(Fraction(0), haut, pas)


def _dessiner_barres(m: dict) -> tuple[float, list[str]]:
    cats = m["categories"]
    vmax = max(v for _, v in cats)
    haut, ticks = _axe_valeurs(vmax)
    out: list[str] = []
    larg_y = max(_largeur(fmt(v)) for v in ticks)
    ML, MR = larg_y + 12, 8.0
    slot = (W - ML - MR) / len(cats)
    lignes = [_deux_lignes(n, slot - 4) for n, _ in cats]
    if len(cats) <= 8 and None not in lignes:  # barres verticales
        MT = 22.0 + (16 if m["titre_y"] else 0)
        Hp = 170.0
        nl = max(len(x) for x in lignes)
        Y = lambda v: MT + Hp * (1 - float(v / haut))
        if m["titre_y"]:
            out.append(_texte(4, 14, m["titre_y"], "start", "pp-nom"))
        for v in ticks:
            out += [_ligne(ML, Y(v), W - MR, Y(v), "pp-q"), _texte(ML - 6, Y(v) + 5, fmt(v), "end")]
        for k, ((n, v), ls) in enumerate(zip(cats, lignes)):
            x = ML + k * slot + slot * 0.18
            out.append(f'<rect x="{_n(x)}" y="{_n(Y(v))}" width="{_n(slot * 0.64)}" height="{_n(Y(0) - Y(v))}" class="pp-barre"/>')
            out.append(_texte(x + slot * 0.32, Y(v) - 6, fmt(v), cls="pp-val"))
            for j, l in enumerate(ls):
                out.append(_texte(x + slot * 0.32, Y(0) + 18 + 17 * j, l))
        out += [_ligne(ML, Y(0), W - MR, Y(0)), _ligne(ML, Y(0), ML, MT - 8)]
        H = Y(0) + 8 + 17 * nl
        if m["titre_x"]:
            out.append(_texte(ML + (W - ML - MR) / 2, H + 12, m["titre_x"], cls="pp-nom"))
            H += 18
        return H, out
    # Barres horizontales (beaucoup de catégories ou noms longs) : nom à gauche, valeur au bout de la barre.
    larg_noms = min(150.0, max(_largeur(n) for n, _ in cats))
    ML = larg_noms + 12
    MT = 8.0 + (18 if m["titre_x"] else 0)
    larg_val = max(_largeur(fmt(v)) for _, v in cats) + 8
    Wp = W - ML - larg_val - 4
    if m["titre_x"]:
        out.append(_texte(ML, 16, m["titre_x"], "start", "pp-nom"))
    y = MT
    for n, v in cats:
        lg = Wp * float(v / vmax) if vmax else 0
        out.append(f'<rect x="{_n(ML)}" y="{_n(y)}" width="{_n(lg)}" height="20" class="pp-barre"/>')
        out.append(_texte(ML - 6, y + 15, n, "end"))
        out.append(_texte(ML + lg + 5, y + 15, fmt(v), "start", "pp-val"))
        y += 28
    out.append(_ligne(ML, MT - 4, ML, y))
    if m["titre_y"]:
        out.append(_texte(ML, y + 16, m["titre_y"], "start", "pp-nom"))
        y += 20
    return y + 6, out


def _lire_histogramme(f: dict, L: _Lecteur, nom: str) -> dict | None:
    liste = L.liste(f.get("classes"), f"{nom}, classes", 1, CLASSES_MAX)
    if liste is None:
        return None
    classes = []
    for k, c in enumerate(liste):
        ou = f"{nom}, classe {k + 1}"
        if L.objet(c, ou, ("de", "a", "effectif"), ("de", "a", "effectif")) is None:
            return None
        de, a, e = (L.nombre(c.get(x), f"{ou}, {x}") for x in ("de", "a", "effectif"))
        if None in (de, a, e):
            return None
        if a <= de or e < 0:
            L.err("FIGURE_BORNES", f"{ou} : [de ; a[ avec de < a et effectif ≥ 0.")
            return None
        if classes and classes[-1][1] != de:
            L.err("FIGURE_BORNES", f"{ou} : commence à {fmt(de)}, la classe précédente finit à {fmt(classes[-1][1])} "
                                   "(classes contiguës et dans l'ordre).")
            return None
        classes.append((de, a, e))
    m = {"classes": classes}
    _lire_titres(f, L, nom, m)
    return m


def _dessiner_histogramme(m: dict) -> tuple[float, list[str]]:
    cl = m["classes"]
    egales = len({a - de for de, a, _ in cl}) == 1
    hauteurs = [e if egales else e / (a - de) for de, a, e in cl]
    hmax = max(hauteurs) or Fraction(1)
    out: list[str] = []
    if egales:
        haut, ticks = _axe_valeurs(hmax)
        ML = max(_largeur(fmt(v)) for v in ticks) + 12
    else:
        haut, ticks, ML = hmax, [], 14.0
    MR, MT, Hp = 14.0, 24.0 + (16 if m["titre_y"] else 0), 170.0
    x0, x1 = cl[0][0], cl[-1][1]
    X = lambda v: ML + (W - ML - MR) * float((v - x0) / (x1 - x0))
    Y = lambda v: MT + Hp * (1 - float(v / haut))
    if m["titre_y"]:
        out.append(_texte(4, 14, m["titre_y"], "start", "pp-nom"))
    for v in ticks:
        out += [_ligne(ML, Y(v), W - MR, Y(v), "pp-q"), _texte(ML - 6, Y(v) + 5, fmt(v), "end")]
    for (de, a, e), h in zip(cl, hauteurs):
        out.append(f'<rect x="{_n(X(de))}" y="{_n(Y(h))}" width="{_n(X(a) - X(de))}" height="{_n(Y(0) - Y(h))}" class="pp-barre"/>')
        out.append(_texte((X(de) + X(a)) / 2, Y(h) - 6, fmt(e), cls="pp-val"))
    bornes = [cl[0][0]] + [a for _, a, _ in cl]
    pas = min(X(b) - X(a) for a, b in itertools.pairwise(bornes))
    k = max(1, math.ceil((max(_largeur(fmt(b)) for b in bornes) + 6) / pas))
    for j, b in enumerate(bornes):
        out.append(_ligne(X(b), Y(0), X(b), Y(0) + 5))
        if j % k == 0:
            out.append(_texte(X(b), Y(0) + 19, fmt(b)))
    out.append(_ligne(ML, Y(0), W - MR, Y(0)))
    if egales:
        out.append(_ligne(ML, Y(0), ML, MT - 8))
    H = Y(0) + 26
    if m["titre_x"]:
        out.append(_texte(ML + (W - ML - MR) / 2, H + 10, m["titre_x"], cls="pp-nom"))
        H += 18
    return H, out


# ---------------------------------------------------------------- boîte à moustaches

_CINQ = ("min", "q1", "mediane", "q3", "max")


def _lire_boites(f: dict, L: _Lecteur, nom: str) -> dict | None:
    if "boites" in f:
        if any(c in f for c in _CINQ + ("nom",)):
            L.err("FIGURE_STRUCTURE", f"{nom} : « boites » OU min/q1/mediane/q3/max, pas les deux.")
            return None
        liste = L.liste(f["boites"], f"{nom}, boites", 1, BOITES_MAX)
    else:
        liste = [{c: f[c] for c in _CINQ + ("nom",) if c in f}]
    if liste is None:
        return None
    boites = []
    for k, b in enumerate(liste):
        ou = f"{nom}, boite {k + 1}" if "boites" in f else nom
        if L.objet(b, ou, _CINQ + ("nom",), _CINQ) is None:
            return None
        v = [L.nombre(b.get(c), f"{ou}, {c}") for c in _CINQ if c in b]
        if len(v) < 5 or None in v:
            return None
        if any(x > y for x, y in itertools.pairwise(v)):
            L.err("FIGURE_BORNES", f"{ou} : il faut min ≤ q1 ≤ mediane ≤ q3 ≤ max.")
            return None
        boites.append((L.texte(b.get("nom"), ou + ", nom", ETIQUETTE_MAX, obligatoire=False), v))
    bas, haut = min(b[1][0] for b in boites), max(b[1][4] for b in boites)
    if "axe" in f:
        axe = L.couple(f["axe"], f"{nom}, axe")
        if axe is None:
            return None
        if not (axe[0] <= bas and haut <= axe[1] and axe[0] < axe[1]):
            L.err("FIGURE_BORNES", f"{nom}, axe : [{fmt(axe[0])} ; {fmt(axe[1])}] doit contenir toutes les valeurs.")
            return None
    else:
        p = pas_joli(float(haut - bas) or 1, 8)
        axe = (math.floor(bas / p) * p, math.ceil(haut / p) * p)
        if axe[0] == axe[1]:
            axe = (axe[0] - p, axe[1] + p)
    pas = L.nombre(f["pas"], f"{nom}, pas") if "pas" in f else pas_joli(float(axe[1] - axe[0]), 8)
    if pas is None:
        return None
    if pas <= 0 or (axe[1] - axe[0]) / pas > GRADUATIONS_MAX:
        L.err("FIGURE_TAILLE", f"{nom}, pas : positif, {GRADUATIONS_MAX} graduations au plus.")
        return None
    if len(boites) > 1 and any(n is None for n, _ in boites):
        L.err("FIGURE_COURBE_SANS_NOM", f"{nom} : plusieurs boîtes ; donner un « nom » à chacune.", ATTENTION)
    return {"boites": boites, "axe": axe, "pas": pas}


def _dessiner_boites(m: dict) -> tuple[float, list[str]]:
    a, b = m["axe"]
    noms = [n for n, _ in m["boites"] if n]
    ML = min(130.0, max((_largeur(n) for n in noms), default=0) + 14) if noms else 16.0
    MR = 16.0
    X = lambda v: ML + (W - ML - MR) * float((v - a) / (b - a))
    out: list[str] = []
    y = 14.0
    for n, (mn, q1, me, q3, mx) in m["boites"]:
        c = y + 16
        out += [_ligne(X(mn), c, X(q1), c), _ligne(X(q3), c, X(mx), c),
                _ligne(X(mn), c - 9, X(mn), c + 9), _ligne(X(mx), c - 9, X(mx), c + 9),
                f'<rect x="{_n(X(q1))}" y="{_n(c - 14)}" width="{_n(X(q3) - X(q1))}" height="28" class="pp-boite"/>',
                _ligne(X(me), c - 14, X(me), c + 14, "pp-med")]
        if n:
            out.append(_texte(ML - 8, c + 5, n, "end", "pp-nom"))
        y += 46
    ticks = _graduations(a, b, m["pas"])
    px = (W - ML - MR) / max(1, len(ticks) - 1)
    k = max(1, math.ceil((max(_largeur(fmt(v)) for v in ticks) + 6) / px))
    out.append(_ligne(ML - 4, y, W - MR + 4, y))
    for j, v in enumerate(ticks):
        out.append(_ligne(X(v), y - 4, X(v), y + 4))
        if j % k == 0:
            out.append(_texte(X(v), y + 20, fmt(v)))
    return y + 28, out


_LECTURES = {"droite_graduee": _lire_droite, "repere": _lire_repere, "triangle": _lire_polygone,
             "polygone": _lire_polygone, "barres": _lire_barres, "histogramme": _lire_histogramme,
             "boite_moustaches": _lire_boites}
_DESSINS = {"droite_graduee": _dessiner_droite, "repere": _dessiner_repere, "triangle": _dessiner_polygone,
            "polygone": _dessiner_polygone, "barres": _dessiner_barres, "histogramme": _dessiner_histogramme,
            "boite_moustaches": _dessiner_boites}


# ---------------------------------------------------------------- figures du résumé : [[figure:1]] ou [[figure:id]]

def renvois(contenu: str) -> list[str]:
    """Repères [[figure:…]] écrits dans le contenu d'une section, dans l'ordre."""
    return _RENVOI.findall(contenu)


def cle(fig: Any, k: int) -> str:
    """Noms par lesquels une figure de section peut être appelée : son « id », sinon son numéro (1, 2…)."""
    return fig["id"] if isinstance(fig, dict) and isinstance(fig.get("id"), str) else str(k + 1)


def placer(contenu_html: str, figures: list) -> str:
    """Remplace chaque [[figure:N]] / [[figure:id]] (déjà échappé, donc inchangé) par la figure ; un repère seul
    dans son paragraphe remplace tout le paragraphe. Les figures jamais appelées vont à la fin de la section."""
    rendus = {}
    noms = {}
    for k, fig in enumerate(figures):
        rendus[k] = html(fig)
        noms[str(k + 1)] = k
        if isinstance(fig, dict) and isinstance(fig.get("id"), str):
            noms[fig["id"]] = k
    places: set[int] = set()

    def _rempl(m: re.Match) -> str:
        k = noms.get(m.group(1))
        if k is None:
            return ""
        places.add(k)
        return rendus[k]

    sortie = re.sub(r"<p>\s*" + _RENVOI.pattern + r"\s*</p>", _rempl, contenu_html)
    sortie = _RENVOI.sub(_rempl, sortie)
    reste = "".join(rendus[k] for k in range(len(figures)) if k not in places)
    return sortie + ("\n" + reste if reste else "")


def identifiant_permis(v: Any) -> bool:
    return isinstance(v, str) and bool(_ID.match(v)) and len(v) <= 40
