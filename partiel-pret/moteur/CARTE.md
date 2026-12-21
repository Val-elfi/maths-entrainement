# CARTE du moteur (à lire avant d'ouvrir le code)

But : `pack.json` → une page HTML autonome (résumé + QCM), comme `reference/revision-maths-3.html`.
Python 3.11+, une seule dépendance (`pypdf`). Tests : `python -m pytest -q` (110 tests).

## Où est quoi

| Fichier | Rôle | Points d'entrée |
|---|---|---|
| `partiel_pret/pack.py` | Format du pack : champs, types, constantes (niveaux scolaires 6e→M2, types de source), lecture, normalisation (réponses texte → indices, tri par niveau) | `charger`, `normaliser`, `indice_reponse`, `CHAMPS_*`, `TYPES_SOURCE`, `NIVEAUX_SCOLAIRES` |
| `partiel_pret/valider.py` | Tous les contrôles. Un contrôle = une fonction `controle_*(ctx)` listée dans `CONTROLES`. Gravité `erreur` (bloque) ou `attention`. | `valider(pack, Options)` → `Rapport` (`.texte()`, `.bloquant(strict)`) |
| `partiel_pret/generer.py` | Remplit le gabarit : données QCM (format compact `D` du JS de référence), résumé, pied de page, lien retour, clé localStorage | `generer_html(pack, pour=, autonome=, retour=)`, `cle_stockage` |
| `partiel_pret/gabarit/page.html` | La page de référence vidée : CSS + JS identiques, emplacements `{{TETE}} {{TITRE}} {{RESUME}} {{PIED}} {{DONNEES}} {{SCRIPTS_KATEX}}`… | — |
| `partiel_pret/katex.py` | KaTeX embarqué (défaut : polices base64, CSP sans réseau) ou CDN (`--cdn`, avec SRI) | `tete(autonome)`, `scripts(autonome)` |
| `partiel_pret/vendor/katex-0.16.9/` | KaTeX MIT copié du paquet npm (empreintes dans `PROVENANCE.txt`) | — |
| `partiel_pret/markdown.py` | Mini-Markdown sans dépendance pour les sections de résumé (formules protégées, HTML échappé) | `vers_html`, `en_ligne` |
| `partiel_pret/texte.py` | Découpage texte/formules `$…$`, échappement dans les formules, longueur visible, normalisation, slug | `decouper`, `proteger_formules`, `longueur_visible` |
| `partiel_pret/extraction.py` | PDF → texte page par page (`pypdf`), repère les pages sans texte (scans) | `extraire`, `ecrire`, `nb_pages_texte` |
| `partiel_pret/cli.py` | Commandes `extraire`, `valider`, `generer` (codes de sortie 0/1/2) | `main` |
| `schema/pack.schema.json` | Schéma JSON du pack (pour éditeurs/agents) ; `tests/test_schema.py` vérifie qu'il colle au code | — |
| `prompts/fabriquer-pack.md` | Prompt texte.json → pack.json (adapté 6e→M2, mode cours / mode programme) + relecture humaine 10 min | — |
| `exemples/demo-pack.json`, `exemples/demo.html` | Démo publique originale (régression + ACP, 40 questions) | — |
| `outils/verifier_page.mjs` | Test de bout en bout Chromium/Playwright (3 réponses, score, erreurs, résumé, KaTeX, console, hors ligne, captures) | `node outils/verifier_page.mjs page.html captures [hors-ligne]` |
| `tests/` | pytest : un test par contrôle (`test_valider.py`, table `CAS`), génération + aller-retour, Markdown, extraction (PDF fabriqué à la main), CLI, schéma, calculs de la démo | — |
| `reference/revision-maths-3.html` | Page cible d'origine (ne pas modifier) | — |

## Tâches fréquentes

- **Ajouter un contrôle** : écrire `controle_x(ctx)` dans `valider.py`, l'ajouter à `CONTROLES`, ajouter une ligne à `CAS` dans `tests/test_valider.py`.
- **Ajouter un champ au pack** : `pack.py` (`CHAMPS_*`, `OBLIGATOIRES_*`) + `schema/pack.schema.json` (sinon `test_schema.py` échoue) + usage dans `generer.py`.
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
