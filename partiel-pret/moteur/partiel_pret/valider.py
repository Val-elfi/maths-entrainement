"""Contrôles automatiques d'un pack. Une « erreur » bloque la génération, une « attention » non.

Chaque contrôle est une fonction `(Contexte) -> itérable de Probleme`, listée dans CONTROLES.
Pour en ajouter un : écrire la fonction, l'ajouter à la liste, ajouter un test.
"""

from __future__ import annotations

import re
from collections import Counter
from dataclasses import dataclass, field
from datetime import date
from typing import Any, Callable, Iterable, Iterator

from . import pack as P
from .texte import accolades_equilibrees, compter_dollars, formules, hors_formules, longueur_visible, normaliser

ERREUR = "erreur"
ATTENTION = "attention"

# Balises permises dans les questions (énoncé, options, explication).
BALISES_QUESTION = {"b", "strong", "i", "em", "code", "sub", "sup", "br", "span", "u", "small"}
# Motifs interdits partout (le HTML est injecté tel quel dans la page).
_DANGEREUX = re.compile(
    r"<\s*/?\s*(script|iframe|object|embed|style|link|meta|form|input|textarea|base|svg)\b"
    r"|\son[a-z]+\s*=|javascript\s*:",
    re.IGNORECASE,
)
_BALISE = re.compile(r"<\s*/?\s*([a-zA-Z][\w-]*)")
_ENTIER = re.compile(r"\d+")
_ID_SECTION = re.compile(r"^[A-Za-z][\w-]*$")


@dataclass(frozen=True)
class Probleme:
    code: str
    gravite: str
    message: str
    ou: str = "pack"


@dataclass
class Options:
    min_par_niveau: int = 5          # en dessous : attention
    nb_pages: int | None = None      # nombre de pages du cours (via texte.json) pour vérifier les sources
    ratio_longueur: float = 1.6      # bonne réponse ≥ ratio × moyenne des distracteurs : attention
    part_plus_longue_max: float = 0.40  # au-delà, la longueur trahit la réponse : erreur
    part_position_max: float = 0.50     # même position de bonne réponse trop souvent : attention


@dataclass
class Contexte:
    pack: dict[str, Any]
    options: Options


@dataclass
class Rapport:
    problemes: list[Probleme] = field(default_factory=list)
    stats: dict[str, Any] = field(default_factory=dict)

    @property
    def erreurs(self) -> list[Probleme]:
        return [p for p in self.problemes if p.gravite == ERREUR]

    @property
    def avertissements(self) -> list[Probleme]:
        return [p for p in self.problemes if p.gravite == ATTENTION]

    def bloquant(self, strict: bool = False) -> bool:
        return bool(self.erreurs or (strict and self.avertissements))

    def codes(self) -> set[str]:
        return {p.code for p in self.problemes}

    def texte(self) -> str:
        lignes = []
        s = self.stats
        if s:
            par = ", ".join(f"{k} : {v}" for k, v in s.get("par_niveau", {}).items())
            lignes.append(f"Pack : {s.get('nb_questions', 0)} questions ({par}).")
        for titre, liste in (("ERREURS (bloquantes)", self.erreurs), ("À VÉRIFIER", self.avertissements)):
            if liste:
                lignes.append(f"\n{titre} — {len(liste)}")
                lignes += [f"  [{p.code}] {p.ou} : {p.message}" for p in liste]
        if not self.erreurs:
            lignes.append("\nRésultat : OK, le pack peut être généré." if not self.avertissements
                          else "\nRésultat : OK pour générer, mais relis les points « À VÉRIFIER ».")
        else:
            lignes.append(f"\nRésultat : BLOQUÉ — corrige les {len(self.erreurs)} erreur(s) puis relance.")
        return "\n".join(lignes).strip()


# ---------------------------------------------------------------- outils

def _q_ou(i: int, q: dict[str, Any]) -> str:
    return f"question {i + 1}"


