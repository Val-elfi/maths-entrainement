"""Sûreté de la page : liste blanche HTML (surete.py), CSP à empreintes, licence KaTeX.

Le test central remplace CHAQUE texte du pack par une attaque, génère la page malgré les erreurs
(forcer=True, comme si le validateur avait été contourné) et vérifie qu'aucune balise ni aucun attribut
nouveau n'apparaît, ni dans le HTML, ni dans les données du QCM injectées par innerHTML.
"""

import base64
import hashlib
import json
import re
from html.parser import HTMLParser

import pytest

from partiel_pret import katex
from partiel_pret.generer import generer_html
from partiel_pret.pack import champs_affiches
from partiel_pret.surete import BALISES, analyser, echapper, nettoyer

ATTAQUES = [
    "<img src=x onerror=alert(1)>",
    "<b/onmouseover=alert(1)>survol</b>",
    '<img src="x"/onerror=alert(1)>',
    "<details/open/ontoggle=alert(1)>x</details>",
    '<span title="$" onmouseover="alert(1)" x="$">t</span>',
    '<a href="javascript&colon;alert(1)">clic</a>',
    "</script><script>alert(1)</script>",
    "Titre <!-- x",
    '<p class="x" style="background:url(x)" onclick="y">z</p>',
    "<svg><script>alert(1)</script></svg>",
    "x\" onmouseover=\"alert(1)",
]
# Champs qui ne sont pas du texte affiché (structure) : laissés intacts.
_STRUCTURE = {"format", "type_source", "niveau_scolaire", "id", "reponses"}


