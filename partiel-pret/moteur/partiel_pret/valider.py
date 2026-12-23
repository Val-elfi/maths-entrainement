"""Contrôles automatiques d'un pack. Une « erreur » bloque la génération, une « attention » non.

Chaque contrôle est une fonction `(Contexte) -> itérable de Probleme`, listée dans CONTROLES.
Pour en ajouter un : écrire la fonction, l'ajouter à la liste, ajouter un test.
"""

from __future__ import annotations

import html
import json
import re
import subprocess
from collections import Counter
from dataclasses import dataclass, field
from datetime import date
from typing import Any, Callable, Iterable, Iterator

from . import figures, latex
from . import pack as P
from .surete import analyser, probleme_libelle
from .texte import compter_dollars, decouper, formules, longueur_visible, normaliser

ERREUR = "erreur"
ATTENTION = "attention"

_ENTIER = re.compile(r"\d+")
_ID_SECTION = re.compile(r"^[A-Za-z][\w-]*$")
_INVISIBLES = re.compile(r"[\s\u200b-\u200d\u2060\ufeff]")
# « ressemble à un nombre » : 3 ; -2,5 ; 1/2 ; $\frac{1}{2}$ ; 50 % (balises et $ ignorés)
_NOMBRE = re.compile(r"^[-+−]?(\d+([.,]\d+)?(\s*/\s*\d+)?|\\[dt]?frac\{-?\d+\}\{\d+\})\s*(%|\\%)?$")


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
    katex_node: bool = False            # --strict : chaque formule rendue par le vrai KaTeX (node)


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
            if s.get("par_groupe"):
                lignes.append("Groupes : " + ", ".join(f"{k} : {v}" for k, v in s["par_groupe"].items()) + ".")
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


_champs_texte = P.champs_affiches  # la même liste que celle qui part dans la page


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
    if not _INVISIBLES.sub("", p["titre"]):
        yield Probleme("TITRE_VIDE", ERREUR, "le titre est vide.")
    if not p["meta"]["version"].strip():
        yield Probleme("META_VERSION", ATTENTION, "« meta.version » est vide.", "meta")
    ts = p.get("type_source", "page")
    if ts not in P.TYPES_SOURCE:
        yield Probleme("TYPE_SOURCE", ERREUR, f"« type_source » doit être l'un de : {', '.join(P.TYPES_SOURCE)}.")
    ns = p.get("niveau_scolaire")
    if ns is not None and ns not in P.NIVEAUX_SCOLAIRES:
        yield Probleme("NIVEAU_SCOLAIRE_INCONNU", ERREUR,
                       f"« niveau_scolaire » vaut « {ns} » ; valeurs permises : {', '.join(P.NIVEAUX_SCOLAIRES)}.")
    b = p["meta"].get("bareme_multi", P.BAREME_DEFAUT)
    if b not in P.BAREMES:
        yield Probleme("BAREME_INCONNU", ERREUR,
                       f"« meta.bareme_multi » vaut « {b} » ; valeurs permises : {', '.join(P.BAREMES)}.", "meta")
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
    for nom, nb in Counter(normaliser(n) for n in niveaux).items():
        if nb > 1:
            yield Probleme("NIVEAUX_EN_DOUBLE", ERREUR, f"nom de niveau répété {nb} fois : « {nom} ».")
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
        yield from _controle_source(q, ou, ctx.options.nb_pages, ctx.pack.get("type_source", "page"),
                                    len(ctx.pack["resume"]["sections"]))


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
    yield from _controle_reponse_ambigue(q, ou)


def _visible(option: str) -> str:
    return re.sub(r"<[^>]*>|\$|\\[,;:! ]|\s", "", option)


