"""Chaque contrôle est déclenché par un pack fautif fait exprès."""

import pytest

from partiel_pret.valider import ATTENTION, ERREUR, Options, valider


def test_pack_valide_sans_probleme(pack_valide):
    r = valider(pack_valide)
    assert r.problemes == [], r.texte()
    assert not r.bloquant(strict=True)


def test_demo_sans_probleme(demo):
    r = valider(demo)
    assert r.problemes == [], r.texte()
    assert r.stats["par_niveau"] == {"Limpide": 10, "Propriétés": 10, "Formules": 10, "Calculs et pièges": 10}


def _q(p, i=0):
    return p["questions"][i]


# (description, mutation, code attendu, gravité)
CAS = [
    ("champ obligatoire absent", lambda p: p.pop("titre"), "STRUCTURE", ERREUR),
    ("champ inconnu (faute de frappe)", lambda p: _q(p).update(reponse=[0]), "STRUCTURE", ERREUR),
    ("mauvais type", lambda p: _q(p).update(multi="non"), "STRUCTURE", ERREUR),
    ("niveau booléen", lambda p: _q(p).update(niveau=True), "STRUCTURE", ERREUR),
    ("format inconnu", lambda p: p.update(format="autre@9"), "FORMAT_INCONNU", ERREUR),
    ("type de source inconnu", lambda p: p.update(type_source="livre"), "TYPE_SOURCE", ERREUR),
    ("date illisible", lambda p: p["meta"].update(date="21/12/2026"), "META_DATE", ATTENTION),
    ("section vide", lambda p: p["resume"]["sections"][0].update(contenu="  "), "SECTION_VIDE", ERREUR),
    ("format de section inconnu", lambda p: p["resume"]["sections"][0].update(format="rtf"), "SECTION_FORMAT", ERREUR),
    ("id de section en double", lambda p: [s.update(id="r-a") for s in p["resume"]["sections"]], "SECTION_ID", ERREUR),
    ("niveau hors limites", lambda p: _q(p).update(niveau=7), "NIVEAU_HORS_LIMITES", ERREUR),
    ("niveau sans question", lambda p: p["niveaux"].append("Bonus"), "NIVEAU_VIDE", ERREUR),
    ("trop peu de questions dans un niveau",
     lambda p: p.update(questions=[q for q in p["questions"] if q["niveau"] != 0 or "0-0 " in q["enonce"]]),
     "NIVEAU_PEU_DE_QUESTIONS", ATTENTION),
    ("niveaux déséquilibrés", lambda p: p["questions"].extend(dict(q, enonce=q["enonce"] + f" ({k})")
                                                             for k in range(3) for q in p["questions"][:5]),
     "NIVEAUX_DESEQUILIBRES", ATTENTION),
    ("questions pas rangées", lambda p: p["questions"].reverse(), "NIVEAUX_DESORDRE", ATTENTION),
    ("énoncé vide", lambda p: _q(p).update(enonce=""), "ENONCE_VIDE", ERREUR),
    ("une seule option", lambda p: _q(p).update(options=["seule"], reponses=[0]), "OPTIONS_NOMBRE", ERREUR),
    ("sept options", lambda p: _q(p).update(options=[f"opt {k}" for k in range(7)]), "OPTIONS_NOMBRE", ERREUR),
    ("option vide", lambda p: _q(p)["options"].__setitem__(1, " "), "OPTION_VIDE", ERREUR),
    ("options en double", lambda p: _q(p)["options"].__setitem__(1, "  Valeur numéro A0 "), "OPTIONS_EN_DOUBLE", ERREUR),
    ("aucune réponse", lambda p: _q(p).update(reponses=[]), "REPONSE_ABSENTE", ERREUR),
    ("indice hors limites", lambda p: _q(p).update(reponses=[4]), "REPONSE_HORS_LIMITES", ERREUR),
    ("indice négatif", lambda p: _q(p).update(reponses=[-1]), "REPONSE_HORS_LIMITES", ERREUR),
    ("réponse texte introuvable", lambda p: _q(p).update(reponses=["valeur inexistante"]), "REPONSE_INTROUVABLE", ERREUR),
    ("réponse en double", lambda p: _q(p).update(multi=True, reponses=[0, 0, 1]), "REPONSE_EN_DOUBLE", ERREUR),
    ("choix unique, deux réponses", lambda p: _q(p).update(reponses=[0, 1]), "CHOIX_UNIQUE_PLUSIEURS_REPONSES", ERREUR),
    ("trèfle avec une seule réponse", lambda p: _q(p).update(multi=True), "MULTI_UNE_SEULE_REPONSE", ATTENTION),
    ("trèfle tout juste", lambda p: _q(p).update(multi=True, reponses=[0, 1, 2, 3]), "MULTI_TOUT_JUSTE", ATTENTION),
    ("dollars impairs", lambda p: _q(p).update(enonce="Que vaut $x^2 ?"), "LATEX_DOLLARS_IMPAIRS", ERREUR),
    ("dollars impairs dans le résumé", lambda p: p["resume"]["sections"][0].update(contenu="$a"), "LATEX_DOLLARS_IMPAIRS", ERREUR),
    ("accolades déséquilibrées", lambda p: _q(p).update(explication="Car $\\frac{1}{2$."), "LATEX_ACCOLADES", ERREUR),
    ("explication vide", lambda p: _q(p).update(explication=" "), "EXPLICATION_VIDE", ERREUR),
    ("source absente", lambda p: _q(p).update(source=""), "SOURCE_ABSENTE", ERREUR),
    ("source sans numéro", lambda p: _q(p).update(source="voir cours"), "SOURCE_ILLISIBLE", ERREUR),
    ("script dans une option", lambda p: _q(p)["options"].__setitem__(0, "<script>alert(1)</script>"), "HTML_INTERDIT", ERREUR),
    ("onerror dans le résumé", lambda p: p["resume"]["sections"][0].update(contenu='<img src=x onerror="x()">'), "HTML_INTERDIT", ERREUR),
    ("balise non autorisée", lambda p: _q(p).update(enonce="Voir <div>ceci</div>"), "BALISE_NON_AUTORISEE", ERREUR),
    ("bonne réponse bien plus longue",
     lambda p: _q(p)["options"].__setitem__(0, "une réponse beaucoup plus longue que toutes les autres réunies"),
     "OPTIONS_LONGUEUR_INEGALE", ATTENTION),
    ("bonne réponse toujours la plus longue",
     lambda p: [q["options"].__setitem__(q["reponses"][0], q["options"][q["reponses"][0]] + " (bis)") for q in p["questions"]],
     "BONNE_REPONSE_SOUVENT_LA_PLUS_LONGUE", ERREUR),
    ("bonne réponse toujours en premier", lambda p: [q.update(reponses=[0]) for q in p["questions"]],
     "POSITION_REPONSE_DESEQUILIBREE", ATTENTION),
    ("question en double", lambda p: p["questions"].insert(1, dict(_q(p))), "QUESTION_EN_DOUBLE", ATTENTION),
    ("niveau scolaire inconnu", lambda p: p.update(niveau_scolaire="Terminale"), "NIVEAU_SCOLAIRE_INCONNU", ERREUR),
    ("LaTeX lourd au collège", lambda p: (p.update(niveau_scolaire="4e"), _q(p).update(enonce="Que vaut $\\sum_i x_i$ ?")),
     "LATEX_LOURD_COLLEGE", ATTENTION),
    ("référence au programme trop vague", lambda p: (p.update(type_source="programme"), _q(p).update(source="BO")),
     "SOURCE_ILLISIBLE", ERREUR),
]


