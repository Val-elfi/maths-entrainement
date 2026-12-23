"""Construit packs/index.html : la page d'accueil publique des packs et de la démo.

Usage : python construire_index.py   (écrit index.html à côté)

Page autonome, sans script, sans police ni ressource externe, sans formulaire : la CSP n'autorise que la
feuille de style de la page (par son empreinte sha256) et l'icône en data:. Toutes les données viennent des
pack.json (titre, sous-titre, étiquette, niveau, questions, fiches) et passent par html.escape.
Aucun prix, aucun bouton d'achat, aucune collecte, aucun lien vers un réseau social (public mineur).
"""
from __future__ import annotations

import base64
import hashlib
import html
import json
import re
from pathlib import Path

ICI = Path(__file__).resolve().parent
RACINE = ICI.parent

# (dossier du pack.json, page HTML relative à packs/index.html, démo ?)
PAGES = [
    (ICI / "sixieme-fractions-decimaux" / "pack.json", "sixieme-fractions-decimaux/sixieme-fractions-decimaux.html", False),
    (ICI / "brevet-automatismes" / "pack.json", "brevet-automatismes/brevet-automatismes.html", False),
    (ICI / "seconde-automatismes-fonctions" / "pack.json", "seconde-automatismes-fonctions/seconde-automatismes-fonctions.html", False),
    (ICI / "premiere-automatismes" / "pack.json", "premiere-automatismes/premiere-automatismes.html", False),
    (ICI / "premiere-sans-spe-automatismes" / "pack.json", "premiere-sans-spe-automatismes/premiere-sans-spe-automatismes.html", False),
    (ICI / "terminale-spe" / "pack.json", "terminale-spe/terminale-spe.html", False),
    (ICI / "algebre-lineaire-info" / "pack.json", "algebre-lineaire-info/algebre-lineaire-info.html", False),
    (ICI / "probas-stats-info" / "pack.json", "probas-stats-info/probas-stats-info.html", False),
    (RACINE / "moteur" / "exemples" / "demo-pack.json", "../site/demo.html", True),
]
ORDRE = ("6e", "5e", "4e", "3e", "2nde", "1re", "Tle", "L1", "L2", "L3", "M1", "M2")

_BALISE = re.compile(r"<[^>]*>")
_NUMERO = re.compile(r"^\s*\d+[.)]\s*")


def texte(s: str) -> str:
    """Texte simple échappé (les balises éventuelles du pack sont retirées, jamais interprétées)."""
    s = html.escape(_BALISE.sub("", s).replace("$", ""))
    for a, b in ((" :", "\u00a0:"), (" ;", "\u202f;"), (" ?", "\u202f?"), (" !", "\u202f!"), ("« ", "«\u00a0"),
                 (" »", "\u00a0»")):
        s = s.replace(a, b)  # espaces insécables : jamais « : » ni « ; » seul en début de ligne
    return s


def lire(chemin: Path, lien: str, demo: bool) -> dict:
    pack = json.loads(chemin.read_text(encoding="utf-8"))
    qs = pack["questions"]
    sections = pack["resume"]["sections"]
    return {
        "titre": pack["titre"],
        "sous_titre": pack.get("sous_titre", ""),
        "etiquette": pack.get("etiquette") or f"{pack['niveau_etudes']} · {pack['matiere']}",
        "niveau": pack["niveau_etudes"],
        "rang": ORDRE.index(pack["niveau_scolaire"]) if pack.get("niveau_scolaire") in ORDRE else len(ORDRE),
        "n": len(qs),
        "multi": sum(1 for q in qs if q.get("multi")),
        "niveaux": pack["niveaux"],
        "fiches": [_NUMERO.sub("", s["titre"]) for s in sections],
        "lien": lien,
        "demo": demo,
    }


def carte(p: dict) -> str:
    niveaux = " · ".join(f"{k + 1}. {texte(n)}" for k, n in enumerate(p["niveaux"]))
    fiches = " · ".join(texte(f) for f in p["fiches"])
    multi = f", dont {p['multi']} à plusieurs bonnes réponses (☘)" if p["multi"] else ""
    pluriel = "s" if len(p["fiches"]) > 1 else ""
    return f"""<article class="carte{' demo' if p['demo'] else ''}">
<p class="etiquette">{texte(p['etiquette'])}</p>
<h3><a href="{html.escape(p['lien'])}">{texte(p['titre'])}</a></h3>
<p class="sous-titre">{texte(p['sous_titre'])}</p>
<dl>
<div><dt>Niveau</dt><dd>{texte(p['niveau'])}</dd></div>
<div><dt>Questions</dt><dd>{p['n']} questions corrigées{multi}</dd></div>
</dl>
<ul class="contenu">
<li><b>Résumé</b>\u00a0: {len(p['fiches'])} fiche{pluriel} méthode <span class="fiches">({fiches})</span></li>
<li><b>QCM en {len(p['niveaux'])} niveaux</b>\u00a0: {niveaux}\u202f; chaque erreur expliquée</li>
<li><b>Épreuve chronométrée</b> (« Entraînement chronométré » au collège et au lycée, « Partiel blanc » dans le supérieur), notée /20 à la fin</li>
<li><b>À revoir aujourd’hui</b>\u00a0: les questions ratées reviennent les jours suivants</li>
<li><b>Impression</b>\u00a0: questions et corrigé en PDF ou sur papier</li>
</ul>
<p class="ouvrir"><a href="{html.escape(p['lien'])}" aria-hidden="true" tabindex="-1">Ouvrir la page →</a></p>
</article>"""


