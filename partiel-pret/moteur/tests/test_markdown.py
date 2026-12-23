import pytest

from partiel_pret.markdown import en_ligne, vers_html
from partiel_pret.surete import analyser, nettoyer
from partiel_pret.texte import ponctuation_collee


def test_formules_protegees():
    assert en_ligne("**gras** et $a_*b*_c$") == "<b>gras</b> et $a_*b*_c$"


def test_html_brut_echappe():
    assert "<script>" not in vers_html("<script>alert(1)</script>")


def test_comparaison_dans_formule():
    assert vers_html("$a<b$") == "<p>$a&lt;b$</p>"


def test_listes_titres_tableau_citation():
    h = vers_html("### Titre\n\n- un\n- deux\n\n1. a\n2. b\n\n| x | y |\n|---|---|\n| 1 | 2 |\n\n> à retenir")
    assert "<h3>Titre</h3>" in h
    assert "<ul><li>un</li><li>deux</li></ul>" in h
    assert "<ol><li>a</li><li>b</li></ol>" in h
    assert "<th>x</th>" in h and "<td>2</td>" in h
    assert '<p class="lead">à retenir</p>' in h


def test_code_et_italique():
    assert en_ligne("`lm(y ~ x)` et *ici*") == "<code>lm(y ~ x)</code> et <i>ici</i>"


def test_paragraphes():
    assert vers_html("ligne 1\nsuite\n\nligne 2") == "<p>ligne 1 suite</p>\n<p>ligne 2</p>"


# ------------------------------------------------ ponctuation collée à la formule (mobile, 1.3.1)

@pytest.mark.parametrize("entree,attendu", [
    ("Que vaut $x$ ?", 'Que vaut <span class="pp-nb">$x$\u202f?</span>'),
    ("$x$\u00a0? oui", '<span class="pp-nb">$x$\u00a0?</span> oui'),
    ("$x$ !", '<span class="pp-nb">$x$\u202f!</span>'),
    ("$a$ ; $b$", '<span class="pp-nb">$a$\u202f;</span> $b$'),
    ("On a $f$ : vrai", 'On a <span class="pp-nb">$f$\u00a0:</span> vrai'),
    ("$a$, $b$.", '<span class="pp-nb">$a$,</span> <span class="pp-nb">$b$.</span>'),
    ("($x$).", '<span class="pp-nb pp-ouv">($x$).</span>'),
    ("« $x$ » oublie", '<span class="pp-nb pp-ouv">«\u00a0$x$\u00a0»</span> oublie'),
    ("voir « $x$", 'voir <span class="pp-nb pp-ouv">«\u00a0$x$</span>'),
    ("$a$)($b$)", '<span class="pp-nb">$a$)</span><span class="pp-nb pp-ouv">($b$)</span>'),
    ("$a<b$ ?", '<span class="pp-nb">$a&lt;b$\u202f?</span>'),
])
def test_ponctuation_collee_a_la_formule(entree, attendu):
    assert nettoyer(entree) == attendu
    assert en_ligne(entree) == attendu


@pytest.mark.parametrize("entree", ["$x$ ici", "$x$", "$$x^2$$", "texte ?", "$x$  ?", "$x$</b> ?"])
def test_ponctuation_rien_a_coller(entree):
    assert "pp-nb" not in nettoyer(entree) and "pp-nb" not in en_ligne(entree)


def test_formule_centree_jamais_enveloppee():
    assert nettoyer("$$x^2$$.") == "$$x^2$$."


def test_ponctuation_formule_intacte_et_texte_brut():
    """La formule n'est jamais modifiée ; le texte brut (titre, index) garde l'espace d'origine."""
    assert analyser("Vaut-il $\\frac{a}{b}$ ?").texte == "Vaut-il $\\frac{a}{b}$ ?"
    assert analyser("a « $x$ » b").texte == "a « $x$ » b"
    assert "$\\frac{a}{b}$" in nettoyer("Vaut-il $\\frac{a}{b}$ ?")
    assert ponctuation_collee(" ?x") == ("\u202f?", 2) and ponctuation_collee("x ?") == ("", 0)


def test_ponctuation_css_dans_le_gabarit():
    from importlib import resources
    gabarit = resources.files("partiel_pret").joinpath("gabarit/page.html").read_text(encoding="utf-8")
    # Chromium coupe après un bloc KaTeX (inline-block) selon le style de son parent : le dernier bloc devient
    # « inline » pour que la ponctuation reste collée ; les coupures entre les autres blocs restent permises.
    assert (".pp-nb{white-space:nowrap}.pp-nb .katex{white-space:normal}"
            ".pp-nb .katex-html>.base:last-child{display:inline}.pp-ouv .katex-html>.base:first-child{display:inline}") in gabarit


def test_tableau_coin_vide_sans_entete_vide():
    """Coin vide d'un tableau à double entrée : <td>, jamais un <th> sans nom (WCAG 1.3.1, axe empty-table-header)."""
    h = vers_html("|   | A | B |\n|---|---|---|\n| x | 1 | 2 |")
    assert "<thead><tr><td></td><th>A</th><th>B</th></tr></thead>" in h
    assert "<th></th>" not in h
