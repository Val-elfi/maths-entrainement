"""Vérifie chaque réponse du pack « 6e — Fractions et nombres décimaux » par calcul exact (fractions Python).

Principe : pour chaque question, un test indépendant, écrit ici à partir de l'énoncé, est appliqué à
CHAQUE option, lue telle qu'elle s'affiche dans pack.json (texte, LaTeX léger, unités). L'ensemble des
options qui passent le test doit être exactement l'ensemble des bonnes réponses déclarées :
- la bonne réponse est juste ;
- aucun distracteur n'est juste aussi (pas de question à deux bonnes réponses) ;
- pour un trèfle ☘, toutes les bonnes réponses et elles seules.
Contrôle en plus : dans une question à choix unique, deux options n'ont jamais la même valeur.
Toutes les questions sont calculables : aucune n'est laissée « à relire ».
Puis un test de mutation : pour chaque question, chaque distracteur est déclaré « bonne réponse » à la
place de la vraie (réponse faussée exprès) ; le vérificateur doit refuser chacun de ces mutants.

Usage : python verifier_calculs.py [pack.json]      (code de sortie 0 si tout passe)
        python verifier_calculs.py --fausser d1-03    (démontre la détection sur une question faussée)
"""
from __future__ import annotations

import copy
import json
import math
import re
import sys
from fractions import Fraction as F
from itertools import combinations
from pathlib import Path

ICI = Path(__file__).resolve().parent


# --------------------------------------------------------------------------- lecture des options
def nettoyer(t: str) -> str:
    t = re.sub(r"<[^>]+>", "", t).replace("$", "").replace("−", "-")
    t = t.replace("\u00a0", " ").replace("\u202f", " ")
    t = re.sub(r"\\[,;! ]", "", t)
    t = t.replace("{,}", ".").replace(r"\dfrac", r"\frac")
    t = re.sub(r"(\d),(\d)", r"\1.\2", t)
    t = re.sub(r"(\d) (?=\d{3}\b)", r"\1", t)   # séparateur de milliers « 2 500 »
    return t.strip()


def evaluer(t: str) -> F:
    """Expression (déjà nettoyée) → Fraction exacte."""
    t = t.strip()
    for _ in range(3):
        t = re.sub(r"\\frac\{([^{}]*)\}\{([^{}]*)\}", r"((\1)/(\2))", t)
    t = t.replace(r"\times", "*").replace(r"\div", "/")
    t = re.sub(r"(\d+(?:\.\d+)?)", r"F('\1')", t)
    if re.search(r"[A-Za-z\\]", re.sub(r"F\('", "", t)):
        raise ValueError(f"illisible : {t!r}")
    return F(eval(t, {"__builtins__": {}}, {"F": F}))


def nombre(o: str) -> F:
    """Une option numérique : « 0,75 L », « $\\dfrac{3}{4}$ de pizza », « 70 % », « 2 500 g »…"""
    t = nettoyer(o)
    if "<" in t:
        raise ValueError("inégalité, pas un nombre")
    rang = re.fullmatch(r"(\d+)\s+(unités|dixièmes|centièmes|millièmes)", t)
    if rang:
        return valeur_chiffre(o)
    pct = t.endswith("%")
    t = t.rstrip("%").strip()
    t = re.sub(r"\s*[A-Za-zÀ-ÿœ€][A-Za-zÀ-ÿœ€ .']*$", "", t)   # unité ou mots à la fin
    v = evaluer(t)
    return v / 100 if pct else v


def nombres(o: str) -> list[F]:
    """Tous les nombres d'un texte (« 5,8 et 5,9 » → [5,8 ; 5,9])."""
    return [F(s) for s in re.findall(r"\d+(?:\.\d+)?", nettoyer(o))]


def chaine(o: str) -> bool:
    """« a < b < c » (décimaux ou fractions) : la chaîne d'inégalités est-elle vraie ?"""
    v = [evaluer(m) for m in nettoyer(o).split("<")]
    return all(a < b for a, b in zip(v, v[1:]))


def egaux(a, b) -> bool:
    return F(a) == F(b)


# --------------------------------------------------------------------------- outils de calcul (indépendants)
def chiffre(x: F, rang: int) -> int:
    """Chiffre de x au rang 10^(-rang) : rang 1 = dixièmes, 2 = centièmes, -2 = centaines."""
    return math.floor(F(x) * F(10) ** rang) % 10


def arrondi(x: F, k: int) -> F:
    """Arrondi au 10^-k le plus proche (½ vers le haut), x positif."""
    p = F(10) ** k
    return F(math.floor(F(x) * p + F(1, 2))) / p


