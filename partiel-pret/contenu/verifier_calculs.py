#!/usr/bin/env python3
"""Vérification du dossier contenu/ (agent CONTENU VIDÉO).

Relancer :  python3 contenu/verifier_calculs.py      (depuis partiel-pret/, ou de n'importe où)
Sortie 0 si tout est bon, 1 sinon. Bibliothèque standard seulement (fractions, math, statistics, random, json, re).

Ce que le script vérifie :
  1. les chiffres des packs cités par les scripts (nombre de questions, de fiches, de ☘, total de la page des packs),
     relus dans packs/*/pack.json et moteur/exemples/demo-pack.json ;
  2. chaque question de pack citée par un script (identifiant + bonne réponse attendue) ;
  3. chaque calcul des 24 scripts, refait (fractions exactes quand c'est possible) ;
  4. le cap du 21/12 : aucune trace de vente (prix, achat, paiement, « commente COURS »…) dans contenu/ ;
  5. chaque script cite un pack ; le calendrier publie les 24 scripts ; total de minutes et dates/jours cohérents.
"""
import json
import math
import random
import re
import sys
from datetime import date, timedelta
from fractions import Fraction as F
from pathlib import Path
from statistics import NormalDist, mean

ICI = Path(__file__).resolve().parent            # .../partiel-pret/contenu
RACINE = ICI.parent                              # .../partiel-pret
ECHECS = []


def ok(cond, label):
    if not cond:
        ECHECS.append(label)
    print(("  ok   " if cond else "  ÉCHEC ") + label)


def proche(a, b, tol=1e-9):
    return abs(a - b) <= tol


# ---------------------------------------------------------------- 1. packs
# Les chiffres ne sont PAS écrits ici : on les lit dans les pack.json, puis on vérifie que chaque nombre écrit dans
# contenu/ (« Nom du pack » (gratuit, N questions, F fiches)) est le bon. Si un pack change, ce bloc le signale.
NOMS = {  # nom affiché dans les scripts -> dossier
    "6e — Fractions et nombres décimaux": "sixieme-fractions-decimaux",
    "Brevet 2027 — Automatismes": "brevet-automatismes",
    "Seconde — automatismes et fonctions": "seconde-automatismes-fonctions",
    "Automatismes de Première": "premiere-automatismes",
    "Bac spé maths Tle": "terminale-spe",
    "Algèbre linéaire pour l'info": "algebre-lineaire-info",
    "Probas-stats pour l'info": "probas-stats-info",
    "1re sans spé — automatismes et modèles": "premiere-sans-spe-automatismes",
    "Régression linéaire et ACP — bases": "demo",
}
DEMO = RACINE / "moteur" / "exemples" / "demo-pack.json"


def charger(nom):
    p = DEMO if nom == "demo" else RACINE / "packs" / nom / "pack.json"
    return json.loads(p.read_text(encoding="utf-8"))


print("1. Chiffres des packs (lus dans les fichiers) et chiffres écrits dans contenu/")
CHIFFRES = {}
for nom in NOMS.values():
    d = charger(nom)
    CHIFFRES[nom] = (len(d["questions"]), len(d["resume"]["sections"]), sum(1 for x in d["questions"] if x.get("multi")))
    print(f"       {nom} : {CHIFFRES[nom][0]} questions, {CHIFFRES[nom][1]} fiches, {CHIFFRES[nom][2]} ☘")
