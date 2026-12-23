"""Génération du HTML et aller-retour pack → page → données."""

import json
import re

import pytest

from partiel_pret import pack as P
from partiel_pret.generer import LienInvalide, PackInvalide, cle_stockage, generer_html
from partiel_pret.surete import nettoyer

REFERENCE_CSS_JS = ["Revoir mes erreurs", "Recommencer", "clover", "localStorage", "renderMathInElement",
                    "Clavier : 1 à 6", 'id="map"', "function bilan()", "Pas tout à fait"]


def donnees(page: str) -> dict:
    m = re.search(r"const D=(\{.*?\});\n", page, re.S)
    assert m, "données introuvables dans la page"
    return json.loads(m.group(1))


def test_page_complete(pack_valide):
    page = generer_html(pack_valide)
    assert page.startswith("<!DOCTYPE html>")
    assert not re.search(r"\{\{[A-Z_]+\}\}", page), "un emplacement du gabarit n'a pas été rempli"
    for morceau in REFERENCE_CSS_JS:
        assert morceau in page
    assert "<title>Pack de test</title>" in page
    assert "Fait pour Léa — usage personnel." in page
    assert "Vérifie toujours avec ton cours" in page


def test_autonome_aucun_appel_reseau(pack_valide):
    """Par défaut : KaTeX et polices embarqués, CSP qui interdit le réseau, pas de Google Fonts."""
    page = generer_html(pack_valide)
    assert "Content-Security-Policy" in page and "default-src 'none'" in page
    assert "data:font/woff2;base64," in page and "renderMathInElement" in page
    assert not re.search(r'(src|href)="https?://', page), "ressource externe dans la page autonome"
    assert "fonts.googleapis" not in page and "cdnjs" not in page
    assert page.count("<script") == 3  # KaTeX, auto-render, la page


def test_mode_cdn(pack_valide):
    page = generer_html(pack_valide, autonome=False)
    assert page.count('integrity="sha384-') == 3 and "fonts.googleapis" in page
    assert "Content-Security-Policy" in page and "'unsafe-inline'" not in page.split("script-src")[1].split(";")[0]
    # < 80 000 octets : KaTeX et ses polices (~300 Ko) ne sont pas embarqués (1.4 : +14 Ko d'accessibilité).
    assert "https://cdnjs.cloudflare.com" in page.split("script-src")[1].split(";")[0] and len(page) < 80_000


def test_lien_retour(pack_valide):
    page = generer_html(pack_valide, retour=("← Partiel Prêt", "../index.html"))
    assert '<p><a href="../index.html">← Partiel Prêt</a></p>' in page
    assert "<a href" not in generer_html(pack_valide).split("<footer")[1]


@pytest.mark.parametrize("url", ["javascript:alert(1)", 'x" onclick="y', "data:text/html,hi", "//autre-site.fr"])
def test_lien_retour_dangereux_refuse(pack_valide, url):
    with pytest.raises(LienInvalide):
        generer_html(pack_valide, retour=("retour", url))


def test_pied_selon_type_source(pack_valide):
    pack_valide["meta"]["document_source"] = "Fiche 1re spé"
    pack_valide["type_source"] = "programme"
    for q in pack_valide["questions"]:
        q["source"] = "BO 2019, 1re spécialité, Second degré"
    page = generer_html(pack_valide)
    assert "d'après « Fiche 1re spé »" in page and "programme officiel" in page
    assert donnees(page)["src"] == "Programme officiel :"


def test_pied_programme_au_superieur(pack_valide):
    """Supérieur (L1 → M2) : pas de « programme officiel », libellé « Référence : »."""
    pack_valide["meta"]["document_source"] = "Maquettes de licence"
    pack_valide["type_source"] = "programme"
    for q in pack_valide["questions"]:
        q["source"] = "Maquette L2 info, UE probabilités"
    for niveau, libelle in (("L2", "Référence :"), ("M2", "Référence :"), ("Tle", "Programme officiel :"),
                            ("3e", "Programme officiel :")):
        pack_valide["niveau_scolaire"] = niveau
        page = generer_html(pack_valide)
        assert donnees(page)["src"] == libelle
        assert ("programme officiel" in page) == (libelle != "Référence :")
        assert ("documents de formation cités" in page) == (libelle == "Référence :")


def test_libelle_source_du_pack(pack_valide):
    pack_valide["meta"]["libelle_source"] = "Maquette UGA :"
    assert donnees(generer_html(pack_valide))["src"] == "Maquette UGA :"
    pack_valide["meta"]["libelle_source"] = "Maquette <b>UGA</b> :"
    with pytest.raises(PackInvalide, match="LIBELLE_HTML"):  # libellé = texte simple, contrôlé
        generer_html(pack_valide)
    d = donnees(generer_html(pack_valide, forcer=True))
    assert d["src"] == "Maquette &lt;b&gt;UGA&lt;/b&gt; :"  # échappé quand même
    pack_valide["meta"]["libelle_source"] = "  "
    assert donnees(generer_html(pack_valide))["src"] == "Cours : p."


def test_aller_retour(pack_valide):
    """Les données injectées redonnent exactement les questions du pack."""
    d = donnees(generer_html(pack_valide))
    norm = P.normaliser(pack_valide)
    assert d["levels"] == [f"Niveau {k + 1} · {n}" for k, n in enumerate(pack_valide["niveaux"])]
    assert len(d["qs"]) == len(norm["questions"])
    for q, c in zip(norm["questions"], d["qs"]):
        assert (c["l"], c["m"], c["a"], c["s"]) == (q["niveau"], q["multi"], q["reponses"], q["source"])
        assert c["q"] == nettoyer(q["enonce"])
        assert c["o"] == [nettoyer(o) for o in q["options"]]
        assert c["e"] == q["explication"]


