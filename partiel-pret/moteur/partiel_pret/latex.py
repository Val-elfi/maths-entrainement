"""Contrôle des formules : KaTeX saura-t-il les afficher ?

Deux niveaux :
1. `problemes_syntaxe(formule)` (toujours, sans dépendance) : accolades, \\left/\\right appariés,
   \\begin/\\end appariés et environnement connu, commandes inconnues de KaTeX 0.16.9 (liste lue dans
   le katex.min.js embarqué, donc exactement celle de la page), $ imbriqués, commandes interdites
   (\\href, \\url, \\html…, \\includegraphics).
2. `rendre_avec_node(formules)` (option --strict, si `node` est installé) : chaque formule passe par
   `katex.renderToString(…, {throwOnError: true})` avec le KaTeX embarqué. C'est le rendu réel.
"""

from __future__ import annotations

import json
import re
import shutil
import subprocess
from functools import lru_cache
from importlib import resources

from .katex import VERSION
from .texte import accolades_equilibrees

ENVIRONNEMENTS = frozenset({
    "matrix", "pmatrix", "bmatrix", "Bmatrix", "vmatrix", "Vmatrix", "smallmatrix", "matrix*", "pmatrix*",
    "bmatrix*", "array", "darray", "subarray", "cases", "dcases", "rcases", "aligned", "alignedat", "gathered",
    "split", "align", "align*", "alignat", "gather", "gather*", "equation", "equation*", "CD",
})
INTERDITES = frozenset({"href", "url", "includegraphics", "htmlClass", "htmlId", "htmlStyle", "htmlData"})
_DOLLAR = re.compile(r"(?<!\\)\$")


def _js() -> str:
    return str(resources.files("partiel_pret").joinpath(f"vendor/katex-{VERSION}/katex.min.js"))


@lru_cache(maxsize=1)
def commandes_katex() -> frozenset[str]:
    """Toutes les commandes que le KaTeX embarqué définit (≈ 1 000), lues dans son code."""
    with open(_js(), encoding="utf-8") as f:
        return frozenset(re.findall(r'"\\\\([A-Za-z]+)"', f.read()))


def _commandes(formule: str) -> list[str]:
    """Commandes \\nom d'une formule (\\\\ et \\{ ignorés)."""
    noms, i = [], 0
    while i < len(formule):
        if formule[i] == "\\":
            j = i + 1
            while j < len(formule) and formule[j].isalpha() and formule[j].isascii():
                j += 1
            if j > i + 1:
                noms.append(formule[i + 1:j])
                i = j
                continue
            i += 2
            continue
        i += 1
    return noms


def problemes_syntaxe(formule: str) -> list[tuple[str, str]]:
    """[(code, message)] ; vide si la formule a l'air rendable."""
    pbs: list[tuple[str, str]] = []
    if _DOLLAR.search(formule):
        pbs.append(("LATEX_DOLLARS_IMBRIQUES", "$ à l'intérieur d'une formule ($$ et $ mélangés ?)."))
    if not accolades_equilibrees(formule):
        pbs.append(("LATEX_ACCOLADES", "accolades déséquilibrées."))
    cmds = _commandes(formule)
    definies = set(re.findall(r"\\(?:newcommand|renewcommand|def)\s*\{?\\([A-Za-z]+)", formule))
    interdites = sorted({c for c in cmds if c in INTERDITES})
    if interdites:
        pbs.append(("LATEX_INTERDIT", "commande(s) interdite(s) : " + ", ".join("\\" + c for c in interdites) + "."))
    inconnues = sorted({c for c in cmds if c not in commandes_katex() and c not in definies and c not in INTERDITES})
    if inconnues:
        pbs.append(("LATEX_COMMANDE_INCONNUE", "commande(s) inconnue(s) de KaTeX : "
                    + ", ".join("\\" + c for c in inconnues) + " (faute de frappe ?)."))
    gauche, droite = cmds.count("left"), cmds.count("right")
    if gauche != droite:
        pbs.append(("LATEX_LEFT_RIGHT", f"{gauche} \\left pour {droite} \\right (ils vont par paires)."))
    ouverts: list[str] = []
    for sens, env in re.findall(r"\\(begin|end)\s*\{([^}]*)\}", formule):
        if sens == "begin":
            if env not in ENVIRONNEMENTS:
                pbs.append(("LATEX_ENVIRONNEMENT", f"environnement « {env} » inconnu de KaTeX."))
            ouverts.append(env)
        elif not ouverts or ouverts.pop() != env:
            pbs.append(("LATEX_ENVIRONNEMENT", f"\\end{{{env}}} sans \\begin{{{env}}} correspondant."))
    if ouverts:
        pbs.append(("LATEX_ENVIRONNEMENT", f"\\begin{{{ouverts[-1]}}} jamais fermé."))
    return pbs


_SCRIPT_NODE = r"""
const katex = require(process.argv[1]);
let entree = '';
process.stdin.on('data', d => entree += d).on('end', () => {
  const res = JSON.parse(entree).map(([f, d]) => {
    try { katex.renderToString(f, {displayMode: d, throwOnError: true, strict: 'ignore', trust: false}); return null; }
    catch (e) { return String(e.message || e); }
  });
  process.stdout.write(JSON.stringify(res));
});
"""


def node_disponible() -> bool:
    return shutil.which("node") is not None


def rendre_avec_node(formules: list[tuple[str, bool]]) -> list[str | None]:
    """Message d'erreur KaTeX (ou None) pour chaque (formule, affichée). Lève OSError sans node."""
    if not formules:
        return []
    node = shutil.which("node")
    if node is None:
        raise OSError("node introuvable")
    r = subprocess.run([node, "-e", _SCRIPT_NODE, _js()], input=json.dumps(formules), capture_output=True,
                       text=True, timeout=120)
    if r.returncode:
        raise OSError(f"node a échoué : {r.stderr.strip()[:200]}")
    return json.loads(r.stdout)