def _questions(ctx: Contexte) -> Iterator[tuple[int, dict[str, Any]]]:
    yield from enumerate(ctx.pack["questions"])


def _champs_texte(pack: dict[str, Any]) -> Iterator[tuple[str, str, str, str]]:
    """(où, nom du champ, valeur, nature) pour chaque texte affiché. nature ∈ entete/resume/question."""
    for nom in ("titre", "sous_titre", "etiquette"):
        if isinstance(pack.get(nom), str):
            yield "en-tête", nom, pack[nom], "entete"
    for k, s in enumerate(pack["resume"]["sections"]):
        ou = f"résumé, section {k + 1}"
        yield ou, "titre", s["titre"], "entete"
        if "nav" in s:
            yield ou, "nav", s["nav"], "entete"
        yield ou, "contenu", s["contenu"], "markdown" if s.get("format") == "markdown" else "resume"
    for i, q in enumerate(pack["questions"]):
        ou = _q_ou(i, q)
        yield ou, "énoncé", q["enonce"], "question"
        for k, o in enumerate(q["options"]):
            yield ou, f"option {k + 1}", o, "question"
        yield ou, "explication", q["explication"], "question"


# ---------------------------------------------------------------- structure

def _verifier_objet(obj: Any, champs: dict, obligatoires: tuple, ou: str) -> Iterator[Probleme]:
    if not isinstance(obj, dict):
        yield Probleme("STRUCTURE", ERREUR, "doit être un objet {…}.", ou)
        return
    for nom in obligatoires:
        if nom not in obj:
            yield Probleme("STRUCTURE", ERREUR, f"champ obligatoire « {nom} » absent.", ou)
    for nom, valeur in obj.items():
        if nom not in champs:
            yield Probleme("STRUCTURE", ERREUR, f"champ inconnu « {nom} » (faute de frappe ?).", ou)
            continue
        attendu = champs[nom]
        types = attendu if isinstance(attendu, tuple) else (attendu,)
        bool_interdit = bool not in types and isinstance(valeur, bool)
        if bool_interdit or not isinstance(valeur, types):
            noms = " ou ".join(_NOMS_TYPES[t] for t in types)
            yield Probleme("STRUCTURE", ERREUR, f"« {nom} » doit être {noms}.", ou)


_NOMS_TYPES = {str: "un texte", int: "un entier", bool: "true/false", list: "une liste", dict: "un objet"}


def controle_structure(ctx: Contexte) -> Iterator[Probleme]:
    p = ctx.pack
    yield from _verifier_objet(p, P.CHAMPS_PACK, P.OBLIGATOIRES_PACK, "pack")
    if isinstance(p.get("meta"), dict):
        yield from _verifier_objet(p["meta"], P.CHAMPS_META, P.OBLIGATOIRES_META, "meta")
    resume = p.get("resume")
    if isinstance(resume, dict):
        sections = resume.get("sections")
        if set(resume) - {"sections"}:
            yield Probleme("STRUCTURE", ERREUR, "« resume » ne contient que « sections ».", "résumé")
        if not isinstance(sections, list) or not sections:
            yield Probleme("STRUCTURE", ERREUR, "« resume.sections » doit être une liste non vide.", "résumé")
        else:
            for k, s in enumerate(sections):
                yield from _verifier_objet(s, P.CHAMPS_SECTION, P.OBLIGATOIRES_SECTION, f"résumé, section {k + 1}")
    niveaux = p.get("niveaux")
    if isinstance(niveaux, list):
        if not niveaux or not all(isinstance(n, str) and n.strip() for n in niveaux):
            yield Probleme("STRUCTURE", ERREUR, "« niveaux » doit être une liste de noms non vides.", "pack")
    questions = p.get("questions")
    if isinstance(questions, list):
        if not questions:
            yield Probleme("STRUCTURE", ERREUR, "aucune question.", "pack")
        for i, q in enumerate(questions):
            ou = f"question {i + 1}"
            yield from _verifier_objet(q, P.CHAMPS_QUESTION, P.OBLIGATOIRES_QUESTION, ou)
            if isinstance(q, dict):
                if isinstance(q.get("options"), list) and not all(isinstance(o, str) for o in q["options"]):
                    yield Probleme("STRUCTURE", ERREUR, "chaque option doit être un texte.", ou)
                if isinstance(q.get("reponses"), list) and not all(
                        isinstance(r, (int, str)) and not isinstance(r, bool) for r in q["reponses"]):
                    yield Probleme("STRUCTURE", ERREUR, "chaque réponse est un indice (0, 1…) ou le texte d'une option.", ou)


