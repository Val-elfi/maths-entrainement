"""Le SEUL chemin par lequel un texte du pack entre dans la page.

Deux traitements, rien d'autre :
- `echapper(s)` pour les libellés (matière, niveaux, sources, prénom…) : texte simple, tout est échappé ;
- `nettoyer(s)` pour les champs qui acceptent un peu de HTML (titre, énoncés, options, explications,
  résumé…) : LISTE BLANCHE analysée par html.parser (bibliothèque standard). La page ne reçoit que des
  balises reconstruites par ce module (`<b>`, `<p class="lead">`…) et du texte échappé : un navigateur ne
  peut donc jamais y lire une balise ou un attribut qui n'a pas été permis ici.

Les formules $…$ et $$…$$ sont mises de côté AVANT l'analyse (« $a<b$ » n'est pas une balise) et
remises en place, échappées, seulement dans le texte. Une formule à l'intérieur d'une balise (ex.
`<span title="$" onclick="…" x="$">`) est signalée et supprimée.

Exception unique : `nettoyer(s, liens=True)` (contenu des sections HTML du résumé seulement) garde aussi
`<a href="…">` quand `href` est un chemin relatif simple (`lien_permis` : caractères [A-Za-z0-9._/#-],
ni schéma, ni « // », ni « / » au début), href seul (aucun autre attribut, pas même class).

Figures (1.6) : elles ne passent PAS par ici. Le pack ne fournit que des nombres et des textes courts ; le SVG est
écrit par figures.py (balises et attributs fixes : figures.BALISES_SVG / ATTRIBUTS_SVG), chaque texte du pack y
entre par `echapper` (la légende par `nettoyer`). BALISES n'est donc pas élargie : `<svg>` venu du pack reste jeté.

`analyser(s)` fait le même travail que `nettoyer` et renvoie en plus la liste des problèmes (messages en
français) : c'est ce que lit le validateur. Validateur et générateur partagent donc exactement le même code.
"""

from __future__ import annotations

import html
import re
from dataclasses import dataclass, field
from html.parser import HTMLParser

from .texte import decouper, formule_collee, ouverture_collee, ponctuation_collee

# Balises permises (sans aucun attribut, sauf « class »).
BALISES = frozenset({
    "b", "i", "em", "strong", "code", "sub", "sup", "br", "small", "span",
    "p", "ul", "ol", "li", "table", "thead", "tbody", "tr", "th", "td",
    "div", "h3", "h4",  # mise en page du résumé (classes « steps », « formulas », « scroll », « lead »)
})
VIDES = frozenset({"br"})
# Balises dont le CONTENU est jeté aussi (pas seulement la balise).
_CONTENU_JETE = frozenset({"script", "style", "textarea", "title", "iframe", "noscript", "noembed",
                           "noframes", "xmp", "template", "svg", "math", "object", "plaintext"})
_CLASSE = re.compile(r"^[A-Za-z][\w-]*( +[A-Za-z][\w-]*)*$")
_MARQUE = re.compile("\ue000(\\d+)\ue001")
_PRIVES = re.compile("[\ue000\ue001]")
_DOLLAR_ENTITE = re.compile(r"&(#0*36|#[xX]0*24|dollar);")
_DEBUT_BALISE = re.compile(r"<[A-Za-z/!?]")
_LIBELLE_HTML = re.compile(r"<\s*[A-Za-z/!?]")
# Lien du résumé : chemin relatif simple. « : » impossible → aucun schéma (javascript:, data:, http:…) ;
# « // » (adresse sans protocole) et « / » au début (racine du disque en file://) refusés.
_LIEN = re.compile(r"[A-Za-z0-9._/#-]{1,300}")


# Codes des problèmes (repris tels quels par le validateur).
INTERDIT = "HTML_INTERDIT"              # attribut, formule dans une balise, <script>…
NON_AUTORISEE = "BALISE_NON_AUTORISEE"  # balise hors liste blanche
NON_FERMEE = "BALISE_NON_FERMEE"
COMMENTAIRE = "COMMENTAIRE_HTML"        # <!-- -->, <!…>, <?…?>


@dataclass
class Analyse:
    html: str
    problemes: list[tuple[str, str]]  # (code, message en français) = field(default_factory=list)
    texte: str = ""  # contenu sans aucune balise (pour <title>, description)


