"""Le « pack » : format des données d'une page de révision, lecture et normalisation.

Un pack est un fichier JSON (voir schema/pack.schema.json). Ce module :
- lit le fichier ;
- décrit la structure attendue (utilisée par valider.py) ;
- convertit les réponses données en texte en indices (normaliser).
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Iterator

from . import figures

FORMAT = "partiel-pret/pack@1"
MAX_OPTIONS = 6  # le clavier de la page gère les touches 1 à 6
# type_source → libellé affiché sous chaque correction. « programme » : packs originaux alignés sur
# le programme officiel (source = référence libre, ex. « BO 2019, 1re spé, Second degré »).
TYPES_SOURCE = {
    "page": "Cours : p.", "diapo": "Cours : diapo", "section": "Résumé : section",
    "programme": "Programme officiel :",
}
SOURCES_SANS_NUMERO = {"programme"}

# Niveau scolaire normalisé, de la 6e au master.
NIVEAUX_SCOLAIRES = ("6e", "5e", "4e", "3e", "2nde", "1re", "Tle", "L1", "L2", "L3", "M1", "M2")
COLLEGE = frozenset(NIVEAUX_SCOLAIRES[:4])
SUPERIEUR = frozenset(NIVEAUX_SCOLAIRES[7:])  # L1 → M2 : pas de « programme officiel » national
LIBELLE_REFERENCE = "Référence :"

CHAMPS_PACK = {
    "format": str, "titre": str, "sous_titre": str, "matiere": str, "niveau_etudes": str, "niveau_scolaire": str,
    "etiquette": str, "type_source": str, "resume": dict, "niveaux": list,
    "questions": list, "meta": dict,
}
OBLIGATOIRES_PACK = ("format", "titre", "matiere", "niveau_etudes", "resume", "niveaux", "questions", "meta")

CHAMPS_SECTION = {"id": str, "nav": str, "titre": str, "format": str, "contenu": str, "figures": list}
OBLIGATOIRES_SECTION = ("titre", "contenu")
FORMATS_SECTION = ("html", "markdown")

CHAMPS_QUESTION = {
    "id": str, "niveau": int, "multi": bool, "enonce": str, "options": list,
    "reponses": list, "explication": str, "source": (str, int), "groupe": str,
    "figure": dict,
}
OBLIGATOIRES_QUESTION = ("niveau", "multi", "enonce", "options", "reponses", "explication", "source")

CHAMPS_META = {
    "client": str, "date": str, "version": str, "document_source": str,
    "nb_pages": int, "auteur": str, "licence": str, "bareme_multi": str, "libelle_source": str,
    "libelle_examen": str,
}
OBLIGATOIRES_META = ("date", "version")

# Notation des questions ☘ (plusieurs bonnes réponses), dans le score du QCM et au partiel blanc.
# « partiel » : k bonnes options et f fausses → +1/k par bonne case cochée, −1/f par fausse case cochée,
# plancher 0 (tout cocher rapporte 0). « tout_ou_rien » : 1 point seulement si exactement les bonnes cases.
# Groupe facultatif d'une question (ex. chapitre) : libellé court. Quand des groupes existent, le partiel blanc
# tire d'abord par groupe puis, dans chaque groupe, par niveau ; le résultat donne le score par groupe.
GROUPE_MAX = 40
GROUPE_SANS = "Autres questions"  # groupe des questions sans « groupe » quand d'autres en ont un
LIBELLE_EXAMEN_MAX = 40

# Nom de l'épreuve chronométrée (onglet, titres, annonces). Collège et lycée : « Entraînement chronométré » ;
# supérieur ou niveau non précisé : « Partiel blanc » ; meta.libelle_examen force un libellé.
# Chaque entrée : nom (onglet, titre), min (dans une phrase), resultat, nouveau, commence.
EXAMENS = {
    "partiel": {"nom": "Partiel blanc", "min": "partiel blanc", "resultat": "Résultat du partiel blanc",
                "nouveau": "Nouveau partiel blanc", "commence": "Partiel blanc commencé"},
    "entrainement": {"nom": "Entraînement chronométré", "min": "entraînement chronométré",
                     "resultat": "Résultat de l’entraînement chronométré",
                     "nouveau": "Nouvel entraînement chronométré", "commence": "Entraînement chronométré commencé"},
}

BAREMES = ("partiel", "tout_ou_rien")
BAREME_DEFAUT = "partiel"


def bareme(pack: dict[str, Any]) -> str:
    """Barème des questions ☘ du pack (valeur inconnue → défaut ; le validateur la signale)."""
    b = pack.get("meta", {}).get("bareme_multi", BAREME_DEFAUT)
    return b if b in BAREMES else BAREME_DEFAUT


def superieur(pack: dict[str, Any]) -> bool:
    """Pack du supérieur (niveau_scolaire L1 → M2) : aucun programme officiel national."""
    return pack.get("niveau_scolaire") in SUPERIEUR


def libelle_source(pack: dict[str, Any]) -> str:
    """Libellé affiché devant la source de chaque correction (texte brut, à échapper).

    meta.libelle_source s'il est donné ; sinon, pour type_source « programme », « Référence : » au
    supérieur (L1 → M2) et « Programme officiel : » de la 6e à la terminale ; sinon TYPES_SOURCE.
    """
    propre = pack.get("meta", {}).get("libelle_source")
    if isinstance(propre, str) and propre.strip():
        return propre.strip()
    type_source = pack.get("type_source", "page")
    if type_source == "programme" and superieur(pack):
        return LIBELLE_REFERENCE
    return TYPES_SOURCE.get(type_source, TYPES_SOURCE["page"])


def libelles_examen(pack: dict[str, Any]) -> dict[str, str]:
    """Textes bruts (à échapper) qui nomment l'épreuve chronométrée selon le public du pack."""
    propre = pack.get("meta", {}).get("libelle_examen")
    if isinstance(propre, str) and propre.strip():
        nom = " ".join(propre.split())
        return {"nom": nom, "min": nom, "resultat": f"Résultat : {nom}", "nouveau": f"Recommencer : {nom}",
                "commence": f"Épreuve commencée ({nom})"}
    scolaire = pack.get("niveau_scolaire") in NIVEAUX_SCOLAIRES and not superieur(pack)
    return dict(EXAMENS["entrainement" if scolaire else "partiel"])