# ---------------------------------------------------------------- contrôles

def controle_entete(ctx: Contexte) -> Iterator[Probleme]:
    p = ctx.pack
    if p["format"] != P.FORMAT:
        yield Probleme("FORMAT_INCONNU", ERREUR, f"« format » doit valoir « {P.FORMAT} ».")
    if not p["titre"].strip():
        yield Probleme("TITRE_VIDE", ERREUR, "le titre est vide.")
    ts = p.get("type_source", "page")
    if ts not in P.TYPES_SOURCE:
        yield Probleme("TYPE_SOURCE", ERREUR, f"« type_source » doit être l'un de : {', '.join(P.TYPES_SOURCE)}.")
    ns = p.get("niveau_scolaire")
    if ns is not None and ns not in P.NIVEAUX_SCOLAIRES:
        yield Probleme("NIVEAU_SCOLAIRE_INCONNU", ERREUR,
                       f"« niveau_scolaire » vaut « {ns} » ; valeurs permises : {', '.join(P.NIVEAUX_SCOLAIRES)}.")
    d = p["meta"].get("date", "")
    try:
        date.fromisoformat(d)
    except ValueError:
        yield Probleme("META_DATE", ATTENTION, f"date « {d} » pas au format AAAA-MM-JJ.", "meta")


def controle_resume(ctx: Contexte) -> Iterator[Probleme]:
    vus: set[str] = set()
    for k, s in enumerate(ctx.pack["resume"]["sections"]):
        ou = f"résumé, section {k + 1}"
        if not s["titre"].strip():
            yield Probleme("SECTION_VIDE", ERREUR, "titre vide.", ou)
        if not s["contenu"].strip():
            yield Probleme("SECTION_VIDE", ERREUR, "contenu vide.", ou)
        if s.get("format", "html") not in P.FORMATS_SECTION:
            yield Probleme("SECTION_FORMAT", ERREUR, "« format » doit être « html » ou « markdown ».", ou)
        sid = s.get("id", f"r-{k + 1}")
        if not _ID_SECTION.match(sid):
            yield Probleme("SECTION_ID", ERREUR, f"identifiant « {sid} » invalide (lettres, chiffres, tirets).", ou)
        elif sid in vus:
            yield Probleme("SECTION_ID", ERREUR, f"identifiant « {sid} » utilisé deux fois.", ou)
        vus.add(sid)


def controle_niveaux(ctx: Contexte) -> Iterator[Probleme]:
    niveaux = ctx.pack["niveaux"]
    compte = Counter()
    precedent = -1
    desordre = False
    for i, q in _questions(ctx):
        n = q["niveau"]
        if not 0 <= n < len(niveaux):
            yield Probleme("NIVEAU_HORS_LIMITES", ERREUR,
                           f"niveau {n} inexistant (niveaux valides : 0 à {len(niveaux) - 1}).", _q_ou(i, q))
            continue
        compte[n] += 1
        desordre |= n < precedent
        precedent = n
    for k, nom in enumerate(niveaux):
        if compte[k] == 0:
            yield Probleme("NIVEAU_VIDE", ERREUR, f"le niveau « {nom} » n'a aucune question.")
        elif compte[k] < ctx.options.min_par_niveau:
            yield Probleme("NIVEAU_PEU_DE_QUESTIONS", ATTENTION,
                           f"le niveau « {nom} » n'a que {compte[k]} question(s) "
                           f"(minimum conseillé : {ctx.options.min_par_niveau}).")
    non_vides = [c for c in compte.values() if c]
    if non_vides and max(non_vides) > 3 * min(non_vides):
        yield Probleme("NIVEAUX_DESEQUILIBRES", ATTENTION,
                       f"répartition très inégale entre niveaux ({min(non_vides)} à {max(non_vides)} questions).")
    if desordre:
        yield Probleme("NIVEAUX_DESORDRE", ATTENTION,
                       "questions pas rangées par niveau : la page les regroupera (ordre interne gardé).")


