"""pack.json → une page HTML en un seul fichier (même design et mêmes fonctions que la page de référence).

Le gabarit (gabarit/page.html) est la page de référence dont on a retiré le contenu :
CSS et JavaScript identiques, données injectées à la place de {{DONNEES}}.
"""

from __future__ import annotations

import hashlib
import html
import json
import re
from importlib import resources
from pathlib import Path
from typing import Any

from . import __version__, figures, katex
from . import pack as P
from .markdown import vers_html
from .surete import analyser, echapper, nettoyer, texte_seul
from .texte import slug
from .valider import Options, Rapport, valider


class PackInvalide(Exception):
    def __init__(self, rapport: Rapport):
        super().__init__(rapport.texte())
        self.rapport = rapport


_SCRIPT_PAGE = re.compile(r"<script>([^<]*?\{\{DONNEES\}\}.*?)</script>", re.S)


def _gabarit() -> str:
    return resources.files("partiel_pret").joinpath("gabarit/page.html").read_text(encoding="utf-8")


def _json_pour_script(donnees: Any) -> str:
    """JSON sûr à l'intérieur d'une balise <script> (aucun « </script> » possible)."""
    texte = json.dumps(donnees, ensure_ascii=False, separators=(",", ":"))
    return (texte.replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")
            .replace("\u2028", "\\u2028").replace("\u2029", "\\u2029"))


def cle_stockage(pack: dict[str, Any]) -> str:
    """Clé localStorage propre au pack : change si les questions changent (progression remise à zéro)."""
    # « groupe » et « figure » exclus : ranger des questions en chapitres ou ajouter une figure qui illustre
    # l'énoncé ne remet pas la progression à zéro.
    questions = [{k: v for k, v in q.items() if k not in ("groupe", "figure")} for q in pack["questions"]]
    empreinte = hashlib.sha256(
        json.dumps([questions, pack["meta"].get("version")], sort_keys=True, ensure_ascii=False).encode()
    ).hexdigest()[:10]
    return f"partiel-pret:{slug(pack['titre'])}:{empreinte}"


_BALISE_TABLE = re.compile(r"<table\b|</table>")
_DEJA_DEFILANT = '<div class="scroll">'
_TH_VIDE = re.compile(r"<th>(\s*)</th>")


def tableaux_accessibles(fragment: str) -> str:
    """Tableaux d'un HTML déjà nettoyé (résumé, énoncé, explication) :
    - chaque tableau de premier niveau dans <div class="scroll"> (défilement horizontal propre au tableau) : sinon,
      à 320 px (zoom 400 %), un tableau large dépasse et sa fin est coupée (body{overflow-x:clip}) — WCAG 1.4.10 ;
      tableau déjà dans un tel conteneur (Markdown) : inchangé ;
    - case d'en-tête vide (coin d'un tableau à double entrée) → <td> : un <th> sans nom gêne la lecture des
      en-têtes par les lecteurs d'écran (WCAG 1.3.1)."""
    fragment = _TH_VIDE.sub(r"<td>\1</td>", fragment)
    morceaux, pos, prof, enveloppe = [], 0, 0, False
    for m in _BALISE_TABLE.finditer(fragment):
        morceaux.append(fragment[pos:m.start()])
        pos = m.end()
        if m.group(0) != "</table>":
            if prof == 0:
                enveloppe = not "".join(morceaux).rstrip().endswith(_DEJA_DEFILANT)
                if enveloppe:
                    morceaux.append(_DEJA_DEFILANT)
            prof += 1
            morceaux.append(m.group(0))
        else:
            morceaux.append(m.group(0))
            prof = max(0, prof - 1)
            if prof == 0 and enveloppe:
                morceaux.append("</div>")
                enveloppe = False
    morceaux.append(fragment[pos:])
    if enveloppe:  # tableau jamais fermé : on referme quand même le conteneur
        morceaux.append("</div>")
    return "".join(morceaux)


