# CARTE du moteur (à lire avant d'ouvrir le code)

But : `pack.json` → une page HTML autonome (résumé + QCM), comme `reference/revision-maths-3.html`.
Python 3.11+, une seule dépendance (`pypdf`). Tests : `python -m pytest -q` (278 tests). Moteur 1.1.0.

## Où est quoi

| Fichier | Rôle | Points d'entrée |
|---|---|---|
| `partiel_pret/pack.py` | Format du pack : champs, types, constantes (niveaux scolaires 6e→M2, types de source), lecture, normalisation (réponses texte → indices, tri par niveau), **liste de tous les textes affichés** avec leur nature (libellé / html / markdown) | `charger`, `normaliser`, `indice_reponse`, `champs_affiches`, `CHAMPS_*`, `TYPES_SOURCE`, `NIVEAUX_SCOLAIRES` |
| `partiel_pret/surete.py` | **Seul chemin du texte vers la page** : `echapper` (libellés) ou `nettoyer` (liste blanche via html.parser : b, i, em, strong, code, sub, sup, br, small, span, p, ul/ol/li, table…td, div, h3, h4 ; aucun attribut sauf `class` ; commentaires refusés). `analyser` = même code + problèmes, lu par le validateur | `nettoyer`, `echapper`, `analyser`, `texte_seul`, `BALISES` |
| `partiel_pret/latex.py` | Formules : contrôle syntaxique (commandes lues dans le KaTeX embarqué, \left/\right, \begin/\end, $ imbriqués, \href interdit) ; rendu réel par node + KaTeX avec `--strict` | `problemes_syntaxe`, `rendre_avec_node`, `commandes_katex` |
| `partiel_pret/valider.py` | Tous les contrôles. Un contrôle = une fonction `controle_*(ctx)` listée dans `CONTROLES`. Gravité `erreur` (bloque) ou `attention`. Questions autonomes : `renvois_de_place` (option citée par sa place → erreur `OPTION_DESIGNEE_PAR_SA_PLACE`), `enonce_dependant` (« Même … » sans données → attention `ENONCE_DEPENDANT`) | `valider(pack, Options)` → `Rapport` (`.texte()`, `.bloquant(strict)`) |
| `partiel_pret/generer.py` | Remplit le gabarit (chaque texte via `surete.py`) : données QCM (format compact `D` du JS de référence), résumé, pied de page, lien retour, clé localStorage ; calcule les empreintes sha256 des scripts pour la CSP et refuse une page dont un script n'a pas d'empreinte | `generer_html(pack, pour=, autonome=, retour=)`, `cle_stockage`, `html_impression` (questions + corrigé imprimables, à partir des données déjà nettoyées) |
| `partiel_pret/gabarit/page.html` | La page de référence vidée (CSS d'origine intact) + ajouts 1.1 : vues QCM / Résumé / **Partiel blanc** (`#examen`), bouton « Imprimer / PDF », section `#impression` (cachée à l'écran, montrée par `@media print`), aide clavier `<details class="aide">`. Emplacements `{{TETE}} {{TITRE}} {{RESUME}} {{IMPRESSION}} {{PIED}} {{DONNEES}} {{SCRIPTS_KATEX}}`… UN SEUL script de page (empreinte CSP calculée par `generer.py`) : y ajouter le JS, jamais un nouveau `<script>` | JS : bloc `/*pur:debut*/…/*pur:fin*/` = objet `PP` (tirer, noter, horloge, duree, tailles, histo, ajouter, libre, lire/ecrire/effacer, essaiValide), testé par node dans `tests/test_fonctions.py` ; `x*` = partiel blanc (`xstart`, `xfin`, `xtic`, `xdraw`) ; `imprimerPret` ; `garder` (focus conservé aux re-rendus) |
| `partiel_pret/katex.py` | KaTeX embarqué (défaut : polices base64, avis de licence MIT en commentaire, CSP sans réseau) ou CDN (`--cdn`, avec SRI) ; CSP : scripts par empreinte (jamais `'unsafe-inline'`), styles `'unsafe-inline'` (nécessaire : KaTeX et barres de score) | `tete(autonome, empreintes)`, `scripts(autonome)`, `csp`, `empreinte` |
| `partiel_pret/vendor/katex-0.16.9/` | KaTeX MIT copié du paquet npm (empreintes dans `PROVENANCE.txt`) | — |
| `partiel_pret/markdown.py` | Mini-Markdown sans dépendance pour les sections de résumé (formules protégées, HTML échappé) | `vers_html`, `en_ligne` |
| `partiel_pret/texte.py` | Découpage texte/formules `$…$`, écriture d'une formule échappée, longueur visible, normalisation, slug | `decouper`, `formule_html`, `longueur_visible` |
| `partiel_pret/extraction.py` | PDF → texte page par page (`pypdf`), repère les pages sans texte (scans) | `extraire`, `ecrire`, `nb_pages_texte` |
| `partiel_pret/cli.py` | Commandes `extraire`, `valider`, `generer` (codes de sortie 0/1/2) | `main` |
| `schema/pack.schema.json` | Schéma JSON du pack (pour éditeurs/agents) ; `tests/test_schema.py` vérifie qu'il colle au code | — |
| `prompts/fabriquer-pack.md` | Prompt texte.json → pack.json (adapté 6e→M2, mode cours / mode programme) + relecture humaine 10 min | — |
| `exemples/demo-pack.json`, `exemples/demo.html` | Démo publique originale (régression + ACP, 40 questions) | — |
| `outils/verifier_page.mjs` | Test de bout en bout Chromium/Playwright pour TOUT pack (68 vérifications) : QCM, résumé, KaTeX, CSP, console, hors ligne ; partiel blanc avec horloge accélérée (`page.clock`) : tirage, verrouillage à la fin du temps, note, rechargement, historique 10, clés localStorage intactes ; impression (`emulateMedia print` + `page.pdf` → `impression.pdf`, + PNG si `pdftoppm`) ; accessibilité (focus visible, texte ≥ 13 px hors indices KaTeX, 390 px sans débordement par vue) ; captures 1→11 | `node outils/verifier_page.mjs page.html captures [hors-ligne]` |
| `tests/` | pytest : `test_fonctions.py` (partiel blanc via node, impression, accessibilité CSS) ; un test par contrôle (`test_valider.py`, table `CAS`), sûreté (`test_surete.py` : chaque texte du pack remplacé par 11 attaques, CSP, licence), génération + aller-retour, Markdown, extraction (PDF fabriqué à la main), CLI, schéma, calculs de la démo | — |
| `reference/revision-maths-3.html` | Page cible d'origine (ne pas modifier) | — |

