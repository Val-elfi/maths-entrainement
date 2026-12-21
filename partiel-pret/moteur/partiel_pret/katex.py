"""KaTeX (rendu des formules) : embarqué dans la page (par défaut) ou chargé depuis un CDN.

Mode autonome : KaTeX 0.16.9 (MIT, copié dans vendor/) est inséré dans la page, polices en base64,
polices système à la place de Google Fonts, et une politique de sécurité (CSP) interdit tout appel
réseau. Avantages : marche hors ligne, aucune adresse IP de visiteur envoyée à un tiers (RGPD).
Mode CDN : page plus légère (~25 Ko au lieu de ~750 Ko), identique à la page de référence.
"""

from __future__ import annotations

import base64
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
# Aucune requête réseau possible depuis la page autonome (les liens cliquables restent permis).
CSP = ("default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; "
       "font-src data:; img-src data:; base-uri 'none'; form-action 'none'")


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
def js_embarque() -> str:
    morceaux = (_fichier("katex.min.js"), _fichier("contrib/auto-render.min.js"))
    return "\n".join(f"<script>{m.decode('utf-8').replace('</script', '<' + chr(92) + '/script')}</script>"
                     for m in morceaux)


def tete(autonome: bool) -> str:
    if autonome:
        return (f'<meta http-equiv="Content-Security-Policy" content="{CSP}">\n'
                f"<style>{css_embarque()}</style>")
    return (f'<link rel="stylesheet" href="{_GOOGLE_FONTS}">\n'
            f'<link rel="stylesheet" href="{_CDN}/katex.min.css" integrity="{_SRI["katex.min.css"]}" '
            'crossorigin="anonymous">')


def scripts(autonome: bool) -> str:
    if autonome:
        return js_embarque()
    return "\n".join(
        f'<script src="{_CDN}/{f}" integrity="{_SRI[f]}" crossorigin="anonymous"></script>'
        for f in ("katex.min.js", "contrib/auto-render.min.js")
    )