def donnees_qcm(pack: dict[str, Any], groupes: list[str] | None = None) -> dict[str, Any]:
    """Format compact attendu par le JavaScript de la page (identique à la référence).

    Ajouts : `gr` (noms des groupes, échappés) et `g` (indice du groupe de chaque question) seulement si le pack a
    des groupes, dans l'ordre de `groupes` (ordre du pack avant normalisation) ; `ex` (noms de l'épreuve
    chronométrée selon le public, échappés)."""
    noms = P.groupes(pack) if groupes is None else groupes
    d = {
        "levels": [f"Niveau {k + 1} · {echapper(n)}" for k, n in enumerate(pack["niveaux"])],
        "qs": [
            {
                "l": q["niveau"],
                "m": q["multi"],
                "q": tableaux_accessibles(nettoyer(q["enonce"])),
                "o": [nettoyer(o) for o in q["options"]],
                "a": q["reponses"],
                "e": tableaux_accessibles(nettoyer(q["explication"])),
                "s": echapper(q["source"]),
            }
            for q in pack["questions"]
        ],
        "key": cle_stockage(pack),
        # Titre et étiquette en texte brut (sans balise) pour l'index commun « partiel-pret:index » :
        # jamais insérés dans la page, affichés par textContent sur la page d'accueil privée.
        "t": analyser(pack["titre"]).texte,
        "et": analyser(pack["etiquette"]).texte if pack.get("etiquette")
        else f"{pack['niveau_etudes']} · {pack['matiere']}",
        "src": echapper(P.libelle_source(pack)),
        "bm": P.bareme(pack),
        "ex": {k: echapper(v) for k, v in P.libelles_examen(pack).items()},
    }
    if noms:
        d["gr"] = [echapper(g) for g in noms]
        for q, dq in zip(pack["questions"], d["qs"]):
            dq["g"] = noms.index(P.groupe(q) or P.GROUPE_SANS)
    # Figure (1.6) : SVG écrit par figures.py (textes du pack échappés), seulement si la question en a une valide.
    for q, dq in zip(pack["questions"], d["qs"]):
        if "figure" in q and (f := figures.html(q["figure"])):
            dq["f"] = f
    return d


# Barème des questions ☘ affiché dans la page (textes fixes : aucun texte du pack). (court, complet)
TEXTES_BAREME = {
    "partiel": ("<br>☘ notées en points partiels",
                "Barème des questions ☘ : avec k bonnes réponses et f fausses, chaque bonne case cochée "
                "rapporte 1/k point et chaque fausse case cochée en retire 1/f, sans descendre sous 0 "
                "(tout cocher rapporte 0). Exemple : 2 bonnes réponses sur 4, une seule bonne cochée → 0,5 point. "
                "Autres questions : 1 point si juste, 0 sinon."),
    "tout_ou_rien": ("<br>☘ notées tout ou rien",
                     "Barème des questions ☘ : 1 point seulement si toutes les bonnes cases, et elles seules, "
                     "sont cochées ; sinon 0. Autres questions : 1 point si juste, 0 sinon."),
}


LETTRES = "ABCDEFGHIJ"


def html_impression(donnees: dict[str, Any]) -> str:
    """Version imprimable (cachée à l'écran, montrée par @media print) : questions numérotées
    avec options A, B, C…, sans réponse ; puis le « Corrigé » (nouvelle page) avec lettres, texte des
    bonnes options et explication. Reçoit les données déjà nettoyées par donnees_qcm (surete.py),
    donc aucun texte du pack n'arrive ici sans être passé par echapper/nettoyer.
    La numérotation est celle du QCM (questions groupées par niveau)."""
    qs, niveaux = donnees["qs"], donnees["levels"]
    trefle = '<span class="clover" title="Plusieurs réponses possibles">☘</span>'
    parties = [f"<h2>Questions d'entraînement ({len(qs)})</h2>",
               '<p class="imp-consigne">Entoure la ou les bonnes réponses. '
               f'{trefle}= plusieurs réponses possibles ; pas de trèfle = une seule. Le corrigé est à la fin.</p>',
               f'<p class="imp-consigne">{TEXTES_BAREME[donnees.get("bm", P.BAREME_DEFAUT)][1]}</p>']
    niveau = None
    for k, q in enumerate(qs, 1):
        if q["l"] != niveau:
            niveau = q["l"]
            parties.append(f"<h3>{niveaux[niveau]}</h3>")
        options = "".join(f"<li>{o}</li>" for o in q["o"])
        parties.append(f'<div class="imp-q"><div class="imp-enonce"><b>{k}.</b> {trefle if q["m"] else ""}{q["q"]}</div>{q.get("f", "")}'
                       f'<ol class="imp-opts">{options}</ol></div>')
    parties.append('<div class="imp-corrige"><h2>Corrigé</h2>')
    for k, q in enumerate(qs, 1):
        bonnes = " ; ".join(f"<b>{LETTRES[a]}</b> — {q['o'][a]}" for a in q["a"])
        parties.append(f'<div class="imp-c"><p><b>{k}.</b> {bonnes}</p>'
                       f'<div class="imp-e">{q["e"]} <small>{donnees["src"]} {q["s"]}</small></div></div>')
    parties.append("</div>")
    return "\n".join(parties)