class _Inventaire(HTMLParser):
    """Toutes les (balise, attribut) d'un HTML, + nombre de commentaires et de scripts."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.paires, self.commentaires, self.scripts, self.liens = set(), 0, 0, set()

    def handle_starttag(self, balise, attrs):
        self.paires.add((balise, None))
        self.paires |= {(balise, nom) for nom, _ in attrs}
        self.scripts += balise == "script"
        self.liens |= {v for nom, v in attrs if nom in ("href", "src", "action", "formaction")}

    def handle_comment(self, _):
        self.commentaires += 1


def inventaire(html: str) -> _Inventaire:
    p = _Inventaire()
    p.feed(html)
    p.close()
    return p


def donnees(page: str) -> dict:
    return json.loads(re.search(r"const D=(\{.*?\});\n", page, re.S).group(1))


def _empoisonner(objet, attaque):
    if isinstance(objet, dict):
        return {k: v if k in _STRUCTURE else _empoisonner(v, attaque) for k, v in objet.items()}
    if isinstance(objet, list):
        return [_empoisonner(v, attaque) for v in objet]
    return attaque if isinstance(objet, str) else objet


def _html_des_donnees(d: dict) -> list[str]:
    return [*d["levels"], *(x for q in d["qs"] for x in (q["q"], *q["o"], q["e"], q["s"])),
            *d.get("gr", []), *d.get("ex", {}).values()]


@pytest.mark.parametrize("attaque", ATTAQUES)
def test_aucun_champ_ne_peut_injecter(pack_valide, attaque):
    propre = generer_html(pack_valide)
    ref = inventaire(propre)
    # 1.5 : groupes et nom de l'épreuve, empoisonnés aussi
    for q in pack_valide["questions"]:
        q["groupe"] = "Chapitre"
    pack_valide["meta"]["libelle_examen"] = "Brevet blanc"
    sale = generer_html(_empoisonner(pack_valide, attaque), forcer=True, pour=attaque, retour=(attaque, "#haut"))
    assert donnees(sale)["gr"] and donnees(sale)["ex"]["nom"]
    inv = inventaire(sale)
    nouvelles = inv.paires - ref.paires - {(b, None) for b in BALISES} - {(b, "class") for b in BALISES}
    assert not nouvelles, f"balises/attributs injectés : {nouvelles}"
    assert inv.scripts == ref.scripts == 3 and inv.commentaires == ref.commentaires == 1  # 1 = licence KaTeX
    for morceau in _html_des_donnees(donnees(sale)):  # ce qui part dans innerHTML
        paires = inventaire(morceau).paires
        assert all(b in BALISES and a in (None, "class") for b, a in paires), (morceau, paires)
    assert inv.liens <= {"#qcm", "#revoir", "#resume", "#examen", "#haut"}, inv.liens


def test_champs_affiches_complets(pack_valide):
    """La liste partagée validateur/génération couvre tous les textes affichés."""
    noms = {nom for _, nom, _, _ in champs_affiches(pack_valide)}
    for attendu in ("titre", "matiere", "niveau_etudes", "niveau 1", "énoncé", "option 1", "explication", "source",
                    "contenu", "version", "client"):
        assert attendu in noms


def test_json_du_qcm_sans_chevron(pack_valide):
    """Les données du QCM ne contiennent aucun « < » brut (pas de </script> possible)."""
    pack_valide["questions"][0]["enonce"] = "<b>gras</b> et $a<b$ ?"
    pack_valide["niveaux"][0] = "</script><script>alert(1)</script>"
    page = generer_html(pack_valide, forcer=True)
    bloc = re.search(r"const D=(\{.*?\});\n", page, re.S).group(1)
    assert "<" not in bloc and ">" not in bloc
    assert donnees(page)["qs"][0]["q"] == '<b>gras</b> et <span class="pp-nb">$a&lt;b$\u202f?</span>'


@pytest.mark.parametrize("champ,valeur,interdit", [
    ("pour", "<img src=x onerror=alert(1)>", "<img"),
    ("source", "<b onclick=x()>3</b>", "<b onclick"),
    ("retour", "<i onclick=x()>←</i>", "<i onclick"),
    ("titre", "</title><img src=x onerror=alert(1)>", "<img"),
    ("document_source", "<img src=x>", "<img"),
])
def test_libelles_echappes(pack_valide, champ, valeur, interdit):
    kw = {}
    if champ == "pour":
        kw["pour"] = valeur
    elif champ == "retour":
        kw["retour"] = (valeur, "../index.html")
    elif champ == "source":
        pack_valide["questions"][0]["source"] = valeur
    elif champ == "document_source":
        pack_valide["meta"]["document_source"] = valeur
    else:
        pack_valide[champ] = valeur
    page = generer_html(pack_valide, forcer=True, autonome=False, **kw)
    assert interdit not in page
    assert interdit not in json.dumps(donnees(page), ensure_ascii=False)


def test_titre_de_l_onglet_sans_balise(pack_valide):
    pack_valide["titre"] = "Suites <b>et</b> séries $u_n<1$"
    page = generer_html(pack_valide)
    assert "<title>Suites et séries $u_n&lt;1$</title>" in page


# ---------------------------------------------------------------- nettoyer / analyser

@pytest.mark.parametrize("entree,sortie", [
    ("Si $a<b$ et <b>gras</b>", "Si $a&lt;b$ et <b>gras</b>"),
    ('<p class="lead">x</p>', '<p class="lead">x</p>'),
    ('<p class="a" onclick="y">x</p>', '<p class="a">x</p>'),
    ("<b/onmouseover=alert(1)>s</b>", "<b>s</b>"),
    ('<span title="$" onclick="alert(1)" x="$">t</span>', "<span>t</span>"),
    ("<img src=x onerror=alert(1)>ok", "ok"),
    ("<script>alert(1)</script>ok", "ok"),
    ("Titre <!-- x", "Titre "),
    ("a <!-- c --> b", "a  b"),
    ("<b>non fermée", "<b>non fermée</b>"),
    ("x</div>y", "xy"),
    ("<b><i>x</b>", "<b><i>x</i></b>"),
    ("a &lt; b &amp; c", "a &lt; b &amp; c"),
    ("5 &#36; ici", "5 \\$ ici"),
    ("ligne<br/>suite", "ligne<br>suite"),
    ("x\ue0000\ue001", "x0"),
])
def test_nettoyer(entree, sortie):
    assert nettoyer(entree) == sortie


def test_nettoyer_est_stable_sur_du_html_propre():
    propre = '<div class="steps"><div><b>1</b> $\\frac{a}{b}$</div></div><ul><li>x</li></ul>'
    assert nettoyer(propre) == propre and analyser(propre).problemes == []


def test_echapper():
    assert echapper('<a href="x">') == "&lt;a href=&quot;x&quot;&gt;"


# ---------------------------------------------------------------- CSP

def _csp(page: str) -> str:
    return re.search(r'http-equiv="Content-Security-Policy" content="([^"]*)"', page).group(1)


def _sha(texte: str) -> str:
    return "'sha256-" + base64.b64encode(hashlib.sha256(texte.encode()).digest()).decode() + "'"


@pytest.mark.parametrize("autonome", [True, False])
def test_csp_scripts_par_empreinte(pack_valide, autonome):
    page = generer_html(pack_valide, autonome=autonome)
    script_src = next(d for d in _csp(page).split(";") if d.strip().startswith("script-src"))
    assert "unsafe-inline" not in script_src and "unsafe-eval" not in script_src
    scripts = re.findall(r"<script>(.*?)</script>", page, re.S)
    assert len(scripts) == (3 if autonome else 1)
    for s in scripts:
        assert _sha(s) in script_src
    assert len(re.findall(r"'sha256-", script_src)) == len(scripts)


def test_csp_garde_fou_script_sans_empreinte(pack_valide, monkeypatch):
    monkeypatch.setattr(katex, "scripts", lambda autonome: "<script>1</script>" if autonome else "")
    monkeypatch.setattr(katex, "contenus_scripts", lambda html: ["1"] if html == "<script>1</script>" else
                        re.findall(r"<script>(.*?)</script>", html, re.S) + ["autre"])
    with pytest.raises(RuntimeError, match="sans empreinte"):
        generer_html(pack_valide)


def test_csp_autonome_sans_reseau(pack_valide):
    csp = _csp(generer_html(pack_valide))
    assert "default-src 'none'" in csp and "http" not in csp and "object-src 'none'" in csp


# ---------------------------------------------------------------- licence KaTeX

def test_licence_katex_dans_la_page_autonome(pack_valide):
    page = generer_html(pack_valide)
    debut = page.index("<!-- KaTeX 0.16.9")
    assert debut < page.index("<script>")
    assert "Permission is hereby granted" in page and "Khan Academy" in page
    assert "licence MIT" in page.split("<footer")[1]


def test_pas_de_mention_licence_en_mode_cdn(pack_valide):
    page = generer_html(pack_valide, autonome=False)
    assert "Permission is hereby granted" not in page and "licence MIT" not in page