def groupes(pack: dict[str, Any]) -> list[str]:
    """Noms des groupes dans l'ordre de leur première apparition (espaces réduits) ; [] si aucun.

    Si certaines questions seulement ont un groupe, les autres forment GROUPE_SANS (en dernier)."""
    noms: list[str] = []
    sans = False
    for q in pack["questions"]:
        g = groupe(q)
        if g is None:
            sans = True
        elif g not in noms:
            noms.append(g)
    if noms and sans and GROUPE_SANS not in noms:
        noms.append(GROUPE_SANS)
    return noms


def groupe(q: dict[str, Any]) -> str | None:
    """Groupe d'une question, espaces réduits ; None si absent ou vide."""
    g = q.get("groupe")
    if isinstance(g, str) and g.strip():
        return " ".join(g.split())
    return None


# Nature d'un champ affiché : « libelle » (texte simple, échappé), « html » (liste blanche, surete.py),
# « markdown » (converti par markdown.py, qui échappe tout) ; « html_liens » : comme « html », plus <a href>
# vers un chemin relatif simple (contenu des sections du résumé seulement, surete.lien_permis).
LIBELLE, HTML, MARKDOWN, HTML_LIENS = "libelle", "html", "markdown", "html_liens"
META_AFFICHES = ("document_source", "client", "version", "date", "libelle_source", "libelle_examen")