class _Nettoyeur(HTMLParser):
    def __init__(self, formules: list[str], liens: bool = False):
        super().__init__(convert_charrefs=True)
        self.formules = formules
        self.liens = liens
        self.debut_lien = 0
        self.sortie: list[str] = []
        self.brut: list[str] = []
        self.ouvertes: list[str] = []
        self.jete: str | None = None  # balise dont on jette le contenu
        self.problemes: list[tuple[str, str]] = []

    def _pb(self, code: str, message: str) -> None:
        if (code, message) not in self.problemes:
            self.problemes.append((code, message))

    def _attributs(self, balise: str, attrs: list[tuple[str, str | None]]) -> str:
        garde = ""
        for nom, valeur in attrs:
            valeur = valeur or ""
            if _MARQUE.search(valeur) or _MARQUE.search(nom):
                self._pb(INTERDIT, f"formule $…$ à l'intérieur de la balise <{balise}> (interdit, supprimée).")
            elif nom == "class" and _CLASSE.match(valeur):
                garde = f' class="{valeur}"'
            elif nom == "class":
                self._pb(INTERDIT, f"classe « {valeur} » invalide (lettres, chiffres, tirets).")
            else:
                self._pb(INTERDIT, f"attribut « {nom} » interdit sur <{balise}> (seul « class » est permis).")
        return garde

    def _lien(self, attrs: list[tuple[str, str | None]]) -> None:
        """<a> du résumé : href seul, chemin relatif simple (valeur déjà décodée par html.parser :
        « &#106;avascript: » arrive ici en « javascript: » et est refusé)."""
        if "a" in self.ouvertes:
            self._pb(INTERDIT, "lien <a> dans un autre lien (interdit, supprimé).")
            return
        href = None
        for nom, valeur in attrs:
            valeur = valeur or ""
            if _MARQUE.search(valeur) or _MARQUE.search(nom):
                self._pb(INTERDIT, "formule $…$ à l'intérieur de la balise <a> (interdit, supprimée).")
            elif nom == "href" and href is None and lien_permis(valeur):
                href = valeur
            elif nom == "href":
                self._pb(INTERDIT, f"lien « {valeur[:60]} » refusé : chemin relatif simple seulement "
                                   "(lettres, chiffres, . _ / # -, sans « // » ni « / » au début ; ex. ../chapitre-2/page.html).")
            else:
                self._pb(INTERDIT, f"attribut « {nom} » interdit sur <a> (seul « href » est permis).")
        if href is None and not any(n == "href" for n, _ in attrs):
            self._pb(INTERDIT, "lien <a> sans « href ».")
        self.sortie.append(f'<a href="{html.escape(href)}">' if href else "<a>")
        self.ouvertes.append("a")
        self.debut_lien = len(self.brut)

    def handle_starttag(self, balise: str, attrs: list[tuple[str, str | None]]) -> None:
        if self.jete:
            return
        if balise == "a" and self.liens:
            self._lien(attrs)
            return
        if balise not in BALISES:
            code = INTERDIT if balise in _CONTENU_JETE else NON_AUTORISEE
            astuce = " ; liens <a href> permis seulement dans le contenu HTML du résumé" if balise == "a" else ""
            self._pb(code, f"balise <{balise}> interdite (permises : {', '.join(sorted(BALISES))}{astuce}).")
            if balise in _CONTENU_JETE:
                self.jete = balise
            return
        classe = self._attributs(balise, attrs)
        self.sortie.append(f"<{balise}{classe}>")
        if balise not in VIDES:
            self.ouvertes.append(balise)

    def handle_startendtag(self, balise: str, attrs: list[tuple[str, str | None]]) -> None:
        if self.jete:
            return
        if balise in VIDES:
            self.sortie.append(f"<{balise}{self._attributs(balise, attrs)}>")
        else:
            avant = len(self.ouvertes)
            self.handle_starttag(balise, attrs)
            if len(self.ouvertes) > avant:
                self.handle_endtag(balise)

    def handle_endtag(self, balise: str) -> None:
        if self.jete:
            if balise == self.jete:
                self.jete = None
            return
        if balise in VIDES:
            return
        if balise not in BALISES and not (balise == "a" and self.liens):
            self._pb(NON_AUTORISEE, f"balise </{balise}> interdite.")
            return
        if balise not in self.ouvertes:
            self._pb(NON_FERMEE, f"</{balise}> ferme une balise qui n'a pas été ouverte.")
            return
        if balise == "a" and not "".join(self.brut[self.debut_lien:]).strip():
            self._pb(INTERDIT, "lien <a> sans texte (un lecteur d'écran ne pourrait pas le nommer).")
        while self.ouvertes:
            b = self.ouvertes.pop()
            self.sortie.append(f"</{b}>")
            if b == balise:
                break
            self._pb(NON_FERMEE, f"<{b}> non fermée avant </{balise}>.")

    def handle_data(self, donnees: str) -> None:
        if self.jete:
            return
        pos = 0
        marques = list(_MARQUE.finditer(donnees))
        for k, m in enumerate(marques):
            seg = self.formules[int(m.group(1))]
            avant = donnees[pos:m.start()]
            ouv, n_ouv = ("", 0) if seg.affiche else ouverture_collee(avant)
            self._texte(avant[:len(avant) - n_ouv])
            pos = m.end()
            fin = marques[k + 1].start() if k + 1 < len(marques) else len(donnees)
            colle, n = ponctuation_collee(donnees[pos:fin])
            self.sortie.append(formule_collee(seg, html.escape(colle, quote=False), html.escape(ouv, quote=False)))
            self.brut.append(avant[len(avant) - n_ouv:] + ("$$" if seg.affiche else "$") + seg.texte
                             + ("$$" if seg.affiche else "$") + donnees[pos:pos + n])
            pos += n
        self._texte(donnees[pos:])

    def _texte(self, t: str) -> None:
        self.sortie.append(html.escape(t, quote=False))
        self.brut.append(t)

    def handle_comment(self, _: str) -> None:
        self._pb(COMMENTAIRE, "commentaire HTML <!-- … --> interdit (il peut masquer la suite de la page).")

    def handle_decl(self, _: str) -> None:
        self._pb(COMMENTAIRE, "déclaration <!…> interdite.")

    unknown_decl = handle_decl

    def handle_pi(self, _: str) -> None:
        self._pb(COMMENTAIRE, "instruction <?…> interdite.")


