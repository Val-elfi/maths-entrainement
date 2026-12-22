"""Chaque réponse chiffrée du pack de démo est recalculée ici (Python pur)."""

from fractions import Fraction as F
from math import sqrt

import pytest

from partiel_pret.pack import indice_reponse


def moy(v):
    return sum(v) / len(v)


def cov(x, y):
    mx, my = moy(x), moy(y)
    return sum((a - mx) * (b - my) for a, b in zip(x, y)) / len(x)


X, Y = [F(v) for v in (1, 2, 3, 4, 5)], [F(v) for v in (2, 4, 5, 4, 5)]
B = cov(X, Y) / cov(X, X)
A = moy(Y) - B * moy(X)
SCT = sum((y - moy(Y)) ** 2 for y in Y)
SCR = sum((y - (A + B * x)) ** 2 for x, y in zip(X, Y))


def bonne(demo, debut):
    """Texte de la bonne réponse de la question dont l'énoncé commence par `debut`."""
    qs = [q for q in demo["questions"] if q["enonce"].startswith(debut)]
    assert len(qs) == 1, debut
    return [qs[0]["options"][indice_reponse(qs[0], r)] for r in qs[0]["reponses"]]


def nombre(texte):
    return F(texte.strip("$ %").replace("{,}", ".").replace(",", "."))


def test_fil_rouge_du_resume():
    x, y = [F(v) for v in (1, 2, 3, 4)], [F(v) for v in (1, 3, 2, 4)]
    assert (moy(x), moy(y), cov(x, x), cov(x, y)) == (F(5, 2), F(5, 2), F(5, 4), 1)
    b = cov(x, y) / cov(x, x)
    assert b == F(4, 5) and moy(y) - b * moy(x) == F(1, 2)
    r = cov(x, y) / sqrt(cov(x, x) * cov(y, y))
    assert r == pytest.approx(0.8) and r ** 2 == pytest.approx(0.64)


def test_regression_niveau4(demo):
    assert (moy(X), moy(Y), cov(X, X), cov(X, Y)) == (3, 4, 2, F(6, 5))
    assert nombre(bonne(demo, "Avec les données $x=(1,2,3,4,5)$ et $y=(2,4,5,4,5)$, que vaut la pente")[0]) == B == F(3, 5)
    assert nombre(bonne(demo, "Avec les données $x=(1,2,3,4,5)$ et $y=(2,4,5,4,5)$, que vaut l'ordonnée")[0]) == A == F(11, 5)
    assert nombre(bonne(demo, "Avec les données $x=(1,2,3,4,5)$ et $y=(2,4,5,4,5)$, quelle valeur")[0]) == A + 6 * B
    assert nombre(bonne(demo, "Avec les données $x=(1,2,3,4,5)$ et $y=(2,4,5,4,5)$, que vaut le résidu")[0]) == 4 - (A + 2 * B)
    r2 = 1 - SCR / SCT
    assert (SCT, SCR, r2) == (6, F(12, 5), F(3, 5))
    assert nombre(bonne(demo, "Avec les données $x=(1,2,3,4,5)$ et $y=(2,4,5,4,5)$, que vaut $R^2$")[0]) == r2
    r = float(cov(X, Y)) / sqrt(cov(X, X) * cov(Y, Y))
    assert r == pytest.approx(0.7746, abs=1e-4) and r ** 2 == pytest.approx(0.6)


def test_correlation_negative(demo):
    assert nombre(bonne(demo, r"$\operatorname{cov}(x,y)=-4$")[0]) == -4 / (2 * 4)


def test_acp_inertie_et_kaiser(demo):
    lam = [2.1, 1.4, 0.8, 0.5, 0.2]
    assert sum(lam) == pytest.approx(5)  # ACP normée : somme = p
    assert nombre(bonne(demo, "ACP normée sur 5 variables")[0]) == pytest.approx(100 * (lam[0] + lam[1]) / 5)
    assert int(bonne(demo, "Avec les mêmes valeurs propres")[0]) == sum(l > 1 for l in lam)


def test_valeurs_propres_2x2(demo):
    """Matrice [[1, r], [r, 1]] : valeurs propres 1 ± r (polynôme caractéristique)."""
    for r in (0.6, 0.8):
        tr, det = 2, 1 - r * r
        disc = sqrt(tr * tr - 4 * det)
        assert sorted([(tr + disc) / 2, (tr - disc) / 2]) == pytest.approx([1 - r, 1 + r])
    assert bonne(demo, "Deux variables centrées-réduites") == [r"$1{,}8$ et $0{,}2$"]


def test_y_egal_x_carre(demo):
    x = [F(v) for v in (-2, -1, 0, 1, 2)]
    assert cov(x, [v * v for v in x]) == 0
    assert set(bonne(demo, "On prend $x=(-2,-1,0,1,2)$")) == {"$r=0$", "$y$ est entièrement déterminé par $x$"}