DOSSIERS = sorted(d.parent.name for d in (RACINE / "packs").glob("*/pack.json"))
ok(set(DOSSIERS) == set(NOMS.values()) - {"demo"}, f"packs présents {DOSSIERS} : tous connus de NOMS")
NB = len(DOSSIERS)
total = sum(v[0] for k, v in CHIFFRES.items() if k != "demo")
index = (RACINE / "packs" / "index.html").read_text(encoding="utf-8")
ok(f"{NB} packs, {total} questions" in index, f"packs/index.html annonce « {NB} packs, {total} questions »")
textes = {p: p.read_text(encoding="utf-8") for p in sorted(ICI.rglob("*.md"))}
for p, t in textes.items():
    for m in re.finditer(r"(\d+) packs, (\d+) questions", t):
        ok((int(m.group(1)), int(m.group(2))) == (NB, total), f"{p.name} : « {m.group(0)} » (attendu {NB} packs, {total} questions)")
    for affiche, nom in NOMS.items():
        for m in re.finditer("« " + re.escape(affiche) + r"(?: \([^)]*\))? » \((?:gratuite?, )?([^)]*)\)", t):
            inside = m.group(1)
            nq = re.search(r"(\d+) questions", inside)
            nf = re.search(r"(\d+) fiches", inside)
            if nq:
                ok(int(nq.group(1)) == CHIFFRES[nom][0], f"{p.name} : {affiche} : {nq.group(0)} (fichier : {CHIFFRES[nom][0]})")
            if nf:
                ok(int(nf.group(1)) == CHIFFRES[nom][1], f"{p.name} : {affiche} : {nf.group(0)} (fichier : {CHIFFRES[nom][1]})")
nq6 = CHIFFRES["sixieme-fractions-decimaux"][0]
r6 = (RACINE / "packs" / "sixieme-fractions-decimaux" / "RESUME.md").read_text(encoding="utf-8")
mut = re.findall(r"mutation (\d+)/(\d+)", r6)[0]
s08 = (ICI / "scripts" / "08-coulisses-controle-qualite.md").read_text(encoding="utf-8")
ok(f"{nq6}/{nq6} questions recalculées" in r6 and f"{nq6}/{nq6}" in s08, f"08 : « {nq6}/{nq6} » (RESUME du pack 6e)")
ok(f"{mut[0]}/{mut[1]}" in s08, f"08 : mutation « {mut[0]}/{mut[1]} » (RESUME du pack 6e)")
ok("10 mineurs corrigés" in r6 and "Dix petites corrections" in s08, "08 : 10 corrections de la relecture tierce")
for nom in NOMS.values():
    if nom == "demo":
        continue
    html = next((RACINE / "packs" / nom).glob("*.html")).read_text(encoding="utf-8")
    ok("Revoir mes erreurs" in html and "revoir aujourd" in html,
       f"{nom} : modes « Revoir mes erreurs » et « À revoir aujourd'hui » présents")
demo = charger("demo")
ok(CHIFFRES["demo"] == (40, 4, 5), "démo : 40 questions, 4 fiches, 5 ☘ (script 07)")

# ---------------------------------------------------------------- 2. questions citées
print("2. Questions de packs citées par les scripts")
CITEES = {
    "sixieme-fractions-decimaux": {"f0-01": "3}{8}", "f0-03": "1}{2}", "m1-03": "3}{4}", "f2-03": "5}{6}", "f2-07": "5}{6}",
                                   "d0-04": "3,8", "d1-03": "2,38 < 2,4 < 2,5", "d2-05": "0,8", "p3-01": "0,75"},
    "brevet-automatismes": {"g0-02": "opposé à l'angle droit", "g2-02": "12", "r1-03": "pommes",
                            "s1-01": "3}{8}", "s0-02": "1}{6}"},
    "seconde-automatismes-fonctions": {"r2-03": "$-5$ et $5$", "e1-02": "[3 ; 5]", "e3-01": "|T - 25| \\leq 1{,}5",
                                       "f0-01": "17", "f0-02": "9 est l'image de 4", "f1-02": "$2$", "v1-03": "4"},
    "premiere-automatismes": {"r2-02": "y = 2x - 1", "r3-03": "4,9", "u0-01": "13", "u0-02": "40", "f1-01": "3"},
    "terminale-spe": {"su0-01": "0", "su0-02": "infty"},
    "algebre-lineaire-info": {"k0-01": "0{,}7 & 0{,}3", "k1-01": "5}{6}", "k2-01": "0,14", "q3-01": "(2, 2, 2)",
                              "q2-01": "3}{2}", "p3-03": "$2$ et $3$"},
    "probas-stats-info": {"v0-01": "0,7", "t0-02": "12 ms", "v1-04": "12", "v3-03": "11", "s1-03": "−1",
                          "h2-03": "6", "h3-01": "2"},
}
for nom, ids in CITEES.items():
    qs = {x["id"]: x for x in charger(nom)["questions"]}
    for qid, attendu in ids.items():
        rep = " | ".join(qs[qid]["reponses"]) if qid in qs else ""
        ok(qid in qs and attendu in rep, f"{nom} {qid} : réponse contient « {attendu} »")