def controle_questions(ctx: Contexte) -> Iterator[Probleme]:
    for i, q in _questions(ctx):
        ou = _q_ou(i, q)
        opts = q["options"]
        if not q["enonce"].strip():
            yield Probleme("ENONCE_VIDE", ERREUR, "énoncé vide.", ou)
        if not 2 <= len(opts) <= P.MAX_OPTIONS:
            yield Probleme("OPTIONS_NOMBRE", ERREUR, f"{len(opts)} option(s) : il en faut entre 2 et {P.MAX_OPTIONS}.", ou)
        for k, o in enumerate(opts):
            if not o.strip():
                yield Probleme("OPTION_VIDE", ERREUR, f"option {k + 1} vide.", ou)
        formes = Counter(normaliser(o) for o in opts if o.strip())
        for forme, nb in formes.items():
            if nb > 1:
                texte = next(o for o in opts if normaliser(o) == forme)
                yield Probleme("OPTIONS_EN_DOUBLE", ERREUR, f"option en double : « {texte} ».", ou)
        yield from _controle_reponses(q, ou)
        if not q["explication"].strip():
            yield Probleme("EXPLICATION_VIDE", ERREUR, "explication vide : chaque correction doit dire pourquoi.", ou)
        yield from _controle_source(q, ou, ctx.options.nb_pages, ctx.pack.get("type_source", "page"))


def _controle_reponses(q: dict[str, Any], ou: str) -> Iterator[Probleme]:
    rep = q["reponses"]
    n = len(q["options"])
    if not rep:
        yield Probleme("REPONSE_ABSENTE", ERREUR, "aucune bonne réponse indiquée.", ou)
        return
    indices = []
    for r in rep:
        k = P.indice_reponse(q, r)
        if k is None:
            yield Probleme("REPONSE_INTROUVABLE", ERREUR, f"la bonne réponse « {r} » ne correspond à aucune option.", ou)
        elif not 0 <= k < n:
            yield Probleme("REPONSE_HORS_LIMITES", ERREUR,
                           f"indice de réponse {k} hors limites (options numérotées de 0 à {n - 1}).", ou)
        else:
            indices.append(k)
    if len(set(indices)) < len(indices):
        yield Probleme("REPONSE_EN_DOUBLE", ERREUR, "la même bonne réponse est indiquée deux fois.", ou)
    uniques = set(indices)
    if not q["multi"] and len(uniques) > 1:
        yield Probleme("CHOIX_UNIQUE_PLUSIEURS_REPONSES", ERREUR,
                       f"question à choix unique (sans trèfle) mais {len(uniques)} bonnes réponses : "
                       "mettre « multi »: true ou garder une seule réponse.", ou)
    if q["multi"] and len(uniques) == 1:
        yield Probleme("MULTI_UNE_SEULE_REPONSE", ATTENTION,
                       "trèfle (plusieurs réponses possibles) mais une seule bonne réponse : voulu ?", ou)
    if q["multi"] and n and len(uniques) == n:
        yield Probleme("MULTI_TOUT_JUSTE", ATTENTION, "toutes les options sont justes : voulu ?", ou)


