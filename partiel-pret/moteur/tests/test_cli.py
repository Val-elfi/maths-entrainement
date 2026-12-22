import json

from partiel_pret.cli import main
from test_extraction import fabriquer_pdf


def ecrire(tmp_path, pack, nom="pack.json"):
    f = tmp_path / nom
    f.write_text(json.dumps(pack, ensure_ascii=False), encoding="utf-8")
    return f


def test_valider_ok(tmp_path, pack_valide, capsys):
    assert main(["valider", str(ecrire(tmp_path, pack_valide))]) == 0
    assert "OK" in capsys.readouterr().out


def test_valider_bloque(tmp_path, pack_valide, capsys):
    pack_valide["questions"][3]["explication"] = ""
    assert main(["valider", str(ecrire(tmp_path, pack_valide))]) == 1
    assert "EXPLICATION_VIDE" in capsys.readouterr().out


def test_generer_puis_refus(tmp_path, pack_valide):
    sortie = tmp_path / "page.html"
    assert main(["generer", str(ecrire(tmp_path, pack_valide)), "-o", str(sortie), "--pour", "Inès"]) == 0
    assert "Fait pour Inès" in sortie.read_text(encoding="utf-8")
    pack_valide["questions"][0]["reponses"] = [0, 1]
    autre = tmp_path / "autre.html"
    assert main(["generer", str(ecrire(tmp_path, pack_valide, "faux.json")), "-o", str(autre)]) == 1
    assert not autre.exists()


def test_strict(tmp_path, pack_valide):
    pack_valide["meta"]["date"] = "bientôt"
    f = ecrire(tmp_path, pack_valide)
    assert main(["valider", str(f)]) == 0
    assert main(["valider", str(f), "--strict"]) == 1


def test_extraire_puis_verifier_pages(tmp_path, pack_valide):
    pdf = tmp_path / "cours.pdf"
    pdf.write_bytes(fabriquer_pdf(["page un", "page deux"]))
    texte = tmp_path / "texte.json"
    assert main(["extraire", str(pdf), "-o", str(texte)]) == 0
    assert json.loads(texte.read_text(encoding="utf-8"))["nb_pages"] == 2
    # les sources vont jusqu'à la page 5 : hors d'un cours de 2 pages
    assert main(["valider", str(ecrire(tmp_path, pack_valide)), "--texte", str(texte)]) == 1


def test_json_illisible(tmp_path):
    f = tmp_path / "casse.json"
    f.write_text("{ pas du json", encoding="utf-8")
    assert main(["valider", str(f)]) == 2


def test_generer_options_cdn_et_retour(tmp_path, pack_valide):
    sortie = tmp_path / "page.html"
    f = str(ecrire(tmp_path, pack_valide))
    assert main(["generer", f, "-o", str(sortie), "--cdn", "--retour-url", "https://exemple.fr"]) == 0
    page = sortie.read_text(encoding="utf-8")
    assert "cdnjs" in page and '<a href="https://exemple.fr">← Partiel Prêt</a>' in page
    assert main(["generer", f, "-o", str(sortie), "--retour-url", "javascript:x"]) == 1


def test_strict_rend_chaque_formule_avec_katex(tmp_path, pack_valide, capsys):
    """--strict : KaTeX (node) rend chaque formule ; sans --strict, seul le contrôle syntaxique."""
    import pytest
    from partiel_pret import latex
    if not latex.node_disponible():
        pytest.skip("node absent")
    pack_valide["questions"][0]["enonce"] = "Que vaut $x^2^3$ ?"
    f = ecrire(tmp_path, pack_valide)
    assert main(["valider", str(f)]) == 0
    capsys.readouterr()
    assert main(["valider", str(f), "--strict"]) == 1
    assert "LATEX_KATEX" in capsys.readouterr().out


def test_generer_refuse_le_html_dangereux(tmp_path, pack_valide, capsys):
    pack_valide["niveaux"][0] = "<img src=x onerror=alert(1)>"
    sortie = tmp_path / "page.html"
    assert main(["generer", str(ecrire(tmp_path, pack_valide)), "-o", str(sortie)]) == 1
    assert "LIBELLE_HTML" in capsys.readouterr().out and not sortie.exists()