def _controle_reponse_ambigue(q: dict[str, Any], ou: str) -> Iterator[Probleme]:
    """Options numériques + réponse en indice : « 3 » veut-il dire l'option n° 4 ou l'option « 3 » ?"""
    entiers = [r for r in q["reponses"] if isinstance(r, int) and not isinstance(r, bool)]
    opts = [_visible(o) for o in q["options"]]
    if not entiers or not opts or not all(_NOMBRE.match(o) for o in opts):
        return
    for r in entiers:
        homonymes = [k for k, o in enumerate(opts) if o == str(r)]
        if homonymes and r not in homonymes:
            yield Probleme("REPONSE_AMBIGUE", ERREUR,
                           f"réponse {r} : indice (option « {q['options'][r] if 0 <= r < len(opts) else '?'} ») "
                           f"ou texte (option « {q['options'][homonymes[0]]} ») ? Écrire le texte exact de "
                           "la bonne option dans « reponses ».", ou)
            return
    yield Probleme("REPONSE_INDICE_OU_TEXTE", ATTENTION,
                   "options toutes numériques et réponse donnée en indice : réponse donnée en indice ou en "
                   "texte ? Écrire le texte exact de la bonne option dans « reponses ».", ou)


def _controle_source(q: dict[str, Any], ou: str, nb_pages: int | None, type_source: str,
                     nb_sections: int) -> Iterator[Probleme]:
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
    if type_source == "section":  # numéros = sections du résumé, pas pages du PDF
        hors = [x for x in nombres if not 1 <= x <= nb_sections]
        if hors:
            yield Probleme("SOURCE_HORS_DOCUMENT", ERREUR,
                           f"section(s) {', '.join(map(str, hors))} inexistante(s) (le résumé en a {nb_sections}).", ou)
    elif nb_pages is not None:
        hors = [x for x in nombres if not 1 <= x <= nb_pages]
        if hors:
            yield Probleme("SOURCE_HORS_DOCUMENT", ERREUR,
                           f"page(s) {', '.join(map(str, hors))} hors du cours ({nb_pages} pages).", ou)


def controle_latex(ctx: Contexte) -> Iterator[Probleme]:
    """Formules : contrôle syntaxique toujours ; rendu réel par KaTeX (node) avec --strict."""
    a_rendre: list[tuple[str, bool]] = []
    lieux: list[tuple[str, str]] = []
    for ou, nom, valeur, _ in _champs_texte(ctx.pack):
        if compter_dollars(valeur) % 2:
            yield Probleme("LATEX_DOLLARS_IMPAIRS", ERREUR,
                           f"{nom} : nombre impair de $ (formule mal fermée). Dollar littéral : écrire \\$.", ou)
            continue
        for seg in (s for s in decouper(valeur) if s.maths):
            pbs = latex.problemes_syntaxe(seg.texte)
            for code, message in pbs:
                yield Probleme(code, ERREUR, f"{nom} : « ${seg.texte}$ » : {message}", ou)
            if not pbs and (seg.texte, seg.affiche) not in a_rendre:
                a_rendre.append((seg.texte, seg.affiche))
                lieux.append((ou, nom))
    if not ctx.options.katex_node:
        return
    try:
        resultats = latex.rendre_avec_node(a_rendre)
    except (OSError, subprocess.SubprocessError, ValueError) as e:
        yield Probleme("LATEX_NON_VERIFIE", ATTENTION,
                       f"rendu KaTeX non vérifié ({e}) : seul le contrôle syntaxique a été fait. "
                       "Installer node, ou relire la page avec outils/verifier_page.mjs.")
        return
    for (f, _), (ou, nom), erreur in zip(a_rendre, lieux, resultats):
        if erreur:
            yield Probleme("LATEX_KATEX", ERREUR, f"{nom} : KaTeX ne sait pas afficher « ${f}$ » : {erreur}", ou)


def controle_html(ctx: Contexte) -> Iterator[Probleme]:
    """Même analyse que la génération (surete.py) : liste blanche, aucun attribut sauf class."""
    for ou, nom, valeur, nature in _champs_texte(ctx.pack):
        if nature == P.LIBELLE:
            if message := probleme_libelle(valeur):
                yield Probleme("LIBELLE_HTML", ERREUR, f"{nom} : {message}", ou)
        elif nature in (P.HTML, P.HTML_LIENS):
            for code, message in analyser(valeur, liens=nature == P.HTML_LIENS).problemes:
                yield Probleme(code, ERREUR, f"{nom} : {message}", ou)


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
        if "figure" in q:  # même énoncé, autre figure (« Quelle est l'abscisse de A ? ») : pas un doublon
            cle += "|" + json.dumps(q["figure"], sort_keys=True, ensure_ascii=False)
        if cle in vus:
            yield Probleme("QUESTION_EN_DOUBLE", ATTENTION, f"identique à la question {vus[cle] + 1}.", _q_ou(i, q))
        else:
            vus[cle] = i