def _controle_source(q: dict[str, Any], ou: str, nb_pages: int | None, type_source: str) -> Iterator[Probleme]:
    source = str(q["source"]).strip()
    if not source:
        yield Probleme("SOURCE_ABSENTE", ERREUR, "source absente : indiquer la page, la diapo ou la partie du programme.", ou)
        return
    if type_source in P.SOURCES_SANS_NUMERO:
        if len(source) < 4:
            yield Probleme("SOURCE_ILLISIBLE", ERREUR,
                           f"référence au programme « {source} » trop vague (ex. « BO 2019, 1re spé, Second degré »).", ou)
        return
    nombres = [int(x) for x in _ENTIER.findall(source)]
    if not nombres:
        yield Probleme("SOURCE_ILLISIBLE", ERREUR, f"source « {source} » sans numéro de page.", ou)
        return
    if nb_pages is not None:
        hors = [x for x in nombres if not 1 <= x <= nb_pages]
        if hors:
            yield Probleme("SOURCE_HORS_DOCUMENT", ERREUR,
                           f"page(s) {', '.join(map(str, hors))} hors du cours ({nb_pages} pages).", ou)


def controle_latex(ctx: Contexte) -> Iterator[Probleme]:
    for ou, nom, valeur, _ in _champs_texte(ctx.pack):
        if compter_dollars(valeur) % 2:
            yield Probleme("LATEX_DOLLARS_IMPAIRS", ERREUR,
                           f"{nom} : nombre impair de $ (formule mal fermée). Dollar littéral : écrire \\$.", ou)
            continue
        for f in formules(valeur):
            if not accolades_equilibrees(f):
                yield Probleme("LATEX_ACCOLADES", ERREUR, f"{nom} : accolades déséquilibrées dans « ${f}$ ».", ou)


def controle_html(ctx: Contexte) -> Iterator[Probleme]:
    for ou, nom, valeur, nature in _champs_texte(ctx.pack):
        if nature == "markdown":
            continue  # le Markdown est échappé à la génération
        texte = hors_formules(valeur)
        if _DANGEREUX.search(texte):
            yield Probleme("HTML_INTERDIT", ERREUR, f"{nom} : HTML interdit (script, on…=, iframe…).", ou)
            continue
        if nature in ("question", "entete"):
            autres = {b.lower() for b in _BALISE.findall(texte)} - BALISES_QUESTION
            if autres:
                yield Probleme("BALISE_NON_AUTORISEE", ERREUR,
                               f"{nom} : balise(s) {', '.join(sorted(autres))} non autorisée(s) ici. "
                               "Un « < » de comparaison doit être dans une formule $…$.", ou)


def controle_longueurs(ctx: Contexte) -> Iterator[Probleme]:
    """La bonne réponse ne doit pas se reconnaître à sa longueur."""
    uniques = 0
    plus_longue = 0
    for i, q in _questions(ctx):
        if q["multi"] or len(q["options"]) < 3:
            continue
        k = P.indice_reponse(q, q["reponses"][0]) if q["reponses"] else None
        if k is None or not 0 <= k < len(q["options"]):
            continue
        longueurs = [longueur_visible(o) for o in q["options"]]
        bonne = longueurs[k]
        autres = [l for j, l in enumerate(longueurs) if j != k]
        uniques += 1
        if bonne > max(autres):
            plus_longue += 1
        moyenne = sum(autres) / len(autres)
        if bonne >= ctx.options.ratio_longueur * moyenne and bonne - moyenne >= 12:
            yield Probleme("OPTIONS_LONGUEUR_INEGALE", ATTENTION,
                           f"la bonne réponse ({bonne} caractères) est bien plus longue que les autres "
                           f"(moyenne {moyenne:.0f}) : ça donne la réponse.", _q_ou(i, q))
    if uniques >= 10 and plus_longue / uniques > ctx.options.part_plus_longue_max:
        yield Probleme("BONNE_REPONSE_SOUVENT_LA_PLUS_LONGUE", ERREUR,
                       f"dans {plus_longue}/{uniques} questions à choix unique ({plus_longue / uniques:.0%}), "
                       f"la bonne réponse est la plus longue (max toléré {ctx.options.part_plus_longue_max:.0%}) : "
                       "allonger les distracteurs ou raccourcir les bonnes réponses.")