def html_resume(pack: dict[str, Any]) -> str:
    sections = pack["resume"]["sections"]
    ids = [echapper(s.get("id", f"r-{k + 1}")) for k, s in enumerate(sections)]
    nav = "".join(
        f'<a href="#resume" data-go="{sid}">{nettoyer(s.get("nav", s["titre"]))}</a>'
        for sid, s in zip(ids, sections)
    )
    corps = []
    for sid, s in zip(ids, sections):
        # Contenu HTML du résumé : seul endroit où <a href="chemin relatif"> est permis (surete.lien_permis).
        contenu = (vers_html(s["contenu"]) if s.get("format") == "markdown"
                   else tableaux_accessibles(nettoyer(s["contenu"], liens=True)))
        if isinstance(s.get("figures"), list) or figures.renvois(contenu):
            # Figures (1.6) : [[figure:1]] / [[figure:id]] remplacés APRÈS nettoyage par le SVG du moteur.
            contenu = figures.placer(contenu, s.get("figures") if isinstance(s.get("figures"), list) else [])
        corps.append(f'<section id="{sid}">\n<h2>{nettoyer(s["titre"])}</h2>\n{contenu}\n</section>')
    return f'<div class="secnav scroll">{nav}</div>\n' + "\n\n".join(corps)


_RENVOIS = {
    "page": "Les numéros de page renvoient au PDF du cours.",
    "diapo": "Les numéros de diapo renvoient au PDF du cours.",
    "section": "Les numéros renvoient aux sections de l'onglet Résumé.",
    "programme": "Les références renvoient au programme officiel de mathématiques.",
}
# Supérieur (L1 → M2) : pas de programme national, les références citent maquettes, plans de cours…
RENVOI_SUPERIEUR = "Les références sous chaque correction renvoient aux documents de formation cités."
_URL_SURE = re.compile(r"^(https?://|/(?!/)|\./|\.\./|#)[^\s\"'<>]*$|^[\w.-]+\.html?(#[\w-]*)?$")


class LienInvalide(ValueError):
    pass


def lien_retour(texte: str, url: str) -> str:
    """Lien « ← … » du pied de page. Seuls http(s), chemins relatifs et ancres sont acceptés."""
    if not _URL_SURE.match(url):
        raise LienInvalide(f"lien de retour refusé : « {url} » (http(s)://…, chemin relatif ou #ancre seulement ; « //site » sans protocole refusé)")
    return f'<a href="{echapper(url)}">{echapper(texte)}</a>'


def html_pied(pack: dict[str, Any], pour: str | None, retour: tuple[str, str] | None = None,
              autonome: bool = True) -> str:
    meta = pack["meta"]
    type_source = pack.get("type_source", "page")
    lignes = []
    if retour:
        lignes.append(lien_retour(*retour))
    doc = meta.get("document_source")
    if doc:
        pages = f" ({meta['nb_pages']} pages)" if meta.get("nb_pages") else ""
        origine = "d'après" if type_source == "programme" else "tirés uniquement de"
        renvoi = RENVOI_SUPERIEUR if type_source == "programme" and P.superieur(pack) else _RENVOIS[type_source]
        lignes.append(f"Résumé et questions {origine} « {echapper(doc)} »{pages}. {renvoi}")
    lignes.append('<span class="verif">Vérifie toujours avec ton cours :</span> cette page aide à réviser, '
                  "elle ne remplace ni le cours ni l'enseignant, et une erreur reste possible.")
    client = (pour if pour is not None else meta.get("client", "")).strip()
    if client:
        lignes.append(f"Fait pour {echapper(client)} — usage personnel.")
    lignes.append(f"Version {echapper(meta['version'])} · {echapper(meta['date'])}.")
    if autonome:
        lignes.append(katex.MENTION_LICENCE)
    return "\n".join(f"<p>{l}</p>" for l in lignes)