# ---------------------------------------------------------------- questions autonomes (relecture du 22/12)
# Deux défauts de fabrication invisibles aux autres contrôles :
# 1. citer une option par sa PLACE (« la dernière option », « la 3e est … », « réponse B ») : la page
#    mélange les options, la place ne veut rien dire (et 18 renvois sur 22 étaient déjà faux) ;
# 2. un énoncé « Même graphe : … » sans les données : insoluble en partiel blanc (tirage au hasard).

_ORD = (r"(?:premi[eè]re?s?|deuxi[eè]mes?|secon(?:de?s?|ds?)|troisi[eè]mes?|quatri[eè]mes?|cinqui[eè]mes?"
        r"|sixi[eè]mes?|(?:avant-)?derni[eè]re?s?"
        r"|(?:[1-9]|1[0-2])(?:ers?|res?|ères?|èmes?|emes?|es?|è|ndes?|nds?))")
_NOMS_SAUF_CHOIX = r"(?:options?|r[ée]ponses?|propositions?|affirmations?|assertions?|items?|distracteurs?)"
_NOMS = rf"(?:{_NOMS_SAUF_CHOIX}|choix)"
_ADJ = r"(?:(?:bonnes?|mauvaises?|fausses?|justes?|autres?)\s+)?"
_FIN = r"(?![\w'])"
# verbes qui suivent un ordinal employé seul (« la dernière oublie »), sans les mots aussi noms (reste, compte…)
_V1 = (r"(?:est|ne|serait|était|donne|oublie|confond|décrit|définit|applique|divise|multiplie|inverse"
       r"|correspond|calcule|prend|ajoute|retire|ignore|utilise|néglige|suppose|un|une)")
_V2 = (r"(?:sont|ne|seraient|étaient|donnent|oublient|confondent|décrivent|définissent|appliquent"
       r"|divisent|multiplient|inversent|correspondent|calculent|prennent|ajoutent|retirent|ignorent|utilisent"
       r"|négligent|supposent|font|ont)")
# Énoncé, explication et options. Pas de faux positif sur « la 1re ligne », « le premier terme », « la 3e colonne »,
# « Parmi les propositions suivantes », « Proposition 3 du cours » (testé sur les 1 724 questions existantes).
_PLACE = re.compile("|".join([
    rf"(?<![\w-]){_ORD}\s+{_ADJ}{_NOMS_SAUF_CHOIX}{_FIN}",                       # la 3e option, la dernière réponse
    rf"(?<![\w-]){_ORD}\s+{_ADJ}choix(?!\s+(?:de|d'|du|des|pour|parmi)\b)",      # le dernier choix (pas « 1er choix de »)
    rf"(?<![\w-]){_NOMS}\s+(?:n°\s*|numéro\s*)?\(?(?-i:[A-F])\)?(?![\w'])",      # réponse B, option (C) — majuscule
    rf"(?<![\w-])(?:options?|choix)\s+(?:n°\s*|numéro\s*)?\(?[1-6]\)?(?![\w,.])",   # option 3
    rf"(?<![\w-])(?:r[ée]ponses?|propositions?|affirmations?)\s+(?:n°|numéro)\s*[1-6]{_FIN}",
    rf"(?<![\w-]){_NOMS}\s+du\s+milieu{_FIN}",
    rf"(?<![\w-]){_NOMS}[^.;:?!]{{0,40}}?\ben\s+{_ORD}\s+(?:position|place){_FIN}",
    rf"(?<![\w-]){_NOMS}\s+(?:\w+\s+)?(?:est|était|serait)\s+(?:la|le)\s+{_ORD}{_FIN}",  # la bonne réponse est la 3e
    rf"(?<![\w-])(?:{_NOMS}|celles?|les\s+(?:deux|trois))\s+(?:ci-dessus|ci-dessous|pr[ée]c[ée]dente?s){_FIN}",
]), re.I)
# Ordinal employé seul : seulement dans l'explication (« la 3e est la binomiale », « les deux dernières : … »).
_PLACE_ELLIPSE = re.compile("|".join([
    rf"(?<![\w-])(?:la|le|seule\s+la|seul\s+le)\s+{_ORD}(?:\s+et\s+(?:la\s+|le\s+)?{_ORD})?\s+(?:n'|{_V1}(?!\w))",
    rf"(?<![\w-])les\s+(?:(?:deux|trois|quatre|[2-4])\s+)?(?:{_ORD}|suivante?s|pr[ée]c[ée]dente?s)"
    rf"(?:\s+et\s+(?:la\s+|le\s+|les\s+)?{_ORD})?(?:\s+(?:n'|{_V2}(?!\w))|\s*[:;])",
]), re.I)
_SUP_ORDINAL = re.compile(r"<sup>\s*(er|re|ère|e|ème|nde?)\s*</sup>", re.I)
_BALISE = re.compile(r"<[^>]*>")