def test_aller_retour_demo(demo):
    d = donnees(generer_html(demo))
    assert len(d["qs"]) == 40 and d["src"] == "Résumé : section"
    for q, c in zip(P.normaliser(demo)["questions"], d["qs"]):
        assert c["a"] == q["reponses"]


def test_reponses_texte_converties(pack_valide):
    q = pack_valide["questions"][0]
    bonne = q["reponses"][0]
    q["reponses"] = [q["options"][bonne]]
    assert donnees(generer_html(pack_valide))["qs"][0]["a"] == [bonne]


def test_questions_regroupees_par_niveau(pack_valide):
    pack_valide["questions"].reverse()
    niveaux = [c["l"] for c in donnees(generer_html(pack_valide))["qs"]]
    assert niveaux == sorted(niveaux)


def test_pack_invalide_refuse(pack_valide):
    pack_valide["questions"][0]["reponses"] = [8]
    with pytest.raises(PackInvalide) as e:
        generer_html(pack_valide)
    assert "REPONSE_HORS_LIMITES" in str(e.value)


def test_cle_stockage_propre_au_pack(pack_valide, copie):
    autre = copie(pack_valide)
    autre["questions"][0]["enonce"] += " (modifiée)"
    assert cle_stockage(pack_valide) != cle_stockage(autre)
    assert cle_stockage(pack_valide).startswith("partiel-pret:pack-de-test:")
    assert donnees(generer_html(pack_valide))["key"] == cle_stockage(pack_valide)


def test_pied_parametrable(pack_valide):
    assert "Fait pour Tom — usage personnel." in generer_html(pack_valide, pour="Tom")
    assert "Fait pour" not in generer_html(pack_valide, pour="")


def test_injection_script_impossible(pack_valide):
    """Un « </script> » dans une formule ne doit pas fermer le script de la page."""
    pack_valide["questions"][0]["explication"] = "Voir $a</script><script>alert(1)$ ici."
    page = generer_html(pack_valide)
    script = page[page.index("const D="):]
    assert "</script><script>alert" not in script.split("</script>")[0]
    assert donnees(page)["qs"][0]["e"] == "Voir $a&lt;/script&gt;&lt;script&gt;alert(1)$ ici."


def test_comparaison_dans_formule_echappee(pack_valide):
    pack_valide["questions"][0]["enonce"] = "Si $a<b$ et $b>c$, alors ?"
    assert donnees(generer_html(pack_valide))["qs"][0]["q"] == 'Si $a&lt;b$ et <span class="pp-nb">$b&gt;c$,</span> alors ?'


def test_resume_html_et_markdown(pack_valide):
    page = generer_html(pack_valide)
    assert '<section id="r-1">\n<h2>Partie 1</h2>\n<p>Texte avec <span class="pp-nb">$a^2+b^2$.</span></p>' in page
    assert "<li>point <b>important</b></li>" in page
    assert 'data-go="r-2"' in page


def test_libelle_source(pack_valide):
    pack_valide["type_source"] = "diapo"
    assert donnees(generer_html(pack_valide))["src"] == "Cours : diapo"


def test_meme_css_que_la_reference():
    """Le gabarit garde le CSS de la page de référence à l'identique."""
    from pathlib import Path
    from importlib import resources
    ref = (Path(__file__).resolve().parents[1] / "reference" / "revision-maths-3.html").read_text(encoding="utf-8")
    gab = resources.files("partiel_pret").joinpath("gabarit/page.html").read_text(encoding="utf-8")
    css_ref = ref[ref.index("<style>"):ref.index("</style>")]
    for ligne in css_ref.splitlines():
        assert ligne in gab


def test_tableaux_accessibles():
    """Tableau HTML brut (résumé, énoncé, explication) : dans un conteneur qui défile, sinon coupé à 320 px (1.4.10)."""
    from partiel_pret.generer import tableaux_accessibles
    t = "<table><tr><td>1</td></tr></table>"
    assert tableaux_accessibles(f"<p>a</p>{t}") == f'<p>a</p><div class="scroll">{t}</div>'
    assert tableaux_accessibles(f'<div class="scroll">{t}</div>') == f'<div class="scroll">{t}</div>'
    imbrique = "<table><tr><td><table><tr><td>x</td></tr></table></td></tr></table>"
    assert tableaux_accessibles(imbrique) == f'<div class="scroll">{imbrique}</div>'
    assert tableaux_accessibles("<table><tr><td>1") == '<div class="scroll"><table><tr><td>1</div>'
    assert tableaux_accessibles("<p>sans tableau</p>") == "<p>sans tableau</p>"
    assert tableaux_accessibles("<table><tr><th></th><th>A</th></tr></table>") == \
        '<div class="scroll"><table><tr><td></td><th>A</th></tr></table></div>'  # coin vide : pas de <th> sans nom


def test_tableau_du_resume_et_des_questions_defilant(pack_valide):
    pack_valide["resume"]["sections"][0]["contenu"] = "<table><tr><th>x</th><td>1</td></tr></table>"
    pack_valide["resume"]["sections"][0].pop("format", None)
    pack_valide["questions"][0]["explication"] = "Voir <table><tr><td>2</td></tr></table>"
    page = generer_html(pack_valide)
    assert '<div class="scroll"><table><tr><th>x</th>' in page
    assert donnees(page)["qs"][0]["e"] == 'Voir <div class="scroll"><table><tr><td>2</td></tr></table></div>'
