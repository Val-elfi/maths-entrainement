"""Mini-Markdown → HTML pour les sections de résumé (aucune dépendance).

Sous-ensemble géré, volontairement petit :
  ## Titre / ### Titre      → <h3>
  - élément / * élément    → liste à puces
  1. élément               → liste numérotée
  | a | b |  + |---|---|   → tableau (1re ligne = en-tête)
  > texte                  → paragraphe mis en avant (classe « lead »)
  **gras**, *italique*, `code`
  ligne vide               → nouveau paragraphe
Les formules $…$ et $$…$$ sont protégées (jamais transformées). Tout HTML brut est échappé.
"""

from __future__ import annotations

import html
import re

from .texte import decouper, formule_collee, ouverture_collee, ponctuation_collee

_GRAS = re.compile(r"\*\*(.+?)\*\*")
_ITALIQUE = re.compile(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])")
_CODE = re.compile(r"`([^`]+)`")
_PUCE = re.compile(r"^\s*[-*]\s+(.*)$")
_NUMERO = re.compile(r"^\s*\d+[.)]\s+(.*)$")
_TITRE = re.compile(r"^#{2,4}\s+(.*)$")
_SEP_TABLEAU = re.compile(r"^\s*\|?\s*:?-{3,}:?\s*(\|\s*:?-{3,}:?\s*)*\|?\s*$")


def en_ligne(texte: str) -> str:
    """Mise en forme d'une ligne : échappement + gras/italique/code, formules intactes."""
    morceaux = []
    segments = decouper(texte)
    reste = 0  # caractères du segment texte déjà collés à la formule qui le précède
    ouv = ""   # « ou ( de la fin du segment texte, collé à la formule qui le suit
    for k, seg in enumerate(segments):
        if seg.maths:
            suite = segments[k + 1] if k + 1 < len(segments) and not segments[k + 1].maths else None
            colle, reste = ponctuation_collee(suite.texte) if suite else ("", 0)
            morceaux.append(formule_collee(seg, html.escape(colle, quote=False), html.escape(ouv, quote=False)))
            ouv = ""
            continue
        brut = seg.texte[reste:]
        reste = 0
        if k + 1 < len(segments) and not segments[k + 1].affiche:
            ouv, n_ouv = ouverture_collee(brut)
            brut = brut[:len(brut) - n_ouv]
        t = html.escape(brut, quote=False)
        codes: list[str] = []

        def _garder(m: re.Match) -> str:
            codes.append(f"<code>{m.group(1)}</code>")
            return f"\x00{len(codes) - 1}\x00"

        t = _CODE.sub(_garder, t)
        t = _GRAS.sub(r"<b>\1</b>", t)
        t = _ITALIQUE.sub(r"<i>\1</i>", t)
        t = re.sub(r"\x00(\d+)\x00", lambda m: codes[int(m.group(1))], t)
        morceaux.append(t)
    return "".join(morceaux)


def _cellules(ligne: str) -> list[str]:
    ligne = ligne.strip()
    if ligne.startswith("|"):
        ligne = ligne[1:]
    if ligne.endswith("|"):
        ligne = ligne[:-1]
    return [c.strip() for c in ligne.split("|")]


def vers_html(source: str) -> str:
    lignes = source.replace("\r\n", "\n").split("\n")
    sortie: list[str] = []
    paragraphe: list[str] = []
    i = 0

    def fermer_paragraphe() -> None:
        if paragraphe:
            sortie.append(f"<p>{en_ligne(' '.join(paragraphe))}</p>")
            paragraphe.clear()

    while i < len(lignes):
        ligne = lignes[i]
        if not ligne.strip():
            fermer_paragraphe()
            i += 1
            continue
        if m := _TITRE.match(ligne):
            fermer_paragraphe()
            sortie.append(f"<h3>{en_ligne(m.group(1).strip())}</h3>")
            i += 1
            continue
        if ligne.lstrip().startswith(">"):
            fermer_paragraphe()
            bloc = []
            while i < len(lignes) and lignes[i].lstrip().startswith(">"):
                bloc.append(lignes[i].lstrip()[1:].strip())
                i += 1
            sortie.append(f'<p class="lead">{en_ligne(" ".join(bloc))}</p>')
            continue
        if ligne.lstrip().startswith("|") and i + 1 < len(lignes) and _SEP_TABLEAU.match(lignes[i + 1]):
            fermer_paragraphe()
            entete = _cellules(ligne)
            i += 2
            corps = []
            while i < len(lignes) and lignes[i].lstrip().startswith("|"):
                corps.append(_cellules(lignes[i]))
                i += 1
            # Case d'en-tête vide (coin d'un tableau à double entrée) : <td>, pas un <th> sans nom (WCAG 1.3.1).
            th = "".join(f"<th>{en_ligne(c)}</th>" if c.strip() else "<td></td>" for c in entete)
            tr = "".join("<tr>" + "".join(f"<td>{en_ligne(c)}</td>" for c in r) + "</tr>" for r in corps)
            sortie.append(f'<div class="scroll"><table><thead><tr>{th}</tr></thead><tbody>{tr}</tbody></table></div>')
            continue
        for motif, balise in ((_PUCE, "ul"), (_NUMERO, "ol")):
            if motif.match(ligne):
                fermer_paragraphe()
                items = []
                while i < len(lignes) and (m := motif.match(lignes[i])):
                    items.append(m.group(1))
                    i += 1
                    # ligne de continuation indentée
                    while i < len(lignes) and lignes[i].startswith("  ") and lignes[i].strip() \
                            and not _PUCE.match(lignes[i]) and not _NUMERO.match(lignes[i]):
                        items[-1] += " " + lignes[i].strip()
                        i += 1
                sortie.append(f"<{balise}>" + "".join(f"<li>{en_ligne(x)}</li>" for x in items) + f"</{balise}>")
                break
        else:
            paragraphe.append(ligne.strip())
            i += 1
    fermer_paragraphe()
    return "\n".join(sortie)