def _texte_visible(s: str) -> str:
    """Texte lu par l'élève, approché : formules → « § », balises retirées, apostrophes droites."""
    s = _SUP_ORDINAL.sub(r"\1", s)  # 3<sup>e</sup> → 3e
    s = "".join(" § " if seg.maths else seg.texte for seg in decouper(s))
    s = html.unescape(_BALISE.sub(" ", s)).replace("’", "'").replace("\u00a0", " ")
    return re.sub(r"\s+", " ", s)


def renvois_de_place(s: str, explication: bool = False) -> list[str]:
    """Extraits de `s` qui désignent une option par sa place (vide si aucun)."""
    t = _texte_visible(s)
    trouves = [m.group(0).strip() for m in _PLACE.finditer(t)]
    if explication:
        trouves += [m.group(0).strip() for m in _PLACE_ELLIPSE.finditer(t)]
    return trouves


def controle_renvoi_de_place(ctx: Contexte) -> Iterator[Probleme]:
    for i, q in _questions(ctx):
        textes = [("énoncé", q["enonce"], False), ("explication", q["explication"], True)]
        textes += [(f"option {k + 1}", o, False) for k, o in enumerate(q["options"])]
        for nom, valeur, explication in textes:
            for extrait in renvois_de_place(valeur, explication)[:1]:
                yield Probleme("OPTION_DESIGNEE_PAR_SA_PLACE", ERREUR,
                               f"{nom} : « {extrait} » désigne une option par sa place, or la page mélange les "
                               "options. Nommer l'option par son contenu (ex. : « $e^{-3t}$ oublie le facteur $a$ »).",
                               _q_ou(i, q))


_OUVERTURE = re.compile(
    r"^\s*(?:(?:(?:toujours\s+)?(?:avec|pour|dans|sur|de)\s+)?(?:le|la|les|l'|ce|cette|ces)?\s*m[êe]mes?"
    r"|reprendre|reprenons|on\s+reprend|suite\s+(?:de|du|des|à)|toujours\s+(?:avec|pour|dans|sur))(?!\w)", re.I)
_MEME_QUESTION = re.compile(r"^\s*(?:la\s+)?m[êe]me\s+question", re.I)  # la question elle-même manque
_RENVOI_PRECEDENT = re.compile(r"(?<![\w-])(?:question|exercice|exemple|énoncé|cas)s?\s+pr[ée]c[ée]dente?s?(?!\w)", re.I)
_DEBUT_QUESTION = re.compile(
    r"\?|(?<![\w-])(?:que|qu'|quel(?:le)?s?|combien|comment|pourquoi|lequel|laquelle|lesquel(?:le)?s|où|quand"
    r"|peut-on|parmi|calculer|donner|déterminer|indiquer|trouver)(?!\w)", re.I)
_SEPARATEUR = re.compile(r"(?<!\d)[.:;](?!\d)")
_ETIQUETTE = re.compile(r"(?i)\b(exemple|exercice|figure|graphe|tableau|question|cas|partie|matrice|automate"
                        r"|arbre|grammaire|système|réseau|diapos?|pages?|p\.|td|tp|chapitre|section|définition"
                        r"|théorème|propriété|remarque)\s+(?:n°\s*)?\d+\b")  # « Exemple 1 », « diapo 18 » : pas des données