def controle_positions(ctx: Contexte) -> Iterator[Probleme]:
    """Les options sont mélangées à l'affichage, mais un pack équilibré reste plus sûr (impression, export)."""
    positions = Counter()
    for _, q in _questions(ctx):
        if not q["multi"] and len(q["reponses"]) == 1:
            k = P.indice_reponse(q, q["reponses"][0])
            if k is not None:
                positions[k] += 1
    total = sum(positions.values())
    if total >= 8:
        pos, nb = positions.most_common(1)[0]
        if nb / total > ctx.options.part_position_max:
            yield Probleme("POSITION_REPONSE_DESEQUILIBREE", ATTENTION,
                           f"la bonne réponse est en position {pos + 1} dans {nb}/{total} questions. "
                           "Sans gravité (mélange à l'affichage) mais à équilibrer pour un export papier.")


# Commandes LaTeX trop lourdes pour le collège (6e–3e) : on préfère des écritures simples.
_LATEX_LOURD = re.compile(r"\\(operatorname|sum|prod|int|lim|mathbb|mathcal|begin|partial|nabla|infty|forall|exists)(?![A-Za-z])")


def controle_niveau_scolaire(ctx: Contexte) -> Iterator[Probleme]:
    """Au collège : pas de LaTeX lourd (le vocabulaire, lui, se relit à la main)."""
    if ctx.pack.get("niveau_scolaire") not in P.COLLEGE:
        return
    for ou, nom, valeur, _ in _champs_texte(ctx.pack):
        lourdes = sorted({m.group(1) for f in formules(valeur) for m in _LATEX_LOURD.finditer(f)})
        if lourdes:
            liste = ", ".join("\\" + c for c in lourdes)
            yield Probleme("LATEX_LOURD_COLLEGE", ATTENTION,
                           f"{nom} : notation(s) {liste} trop avancée(s) pour le collège.", ou)


def controle_doublons(ctx: Contexte) -> Iterator[Probleme]:
    vus: dict[str, int] = {}
    for i, q in _questions(ctx):
        cle = normaliser(q["enonce"]) + "|" + "|".join(sorted(normaliser(o) for o in q["options"]))
        if cle in vus:
            yield Probleme("QUESTION_EN_DOUBLE", ATTENTION, f"identique à la question {vus[cle] + 1}.", _q_ou(i, q))
        else:
            vus[cle] = i


CONTROLES: list[Callable[[Contexte], Iterable[Probleme]]] = [
    controle_entete, controle_resume, controle_niveaux, controle_questions,
    controle_latex, controle_html, controle_longueurs, controle_positions, controle_doublons,
    controle_niveau_scolaire,
]


def statistiques(pack: dict[str, Any]) -> dict[str, Any]:
    niveaux = pack.get("niveaux") or []
    qs = pack.get("questions") or []
    compte = Counter(q["niveau"] for q in qs if isinstance(q, dict) and isinstance(q.get("niveau"), int))
    return {
        "nb_questions": len(qs),
        "par_niveau": {str(n): compte.get(k, 0) for k, n in enumerate(niveaux)},
        "multi": sum(1 for q in qs if isinstance(q, dict) and q.get("multi") is True),
    }


def valider(pack: dict[str, Any], options: Options | None = None) -> Rapport:
    """Lance tous les contrôles. S'arrête après la structure si elle est fausse."""
    ctx = Contexte(pack, options or Options())
    rapport = Rapport(stats=statistiques(pack) if isinstance(pack, dict) else {})
    rapport.problemes = list(controle_structure(ctx))
    if rapport.erreurs:
        return rapport
    for controle in CONTROLES:
        rapport.problemes.extend(controle(ctx))
    return rapport