CSS = """:root{color-scheme:light dark;--bg:light-dark(#fff,#10191e);--ink:light-dark(#121212,#eef2f4);--mute:light-dark(#4b5a62,#a9b8c0);--red:light-dark(#c0170f,#ff7b72);--slate:light-dark(#2e6f8e,#7fc0dd);--panel:light-dark(#eef3f5,#1a2a32);--line:light-dark(#c9d6dc,#2e434e)}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.55 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}
.page{max-width:980px;margin:0 auto;padding:40px 20px 56px}
h1,h2,h3{font-family:Georgia,"Times New Roman",serif;font-weight:600}
h1{font-size:clamp(34px,6vw,52px);line-height:1.05;margin:0 0 14px}
h1 .point{display:inline-block;width:.42em;height:.42em;background:var(--red);transform:rotate(45deg);margin-right:.35em;vertical-align:.12em}
.intro{font-size:clamp(17px,2.2vw,20px);color:var(--mute);max-width:46em;margin:0 0 18px}
.honnete{border-left:4px solid var(--slate);background:var(--panel);padding:12px 16px;margin:0 0 8px;max-width:46em}
h2{font-size:clamp(24px,3.4vw,30px);margin:44px 0 6px;padding-top:12px;border-top:2px solid var(--ink)}
.legende{color:var(--mute);margin:0 0 18px}
.grille{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,420px),1fr));gap:18px}
.carte{border:1px solid var(--line);padding:18px 20px 16px;display:flex;flex-direction:column;background:var(--bg)}
.carte.demo{background:var(--panel)}
.etiquette{display:inline-block;align-self:flex-start;background:var(--red);color:#fff;font-weight:600;font-size:14px;padding:3px 10px;margin:0 0 10px}
@media (prefers-color-scheme:dark){.etiquette{color:#10191e}}
h3{font-size:23px;line-height:1.2;margin:0 0 8px}
h3 a{color:inherit;text-decoration:underline;text-decoration-thickness:1px;text-underline-offset:4px}
h3 a:hover{text-decoration-thickness:2px}
a{color:var(--slate)}
a:focus-visible{outline:3px solid var(--slate);outline-offset:3px}
.sous-titre{color:var(--mute);margin:0 0 12px}
dl{margin:0 0 10px;display:grid;grid-template-columns:auto 1fr;gap:2px 14px}
dl div{display:contents}
dt{font-weight:600}
dd{margin:0}
.contenu{margin:0 0 12px;padding-left:20px}
.contenu li{margin:3px 0}
.fiches{color:var(--mute);font-size:15px}
.ouvrir{margin:auto 0 0;font-weight:600}
.ouvrir a{text-decoration:none}
footer{margin-top:48px;padding-top:14px;border-top:1px solid var(--line);color:var(--mute);font-size:15px}
footer p{margin:6px 0;max-width:52em}
"""

ICONE = ("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 16 16'%3E%3Crect x='3' y='3' "
         "width='10' height='10' rx='1' transform='rotate(45 8 8)' fill='%23c0170f'/%3E%3C/svg%3E")


def page(packs: list[dict], demos: list[dict]) -> str:
    empreinte = base64.b64encode(hashlib.sha256(CSS.encode("utf-8")).digest()).decode()
    csp = (f"default-src 'none'; style-src 'sha256-{empreinte}'; img-src data:; base-uri 'none'; "
           "form-action 'none'")
    n_total = sum(p["n"] for p in packs)
    return f"""<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="{csp}">
<meta name="referrer" content="no-referrer">
<title>Partiel Prêt — pages de révision de maths</title>
<meta name="description" content="Pages de révision de maths qui s'ouvrent dans le navigateur, même hors connexion : fiches résumé et QCM corrigés.">
<link rel="icon" href="{ICONE}">
<style>{CSS}</style>
</head>
<body>
<main class="page">
<header>
<h1><span class="point" aria-hidden="true"></span>Partiel Prêt</h1>
<p class="intro">Des pages de révision de maths qui s’ouvrent dans le navigateur, même hors connexion : une fiche résumé
et un QCM corrigé où chaque erreur est expliquée. Le projet est en construction : rien n’est à acheter, il n’y a pas de
compte à créer, et tes réponses restent sur ton appareil.</p>
<p class="honnete"><b>À savoir :</b> contenu original, relu par une IA, pas encore relu par un enseignant.
Si tu repères une erreur, vérifie avec ton cours ou ton professeur.</p>
</header>

<section aria-labelledby="t-packs">
<h2 id="t-packs">Les packs</h2>
<p class="legende">{len(packs)} packs, {n_total} questions, du brevet à la licence.</p>
<div class="grille">
{chr(10).join(carte(p) for p in packs)}
</div>
</section>

<section aria-labelledby="t-demo">
<h2 id="t-demo">La démo</h2>
<p class="legende">Le même format sur un exemple du supérieur, écrit pour la démonstration.</p>
<div class="grille">
{chr(10).join(carte(p) for p in demos)}
</div>
</section>

<footer>
<p>Chaque page est un seul fichier HTML, sans publicité ni traceur. La progression est enregistrée dans le navigateur
(stockage local), jamais envoyée.</p>
<p>Les références des questions renvoient aux programmes officiels (collège, lycée) ou aux maquettes publiques de
formation (supérieur) : seul le périmètre en vient ; questions et explications sont écrites pour ces pages.</p>
</footer>
</main>
</body>
</html>
"""


def main() -> None:
    pages = [lire(*x) for x in PAGES]
    packs = sorted((p for p in pages if not p["demo"]), key=lambda p: p["rang"])
    demos = [p for p in pages if p["demo"]]
    (ICI / "index.html").write_text(page(packs, demos), encoding="utf-8")
    print(f"index.html : {len(packs)} packs ({sum(p['n'] for p in packs)} questions) + {len(demos)} démo")


if __name__ == "__main__":
    main()