_TABLEAU = re.compile(r"<(?:table|ul|ol|pre)\b", re.I)
_NOMBRE_TEXTE = re.compile(r"\d+(?:[.,]\d+)?")
_DECOR = re.compile(r"\\(?:math[a-z]+|bm|boldsymbol|hat|bar|tilde|vec|overline|operatorname|text)(?![A-Za-z])|[{}\s]")
_SYMBOLE_SEUL = re.compile(r"(?:\\[A-Za-z]+|[A-Za-z])(?:[_^](?:\\[A-Za-z]+|\w+))*'*")  # $A$, $\mathcal B_2$, $s_3$


def _masquer_formules(s: str) -> str:
    """Même longueur que `s`, formules (délimiteurs compris) remplacées par des « § »."""
    return "".join("§" * (len(seg.texte) + (4 if seg.affiche else 2)) if seg.maths else seg.texte
                   for seg in decouper(s))


def _a_des_donnees(s: str) -> bool:
    """Données redonnées : un tableau, au moins 2 nombres, ou une formule qui n'est pas un simple nom ($A$)."""
    if _TABLEAU.search(s):
        return True
    segs = decouper(_ETIQUETTE.sub(r"\1", s))
    texte = html.unescape(_BALISE.sub(" ", "".join(" " if seg.maths else seg.texte for seg in segs)))
    if len(_NOMBRE_TEXTE.findall(texte)) >= 2:
        return True
    return any(not _SYMBOLE_SEUL.fullmatch(_DECOR.sub("", seg.texte)) for seg in segs if seg.maths)


def enonce_dependant(enonce: str) -> str | None:
    """Amorce fautive si l'énoncé renvoie à une autre question sans redonner de données, sinon None.

    Heuristique : « Même … », « Avec le même … », « Reprendre l'exemple … », « Suite de … », « question
    précédente ». Le contexte (avant la question proprement dite, « Même Exemple 1 : » compris) doit contenir
    des données ; une formule réduite à un nom ($A$) ou une étiquette (« Exemple 1 ») n'en est pas.
    """
    if m := _MEME_QUESTION.match(enonce):
        return m.group(0).strip()
    if m := _RENVOI_PRECEDENT.search(enonce):
        return None if _a_des_donnees(enonce) else m.group(0).strip()
    if not (m := _OUVERTURE.match(enonce)):
        return None
    reste = enonce[m.end():]
    if _TABLEAU.search(reste):
        return None
    masque = _masquer_formules(reste)
    seps = list(_SEPARATEUR.finditer(masque))
    q = _DEBUT_QUESTION.search(masque, seps[-1].end() if seps else 0)
    contexte = reste[:q.start() if q else len(reste)]
    return None if _a_des_donnees(contexte) else m.group(0).strip()


# Renvoi à un objet du cours (relecture n°2 : 11 des 12 défauts importants) : « l'exemple 12 », « l'Exemple 1 »,
# « l'automate du cours », « la grammaire du français du cours », « vue en cours », « exercice 3 du TD »,
# « plus haut ». Signalé seulement si l'énoncé ne redonne pas les données (même règle que « Même … »).
# (« fonction de coût du cours », « grammaire rationnelle au sens du cours » : définitions, pas des données.)
_OBJETS = (r"exemples?|exercices?|automates?|AF[ND]D?|AFND|grammaires?|graphes?|arbres?|matrices?|codes?|programmes?"
           r"|algorithmes?|tableaux?|figures?|réseaux?|systèmes?|schémas?|machines?|circuits?")
_RENVOI_COURS = re.compile("|".join([
    r"(?<![\w-])(?:exemple|exercice|ex\.)s?\s+(?:n°\s*)?\d+[a-z]?(?!\w)",                # Exemple 12, exercice 3
    r"(?<![\w-])(?:l'|cet\s+)(?:exemple|exercice)(?:\s+(?:n°\s*)?\d+)?(?!\w)(?!\s+(?:suivant|ci-dessous))",       # l'exemple, cet exercice
    rf"(?<![\w-])(?:{_OBJETS})(?:\s+(?!au\s+sens)[\w'§-]+){{0,4}}?\s+(?:du|des|de\s+la|en)\s+(?:cours|td|tp|diapos?|poly)(?!\w)",
    r"(?<![\w-])vue?s?\s+(?:en|au|dans\s+le)\s+(?:cours|td|tp)(?!\w)",
    r"(?<![\w-])(?:(?:vue?s?|donnée?s?|que|comme|cités?)\s+plus\s+haut|ci-dessus)(?!\w)",
]), re.I)