# démo : questions sans identifiant, retrouvées par l'énoncé
dq = demo["questions"]
def demo_rep(motif):
    q = next(x for x in dq if motif in x["enonce"])
    return [q["options"][i] for i in q["reponses"]]
ok(demo_rep("que vaut la pente $b$ ?") == ["$0{,}6$"], "démo : pente 0,6 pour x = 1…5, y = 2,4,5,4,5")
ok(demo_rep("que vaut $R^2$") == ["$0{,}6$"], "démo : R² = 0,6")
ok("$r=0$" in demo_rep("$y=x^2$"), "démo : x = −2…2, y = x² → r = 0")
ok(demo_rep("corrélation $r=0{,}8$") == ["$1{,}8$ et $0{,}2$"], "démo : r = 0,8 → valeurs propres 1,8 et 0,2")

# ---------------------------------------------------------------- 3. calculs des scripts
print("3. Calculs des scripts")


def pearson(x, y):
    mx, my = mean(x), mean(y)
    sxy = sum((a - mx) * (b - my) for a, b in zip(x, y))
    sxx = sum((a - mx) ** 2 for a in x)
    syy = sum((b - my) ** 2 for b in y)
    return sxy, sxx, syy, sxy / math.sqrt(sxx * syy)

# 01 Pearson
sxy, sxx, syy, r = pearson([1, 2, 3, 4, 5], [2, 4, 5, 4, 5])
ok((sxy, sxx, syy) == (6, 10, 6) and proche(r, 6 / math.sqrt(60)) and round(r, 2) == 0.77, "01 : Σ = 6, 10, 6 ; r = 6/√60 ≈ 0,77")
ok(pearson([-2, -1, 0, 1, 2], [4, 1, 0, 1, 4])[0] == 0, "01 : r(x, x²) = 0 sur −2…2")
# 02 ACP : valeurs propres de [[1, r], [r, 1]] = 1 ± r ; part 90 %
def vp2(a, b, c, d):
    tr, det = a + d, a * d - b * c
    disc = math.sqrt(tr * tr / 4 - det)
    return tr / 2 + disc, tr / 2 - disc
l1, l2 = vp2(1, 0.8, 0.8, 1)
ok(proche(l1, 1.8) and proche(l2, 0.2) and proche(l1 / (l1 + l2), 0.9), "02 : λ = 1,8 et 0,2 ; 1,8/2 = 90 %")
ok(all(proche(1 * 1 + 0.8 * 1, 1.8 * c) for c in (1, 1)) and proche(1 * 1 + 0.8 * -1, 0.2 * 1), "02 : (1, 1) et (1, −1) vecteurs propres (A·(1,1) = 1,8·(1,1) ; A·(1,−1) = 0,2·(1,−1))")
ok(vp2(4, 1, 2, 3) == (5.0, 2.0), "algèbre linéaire p1-01/p3-03 : trace et déterminant → valeurs propres")
# 03 descente de gradient
x, suite = F(3), []
for _ in range(3):
    x = x - F(1, 10) * 2 * x
    suite.append(x)