## Tâches fréquentes

- **Ajouter un contrôle** : écrire `controle_x(ctx)` dans `valider.py`, l'ajouter à `CONTROLES`, ajouter une ligne à `CAS` dans `tests/test_valider.py`.
- **Ajouter un champ au pack** : `pack.py` (`CHAMPS_*`, `OBLIGATOIRES_*`, et `champs_affiches` s'il est affiché) + `schema/pack.schema.json` (sinon `test_schema.py` échoue) + usage dans `generer.py` TOUJOURS via `surete.echapper` ou `surete.nettoyer`.
- **Permettre une balise** : `surete.BALISES` (+ prompt). Ne jamais ajouter d'attribut autre que `class`.
- **Ajouter une fonction à la page** : JS dans le script existant du gabarit (après `const D=…;`), logique pure dans `PP` + test node dans `tests/test_fonctions.py`, vérification navigateur dans `verifier_page.mjs`. Jamais de `<script>` en plus, jamais de `on…=` (CSP).
- **localStorage** : clé du pack `D.key` (progression QCM) ; `D.key+':chrono'` (épreuve en cours, reprise après rechargement) ; `D.key+':partiels'` (10 derniers essais). Toujours via `PP.lire/ecrire` (try/catch) ; on n'écrit l'historique que si la clé est vide ou déjà un tableau.
- **Changer le design** : `gabarit/page.html` (le test `test_meme_css_que_la_reference` exige de garder les lignes CSS d'origine ; ajouter, ne pas retirer).

## graphify (moins de lecture, moins de tokens)

Graphe déjà construit dans `graphify-out/` (ignoré par git, à reconstruire après des changements) :

```bash
cd /home/user/partiel-pret/moteur
GRAPHIFY_BACKEND=none graphify extract . --code-only && GRAPHIFY_BACKEND=none graphify cluster-only .
graphify outline partiel_pret/valider.py     # symboles d'un fichier avec n° de ligne
graphify def generer_html                    # où est défini un symbole
graphify callers indice_reponse              # qui l'appelle (+ vérification rg)
graphify callees generer_html                # ce qu'il appelle
graphify explain valider                     # voisins d'un nœud, en clair
```
`.graphifyignore` exclut KaTeX embarqué, la référence et les captures.
