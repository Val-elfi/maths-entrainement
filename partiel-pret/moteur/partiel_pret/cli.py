"""Ligne de commande :

    python -m partiel_pret extraire cours.pdf -o texte.json
    python -m partiel_pret valider pack.json [--texte texte.json] [--strict]
    python -m partiel_pret generer pack.json -o page.html [--pour Prénom] [--strict]
                                   [--cdn] [--retour-url URL [--retour-texte TEXTE]]

Codes de sortie : 0 = OK, 1 = pack bloqué, 2 = fichier illisible.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from . import __version__
from .extraction import ExtractionImpossible, ecrire, extraire, nb_pages_texte
from .generer import LienInvalide, PackInvalide, generer_html
from .pack import PackIllisible, charger
from .valider import Options, valider


def _options(args: argparse.Namespace) -> Options:
    nb = nb_pages_texte(args.texte) if getattr(args, "texte", None) else None
    return Options(min_par_niveau=args.min_par_niveau, nb_pages=nb, katex_node=args.strict)


def cmd_extraire(args: argparse.Namespace) -> int:
    try:
        resultat = extraire(args.pdf)
    except ExtractionImpossible as e:
        print(f"Erreur : {e}", file=sys.stderr)
        return 2
    sortie = ecrire(resultat, args.sortie or Path(args.pdf).with_suffix(".texte.json"))
    print(f"{resultat['nb_pages']} pages extraites → {sortie}")
    if resultat["pages_sans_texte"]:
        pages = ", ".join(map(str, resultat["pages_sans_texte"]))
        print(f"Attention : pages sans texte (images ou scans ?) : {pages}. Les lire à la main ou passer un OCR.")
    return 0


def cmd_valider(args: argparse.Namespace) -> int:
    pack = charger(args.pack)
    rapport = valider(pack, _options(args))
    print(rapport.texte())
    return 1 if rapport.bloquant(args.strict) else 0


def cmd_generer(args: argparse.Namespace) -> int:
    pack = charger(args.pack)
    options = _options(args)
    rapport = valider(pack, options)
    if rapport.bloquant(args.strict):
        print(rapport.texte())
        print("\nPage NON générée.", file=sys.stderr)
        return 1
    retour = (args.retour_texte, args.retour_url) if args.retour_url else None
    try:
        page = generer_html(pack, pour=args.pour, options=options, autonome=not args.cdn, retour=retour)
    except (PackInvalide, LienInvalide) as e:  # PackInvalide : garde-fou, déjà contrôlé ci-dessus
        print(f"Erreur : {e}", file=sys.stderr)
        return 1
    sortie = Path(args.sortie or Path(args.pack).with_suffix(".html"))
    sortie.parent.mkdir(parents=True, exist_ok=True)
    sortie.write_text(page, encoding="utf-8")
    nb_att = len(rapport.avertissements)
    note = f" ({nb_att} point(s) à vérifier : lancer « valider » pour le détail)" if nb_att else ""
    print(f"Page générée → {sortie}{note}")
    return 0


def construire_parseur() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="partiel_pret", description="Un cours → une page de révision (résumé + QCM).")
    p.add_argument("--version", action="version", version=f"partiel-pret {__version__}")
    sous = p.add_subparsers(dest="commande", required=True)

    e = sous.add_parser("extraire", help="texte d'un PDF page par page → texte.json")
    e.add_argument("pdf")
    e.add_argument("-o", "--sortie")
    e.set_defaults(fonction=cmd_extraire)

    for nom, aide, fonction in (("valider", "contrôler un pack", cmd_valider),
                                ("generer", "fabriquer la page HTML", cmd_generer)):
        c = sous.add_parser(nom, help=aide)
        c.add_argument("pack")
        c.add_argument("--texte", help="texte.json du cours : vérifie que chaque page citée existe")
        c.add_argument("--strict", action="store_true", help="les points « à vérifier » bloquent aussi, et chaque formule est "
                       "rendue par le vrai KaTeX (node requis)")
        c.add_argument("--min-par-niveau", type=int, default=5)
        if nom == "generer":
            c.add_argument("-o", "--sortie")
            c.add_argument("--pour", help="prénom affiché en pied de page (« Fait pour … — usage personnel »)")
            c.add_argument("--cdn", action="store_true",
                           help="charger KaTeX et les polices depuis Internet (page légère) au lieu de les embarquer")
            c.add_argument("--retour-url", help="lien en pied de page, ex. https://exemple.fr ou ../index.html")
            c.add_argument("--retour-texte", default="← Partiel Prêt", help="texte du lien de retour")
        c.set_defaults(fonction=fonction)
    return p


def main(argv: list[str] | None = None) -> int:
    args = construire_parseur().parse_args(argv)
    try:
        return args.fonction(args)
    except PackIllisible as e:
        print(f"Erreur : {e}", file=sys.stderr)
        return 2
    except (OSError, KeyError, ValueError) as e:
        print(f"Erreur : fichier illisible ({e}).", file=sys.stderr)
        return 2
