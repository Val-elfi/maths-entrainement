"""Figures (1.6) : lecture/validation, rendu SVG déterministe, sûreté des textes, expressions sans eval, intégration."""

import copy
import itertools
import json
import math
import re
from fractions import Fraction
from html.parser import HTMLParser

import pytest

from partiel_pret import expression as X
from partiel_pret import figures as F
from partiel_pret.generer import cle_stockage, generer_html
from partiel_pret.pack import champs_affiches
from partiel_pret.surete import BALISES
from partiel_pret.valider import valider

EXEMPLES = {
    "droite_graduee": {"type": "droite_graduee", "alt": "Droite graduée de 0 à 2, pas 1/3 ; A à la 2e graduation.",
                       "min": 0, "max": 2, "pas": "1/3", "points": [{"x": "2/3", "nom": "A"}],
                       "etiquettes": [0, 1, 2, {"x": "1/3", "texte": "I"}]},
    "repere": {"type": "repere", "alt": "Parabole y = x² − 1 et droite y = 2x + 1.", "x": [-3, 3], "y": [-2, 5],
               "courbes": [{"expression": "x^2 - 1", "nom": "𝒞f"}, {"points": [[-1, -1], [2, 5]], "nom": "D"}],
               "points": [{"x": 1, "y": 0, "nom": "A"}], "segments": [{"de": [1, 0], "a": [1, 3], "pointille": True}]},
    "triangle": {"type": "triangle", "alt": "Triangle ABC rectangle en C, AB = 5 cm.", "sommets": ["A", "B", "C"],
                 "cotes": [5, 4, 3], "longueurs": [{"cote": "AB", "texte": "5 cm"}], "angles_droits": ["C"],
                 "angles": [{"sommet": "A", "texte": "?"}], "egaux": []},
    "polygone": {"type": "polygone", "alt": "Rectangle ABCD.", "sommets": [
        {"nom": "A", "x": 0, "y": 0}, {"nom": "B", "x": 4, "y": 0}, {"nom": "C", "x": 4, "y": 3}, {"nom": "D", "x": 0, "y": 3}],
        "angles_droits": ["A"], "egaux": [["AB", "CD"], ["BC", "DA"]]},
    "barres": {"type": "barres", "alt": "Lundi 12, mardi 7,5.", "categories": [{"nom": "Lundi", "valeur": 12},
                                                                             {"nom": "Mardi", "valeur": 7.5}],
               "titre_y": "Effectif"},
    "histogramme": {"type": "histogramme", "alt": "Trois classes.", "classes": [
        {"de": 0, "a": 10, "effectif": 4}, {"de": 10, "a": 20, "effectif": 9}, {"de": 20, "a": 40, "effectif": 6}]},
    "boite_moustaches": {"type": "boite_moustaches", "alt": "Min 2, Q1 5, Me 7, Q3 9, max 14.", "min": 2, "q1": 5,
                         "mediane": 7, "q3": 9, "max": 14},
}


