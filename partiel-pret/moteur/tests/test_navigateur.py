"""Bout en bout dans Chromium (outils/verifier_page.mjs) sur un mini-pack fait pour le défaut du 22/12 :
options réduites à une formule avec indice ($x_1$), qui devenaient focalisables au clavier après la réponse
avec un contour de 1 px. Le mini-pack a aussi des ☘ à plusieurs réponses (points partiels). ~15 s ;
sauté si node ou Playwright/Chromium manquent."""

import shutil
import subprocess
from pathlib import Path

import pytest

from partiel_pret.generer import generer_html

MOTEUR = Path(__file__).resolve().parents[1]
NODE = shutil.which("node")


def _chromium_disponible() -> bool:
    if not NODE:
        return False
    code = "const {chromium}=require('playwright');chromium.launch().then(b=>b.close()).then(()=>process.exit(0),()=>process.exit(1))"
    try:
        return subprocess.run([NODE, "-e", code], cwd=MOTEUR / "outils", capture_output=True, timeout=60).returncode == 0
    except (OSError, subprocess.TimeoutExpired):
        return False


def mini_pack() -> dict:
    qs = [{"niveau": 0, "multi": False, "enonce": f"Quelle coordonnée porte le numéro {i} ?",
           "options": ["$x_1$", "$x_2$", "$y_1$", "$y_2$"], "reponses": [i % 4],
           "explication": "Lecture directe.", "source": "1"} for i in range(6)]
    qs.append({"niveau": 0, "multi": True, "enonce": "Lesquelles ont l'indice 1 ?",
               "options": ["$x_1$", "$x_2$", "$y_1$", "$y_2$"], "reponses": ["$x_1$", "$y_1$"],
               "explication": "$x_1$ et $y_1$ portent l'indice 1.", "source": "1"})
    # 1.6 : une figure dans une question et une dans le résumé (présence, nom, 390 px, contrastes, impression).
    qs[0]["figure"] = {"type": "repere", "alt": "Droite passant par A(1 ; 2).", "x": [-1, 3], "y": [-1, 4],
                       "courbes": [{"expression": "2x", "nom": "D"}], "points": [{"x": 1, "y": 2, "nom": "A"}]}
    fig = {"type": "droite_graduee", "alt": "Droite graduée de 0 à 1, pas 1/4.", "min": 0, "max": 1, "pas": "1/4"}
    return {"format": "partiel-pret/pack@1", "titre": "Mini focus", "matiere": "Maths", "niveau_etudes": "L1",
            "resume": {"sections": [{"titre": "Partie", "contenu": "<p>Coordonnées $x_1$, $y_1$.</p>\n<p>[[figure:1]]</p>",
                                     "figures": [fig]}]},
            "niveaux": ["Seul"], "questions": qs, "meta": {"date": "2026-12-22", "version": "1"}}


@pytest.mark.skipif(not _chromium_disponible(), reason="node + Playwright/Chromium absents")
def test_mini_pack_formules_indices_focus_visible(tmp_path):
    page = tmp_path / "mini.html"
    page.write_text(generer_html(mini_pack()), encoding="utf-8")
    r = subprocess.run([NODE, "outils/verifier_page.mjs", str(page), str(tmp_path / "captures"), "hors-ligne"],
                       cwd=MOTEUR, capture_output=True, text=True, timeout=300)
    assert r.returncode == 0, r.stdout[-3000:] + r.stderr[-2000:]
    assert "OK   focus clavier visible sur 8 éléments successifs" in r.stdout
    assert "OK   vue qcm : focus visible" in r.stdout
    assert "OK   ☘ points partiels : 1 bonne case sur 2 → 0,5 point (verdict)" in r.stdout
    assert "OK   figures du résumé : 1/1, role=img" in r.stdout
    assert "OK   figures des questions (1) : sous l’énoncé" in r.stdout
    assert "OK   impression : figures (vectorielles) du résumé (1) et des questions (1) imprimées" in r.stdout
