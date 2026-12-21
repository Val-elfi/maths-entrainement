"""Fixtures communes : un petit pack valide qu'on abîme exprès dans chaque test."""

import copy
import json
from pathlib import Path

import pytest

MOTEUR = Path(__file__).resolve().parents[1]
DEMO = MOTEUR / "exemples" / "demo-pack.json"


def _question(niveau: int, i: int) -> dict:
    return {
        "niveau": niveau,
        "multi": False,
        "enonce": f"Question {niveau}-{i} : que vaut $x_{{{i}}}$ ?",
        "options": [f"valeur numéro {k}{i}" for k in "ABCD"],
        "reponses": [i % 4],
        "explication": "Parce que c'est écrit dans le cours.",
        "source": str(i + 1),
    }


@pytest.fixture
def pack_valide() -> dict:
    return {
        "format": "partiel-pret/pack@1",
        "titre": "Pack de test",
        "matiere": "Maths",
        "niveau_etudes": "L1",
        "resume": {"sections": [
            {"titre": "Partie 1", "contenu": "<p>Texte avec $a^2+b^2$.</p>"},
            {"titre": "Partie 2", "format": "markdown", "contenu": "- point **important**\n- formule $\\frac{1}{2}$"},
        ]},
        "niveaux": ["Limpide", "Propriétés", "Formules", "Calculs et pièges"],
        "questions": [_question(n, i) for n in range(4) for i in range(5)],
        "meta": {"date": "2026-12-21", "version": "1", "client": "Léa", "nb_pages": 20},
    }


@pytest.fixture
def demo() -> dict:
    return json.loads(DEMO.read_text(encoding="utf-8"))


@pytest.fixture
def copie():
    return copy.deepcopy