VALEURS_RANGS = {"millièmes": F(1, 1000), "centièmes": F(1, 100), "dixièmes": F(1, 10), "unités": F(1)}


def valeur_chiffre(o: str) -> F:
    """« 9 millièmes » → 9/1000."""
    m = re.match(r"(\d+)\s+(\w+)", nettoyer(o))
    return int(m.group(1)) * VALEURS_RANGS[m.group(2)]


def operation(o: str):
    """« le diviser par 10 », « lui ajouter 0,1 »… → fonction."""
    t = nettoyer(o)
    m = re.search(r"(diviser|multiplier|ajouter)\s+(?:par\s+)?([\d.]+)", t)
    verbe, n = m.group(1), F(m.group(2))
    return {"diviser": lambda x: x / n, "multiplier": lambda x: x * n, "ajouter": lambda x: x + n}[verbe]


# --------------------------------------------------------------------------- types de tests
def val(attendu):
    return lambda o: egaux(nombre(o), attendu)


def pred(f):
    return lambda o: bool(f(nombre(o)))


def le_plus_grand(liste):
    return pred(lambda x: x == max(F(v) for v in liste))


def vrai_ordre_croissant(valeurs):
    """L'option est la chaîne « a < b < c » vraie ET contient exactement les nombres donnés."""
    attendu = sorted(F(v) for v in valeurs)

    def test(o):
        v = [evaluer(m) for m in nettoyer(o).split("<")]
        return chaine(o) and sorted(v) == attendu
    return test


def entre_consecutifs(x, pas):
    """Option « a et b » : a et b multiples de `pas`, b = a + pas, a < x < b."""
    def test(o):
        a, b = nombres(o)
        return (a / pas).denominator == 1 and b - a == pas and a < x < b
    return test


def nom(valeurs: dict, choix):
    """Option = un prénom (ou « autant ») ; `choix` désigne la bonne clé à partir des valeurs."""
    def test(o):
        t = nettoyer(o).rstrip(".")
        cle = "autant" if "autant" in t else t
        return cle == choix(valeurs)
    return test


def division_euclidienne(a, b):
    def test(o):
        n = nombres(o)
        if "rien" in o:
            n = n + [F(0)]
        if len(n) != 2 or any(v.denominator != 1 for v in n):
            return False
        q, r = n
        return q * b + r == a and 0 <= r < b
    return test


def ecriture_avec_denominateur(fractions, den):
    """Option « a/den + b/den » : chaque terme a le dénominateur `den` et est égal à la fraction attendue
    au même rang (écrire les fractions avec un dénominateur commun, sans changer leur valeur)."""
    attendues = [F(x) for x in fractions]

    def test(o):
        termes = [(int(a), int(b)) for a, b in re.findall(r"\\frac\{(\d+)\}\{(\d+)\}", nettoyer(o))]
        return (len(termes) == len(attendues)
                and all(b == den and F(a, b) == x for (a, b), x in zip(termes, attendues)))
    return test


def parts_communes(fractions):
    """Option « n parts » : l'unité coupée en n parts égales permet d'écrire chaque fraction
    avec un numérateur entier (n est un multiple commun des dénominateurs)."""
    return pred(lambda n: n.denominator == 1 and n > 0 and all((n * F(x)).denominator == 1 for x in fractions))


# --------------------------------------------------------------------------- un test par question
def plus_grand_que_un(x):
    return x > 1