_PARENTHESES = re.compile(r"\([^()]*\)")


def _donnees_recopiees(s: str) -> bool:
    """Exemple du cours recopié : un tableau, au moins 3 formules ou au moins 3 nombres (« Exemple 12 », « diapo 18 »
    ne comptent pas). Plus exigeant que pour « Même … » : l'énoncé contient aussi la question ($01c10$, $N(M)$)."""
    if _TABLEAU.search(s):
        return True
    segs = decouper(_ETIQUETTE.sub(r"\1", s))
    texte = html.unescape(_BALISE.sub(" ", "".join(" " if seg.maths else seg.texte for seg in segs)))
    nombres = len(_NOMBRE_TEXTE.findall(texte)) + sum(len(_NOMBRE_TEXTE.findall(seg.texte)) for seg in segs if seg.maths)
    return sum(seg.maths for seg in segs) >= 3 or nombres >= 3


# Objet nommé par son contenu juste après le renvoi : « l'automate du cours qui reconnaît $…$ »,
# « l'automate $\omega c\omega^R$ du cours », « l'exemple « exactement trois $a$ » » : décrit, pas un renvoi.
_DECRIT = re.compile(r"^\s*(?:§|«|qui\b|pour\b|reconnaissant\b|de\s+§|sur\s+§)", re.I)


def renvoi_au_cours(enonce: str) -> str | None:
    """Extrait fautif si l'énoncé renvoie à un exemple, exercice, automate, grammaire… du cours (ou « plus
    haut ») sans recopier ses données, sinon None. Ne comptent pas : « par exemple », une simple référence entre
    parenthèses (« (exemple 9) », « (TD1, exercice 4) ») et « au sens du cours »."""
    t = _PARENTHESES.sub(lambda m: " " if _RENVOI_COURS.search(m.group(0)) and not re.search(
        r"(?i)\b(?:du|en)\s+cours\b", m.group(0)) else m.group(0), _texte_visible(enonce))
    for m in _RENVOI_COURS.finditer(t):
        if "§" in m.group(0) or _DECRIT.match(t[m.end():]):
            continue
        return None if _donnees_recopiees(enonce) else m.group(0).strip()
    return None


def controle_enonce_autonome(ctx: Contexte) -> Iterator[Probleme]:
    for i, q in _questions(ctx):
        if isinstance(q.get("figure"), dict):  # la figure redonne les données (droite, courbe, triangle…)
            continue
        if amorce := enonce_dependant(q["enonce"]):
            yield Probleme("ENONCE_DEPENDANT", ATTENTION,
                           f"l'énoncé commence par « {amorce} » sans redonner les données : insoluble en partiel "
                           "blanc et dans « revoir mes erreurs » (questions tirées au hasard). Redonner les données "
                           "(graphe, matrice, valeurs…) dans l'énoncé.", _q_ou(i, q))
        elif renvoi := renvoi_au_cours(q["enonce"]):
            yield Probleme("ENONCE_DEPENDANT", ATTENTION,
                           f"l'énoncé renvoie à « {renvoi} » sans en redonner les données : l'élève n'a pas le cours "
                           "sous les yeux en partiel blanc. Recopier l'exemple dans l'énoncé (données, règles, "
                           "transitions, code).", _q_ou(i, q))


