"""Mutations du moteur corrigé : chaque mutant doit faire échouer au moins un test.
Usage : python outils/mutants.py /chemin/vers/une/COPIE/du/moteur  (fichiers modifiés puis restaurés : jamais sur moteur/ en service)"""
import subprocess, sys, pathlib
racine = pathlib.Path(sys.argv[1])
V, T, PK, G, K, MD, S, L, C = ("partiel_pret/valider.py", "partiel_pret/texte.py", "partiel_pret/pack.py",
    "partiel_pret/generer.py", "partiel_pret/katex.py", "partiel_pret/markdown.py", "partiel_pret/surete.py",
    "partiel_pret/latex.py", "partiel_pret/cli.py")
M = [
 # --- les 30 mutants de la relecture (adaptés au nouveau code quand la ligne visée a changé)
 ("choix unique retiré", V, 'if not q["multi"] and len(uniques) > 1:', 'if False:'),
 ("hors limites off-by-one", V, "elif not 0 <= k < n:", "elif not 0 <= k <= n:"),
 ("hors limites négatif", V, "elif not 0 <= k < n:", "elif not k < n:"),
 ("réponse en double retirée", V, "if len(set(indices)) < len(indices):", "if False:"),
 ("doublons options sans casse", T, 'return _ESPACES.sub("", s).casefold()', 'return _ESPACES.sub("", s)'),
 ("doublons options sans espaces", T, 'return _ESPACES.sub("", s).casefold()', 'return s.casefold()'),
 ("texte partiel accepté", PK, "opt.strip() == cible", "cible in opt"),
 ("texte casse ignorée", PK, "opt.strip() == cible", "opt.strip().lower() == cible.lower()"),
 ("dollar échappé ignoré", T, r'_DOLLAR = re.compile(r"(?<!\\)\$")', r'_DOLLAR = re.compile(r"\$")'),
 ("accolades toujours OK", T, "    return niveau == 0\n", "    return True\n"),
 ("[liste blanche] attributs gardés", S, 'elif nom == "class" and _CLASSE.match(valeur):', 'elif True:'),
 ("[liste blanche] attribut on… non signalé", S, '            else:\n                self._pb(INTERDIT, f"attribut', '            elif False:\n                self._pb(INTERDIT, f"attribut'),
 ("[liste blanche] retirée (ouvrantes)", S, "        if balise not in BALISES:\n            code =", "        if False:\n            code ="),
 ("[liste blanche] retirée (fermantes)", S, "        if balise not in BALISES:\n            self._pb(", "        if False:\n            self._pb("),
 ("JSON script sans échappement <", G, 'texte.replace("<", "\\\\u003c")', 'texte'),
 ("prénom non échappé", G, 'f"Fait pour {echapper(client)}', 'f"Fait pour {client}'),
 ("source non échappée", G, '"s": echapper(q["source"]),', '"s": q["source"],'),
 ("lien retour accepte tout", G, "if not _URL_SURE.match(url):", "if False:"),
 ("texte du lien non échappé", G, "{echapper(texte)}</a>", "{texte}</a>"),
 ("formules non protégées", T, "return d + html.escape(seg.texte, quote=False) + d", "return d + seg.texte + d"),
 ("markdown non échappé", MD, "t = html.escape(seg.texte, quote=False)", "t = seg.texte"),
 ("CSP retirée", K, '_CSP_AUTONOME = ("default-src \'none\'; ', '_CSP_AUTONOME = ("'),
 ("CSP connect permis", K, '_CSP_AUTONOME = ("default-src \'none\'', '_CSP_AUTONOME = ("default-src *'),
 ("normaliser sans tri par niveau", PK, "    questions.sort(key=lambda q: q[\"niveau\"])", "    pass"),
 ("niveau hors limites retiré", V, "if not 0 <= n < len(niveaux):", "if n < 0:"),
 ("titre page non échappé", G, '"TITRE_PAGE": texte_seul(pack["titre"]),', '"TITRE_PAGE": pack["titre"],'),
 ("clé stockage fixe", G, 'return f"partiel-pret:{slug(pack[\'titre\'])}:{empreinte}"', 'return "partiel-pret"'),
 ("source hors document retiré", V, "        if hors:\n            yield Probleme(\"SOURCE_HORS_DOCUMENT\", ERREUR,\n                           f\"page(s)", "        if False:\n            yield Probleme(\"SOURCE_HORS_DOCUMENT\", ERREUR,\n                           f\"page(s)"),
 ("forcer ignoré (génère pack faux)", G, "if rapport.erreurs and not forcer:", "if False:"),
 ("contrôle structure ignoré", V, "    if rapport.erreurs:\n        return rapport", "    pass"),
 ("CLI valider toujours 0", C, "return 1 if rapport.bloquant(args.strict) else 0", "return 0"),
 # --- nouveaux correctifs
 ("CSP : scripts 'unsafe-inline'", K, "script-src {scripts}; \"\n", "script-src 'unsafe-inline' {scripts}; \"\n"),
 ("CSP : garde-fou retiré", G, "    if inconnus:", "    if False:"),
 ("commentaire accepté", S, "    def handle_comment(self, _: str) -> None:\n        self._pb(", "    def handle_comment(self, _: str) -> None:\n        return\n        self._pb("),
 ("balises laissées ouvertes", S, "        p.sortie.append(f\"</{b}>\")", "        pass"),
 ("contenu de <script> gardé", S, "                self.jete = balise", "                pass"),
 ("niveaux non échappés", G, 'f"Niveau {k + 1} · {echapper(n)}"', 'f"Niveau {k + 1} · {n}"'),
 ("libellés non contrôlés", V, "if message := probleme_libelle(valeur):", "if False:"),
 ("section : borne retirée", V, "        if hors:\n            yield Probleme(\"SOURCE_HORS_DOCUMENT\", ERREUR,\n                           f\"section(s)", "        if False:\n            yield Probleme(\"SOURCE_HORS_DOCUMENT\", ERREUR,\n                           f\"section(s)"),
 ("ambiguïté indice/texte ignorée", V, "if homonymes and r not in homonymes:", "if False:"),
 ("avertissement options numériques retiré", V, "    yield Probleme(\"REPONSE_INDICE_OU_TEXTE\"", "    return\n    yield Probleme(\"REPONSE_INDICE_OU_TEXTE\""),
 ("LaTeX \\left/\\right ignoré", L, "if gauche != droite:", "if False:"),
 ("LaTeX commandes inconnues ignorées", L, "    if inconnues:", "    if False:"),
 ("LaTeX $ imbriqués ignorés", L, "    if _DOLLAR.search(formule):", "    if False:"),
 ("KaTeX réel jamais lancé", V, "    if not ctx.options.katex_node:\n        return", "    if True:\n        return"),
 ("--strict sans KaTeX réel", C, "katex_node=args.strict", "katex_node=False"),
 ("licence KaTeX retirée", K, 'return licence() + "\\n" + ', 'return '),
]
tues = 0
for nom, f, avant, apres in M:
    p = racine / f; orig = p.read_text(encoding='utf-8')
    if avant not in orig:
        print(f"?? motif absent : {nom}"); continue
    p.write_text(orig.replace(avant, apres, 1), encoding='utf-8')
    try:
        r = subprocess.run([sys.executable, '-m', 'pytest', '-q', '-x', '-p', 'no:cacheprovider'], cwd=racine,
                           capture_output=True, text=True, timeout=300)
        der = [l for l in r.stdout.splitlines() if l.strip()][-1]
        tues += bool(r.returncode)
        print(f"{'TUÉ ' if r.returncode else 'SURVIT'} | {nom} | {der}")
    finally:
        p.write_text(orig, encoding='utf-8')
print(f"\n{tues}/{len(M)} mutants attrapés")
