"""Extraction page par page sur un PDF fabriqué à la main (aucune dépendance en plus)."""

import json

import pytest

from partiel_pret.extraction import ExtractionImpossible, extraire


def fabriquer_pdf(textes: list[str]) -> bytes:
    """PDF minimal valide : une page par texte (police Helvetica standard)."""
    objets = ["<< /Type /Catalog /Pages 2 0 R >>", None, "<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>"]
    kids = []
    for t in textes:
        flux = f"BT /F1 12 Tf 72 720 Td ({t}) Tj ET".encode("latin-1")
        objets.append(f"<< /Length {len(flux)} >>\nstream\n{flux.decode('latin-1')}\nendstream")
        contenu = len(objets)
        objets.append(f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] "
                      f"/Resources << /Font << /F1 3 0 R >> >> /Contents {contenu} 0 R >>")
        kids.append(f"{len(objets)} 0 R")
    objets[1] = f"<< /Type /Pages /Kids [{' '.join(kids)}] /Count {len(kids)} >>"
    sortie = b"%PDF-1.4\n"
    positions = []
    for i, o in enumerate(objets, start=1):
        positions.append(len(sortie))
        sortie += f"{i} 0 obj\n{o}\nendobj\n".encode("latin-1")
    xref = len(sortie)
    sortie += f"xref\n0 {len(objets) + 1}\n0000000000 65535 f \n".encode()
    sortie += b"".join(f"{p:010d} 00000 n \n".encode() for p in positions)
    sortie += f"trailer\n<< /Size {len(objets) + 1} /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF\n".encode()
    return sortie


def test_extraction_page_par_page(tmp_path):
    pdf = tmp_path / "cours.pdf"
    pdf.write_bytes(fabriquer_pdf(["La droite des moindres carres", "Analyse en composantes principales", ""]))
    r = extraire(pdf)
    assert r["nb_pages"] == 3 and r["source"] == "cours.pdf"
    assert [p["page"] for p in r["pages"]] == [1, 2, 3]
    assert "moindres carres" in r["pages"][0]["texte"]
    assert "composantes" in r["pages"][1]["texte"]
    assert r["pages_sans_texte"] == [3]
    json.dumps(r)  # sérialisable


def test_pdf_illisible(tmp_path):
    faux = tmp_path / "faux.pdf"
    faux.write_bytes(b"pas un pdf")
    with pytest.raises(ExtractionImpossible):
        extraire(faux)