ok(suite == [F(12, 5), F(48, 25), F(192, 125)], "03 : 3 → 2,4 → 1,92 → 1,536 (facteur 0,8)")
ok(all(F(3) * F(4, 5) ** n == v for n, v in zip((1, 2, 3), suite)), "03 : xₙ = 3 × 0,8ⁿ (lien Tle su0-01)")
ok(1 - 2 * 1 == -1 and abs(1 - 2 * 1.5) > 1, "03 : η = 1 → ×(−1) ; η = 1,5 → |1 − 2η| > 1")
# 04 sigmoïde
sig = lambda z: 1 / (1 + math.exp(-z))
ok(sig(0) == 0.5 and round(sig(2), 4) == 0.8808, "04 : σ(0) = 0,5 ; σ(2) = 0,8808")
ok(-4 + 2 * 2 == 0 and -4 + 2 * 3 == 2 and round(sig(2), 2) == 0.88, "04 : β₀ = −4, β₁ = 2 → x = 2 : p = 0,5 ; x = 3 : p ≈ 0,88")
ok(max(sig(z / 100) * (1 - sig(z / 100)) for z in range(-500, 501)) == 0.25, "04 : max de σ' = 0,25 en 0")
# 05 khi-deux
O = [[30, 20], [10, 40]]
N = sum(map(sum, O))
L = [sum(l) for l in O]
C = [sum(c) for c in zip(*O)]
E = [[F(L[i] * C[j], N) for j in range(2)] for i in range(2)]
chi2 = sum((O[i][j] - E[i][j]) ** 2 / E[i][j] for i in range(2) for j in range(2))
ok(E == [[20, 30], [20, 30]] and chi2 == F(50, 3), "05 : E = [20, 30] / [20, 30] ; χ² = 50/3 ≈ 16,67")
q95 = NormalDist().inv_cdf(0.975) ** 2
pval = math.erfc(math.sqrt(float(chi2) / 2))
ok(round(q95, 3) == 3.841 and 4.4e-5 < pval < 4.6e-5, "05 : seuil χ²(1) à 5 % = 3,841 ; p ≈ 4,5·10⁻⁵")
ok((3 - 1) * (4 - 1) == 6 and sum((o - 100) ** 2 / 100 for o in (90, 100, 110)) == 2, "05 : pack h2-03 (6 ddl), h3-01 (χ² = 2)")
# 06 Ridge (solution fermée sur un petit exemple, λ = 0 → MCO)
X, Y = [0, 1, 2], [1, 3, 4]
def ridge_pente(lam):  # régression sans constante sur données centrées
    mx, my = mean(X), mean(Y)
    return sum((a - mx) * (b - my) for a, b in zip(X, Y)) / (sum((a - mx) ** 2 for a in X) + lam)
ok(ridge_pente(0) == 1.5 and ridge_pente(1) < 1.5 and ridge_pente(10) > 0, "06 : λ = 0 → MCO (pente 3/2, pack q2-01) ; λ > 0 rétrécit sans annuler")
# 07-09 : chiffres repris des packs (blocs 1 et 2)
# 13 Pythagore
ok(3**2 + 4**2 == 5**2 and 6**2 + 8**2 == 10**2 and 5**2 + 6**2 == 61 != 8**2, "13 : 3-4-5 et 6-8-10 rectangles ; 5-6-8 : 61 ≠ 64")
ok(math.isqrt(13**2 - 5**2) == 12, "13 : pack Brevet g2-02 : √(169 − 25) = 12")
# 14 proportionnalité
ok(F(450, 100) / 3 == F(3, 2) and 7 * F(3, 2) == F(21, 2), "14 : 4,50 / 3 = 1,50 ; 7 × 1,50 = 10,50")
ok(3 + 2 * 2 == 7 and 3 + 2 * 4 == 11 and F(7, 2) != F(11, 4), "14 : taxi 7 € et 11 € ; 3,5 ≠ 2,75")
ok(F(1, 2) + F(1, 4) == F(3, 4), "14 : pack 6e p3-01 : 0,5 + 0,25 = 0,75 L")
# 15 dérivée
for h in (F(1), F(1, 10), F(1, 100)):
    ok(((3 + h) ** 2 - 9) / h == 6 + h, f"15 : ((3 + h)² − 9)/h = 6 + h pour h = {h}")
