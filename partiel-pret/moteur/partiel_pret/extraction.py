"""Texte d'un PDF, page par page, pour que chaque question puisse citer sa page."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

from pypdf import PdfReader
from pypdf.errors import PdfReadError

SEUIL_PAGE_VIDE = 20  # en dessous, la page est sans doute une image (scan) : il faudrait un OCR


class ExtractionImpossible(Exception):
    pass


def _nettoyer(texte: str) -> str:
    texte = texte.replace("\x00", "")
    texte = re.sub(r"[ \t]+\n", "\n", texte)
    texte = re.sub(r"\n{3,}", "\n\n", texte)
    return texte.strip()


def extraire(chemin_pdf: str | Path) -> dict[str, Any]:
    """Renvoie {source, nb_pages, pages: [{page, texte}], pages_sans_texte}. Les pages sont numérotées dès 1."""
    chemin = Path(chemin_pdf)
    try:
        lecteur = PdfReader(str(chemin))
        if lecteur.is_encrypted:
            try:
                lecteur.decrypt("")
            except Exception as e:  # pragma: no cover - dépend du chiffrement
                raise ExtractionImpossible(f"{chemin.name} est protégé par mot de passe.") from e
        pages = [{"page": i + 1, "texte": _nettoyer(p.extract_text() or "")} for i, p in enumerate(lecteur.pages)]
    except (OSError, PdfReadError) as e:
        raise ExtractionImpossible(f"Impossible de lire {chemin.name} : {e}") from e
    vides = [p["page"] for p in pages if len(p["texte"]) < SEUIL_PAGE_VIDE]
    return {"source": chemin.name, "nb_pages": len(pages), "pages": pages, "pages_sans_texte": vides}


def ecrire(resultat: dict[str, Any], sortie: str | Path) -> Path:
    sortie = Path(sortie)
    sortie.parent.mkdir(parents=True, exist_ok=True)
    sortie.write_text(json.dumps(resultat, ensure_ascii=False, indent=1), encoding="utf-8")
    return sortie


def nb_pages_texte(chemin_texte: str | Path) -> int:
    """Nombre de pages d'un texte.json (pour vérifier les sources des questions)."""
    donnees = json.loads(Path(chemin_texte).read_text(encoding="utf-8"))
    return int(donnees["nb_pages"])