@pytest.mark.parametrize("description,mutation,code,gravite", CAS, ids=[c[0] for c in CAS])
def test_controle_declenche(pack_valide, description, mutation, code, gravite):
    mutation(pack_valide)
    r = valider(pack_valide)
    trouves = [p for p in r.problemes if p.code == code]
    assert trouves, f"{code} attendu pour « {description} ». Rapport :\n{r.texte()}"
    assert all(p.gravite == gravite for p in trouves)
    # une erreur bloque toujours ; un avertissement seul ne bloque pas (sauf --strict)
    assert r.bloquant() is (gravite == ERREUR), r.texte()


def test_source_hors_document(pack_valide):
    r = valider(pack_valide, Options(nb_pages=3))
    assert "SOURCE_HORS_DOCUMENT" in r.codes()
    assert not valider(pack_valide, Options(nb_pages=20)).problemes


def test_reponses_en_texte_acceptees(pack_valide):
    q = pack_valide["questions"][0]
    q["reponses"] = [q["options"][q["reponses"][0]]]
    assert valider(pack_valide).problemes == []


def test_source_programme_sans_numero_acceptee(pack_valide):
    pack_valide["type_source"] = "programme"
    pack_valide["niveau_scolaire"] = "1re"
    for q in pack_valide["questions"]:
        q["source"] = "BO 2019, 1re spécialité, Second degré"
    assert valider(pack_valide).problemes == []


@pytest.mark.parametrize("niveau", ["6e", "5e", "4e", "3e", "2nde", "1re", "Tle", "L1", "L2", "L3", "M1", "M2"])
def test_tous_les_niveaux_scolaires(pack_valide, niveau):
    pack_valide["niveau_scolaire"] = niveau
    assert valider(pack_valide).problemes == []


def test_latex_lourd_tolere_au_lycee(pack_valide):
    pack_valide["niveau_scolaire"] = "Tle"
    pack_valide["questions"][0]["enonce"] = "Que vaut $\\lim_{n\\to\\infty} u_n$ ?"
    assert valider(pack_valide).problemes == []


def test_dollar_echappe_ignore(pack_valide):
    pack_valide["questions"][0]["enonce"] = "Un livre coûte 5 \\$ : combien pour $n$ livres ?"
    assert valider(pack_valide).problemes == []


def test_structure_fausse_arrete_les_controles():
    r = valider({"format": "partiel-pret/pack@1"})
    assert r.erreurs and {p.code for p in r.problemes} == {"STRUCTURE"}


def test_strict_bloque_les_avertissements(pack_valide):
    pack_valide["meta"]["date"] = "demain"
    r = valider(pack_valide)
    assert not r.bloquant() and r.bloquant(strict=True)


def test_rapport_en_francais(pack_valide):
    pack_valide["questions"][0]["reponses"] = [9]
    texte = valider(pack_valide).texte()
    assert "BLOQUÉ" in texte and "question 1" in texte and "hors limites" in texte