ok(6 * 3 - 9 == 9, "15 : tangente y = 6x − 9 passe par (3 ; 9)")
ok(2 * (1 - 1) + 1 == 1 and 5 + (-1) * F(1, 10) == F(49, 10), "15 : pack 1re r2-02 (y = 2x − 1 en 1) et r3-03 (4,9)")
# 16 suites
ok(100 + 10 * 5 == 150 and round(100 * 1.05**10, 2) == 162.89, "16 : 150 € et 100 × 1,05¹⁰ ≈ 162,89 €")
ok(4 + 3 * 3 == 13 and 5 * 2**3 == 40, "16 : pack 1re u0-01 (13) et u0-02 (40)")
# 17 Pythagore → master
u, v = (3, 0), (0, 4)
ok((u[0] + v[0]) ** 2 + (u[1] + v[1]) ** 2 == 25 == 9 + 16, "17 : ‖u + v‖² = 25 = 9 + 16")
a, b, g = 3, 4, math.pi / 2
ok(proche(a * a + b * b - 2 * a * b * math.cos(g), 25), "17 : Al-Kashi avec γ = 90° redonne 25")
ok(4 + 4 + 2 * 2 == 12 and F(6, 3) == 2, "17 : pack v1-04 : V(X + Y) = 12 ; q3-01 : (y·u)/(u·u) = 6/3 = 2")
# 18 pente / gradient
ok((2 * 1, 2 * 2) == (2, 4) and F(11 - 3, 3 - 1) == 4 and F(12 - 3, 4 - 1) == 3, "18 : ∇f(1, 2) = (2, 4) ; packs v1-03 (4), f1-01 (3)")
# 19 décimaux (6e)
ok(F("0.3") > F("0.25") and F("0.30") == F("0.3") and F("0.698") < F("0.7"), "19 : 0,3 > 0,25 ; 0,30 = 0,3 ; 0,698 < 0,7")
ok(int(F("0.25") * 10) == 2 and int(F("0.3") * 10) == 3 and F("0.25") * 100 == 25 and F("0.30") * 100 == 30, "19 : 2 et 3 dixièmes ; 25 c et 30 c")
ok(max(F(s.replace(",", ".")) for s in ("3,8", "3,15", "3,09", "3,7")) == F("3.8"), "19 : pack d0-04 : 3,8 le plus grand")
# 20 fractions (6e)
ok(F(1, 4) + F(1, 4) == F(1, 2) and F(2, 8) == F(1, 4) != F(1, 2), "20 : 1/4 + 1/4 = 1/2 ; 2/8 = 1/4 ≠ 1/2")
ok(F(1, 2) + F(1, 4) == F(3, 4) and F(2, 3) + F(1, 6) == F(5, 6) and F(2, 3) == F(4, 6), "20 : 1/2 + 1/4 = 3/4 ; 2/3 + 1/6 = 5/6")
ok(F(1, 2) + F(1, 3) == F(5, 6), "20 : pack f2-07 : 1/2 + 1/3 = 5/6")
# 21 valeur absolue (Seconde)
grille = [F(k, 100) for k in range(-1000, 1001)]
ok(abs(-7) == 7 and [x for x in grille if abs(x) == 5] == [-5, 5] and abs(3 - 8) == 5, "21 : |−7| = 7 ; |x| = 5 → −5 et 5 ; |3 − 8| = 5")
sol = [x for x in grille if abs(x - 4) <= 1]
ok(min(sol) == 3 and max(sol) == 5 and len(sol) == 201, "21 : |x − 4| ≤ 1 ⇔ x ∈ [3 ; 5] (grille au centième)")
ok((F(25) - F(3, 2), F(25) + F(3, 2)) == (F(47, 2), F(53, 2)), "21 : aquarium : [23,5 ; 26,5]")
# 22 image / antécédent (Seconde)
f = lambda x: 2 * x * x - 1
ok(f(3) == 17 and (2 * 3) ** 2 - 1 == 35, "22 : f(3) = 17 ; (2 × 3)² − 1 = 35 (le piège)")
ok([x for x in grille if x * x == 9] == [-3, 3] and not [x for x in grille if x * x == -1], "22 : antécédents de 9 par x² = −3 et 3 ; −1 n'en a aucun")
tab = dict(zip([-4, -2, 0, 2, 4], [3, 0, -1, 0, 5]))
ok([x for x, y in tab.items() if y == 0] == [-2, 2], "22 : tableau du pack f1-02 : antécédents de 0 = −2 et 2")
# 23 fraction → probabilité → espérance
ok(F(3, 3 + 5) == F(3, 8), "23 : 3 rouges sur 8 boules → 3/8 (comme 3 parts sur 8)")
ok(sum(F(k, 6) for k in range(1, 7)) == F(7, 2) and sum(range(1, 7)) == 21, "23 : E(dé) = 21/6 = 3,5")
ok(0 * F(1, 2) + 1 * F(3, 10) + 2 * F(1, 5) == F(7, 10) and mean([0, 1, 2]) == 1, "23 : E = 0,7 (pack v0-01) ; moyenne sans poids = 1")
random.seed(20261224)
lancers = [random.randint(1, 6) for _ in range(10_000)]
m = mean(lancers)
ok(abs(m - 3.5) < 0.05, f"23 : 10 000 lancers simulés (graine 20261224) → moyenne {m:.3f}, proche de 3,5")
# 24 pourcentage → coefficient → matrice
ok(100 * F(6, 5) * F(4, 5) == 96 and F(6, 5) * F(4, 5) == F(24, 25), "24 : 100 → 120 → 96 ; 1,2 × 0,8 = 0,96 (−4 %)")
ok(round(1.05**10, 4) == 1.6289, "24 : 1,05¹⁰ = 1,6289 ≈ 1,63")
P = [[F(9, 10), F(1, 10)], [F(1, 2), F(1, 2)]]
def fois(pi, M):
    return [sum(pi[i] * M[i][j] for i in range(2)) for j in range(2)]