def generer_html(pack: dict[str, Any], *, pour: str | None = None, forcer: bool = False,
                 options: Options | None = None, autonome: bool = True,
                 retour: tuple[str, str] | None = None) -> str:
    """Valide puis fabrique la page. Lève PackInvalide si le pack a des erreurs (sauf forcer=True).

    autonome=True : KaTeX et polices embarqués, aucun appel réseau (voir katex.py).
    retour=(texte, url) : lien facultatif en pied de page, ex. ("← Partiel Prêt", "../index.html").
    """
    rapport = valider(pack, options)
    if rapport.erreurs and not forcer:
        raise PackInvalide(rapport)
    groupes = P.groupes(pack) if isinstance(pack.get("questions"), list) else []  # ordre du pack, avant le tri par niveau
    pack = P.normaliser(pack)
    if pack.get("etiquette"):
        etiquette = nettoyer(pack["etiquette"])
    else:
        etiquette = f"{echapper(pack['niveau_etudes'])} · {echapper(pack['matiere'])}"
    gabarit = _gabarit()
    qcm = donnees_qcm(pack, groupes)
    donnees = _json_pour_script(qcm)
    scripts_katex = katex.scripts(autonome)
    # CSP : empreinte sha256 de chaque script inline (KaTeX + script de la page), calculée ici.
    script_page = _SCRIPT_PAGE.search(gabarit).group(1).replace("{{DONNEES}}", donnees)
    empreintes = [katex.empreinte(c) for c in katex.contenus_scripts(scripts_katex) + [script_page]]
    valeurs = {
        "TITRE_PAGE": texte_seul(pack["titre"]),
        "DESCRIPTION": html.escape(f"Page de révision : {analyser(pack['titre']).texte}. Résumé du cours et QCM corrigé."),
        "VERSION_MOTEUR": __version__,
        "TETE": katex.tete(autonome, empreintes),
        "SCRIPTS_KATEX": scripts_katex,
        "ETIQUETTE": etiquette,
        "TITRE": nettoyer(pack["titre"]),
        "SOUS_TITRE": nettoyer(pack.get("sous_titre", "")),
        "RESUME": html_resume(pack),
        "PIED": html_pied(pack, pour, retour, autonome),
        "IMPRESSION": html_impression(qcm),
        "DONNEES": donnees,
        "BAREME_COURT": TEXTES_BAREME[qcm["bm"]][0],
        "BAREME": TEXTES_BAREME[qcm["bm"]][1],
        "EXAMEN_NOM": qcm["ex"]["nom"],
        "EXAMEN_MIN": qcm["ex"]["min"],
    }
    # Remplacement en une passe : un {{NOM}} écrit dans le contenu n’est jamais réinterprété.
    page = re.sub(r"\{\{([A-Z_]+)\}\}", lambda m: valeurs[m.group(1)], gabarit)
    # Garde-fou : chaque script inline de la page doit avoir son empreinte dans la CSP.
    inconnus = [c for c in katex.contenus_scripts(page) if katex.empreinte(c) not in empreintes]
    if inconnus:
        raise RuntimeError(f"{len(inconnus)} script(s) inline sans empreinte CSP : gabarit modifié ?")
    return page


def generer_fichier(entree: str | Path, sortie: str | Path, **kwargs: Any) -> Path:
    page = generer_html(P.charger(entree), **kwargs)
    sortie = Path(sortie)
    sortie.parent.mkdir(parents=True, exist_ok=True)
    sortie.write_text(page, encoding="utf-8")
    return sortie