TESTS = {
    # niveau 0
    "f0-01": val(F(3, 8)),
    "f0-02": val(7),                              # dénominateur de 5/7
    "f0-03": val(F(1, 4) + F(1, 4)),
    "f0-04": val(F(1, 4)),
    "f0-05": pred(plus_grand_que_un),
    "f0-06": val(F(1, 3) * 12),
    "d0-01": val(chiffre(F("652.371"), 2)),
    "d0-02": val(F(3, 100)),
    "d0-03": val(4 + F(7, 10)),
    "d0-04": le_plus_grand(["3.8", "3.15", "3.09", "3.7"]),
    "d0-05": val(F("3.6") * 10),
    "d0-06": val(F(45, 100)),
    "o0-01": val(F("2.7") + F("1.5")),
    "o0-02": val(5 - F("0.4")),
    "o0-03": val(F("0.5") * 8),
    "o0-04": lambda o: all(operation(o)(x) == x * F("0.1") for x in (F(3), F("7.5"), F(120))),
    "m0-01": val(6 * 7),
    "m0-02": val(2 * F("3.5")),
    "m0-03": val(1 - F(1, 4)),
    "p0-01": val(5 - F("2.30")),
    "p0-02": val(F(200, 4) * 2),
    "p0-03": val(F(1, 2) * 100),                  # cm
    # niveau 1
    "f1-01": lambda o: evaluer(nettoyer(o)) == F(3, 4),
    "f1-02": pred(lambda x: 5 * x == 2),
    "f1-03": pred(lambda x: x == F(1, 2)),
    "f1-04": pred(lambda x: x.denominator == 1),
    "f1-05": val(5 * F(1, 3)),
    "f1-06": val(F(3, 4) * 24),
    "d1-01": lambda o: valeur_chiffre(o) == chiffre(F("70.409"), 3) * F(1, 1000)
                       and next(k for k in (1, 2, 3) if chiffre(F("70.409"), k) == 9) == 3,
    "d1-02": val(F("2.35")),
    "d1-03": vrai_ordre_croissant(["2.4", "2.38", "2.5"]),
    "d1-04": pred(lambda x: F("4.5") < x < F("4.6")),
    "d1-05": val(arrondi(F("12.68"), 1)),
    "d1-06": val(F(8, 1000)),
    "o1-01": val(F("12.5") - F("3.75")),
    "o1-02": val(F("0.3") * F("0.2")),
    "o1-03": val(F("2.5") * 4),
    "o1-04": val(35 * F("0.01")),
    "m1-01": val(F("3.7") + F("2.3")),
    "m1-02": val(14 * F("0.5")),
    "m1-03": val(F(1, 2) + F(1, 4)),
    "p1-01": val(3 * F("0.25")),
    "p1-02": val(F("3.8") - F("3.08")),
    "p1-03": val(F(25, 100) * 40),
    # niveau 2
    "f2-01": le_plus_grand([F(5, 6), F(5, 9), F(5, 8), F(5, 7)]),
    "f2-02": vrai_ordre_croissant([F(3, 2), 1, F(3, 4)]),
    "f2-03": val(F(2, 3) + F(1, 6)),
    "f2-04": val(3 * F(2, 7)),
    "f2-05": pred(lambda x: F(x, 20) == F(3, 5)),
    "f2-06": val(arrondi(F(1, 3), 2)),
    "d2-01": val(3 + F(45, 1000)),
    "d2-02": entre_consecutifs(F("5.862"), F(1, 10)),
    "d2-03": val(arrondi(F("19.87"), 0)),
    "d2-04": val(2 + 4 * F(1, 10)),
    "d2-05": pred(lambda x: x > F("0.7")),
    "d2-06": val(F("2.5") * 1000),
    "o2-01": val(F("1.2") * F("0.4")),
    "o2-02": val(round(F("4.9")) * round(F("20.3"))),   # ordre de grandeur : 5 × 20
    "o2-03": val(F("7.2") / 3),
    "o2-04": division_euclidienne(50, 6),
    "m2-01": val(230 * F("0.1")),
    "m2-02": val(F("0.25") * 8),
    "m2-03": val(F(3, 4) - F(1, 2)),
    "p2-01": val(F("7.50") * 4),
    "p2-02": val(F(3, 4) * 100),                   # cL
    "p2-03": val(F(7, 10)),
    # niveau 3
    "f3-01": val(28 - F(3, 7) * 28),
    "f3-02": val(1 - F(1, 4) - F(1, 8)),
    "f3-03": nom({"Zoé": F(2, 3), "Adam": F(5, 6)},
                 lambda v: "autant" if len(set(v.values())) == 1 else max(v, key=v.get)),
    "f3-04": pred(lambda x: x == F("0.75")),
    "f3-05": val(F(3) / 4),
    "f3-06": entre_consecutifs(F(11, 4), F(1)),
    "d3-01": nom({"Ana": F("38.5"), "Ben": F("38.45"), "Chloé": F("38.09")},
                 lambda v: min(v, key=v.get)),
    "d3-02": val(arrondi(F(25, 3), 2)),
    "d3-03": pred(lambda x: F(1, 2) < x < F(3, 4)),
    "d3-04": val(4 * 10 + 0 * 1 + 7 * F(1, 10) + 0 * F(1, 100) + 3 * F(1, 1000)),
    "d3-05": val(F("1.2") + 7 * (F("1.3") - F("1.2")) / 10),
    "d3-06": val(F("1.2") / 100),
    "o3-01": val(F("2.40") * F("1.5")),
    "o3-02": val(20 - F("7.95") - F("2.50")),
    "o3-03": val(F("4.5") / 6),
    "o3-04": val(F("0.4") * 12),
    "m3-01": val(F("2.5") * F("3.7") * 4),
    "m3-02": val(F(3, 4) * 60),
    "m3-03": val(6 - F("2.75")),
    "p3-01": val(F("0.5") / 4 * 6),
    "p3-02": val(36 - F(36, 3) - F("4.50")),
    "p3-03": val(math.ceil(F(75, 8))),
    # ajout du 23/12 : additionner, soustraire des fractions de dénominateurs quelconques (cas simples)
    "f1-07": parts_communes([F(1, 2), F(1, 3)]),
    "f1-08": ecriture_avec_denominateur([F(3, 4), F(1, 6)], 12),
    "f2-07": val(F(1, 2) + F(1, 3)),
    "f2-08": val(F(5, 6) - F(1, 4)),
    "f2-09": val(F(2, 3) + F(1, 5)),
    "p3-04": val(F(1, 2) + F(1, 5)),               # L
    "p3-05": val(F(1, 4) + F(1, 3)),               # fraction d'heure
    "p3-06": val(1 - F(1, 3) - F(2, 5)),
}


