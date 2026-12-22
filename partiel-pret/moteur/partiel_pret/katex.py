"""KaTeX (rendu des formules) : embarqué dans la page (par défaut) ou chargé depuis un CDN.

Mode autonome : KaTeX 0.16.9 (MIT, copié dans vendor/) est inséré dans la page, polices en base64,
polices système à la place de Google Fonts, et une politique de sécurité (CSP) interdit tout appel
réseau. Avantages : marche hors ligne, aucune adresse IP de visiteur envoyée à un tiers (RGPD).
Mode CDN : page plus légère (~25 Ko au lieu de ~750 Ko), identique à la page de référence.
"""

from __future__ import annotations

import base64
import hashlib
import re
from functools import lru_cache
from importlib import resources

VERSION = "0.16.9"
_CDN = f"https://cdnjs.cloudflare.com/ajax/libs/KaTeX/{VERSION}"
_SRI = {
    "katex.min.css": "sha384-n8MVd4RsNIU0tAv4ct0nTaAbDJwPJzDEaqSD1odI+WdtXRGWt2kTvGFasHpSy3SV",
    "katex.min.js": "sha384-XjKyOOlGwcjNTAIQHIpgOno0Hl1YQqzUOEleOLALmuqehneUG+vnGctmUb0ZY0l8",
    "contrib/auto-render.min.js": "sha384-+VBxd3r6XgURycqtZ117nYw44OOcIax56Z4dCRWbxyPt0Koah1uHoK0o4+/RRE05",
}
_GOOGLE_FONTS = ("https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700"
                 "&family=Source+Serif+4:opsz,wght@8..60,600&display=swap")
# CSP. Scripts : SEULEMENT ceux dont l'empreinte sha256 est listée (calculée à chaque génération) ;
# donc aucun gestionnaire on…=, aucun lien javascript:, aucun script injecté ne s'exécute.
# Styles : 'unsafe-inline' reste NÉCESSAIRE (CSS embarqué, barres de score style="width:…" calculées
# par le script, et KaTeX qui positionne chaque symbole par style="…"). Aucun attribut style ne
# peut venir du pack : surete.py ne garde que « class ».
# Autonome : aucune requête réseau possible (les liens cliquables restent permis).
_CSP_AUTONOME = ("default-src 'none'; style-src 'unsafe-inline'; script-src {scripts}; "
                 "font-src data:; img-src data:; base-uri 'none'; form-action 'none'; object-src 'none'")
_CSP_CDN = ("default-src 'none'; style-src 'unsafe-inline' https://cdnjs.cloudflare.com https://fonts.googleapis.com; "
            "script-src {scripts} https://cdnjs.cloudflare.com; "
            "font-src https://cdnjs.cloudflare.com https://fonts.gstatic.com data:; img-src data:; "
            "base-uri 'none'; form-action 'none'; object-src 'none'")
MENTION_LICENCE = ("Formules affichées avec KaTeX 0.16.9 (© Khan Academy et contributeurs, licence MIT, "
                   "texte complet en commentaire au début des scripts de cette page).")
_SCRIPT_INLINE = re.compile(r"<script>(.*?)</script>", re.S)


def empreinte(contenu: str) -> str:
    """Source CSP d'un script inline : 'sha256-…' du texte exact entre <script> et </script>."""
    return "'sha256-" + base64.b64encode(hashlib.sha256(contenu.encode("utf-8")).digest()).decode("ascii") + "'"


def contenus_scripts(html: str) -> list[str]:
    """Texte de chaque <script> inline (sans attribut) d'un morceau de HTML."""
    return _SCRIPT_INLINE.findall(html)


def csp(empreintes: list[str], autonome: bool = True) -> str:
    return (_CSP_AUTONOME if autonome else _CSP_CDN).format(scripts=" ".join(empreintes) or "'none'")


def _fichier(chemin: str) -> bytes:
    return resources.files("partiel_pret").joinpath(f"vendor/katex-{VERSION}/{chemin}").read_bytes()


@lru_cache(maxsize=1)
def css_embarque() -> str:
    """CSS de KaTeX dont chaque police devient une donnée base64 (woff2 seulement)."""
    css = _fichier("katex.min.css").decode("utf-8")

    def _police(m: re.Match) -> str:
        nom = m.group(1)
        donnees = base64.b64encode(_fichier(f"fonts/{nom}.woff2")).decode("ascii")
        return f'src:url(data:font/woff2;base64,{donnees}) format("woff2")'

    css, nb = re.subn(r"src:url\(fonts/([\w-]+)\.woff2\)[^;}]*", _police, css)
    if nb == 0:  # garde-fou si le CSS de KaTeX change de forme
        raise RuntimeError("polices KaTeX introuvables dans katex.min.css")
    return css.replace("</style", "<\\/style")


@lru_cache(maxsize=1)
def licence() -> str:
    """Avis MIT de KaTeX (obligatoire dans toute copie), en commentaire HTML."""
    texte = _fichier("LICENSE").decode("utf-8").replace("--", "- -").strip()
    return f"<!-- KaTeX {VERSION} (https://katex.org), embarqué dans cette page. Licence :\n\n{texte}\n-->"


@lru_cache(maxsize=1)
def js_embarque() -> str:
    morceaux = (_fichier("katex.min.js"), _fichier("contrib/auto-render.min.js"))
    return licence() + "\n" + "\n".join(
        f"<script>{m.decode('utf-8').replace('</script', '<' + chr(92) + '/script')}</script>" for m in morceaux)


def tete(autonome: bool, empreintes: list[str] | None = None) -> str:
    """En-tête : CSP (empreintes des scripts inline de la page) + CSS de KaTeX."""
    regle = f'<meta http-equiv="Content-Security-Policy" content="{csp(empreintes or [], autonome)}">\n'
    if autonome:
        return regle + f"<style>{css_embarque()}</style>"
    return (regle + f'<link rel="stylesheet" href="{_GOOGLE_FONTS}">\n'
            f'<link rel="stylesheet" href="{_CDN}/katex.min.css" integrity="{_SRI["katex.min.css"]}" '
            'crossorigin="anonymous">')


def scripts(autonome: bool) -> str:
    if autonome:
        return js_embarque()
    return "\n".join(
        f'<script src="{_CDN}/{f}" integrity="{_SRI[f]}" crossorigin="anonymous"></script>'
        for f in ("katex.min.js", "contrib/auto-render.min.js")
    )