def controle_groupes(ctx: Contexte) -> Iterator[Probleme]:
    """Champ facultatif « groupe » (ex. chapitre) et libellé de l'épreuve chronométrée : textes courts."""
    lib = ctx.pack["meta"].get("libelle_examen")
    if isinstance(lib, str) and len(" ".join(lib.split())) > P.LIBELLE_EXAMEN_MAX:
        yield Probleme("LIBELLE_EXAMEN_LONG", ERREUR, f"« meta.libelle_examen » dépasse {P.LIBELLE_EXAMEN_MAX} "
                       "caractères (il nomme un onglet).", "meta")
    avec, sans = 0, 0
    for i, q in _questions(ctx):
        if "groupe" not in q:
            sans += 1
            continue
        g = P.groupe(q)
        if g is None:
            yield Probleme("GROUPE_VIDE", ERREUR, "« groupe » vide (retirer le champ ou le remplir).", _q_ou(i, q))
            sans += 1
            continue
        avec += 1
        if len(g) > P.GROUPE_MAX:
            yield Probleme("GROUPE_LONG", ERREUR, f"groupe de {len(g)} caractères (max {P.GROUPE_MAX}) : "
                           f"un nom court, ex. « Chapitre 3 · Suites ».", _q_ou(i, q))
    if not avec:
        return
    if sans:
        yield Probleme("GROUPE_MANQUANT", ATTENTION, f"{sans} question(s) sans « groupe » alors que {avec} en ont un : "
                       f"elles formeront le groupe « {P.GROUPE_SANS} » au partiel blanc.")
    noms = P.groupes(ctx.pack)
    for forme, nb in Counter(normaliser(g) for g in noms).items():
        if nb > 1:
            proches = [g for g in noms if normaliser(g) == forme]
            yield Probleme("GROUPES_PROCHES", ATTENTION, "groupes presque identiques (faute de frappe ?) : "
                           + ", ".join(f"« {g} »" for g in proches) + ".")
    compte = Counter(P.groupe(q) or P.GROUPE_SANS for q in ctx.pack["questions"])
    for g in noms:
        if compte[g] == 1:
            yield Probleme("GROUPE_UNE_QUESTION", ATTENTION, f"le groupe « {g} » n'a qu'une question "
                           "(elle sera posée à chaque partiel blanc).")


FIGURES_PAR_SECTION = 12


def controle_figures(ctx: Contexte) -> Iterator[Probleme]:
    """Figures (1.6) : même lecture que la génération (figures.lire) ; repères [[figure:…]] du résumé."""
    for i, q in _questions(ctx):
        if "figure" in q:
            for gravite, code, message in figures.lire(q["figure"])[1]:
                yield Probleme(code, gravite, message, _q_ou(i, q))
    for k, s in enumerate(ctx.pack["resume"]["sections"]):
        ou = f"résumé, section {k + 1}"
        figs = s.get("figures", [])
        if len(figs) > FIGURES_PAR_SECTION:
            yield Probleme("FIGURE_TAILLE", ERREUR, f"{len(figs)} figures, {FIGURES_PAR_SECTION} au plus par section.", ou)
        noms: dict[str, int] = {}
        for j, fig in enumerate(figs):
            for gravite, code, message in figures.lire(fig, f"figure {j + 1}")[1]:
                yield Probleme(code, gravite, message, ou)
            for nom in {str(j + 1), figures.cle(fig, j)}:
                if nom in noms and noms[nom] != j:
                    yield Probleme("FIGURE_RENVOI", ERREUR, f"deux figures s'appellent « {nom} ».", ou)
                noms[nom] = j
        vus: set[str] = set()
        for r in figures.renvois(s["contenu"]):
            if r not in noms:
                yield Probleme("FIGURE_RENVOI", ERREUR, f"[[figure:{r}]] : aucune figure n° {r} ni d'« id » {r} "
                               f"dans « figures » de cette section ({len(figs)} figure(s)).", ou)
            elif noms[r] in vus:
                yield Probleme("FIGURE_RENVOI", ATTENTION, f"[[figure:{r}]] placée deux fois.", ou)
            else:
                vus.add(noms[r])


CONTROLES: list[Callable[[Contexte], Iterable[Probleme]]] = [
    controle_entete, controle_resume, controle_niveaux, controle_questions,
    controle_latex, controle_html, controle_longueurs, controle_positions, controle_doublons,
    controle_niveau_scolaire, controle_renvoi_de_place, controle_enonce_autonome, controle_groupes,
    controle_figures,
]


def statistiques(pack: dict[str, Any]) -> dict[str, Any]:
    niveaux = pack.get("niveaux") or []
    qs = pack.get("questions") or []
    compte = Counter(q["niveau"] for q in qs if isinstance(q, dict) and isinstance(q.get("niveau"), int))
    return {
        "nb_questions": len(qs),
        "par_niveau": {str(n): compte.get(k, 0) for k, n in enumerate(niveaux)},
        "multi": sum(1 for q in qs if isinstance(q, dict) and q.get("multi") is True),
        **({"par_groupe": dict(gr)} if (gr := Counter(P.groupe(q) or P.GROUPE_SANS for q in qs if isinstance(q, dict)))
           and any(isinstance(q, dict) and P.groupe(q) for q in qs) else {}),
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