# --------------------------------------------------------------------------- contrôles
def valeurs_distinctes(q) -> str | None:
    """Choix unique : deux options numériques n'ont jamais la même valeur."""
    if q["multi"]:
        return None
    try:
        v = [nombre(o) for o in q["options"]]
    except Exception:
        return None  # options non numériques (prénoms, phrases, inégalités)
    for (i, a), (j, b) in combinations(enumerate(v), 2):
        if a == b:
            return f"options {i + 1} et {j + 1} ont la même valeur"
    return None


def controler(q) -> str | None:
    """None si la question est juste ; sinon la raison de l'échec."""
    t = TESTS.get(q["id"])
    if t is None:
        return "aucun test écrit"
    try:
        justes = {i for i, o in enumerate(q["options"]) if t(o)}
    except Exception as e:
        return f"option illisible ({e})"
    try:
        bonnes = {q["options"].index(r) for r in q["reponses"]}
    except ValueError:
        return "réponse déclarée absente des options"
    if justes != bonnes:
        return f"options justes selon le calcul {sorted(justes)}, déclarées {sorted(bonnes)}"
    if not q["multi"] and len(justes) != 1:
        return f"choix unique mais {len(justes)} option(s) juste(s)"
    if q["multi"] and len(justes) < 2:
        return "trèfle avec moins de 2 bonnes réponses"
    return valeurs_distinctes(q)


def mutants(q):
    """Réponses faussées exprès : chaque distracteur pris pour bonne réponse."""
    for f in [o for o in q["options"] if o not in q["reponses"]]:
        m = copy.deepcopy(q)
        m["reponses"] = [f] if not q["multi"] else q["reponses"][1:] + [f]
        yield m


def main(argv: list[str]) -> int:
    chemin = ICI / "pack.json"
    fausser = None
    if "--fausser" in argv:
        fausser = argv[argv.index("--fausser") + 1]
    elif len(argv) > 1:
        chemin = Path(argv[1])
    pack = json.loads(chemin.read_text(encoding="utf-8"))
    questions = pack["questions"]
    if fausser:
        q = next(q for q in questions if q["id"] == fausser)
        faux = next(o for o in q["options"] if o not in q["reponses"])
        print(f"Question {fausser} faussée exprès : réponse déclarée {q['reponses']} → [{faux!r}]")
        q["reponses"] = [faux]

    erreurs, ok = [], 0
    ids = {q["id"] for q in questions}
    for inutile in sorted(TESTS.keys() - ids):
        erreurs.append(f"{inutile} : test sans question")
    for q in questions:
        raison = controler(q)
        if raison:
            erreurs.append(f"{q['id']} : {raison} — {q['enonce'][:90]}")
        else:
            ok += 1
    print(f"Questions vérifiées par calcul exact : {ok}/{len(questions)} (aucune laissée « à relire »)")

    if not fausser and not erreurs:
        total = detectes = 0
        for q in questions:
            for m in mutants(q):
                total += 1
                if controler(m):
                    detectes += 1
                else:
                    erreurs.append(f"{q['id']} : réponse faussée {m['reponses']} non détectée")
        print(f"Test de mutation : {detectes}/{total} réponses faussées exprès détectées")

    if erreurs:
        print(f"\nÉCHECS ({len(erreurs)}) :")
        for e in erreurs:
            print("  ✗ " + e)
        return 1
    print("\nRésultat : OK — chaque bonne réponse est juste, aucun distracteur n'est juste, "
          "et toute réponse faussée est détectée.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