ok(fois([F(1, 2), F(1, 2)], P) == [F(7, 10), F(3, 10)], "24 : (0,5 ; 0,5) P = (0,7 ; 0,3) (pack k0-01)")
ok(fois([F(5, 6), F(1, 6)], P) == [F(5, 6), F(1, 6)], "24 : (5/6 ; 1/6) P = (5/6 ; 1/6) (pack k1-01)")
pi = [0.5, 0.5]
for _ in range(50):
    pi = [pi[0] * 0.9 + pi[1] * 0.5, pi[0] * 0.1 + pi[1] * 0.5]
ok(abs(pi[0] - 5 / 6) < 1e-15, "24 : 50 multiplications → (5/6 ; 1/6)")
ok(fois([F(1), F(0)], P)[0] * P[0][1] + fois([F(1), F(0)], P)[1] * P[1][1] == F(14, 100), "24 : (P²)₁₂ = 0,14 (pack k2-01)")

# ---------------------------------------------------------------- 4. cap du 21/12
print("4. Cap du 21/12 : aucune trace de vente dans contenu/")
INTERDITS = [r"\[PRIX", r"\btarif", r"paiement", r"\bachat", r"\bachet", r"\bcommander\b", r"pour commander",
             r"commente COURS", r"\[LIEN\]", r"\[LIEN DÉMO\]", r"\[LIEN SITE\]", r"qui paie", r"Votre marque",
             r"lien de paiement", r"code promo", r"commission", r"10 premiers", r"en 24 h", r"~100 QCM",
             r"\bpayant\b(?! utilisé)", r"\bvendre\b(?! pour l'instant)", r"\bclients?\b", r"€ par mois"]