class _Inv(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.paires, self.textes = set(), []

    def handle_starttag(self, b, attrs):
        self.paires |= {(b, None)} | {(b, a) for a, _ in attrs}

    handle_startendtag = handle_starttag

    def handle_data(self, d):
        self.textes.append(d)


def _inv(s):
    p = _Inv()
    p.feed(s)
    p.close()
    return p


def _codes(fig):
    return {c for _, c, _ in F.lire(fig)[1]}


# ---------------------------------------------------------------- rendu

@pytest.mark.parametrize("t", F.TYPES)
def test_chaque_type_rendu_accessible_et_deterministe(t):
    fig = EXEMPLES[t]
    modele, pbs = F.lire(fig)
    assert modele is not None and not pbs, pbs
    h = F.html(fig)
    assert h == F.html(copy.deepcopy(fig))  # déterministe
    assert h.startswith('<figure class="pp-fig"><svg viewBox="0 0 340 ')
    assert f'role="img" aria-label="{F.echapper(" ".join(fig["alt"].split()))}"' in h
    assert '<g aria-hidden="true">' in h and "<title>" in h
    inv = _inv(h)
    assert all(b in F.BALISES_SVG and (a is None or a in F.ATTRIBUTS_SVG) for b, a in inv.paires), inv.paires
    # aucune coordonnée avec plus d'une décimale (arrondi stable) ni de valeur non finie
    nombres = re.findall(r'"(-?[\d.]+)"', h)
    assert all(re.fullmatch(r"-?\d+(\.\d)?", n) for n in nombres if re.fullmatch(r"-?[\d.]+", n))
    assert "nan" not in h.lower() and "inf" not in h.lower()


def test_rendu_exact_droite_graduee():
    """Rendu de référence : un changement involontaire du dessin se voit ici."""
    fig = {"type": "droite_graduee", "alt": "Droite de 0 à 1", "min": 0, "max": 1, "pas": "1/2",
           "points": [{"x": "1/2", "nom": "A"}]}
    assert F.html(fig) == (
        '<figure class="pp-fig"><svg viewBox="0 0 340 76" role="img" aria-label="Droite de 0 à 1" '
        'class="pp-droite_graduee"><title>Droite de 0 à 1</title><g aria-hidden="true">'
        '<line x1="12" y1="40" x2="332" y2="40" class="pp-t"/><polygon points="334,40 326,36 326,44" class="pp-pl"/>'
        '<line x1="22" y1="32" x2="22" y2="48" class="pp-t"/><line x1="167" y1="35" x2="167" y2="45" class="pp-t"/>'
        '<line x1="312" y1="32" x2="312" y2="48" class="pp-t"/><text x="22" y="65" text-anchor="middle">0</text>'
        '<text x="312" y="65" text-anchor="middle">1</text><circle cx="167" cy="40" r="3.5" class="pp-pt"/>'
        '<text x="167" y="27" text-anchor="middle" class="pp-nom">A</text></g></svg></figure>')


def test_fractions_empilees_et_nombres_francais():
    h = F.html({"type": "droite_graduee", "alt": "d", "min": 0, "max": 1, "pas": "1/6", "etiquettes": ["2/3", 0.5]})
    assert ">2</text>" in h and ">3</text>" in h and ">0,5</text>" in h  # 2/3 empilé : numérateur, trait, dénominateur
    assert h.count("<line") == 1 + 7 + 1  # axe, 7 graduations, 1 trait de fraction
    assert F.fmt(Fraction(-3)) == "−3" and F.fmt(Fraction(5, 2)) == "2,5" and F.fmt(Fraction(1, 3)) == "1/3"
    assert F.fmt(Fraction(1, 8)) == "0,125"


def test_etiquettes_auto_espacees():
    """De −5 à 15 au pas de 1, les 21 nombres ne tiennent pas : un sur deux (jamais de chevauchement)."""
    m, _ = F.lire({"type": "droite_graduee", "alt": "d", "min": -5, "max": 15, "pas": 1})
    xs = [v for v, _ in m["etiquettes"]]
    assert len(xs) < 21 and xs[0] == -5 and all(b - a == xs[1] - xs[0] for a, b in itertools.pairwise(xs))
    m, _ = F.lire({"type": "droite_graduee", "alt": "d", "min": 0, "max": 2, "pas": "1/3"})
    assert [v for v, _ in m["etiquettes"]] == [0, 1, 2]  # pas fractionnaire : entiers seulement


def test_asymptote_coupee_et_courbe_dans_le_cadre():
    fig = {"type": "repere", "alt": "Hyperbole", "x": [-4, 4], "y": [-4, 4], "courbes": [{"expression": "1/x"}]}
    h = F.html(fig)
    chemins = re.findall(r'<path d="([^"]+)" class="pp-c1"', h)
    assert len(chemins) == 2  # deux branches, pas de trait vertical à travers l'asymptote
    cadre = re.search(r'<rect x="([\d.]+)" y="([\d.]+)" width="([\d.]+)" height="([\d.]+)" class="pp-cadre"', h)
    x0, y0, w, hh = map(float, cadre.groups())
    for d in chemins:
        for x, y in re.findall(r"(-?[\d.]+) (-?[\d.]+)", d):
            assert x0 - 0.1 <= float(x) <= x0 + w + 0.1 and y0 - 0.1 <= float(y) <= y0 + hh + 0.1
    gauche = [float(x) for x, _ in re.findall(r"(-?[\d.]+) (-?[\d.]+)", chemins[0])]
    assert max(gauche) < x0 + w / 2  # la branche de gauche reste à gauche de l'axe


def test_courbes_distinctes_sans_la_couleur():
    h = F.html(EXEMPLES["repere"])
    assert 'class="pp-c1"/>' in h and 'class="pp-c2" stroke-dasharray="7 4"' in h  # trait plein puis tirets
    assert "pp-nom pp-n1" in h and "pp-nom pp-n2" in h  # chaque courbe nommée sur la figure


def test_barres_valeurs_ecrites_et_horizontales_si_noms_longs():
    h = F.html(EXEMPLES["barres"])
    assert ">12</text>" in h and ">7,5</text>" in h
    longues = {"type": "barres", "alt": "b", "categories": [{"nom": f"Catégorie numéro {k}", "valeur": k} for k in range(1, 11)]}
    h = F.html(longues)
    assert h.count('height="20" class="pp-barre"') == 10  # barres horizontales


def test_histogramme_amplitudes_inegales_aire():
    _m, _ = F.lire(EXEMPLES["histogramme"])
    h = F.html(EXEMPLES["histogramme"])
    hauteurs = [float(x) for x in re.findall(r'height="([\d.]+)" class="pp-barre"', h)]
    assert hauteurs[2] < hauteurs[0] * 1.6  # [20 ; 40[ : 6 sur une amplitude double → hauteur 3 « par 10 »
    assert ">6</text>" in h  # l'effectif reste écrit


def test_triangle_par_ses_cotes():
    m, _pbs = F.lire(EXEMPLES["triangle"])
    (ax, ay), (bx, by), (cx, cy) = m["coords"]
    assert math.isclose(math.dist((ax, ay), (bx, by)), 5) and math.isclose(math.dist((bx, by), (cx, cy)), 4)
    assert math.isclose(math.dist((cx, cy), (ax, ay)), 3)
    assert F.html(EXEMPLES["triangle"]).count('class="pp-mq"') == 2  # angle droit + arc


# ---------------------------------------------------------------- validation (bornes, tailles, nombres, textes)

def _avec(t, **chg):
    f = copy.deepcopy(EXEMPLES[t])
    for k, v in chg.items():
        if v is None:
            f.pop(k, None)
        else:
            f[k] = v
    return f


CAS = [
    (_avec("droite_graduee", alt=None), "FIGURE_ALT"),
    (_avec("droite_graduee", alt="   "), "FIGURE_ALT"),
    (_avec("droite_graduee", alt="x" * 401), "FIGURE_TEXTE"),
    (_avec("droite_graduee", alt="la courbe de $f$"), "FIGURE_TEXTE"),
    (_avec("droite_graduee", type="camembert"), "FIGURE_STRUCTURE"),
    (_avec("droite_graduee", couleur="rouge"), "FIGURE_STRUCTURE"),
    (_avec("droite_graduee", svg="<svg onload=alert(1)>"), "FIGURE_STRUCTURE"),
    (_avec("droite_graduee", max=-1), "FIGURE_BORNES"),
    (_avec("droite_graduee", pas="1/1000"), "FIGURE_TAILLE"),
    (_avec("droite_graduee", pas=0), "FIGURE_BORNES"),
    (_avec("droite_graduee", min=float("nan")), "FIGURE_NOMBRE"),
    (_avec("droite_graduee", max=float("inf")), "FIGURE_NOMBRE"),
    (_avec("droite_graduee", max=1e9), "FIGURE_NOMBRE"),
    (_avec("droite_graduee", pas="1/0"), "FIGURE_NOMBRE"),
    (_avec("droite_graduee", pas=True), "FIGURE_NOMBRE"),
    (_avec("droite_graduee", pas="un tiers"), "FIGURE_NOMBRE"),
    (_avec("droite_graduee", points=[{"x": 3, "nom": "A"}]), "FIGURE_BORNES"),
    (_avec("droite_graduee", points=[{"x": 1, "nom": "ABCDEFG"}]), "FIGURE_TEXTE"),
    (_avec("droite_graduee", points=[{"x": 1, "nom": "A\x00"}]), "FIGURE_TEXTE"),
    (_avec("droite_graduee", points=[{"x": 1, "nom": "A"}, {"x": "3/3", "nom": "B"}]), "FIGURE_BORNES"),
    (_avec("droite_graduee", points=[{"x": k / 10, "nom": "P"} for k in range(21)]), "FIGURE_TAILLE"),
    (_avec("droite_graduee", etiquettes="toutes"), "FIGURE_STRUCTURE"),
    (_avec("repere", x=[2, 1]), "FIGURE_BORNES"),
    (_avec("repere", x=[0]), "FIGURE_STRUCTURE"),
    (_avec("repere", courbes=[{"expression": "__import__('os').system('x')"}]), "FIGURE_EXPRESSION"),
    (_avec("repere", courbes=[{"expression": "x**2"}]), "FIGURE_EXPRESSION"),
    (_avec("repere", courbes=[{"expression": "foo(x)"}]), "FIGURE_EXPRESSION"),
    (_avec("repere", courbes=[{"expression": "(" * 40 + "x" + ")" * 40}]), "FIGURE_EXPRESSION"),
    (_avec("repere", courbes=[{"expression": "x+" * 70 + "1"}]), "FIGURE_EXPRESSION"),
    (_avec("repere", courbes=[{"expression": "x + 100"}]), "FIGURE_BORNES"),
    (_avec("repere", courbes=[{"expression": "x", "points": [[0, 0], [1, 1]]}]), "FIGURE_STRUCTURE"),
    (_avec("repere", courbes=[{"points": [[0, 0], [1, 1]]}] * 5), "FIGURE_TAILLE"),
    (_avec("repere", courbes=[{"points": [[0, k % 3] for k in range(201)]}]), "FIGURE_TAILLE"),
    (_avec("repere", courbes=[{"expression": "x"}, {"expression": "2x"}]), "FIGURE_COURBE_SANS_NOM"),
    (_avec("repere", points=[{"x": 10, "y": 0}]), "FIGURE_BORNES"),
    (_avec("repere", pas_x="1/100"), "FIGURE_TAILLE"),
    (_avec("triangle", cotes=[1, 2, 10]), "FIGURE_GEOMETRIE"),
    (_avec("triangle", sommets=["A", "A", "C"]), "FIGURE_GEOMETRIE"),
    (_avec("triangle", angles_droits=["Z"]), "FIGURE_GEOMETRIE"),
    (_avec("triangle", longueurs=[{"cote": "AZ", "texte": "3"}]), "FIGURE_GEOMETRIE"),
    (_avec("polygone", sommets=[{"nom": n, "x": k, "y": k} for k, n in enumerate("ABC")]), "FIGURE_GEOMETRIE"),
    (_avec("polygone", sommets=[{"nom": f"P{k}", "x": k, "y": k * k} for k in range(9)]), "FIGURE_TAILLE"),
    (_avec("barres", categories=[{"nom": "a", "valeur": -1}]), "FIGURE_BORNES"),
    (_avec("barres", categories=[{"nom": f"c{k}", "valeur": k} for k in range(17)]), "FIGURE_TAILLE"),
    (_avec("barres", categories=[{"nom": "x" * 25, "valeur": 1}]), "FIGURE_TEXTE"),
    (_avec("histogramme", classes=[{"de": 0, "a": 10, "effectif": 1}, {"de": 12, "a": 20, "effectif": 1}]), "FIGURE_BORNES"),
    (_avec("boite_moustaches", q1=10), "FIGURE_BORNES"),
    (_avec("boite_moustaches", axe=[3, 10]), "FIGURE_BORNES"),
    (_avec("boite_moustaches", mediane=None), "FIGURE_STRUCTURE"),
]


@pytest.mark.parametrize("fig,code", CAS, ids=[f"{k}-{c}" for k, (_, c) in enumerate(CAS)])
def test_validation(fig, code):
    assert code in _codes(fig)
    gravites = {g for g, c, _ in F.lire(fig)[1] if c == code}
    if code == "FIGURE_COURBE_SANS_NOM":
        assert gravites == {"attention"} and F.html(fig)  # dessinée quand même
    else:
        assert "erreur" in gravites and F.html(fig) == ""  # rien n'est dessiné d'une figure fausse


def test_structures_inattendues_sans_exception():
    for f in (None, 3, "droite", [], {"type": "repere"}, {"type": "repere", "alt": "a", "x": "zéro", "y": {}},
              {"type": "triangle", "alt": "a", "sommets": [1, 2, 3]}, {"type": "polygone", "alt": "a", "sommets": "ABC"},
              {"type": "barres", "alt": "a", "categories": [None]}, {"type": "boite_moustaches", "alt": "a", "boites": [[]]},
              {"type": "histogramme", "alt": "a", "classes": [{"de": [], "a": 1, "effectif": 1}]}):
        modele, pbs = F.lire(f)
        assert modele is None and pbs and F.html(f) == ""


# ---------------------------------------------------------------- sûreté : le pack décrit, le moteur dessine

ATTAQUES = ['<script>alert(1)</script>', '"><img src=x onerror=alert(1)>', "</text><script>x()</script>",
            "' onmouseover='x", "&lt;b&gt;", "]]><svg onload=alert(1)>", "{{DONNEES}}"]


@pytest.mark.parametrize("attaque", ATTAQUES)
def test_textes_des_figures_echappes(attaque):
    for t, fig in EXEMPLES.items():
        f = copy.deepcopy(fig)
        f["alt"] = attaque
        sale = json.loads(json.dumps(f).replace('"A"', json.dumps(attaque[:6])).replace('"5 cm"', json.dumps(attaque[:24])))
        for c in ("titre_y", "titre_x"):
            if c in sale:
                sale[c] = attaque[:24]
        h = F.html(sale) or F.html(f)
        assert h, t
        inv = _inv(h)
        assert all(b in F.BALISES_SVG and (a is None or a in F.ATTRIBUTS_SVG) for b, a in inv.paires), (t, inv.paires)
        assert "<script" not in h and "<img" not in h
        assert re.search(r"<(?!/?(" + "|".join(F.BALISES_SVG) + r")\b)", h) is None, h


def test_legende_nettoyee_et_validee(pack_valide):
    f = dict(EXEMPLES["barres"], legende='Source <img src=x onerror=alert(1)> : $\\frac{1}{2}$')
    h = F.html(f)
    assert "<img" not in h and "<figcaption>Source" in h and "$\\frac{1}{2}$" in h
    pack_valide["questions"][0]["figure"] = f
    assert valider(pack_valide).codes() & {"HTML_INTERDIT", "BALISE_NON_AUTORISEE"}  # même analyse que les autres textes (champs_affiches)


def test_page_avec_figures_sure(pack_valide):
    """Figures du pack (question + résumé) avec des étiquettes piégées : la page ne contient que les balises de
    surete.BALISES, celles du gabarit et celles de figures.BALISES_SVG ; toujours 3 scripts (empreintes CSP)."""
    ref = _inv(generer_html(copy.deepcopy(pack_valide)))
    fig = copy.deepcopy(EXEMPLES["repere"])
    fig["courbes"][0]["nom"] = '<script>alert(1)</script>'[:24]
    fig["points"][0]["nom"] = '"><b>'
    pack_valide["questions"][0]["figure"] = fig
    pack_valide["resume"]["sections"][0]["figures"] = [dict(EXEMPLES["triangle"], alt='"/><script>x</script>')]
    page = generer_html(pack_valide, forcer=True)
    assert page.count("<script>") == 3
    inv = _inv(page)
    nouvelles = {p for p in inv.paires - ref.paires if p[0] not in F.BALISES_SVG | BALISES or (p[1] and p[1] not in F.ATTRIBUTS_SVG | {"class"})}
    assert not nouvelles, nouvelles
    d = json.loads(re.search(r"const D=(\{.*?\});\n", page, re.DOTALL).group(1))
    f = d["qs"][next(i for i, q in enumerate(d["qs"]) if "f" in q)]["f"]
    assert all(b in F.BALISES_SVG and (a is None or a in F.ATTRIBUTS_SVG) for b, a in _inv(f).paires)
    assert "&lt;script&gt;" in f and "<script" not in f


# ---------------------------------------------------------------- expressions (liste blanche, pas d'eval)

@pytest.mark.parametrize("src,x,attendu", [
    ("x^2 - 1", 2, 3), ("2x", 3, 6), ("-x^2", 2, -4), ("2^-1", 0, 0.5), ("2^3^2", 0, 512), ("3(x+1)", 1, 6),
    ("(x-1)(x+1)", 3, 8), ("2sin(pi/2)", 0, 2), ("ln(e)", 0, 1), ("sqrt(x)", 9, 3), ("racine(4)", 0, 2),
    ("0,5x + 1", 2, 2), ("π", 0, math.pi), ("abs(x) − 1", -3, 2), ("exp(0)", 0, 1), ("log(100)", 0, 2),
    ("x × 2 · 3", 1, 6), ("x²", 3, 9), ("1/x", 0, None), ("sqrt(x)", -1, None), ("(-8)^(1/3)", 0, None),
    ("ln(x)", 0, None), ("exp(x)", 1000, None), ("tan(x)", 1, math.tan(1)),
])
def test_expression_valeurs(src, x, attendu):
    v = X.evaluer(X.analyser(src), x)
    assert (v is None) if attendu is None else math.isclose(v, attendu, rel_tol=1e-9)


@pytest.mark.parametrize("src", ["", "   ", "x**2", "import os", "__class__", "x;1", "eval(x)", "x(", "sin x", "2 +",
                                 "x)", "a" * 121, "lambda", "x.real", "[x]", "x if x else 1"])
def test_expression_refusees(src):
    with pytest.raises(X.ExpressionInvalide):
        X.analyser(src)


# ---------------------------------------------------------------- intégration : validateur, générateur, page

def test_question_avec_figure(pack_valide):
    cle = cle_stockage(pack_valide)
    pack_valide["questions"][0]["figure"] = EXEMPLES["droite_graduee"]
    assert cle_stockage(pack_valide) == cle  # ajouter une figure ne remet pas la progression à zéro
    assert not valider(pack_valide).erreurs
    page = generer_html(pack_valide)
    d = json.loads(re.search(r"const D=(\{.*?\});\n", page, re.DOTALL).group(1))
    avec = [q for q in d["qs"] if "f" in q]
    assert len(avec) == 1 and avec[0]["f"].startswith('<figure class="pp-fig">')
    assert '<figure class="pp-fig">' in page.split('id="impression"')[1]  # version imprimable


def test_pack_sans_figure_inchange(pack_valide):
    page = generer_html(pack_valide)
    d = json.loads(re.search(r"const D=(\{.*?\});\n", page, re.DOTALL).group(1))
    assert all("f" not in q for q in d["qs"]) and '<figure class="pp-fig">' not in page


def test_figure_fausse_bloque_et_forcer_ne_dessine_rien(pack_valide):
    pack_valide["questions"][0]["figure"] = _avec("droite_graduee", max=-5)
    assert "FIGURE_BORNES" in {p.code for p in valider(pack_valide).erreurs}
    page = generer_html(pack_valide, forcer=True)
    assert '<figure class="pp-fig">' not in page


def test_resume_reperes(pack_valide):
    s = pack_valide["resume"]["sections"]
    s[0]["contenu"] = "<p>Avant.</p>\n<p>[[figure:tri]]</p>\n<p>Après.</p>"
    s[0]["figures"] = [dict(EXEMPLES["triangle"], id="tri"), EXEMPLES["barres"]]
    s[1]["contenu"] = "Texte.\n\n[[figure:1]]\n\nFin."
    s[1]["figures"] = [EXEMPLES["boite_moustaches"]]
    assert not valider(pack_valide).problemes
    page = generer_html(pack_valide)
    resume = page.split('id="resume">')[1].split("</section>\n</div>")[0]
    assert "[[figure" not in resume and "<p><figure" not in resume
    sec1 = resume.split('<section id="r-2">')[0]
    assert sec1.index("pp-triangle") < sec1.index("Après.") < sec1.index("pp-barres")  # non appelée → à la fin
    assert resume.index("pp-boite_moustaches") < resume.index("Fin.")


@pytest.mark.parametrize("contenu,figs,code", [
    ("<p>[[figure:2]]</p>", [EXEMPLES["barres"]], "FIGURE_RENVOI"),
    ("<p>[[figure:x]]</p>", [], "FIGURE_RENVOI"),
    ("<p>[[figure:1]]</p>", [EXEMPLES["barres"], dict(EXEMPLES["barres"], id="1")], "FIGURE_STRUCTURE"),
    ("<p>[[figure:a]]</p>", [dict(EXEMPLES["barres"], id="a"), dict(EXEMPLES["barres"], id="a")], "FIGURE_RENVOI"),
    ("<p>x</p>", [EXEMPLES["barres"]] * 13, "FIGURE_TAILLE"),
    ("<p>x</p>", [{"type": "barres", "alt": "a"}], "FIGURE_STRUCTURE"),
])
def test_resume_erreurs(pack_valide, contenu, figs, code):
    s = pack_valide["resume"]["sections"][0]
    s["contenu"], s["figures"] = contenu, figs
    assert code in {p.code for p in valider(pack_valide).erreurs}


def test_doublon_et_autonomie_avec_figure(pack_valide):
    q0, q1 = pack_valide["questions"][0], pack_valide["questions"][1]
    q1.update(enonce="Même droite : quelle est l'abscisse de A ?", options=q0["options"], reponses=q0["reponses"])
    q0.update(enonce="Même droite : quelle est l'abscisse de A ?")
    q0["figure"] = EXEMPLES["droite_graduee"]
    q1["figure"] = _avec("droite_graduee", points=[{"x": 1, "nom": "A"}])
    codes = valider(pack_valide).codes()
    assert "QUESTION_EN_DOUBLE" not in codes and "ENONCE_DEPENDANT" not in codes


def test_textes_des_figures_dans_champs_affiches(pack_valide):
    pack_valide["questions"][0]["figure"] = EXEMPLES["repere"]
    pack_valide["resume"]["sections"][0]["figures"] = [EXEMPLES["triangle"]]
    noms = {(ou, nom) for ou, nom, _, _ in champs_affiches(pack_valide)}
    assert ("question 1", "figure, alt") in noms and ("question 1", "figure, courbes 1, nom") in noms
    assert ("résumé, section 1", "figure 1, alt") in noms and ("résumé, section 1", "figure 1, sommets 1") in noms
    pack_valide["questions"][0]["figure"]["points"][0]["nom"] = "<b>A"
    assert "LIBELLE_HTML" in valider(pack_valide).codes()


def test_schema_figures():
    from pathlib import Path
    SCHEMA = json.loads((Path(__file__).resolve().parents[1] / "schema" / "pack.schema.json").read_text(encoding="utf-8"))
    types = SCHEMA["$defs"]["figure"]["oneOf"]
    assert [t["properties"]["type"]["const"] for t in types] == list(F.TYPES)
    for t in types:
        nom = t["properties"]["type"]["const"]
        assert set(t["properties"]) == set(F.COMMUNS) | set(F.CHAMPS[nom]), nom
        assert set(t["required"]) == {"type", "alt"} | set(F.OBLIGATOIRES[nom]), nom
    jsonschema = pytest.importorskip("jsonschema")
    for fig in EXEMPLES.values():
        jsonschema.validate(fig, {"$defs": SCHEMA["$defs"], "$ref": "#/$defs/figure"})


def test_exemples_du_guide_valides():
    """Chaque exemple de FIGURES.md est lu sans problème et dessiné (le guide ne ment pas)."""
    from pathlib import Path
    guide = (Path(__file__).resolve().parents[1] / "FIGURES.md").read_text(encoding="utf-8")
    blocs = [json.loads(b) for b in re.findall(r"```json\n(.*?)```", guide, re.DOTALL)]
    figs = [b for b in blocs if "type" in b] + [f for b in blocs for f in b.get("figures", [])]
    assert {f["type"] for f in figs} == set(F.TYPES)
    for f in figs:
        if f["alt"] == "…":
            f["alt"] = "Parabole."
        assert F.lire(f)[1] == [] and F.html(f), f