def lien_permis(href: str) -> bool:
    """Chemin relatif simple : ../chapitre-2/page.html, page.html#r-3, #r-2. Tout le reste est refusé."""
    return bool(_LIEN.fullmatch(href)) and "//" not in href and not href.startswith("/")


def analyser(s: str, liens: bool = False) -> Analyse:
    """Nettoie `s` (liste blanche) et liste ce qui a été refusé."""
    problemes: list[tuple[str, str]] = []
    if _PRIVES.search(s):
        problemes.append((INTERDIT, "caractère invisible réservé (U+E000/U+E001) supprimé."))
        s = _PRIVES.sub("", s)
    formules: list = []
    morceaux = []
    for seg in decouper(s):
        if seg.maths:
            morceaux.append(f"\ue000{len(formules)}\ue001")
            formules.append(seg)
        else:
            t = seg.texte
            if _DOLLAR_ENTITE.search(t):
                problemes.append((INTERDIT, "dollar écrit en entité (&#36;) : écrire \\$."))
                t = _DOLLAR_ENTITE.sub(r"\\$", t)
            morceaux.append(t)
    p = _Nettoyeur(formules, liens)
    p.feed("".join(morceaux))
    reste = p.rawdata[p.rawdata.find("<"):] if "<" in p.rawdata else ""
    if _DEBUT_BALISE.match(reste):
        if reste.startswith("<!--"):
            p._pb(COMMENTAIRE, "commentaire HTML <!-- non fermé : toute la suite de la page disparaîtrait.")
        else:
            p._pb(NON_FERMEE, f"balise non terminée en fin de texte : « {reste[:30]} » (il manque « > »).")
        # Jeté ici : sinon le résultat dépendrait de la version de Python (3.13 le jette, 3.11 le recopie échappé).
        p.rawdata = p.rawdata[:len(p.rawdata) - len(reste)]
    p.close()
    if p.jete:
        p._pb(INTERDIT, f"<{p.jete}> jamais fermée : son contenu est supprimé.")
    for b in reversed(p.ouvertes):
        p._pb(NON_FERMEE, f"<{b}> ouverte mais jamais fermée.")
        p.sortie.append(f"</{b}>")
    return Analyse("".join(p.sortie), problemes + p.problemes, "".join(p.brut))


def nettoyer(s: str, liens: bool = False) -> str:
    """HTML sûr : balises de la liste blanche (avec au plus « class »), texte et formules échappés.
    liens=True (contenu du résumé seulement) : <a href> vers un chemin relatif simple en plus."""
    return analyser(s, liens).html


def texte_seul(s: str) -> str:
    """Contenu sans balise, échappé (pour <title>, <meta description>)."""
    return html.escape(analyser(s).texte)


def echapper(s: str) -> str:
    """Libellé : texte simple, tout est échappé (guillemets compris)."""
    return html.escape(s)


def probleme_libelle(s: str) -> str | None:
    """Un libellé (matière, niveau, source…) ne contient pas de HTML : il serait affiché tel quel."""
    if _LIBELLE_HTML.search(s):
        return "texte simple attendu, sans balise HTML (elle s'afficherait telle quelle)."
    return None