# phrases autorisées (elles disent qu'il n'y a PAS de vente)
AUTORISE = [r"[Rr]ien à acheter", r"\(pas `site/`\)",
            r"[Pp]lus de « commente COURS »", r"l'ancien script « ton PDF → ta page en 24 h » vendait",
            r"« C'est payant \? »", r"pas de paiement", r"pas de code, pas de commission", r"Pas de code, pas de commission",
            r"aucun outil payant", r"Aucun outil payant", r"[Rr]ien de payant", r"[Rr]ien à vendre",
            r"[Rr]ien n'est à vendre",
            r"Plus de prix, d'achat, de paiement, de « commente COURS ».*?« c'est un parent qui paie »"]  # RESUME : liste de ce qui a été retiré
fichiers = sorted(p for p in ICI.rglob("*") if p.suffix in (".md", ".json") and p.is_file())
for p in fichiers:
    texte = p.read_text(encoding="utf-8")
    for a in AUTORISE:
        texte = re.sub(a, "", texte)
    hits = [m.group(0) for motif in INTERDITS for m in re.finditer(motif, texte, re.I)]
    ok(not hits, f"{p.relative_to(RACINE)} : aucune trace de vente" + (f" (trouvé : {hits})" if hits else ""))

# ---------------------------------------------------------------- 5. scripts, calendrier
print("5. Scripts et calendrier")
scripts = sorted((ICI / "scripts").glob("[0-9][0-9]-*.md"))
ok(len(scripts) == 24, f"{len(scripts)} scripts (attendu 24)")
for p in scripts:
    t = p.read_text(encoding="utf-8")
    ok(re.search(r"\*\*Packs? (qui prolonge|qui prolongent|montré)", t) is not None, f"{p.name} : cite un pack")
cal = (ICI / "calendrier-30-jours.md").read_text(encoding="utf-8")
lignes = [l for l in cal.splitlines() if re.match(r"\| \d\d/\d\d \|", l)]
ok(len(lignes) == 30, f"calendrier : {len(lignes)} jours (attendu 30)")
JOURS = ["lun.", "mar.", "mer.", "jeu.", "ven.", "sam.", "dim."]
publies, minutes, public = [], 0, {}
for k, l in enumerate(lignes):
    c = [x.strip() for x in l.strip("|").split("|")]
    jour = date(2026, 12, 24) + timedelta(days=k)
    ok(c[0] == jour.strftime("%d/%m") and c[1] == JOURS[jour.weekday()], f"calendrier : {c[0]} {c[1]} = {jour.isoformat()}")
    minutes += int(c[7].split()[0])
    if c[4] != "—":
        publies.append(c[4])
        public[c[6]] = public.get(c[6], 0) + 1
ok(sorted(publies) == [f"{n:02d}" for n in range(1, 25)], f"calendrier : les 24 scripts publiés une fois ({len(publies)})")
h, mn = divmod(minutes, 60)
ok(f"≈ {h} h {mn:02d} sur 30 jours" in cal, f"calendrier : total {h} h {mn:02d} ({minutes / 30:.0f} min/jour) écrit dans le fichier")
rep = ", ".join(f"{k} = {public.get(k, 0)}" for k in ("E", "M", "T"))
ok(f"Répartition : {rep}" in cal, f"calendrier : répartition {rep} écrite dans le fichier")

print()
if ECHECS:
    print(f"{len(ECHECS)} échec(s).")
    sys.exit(1)
print("Tout est bon.")