def champs_affiches(pack: dict[str, Any]) -> Iterator[tuple[str, str, str, str]]:
    """(où, nom, valeur, nature) pour CHAQUE texte du pack qui finit dans la page.

    Liste unique partagée par le validateur et par les tests de sûreté : un champ ajouté ici est
    contrôlé partout. À appeler sur un pack dont la structure est valide.
    """
    for nom in ("titre", "sous_titre", "etiquette"):
        if isinstance(pack.get(nom), str):
            yield "en-tête", nom, pack[nom], HTML
    for nom in ("matiere", "niveau_etudes"):
        yield "en-tête", nom, pack[nom], LIBELLE
    for k, n in enumerate(pack["niveaux"]):
        yield "niveaux", f"niveau {k + 1}", n, LIBELLE
    for nom in META_AFFICHES:
        if isinstance(pack["meta"].get(nom), str):
            yield "meta", nom, pack["meta"][nom], LIBELLE
    for k, s in enumerate(pack["resume"]["sections"]):
        ou = f"résumé, section {k + 1}"
        yield ou, "titre", s["titre"], HTML
        if "nav" in s:
            yield ou, "nav", s["nav"], HTML
        yield ou, "contenu", s["contenu"], MARKDOWN if s.get("format") == "markdown" else HTML_LIENS
        for j, fig in enumerate(s.get("figures") if isinstance(s.get("figures"), list) else []):
            for nom, valeur, nature in figures.textes(fig):
                yield ou, nom.replace("figure", f"figure {j + 1}", 1), valeur, nature
    for i, q in enumerate(pack["questions"]):
        ou = f"question {i + 1}"
        yield ou, "énoncé", q["enonce"], HTML
        for k, o in enumerate(q["options"]):
            yield ou, f"option {k + 1}", o, HTML
        yield ou, "explication", q["explication"], HTML
        yield ou, "source", str(q["source"]), LIBELLE
        if isinstance(q.get("groupe"), str):
            yield ou, "groupe", q["groupe"], LIBELLE
        if "figure" in q:
            yield from ((ou, nom, valeur, nature) for nom, valeur, nature in figures.textes(q["figure"]))


class PackIllisible(Exception):
    """Le fichier n'est pas un JSON lisible."""


def charger(chemin: str | Path) -> dict[str, Any]:
    try:
        texte = Path(chemin).read_text(encoding="utf-8")
    except OSError as e:
        raise PackIllisible(f"Impossible de lire {chemin} : {e.strerror}") from e
    try:
        donnees = json.loads(texte)
    except json.JSONDecodeError as e:
        raise PackIllisible(f"JSON invalide dans {chemin}, ligne {e.lineno}, colonne {e.colno} : {e.msg}") from e
    if not isinstance(donnees, dict):
        raise PackIllisible(f"{chemin} doit contenir un objet JSON {{…}}.")
    return donnees


def indice_reponse(question: dict[str, Any], reponse: int | str) -> int | None:
    """Indice d'une réponse : entier tel quel, ou texte exact d'une option.

    Renvoie None si le texte ne correspond à aucune option.
    """
    if isinstance(reponse, bool):
        return None
    if isinstance(reponse, int):
        return reponse
    if isinstance(reponse, str):
        options = question.get("options", [])
        for i, opt in enumerate(options):
            if opt == reponse:
                return i
        cible = reponse.strip()
        for i, opt in enumerate(options):
            if isinstance(opt, str) and opt.strip() == cible:
                return i
    return None


def normaliser(pack: dict[str, Any]) -> dict[str, Any]:
    """Copie du pack prête à générer : réponses en indices triés, questions groupées par niveau.

    À appeler seulement sur un pack validé (sans erreur).
    """
    questions = []
    for q in pack["questions"]:
        indices = sorted({indice_reponse(q, r) for r in q["reponses"]})
        questions.append({**q, "reponses": indices, "source": str(q["source"]).strip()})
    questions.sort(key=lambda q: q["niveau"])  # tri stable : l'ordre interne est gardé
    return {**pack, "questions": questions}
