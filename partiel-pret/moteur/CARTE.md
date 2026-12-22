# CARTE du moteur (à lire avant d'ouvrir le code)

But : `pack.json` → une page HTML autonome (résumé + QCM), comme `reference/revision-maths-3.html`.
Python 3.11+, une seule dépendance (`pypdf`). Tests : `python -m pytest -q` (340 tests, dont 1 dans Chromium ~12 s, sauté sans Playwright). Moteur 1.2.0.

## Où est quoi

| Fichier | Rôle | Points d'entrée |
|---|---|---|
| `partiel_pret/pack.py` | Format du pack : champs, types, constantes (niveaux scolaires 6e→M2, types de source), lecture, normalisation (réponses texte → indices, tri par niveau), **liste de tous les textes affichés** avec leur nature (libellé / html / markdown) ; barème des ☘ (`meta.bareme_multi` : `partiel` par défaut, `tout_ou_rien`) | `charger`, `normaliser`, `indice_reponse`, `champs_affiches`, `CHAMPS_*`, `TYPES_SOURCE`, `NIVEAUX_SCOLAIRES`, `BAREMES`, `bareme` |
| `partiel_pret/surete.py` | **Seul chemin du texte vers la page** : `echapper` (libellés) ou `nettoyer` (liste blanche via html.parser : b, i, em, strong, code, sub, sup, br, small, span, p, ul/ol/li, table…td, div, h3, h4 ; aucun attribut sauf `class` ; commentaires refusés). `analyser` = même code + problèmes, lu par le validateur | `nettoyer`, `echapper`, `analyser`, `texte_seul`, `BALISES` |
| `partiel_pret/latex.py` | Formules : contrôle syntaxique (commandes lues dans le KaTeX embarqué, \left/\right, \begin/\end, $ imbriqués, \href interdit) ; rendu réel par node + KaTeX avec `--strict` | `problemes_syntaxe`, `rendre_avec_node`, `commandes_katex` |
| `partiel_pret/valider.py` | Tous les contrôles. Un contrôle = une fonction `controle_*(ctx)` listée dans `CONTROLES`. Gravité `erreur` (bloque) ou `attention`. Questions autonomes : `renvois_de_place` (option citée par sa place → erreur `OPTION_DESIGNEE_PAR_SA_PLACE`), `enonce_dependant` (« Même … » sans données) et `renvoi_au_cours` (« l'exemple 12 », « l'automate du cours », « vue en cours », « exercice 3 du TD », « plus haut » sans les données recopiées : tableau, ≥ 3 formules ou ≥ 3 nombres ; permis : « (exemple 9) », objet nommé par son contenu « …du cours qui reconnaît $…$ ») → attention `ENONCE_DEPENDANT` (bloquant en --strict). Doublons d'options/questions : `texte.normaliser` (formules : `normaliser_formule`). `BAREME_INCONNU` (erreur) | `valider(pack, Options)` → `Rapport` (`.texte()`, `.bloquant(strict)`) |
| `partiel_pret/generer.py` | Remplit le gabarit (chaque texte via `surete.py`) : données QCM (format compact `D` du JS de référence), résumé, pied de page, lien retour, clé localStorage ; calcule les empreintes sha256 des scripts pour la CSP et refuse une page dont un script n'a pas d'empreinte ; `D.bm` = barème des ☘, textes fixes `TEXTES_BAREME` → `{{BAREME_COURT}}` (légende) et `{{BAREME}}` (`#bareme` sous la carte, partiel blanc, consigne imprimée) | `generer_html(pack, pour=, autonome=, retour=)`, `cle_stockage`, `html_impression` (questions + corrigé imprimables, à partir des données déjà nettoyées) |
| `partiel_pret/gabarit/page.html` | La page de référence vidée (CSS d'origine intact) + ajouts 1.1 : vues QCM / Résumé / **Partiel blanc** (`#examen`), bouton « Imprimer / PDF », section `#impression` (cachée à l'écran, montrée par `@media print`), aide clavier `<details class="aide">`. Emplacements `{{TETE}} {{TITRE}} {{RESUME}} {{IMPRESSION}} {{PIED}} {{DONNEES}} {{SCRIPTS_KATEX}}`… UN SEUL script de page (empreinte CSP calculée par `generer.py`) : y ajouter le JS, jamais un nouveau `<script>` | JS : bloc `/*pur:debut*/…/*pur:fin*/` = objet `PP` (tirer, points (barème ☘), noter (points partiels, `pts`, `part`), fmtPts, horloge, duree, tailles, histo, ajouter, libre, lire/ecrire/effacer, essaiValide), testé par node dans `tests/test_fonctions.py` ; `x*` = partiel blanc (`xstart`, `xfin`, `xtic`, `xdraw`) ; `imprimerPret` ; `garder` (focus conservé aux re-rendus) |
| `partiel_pret/katex.py` | KaTeX embarqué (défaut : polices base64, avis de licence MIT en commentaire, CSP sans réseau) ou CDN (`--cdn`, avec SRI) ; CSP : scripts par empreinte (jamais `'unsafe-inline'`), styles `'unsafe-inline'` (nécessaire : KaTeX et barres de score) | `tete(autonome, empreintes)`, `scripts(autonome)`, `csp`, `empreinte` |
| `partiel_pret/vendor/katex-0.16.9/` | KaTeX MIT copié du paquet npm (empreintes dans `PROVENANCE.txt`) | — |
| `partiel_pret/markdown.py` | Mini-Markdown sans dépendance pour les sections de résumé (formules protégées, HTML échappé) | `vers_html`, `en_ligne` |
| `partiel_pret/texte.py` | Découpage texte/formules `$…$`, écriture d'une formule échappée, longueur visible, normalisation pour les doublons (`$x^{2}$`=`$x^2$`, `\frac12`=`\frac{1}{2}`=`\dfrac{1}{2}`, `\left(`=`(`, espaces et `\,` ignorés, `\leq`=`\le`, `$2$`=`2` ; la casse compte dans les formules), slug | `decouper`, `formule_html`, `longueur_visible`, `normaliser`, `normaliser_formule` |
| `partiel_pret/extraction.py` | PDF → texte page par page (`pypdf`), repère les pages sans texte (scans) | `extraire`, `ecrire`, `nb_pages_texte` |
| `partiel_pret/cli.py` | Commandes `extraire`, `valider`, `generer` (codes de sortie 0/1/2) | `main` |
| `schema/pack.schema.json` | Schéma JSON du pack (pour éditeurs/agents) ; `tests/test_schema.py` vérifie qu'il colle au code | — |
| `prompts/fabriquer-pack.md` | Prompt texte.json → pack.json (adapté 6e→M2, mode cours / mode programme) + relecture humaine 10 min | — |
| `exemples/demo-pack.json`, `exemples/demo.html` | Démo publique originale (régression + ACP, 40 questions) | — |
| `outils/verifier_page.mjs` | Test de bout en bout Chromium/Playwright pour TOUT pack (73 vérifications ; Chromium seulement, Firefox non installé) : QCM, résumé, KaTeX, CSP, console, hors ligne ; partiel blanc avec horloge accélérée (`page.clock`) : tirage, verrouillage à la fin du temps, note, rechargement, historique 10, clés localStorage intactes ; impression (`emulateMedia print` + `page.pdf` → `impression.pdf`, + PNG si `pdftoppm`) ; accessibilité (focus visible sur 8 arrêts puis sur TOUS les arrêts de tabulation des vues QCM (question corrigée) et Résumé : contour ≥ 2 px et contraste ≥ 3:1 avec le fond ; points partiels d'une ☘ dans le verdict et le score ; texte ≥ 13 px hors indices KaTeX, 390 px sans débordement par vue) ; captures 1→11 | `node outils/verifier_page.mjs page.html captures [hors-ligne]` |
| `tests/` | pytest : `test_fonctions.py` (partiel blanc via node dont points partiels et conversion de l'historique, impression, accessibilité CSS) ; `test_navigateur.py` (mini-pack `$x_1$` + ☘ passé dans `verifier_page.mjs`, sauté sans Chromium) ; un test par contrôle (`test_valider.py`, table `CAS`), sûreté (`test_surete.py` : chaque texte du pack remplacé par 11 attaques, CSP, licence), génération + aller-retour, Markdown, extraction (PDF fabriqué à la main), CLI, schéma, calculs de la démo | — |
| `reference/revision-maths-3.html` | Page cible d'origine (ne pas modifier) | — |

## Tâches fréquentes

- **Ajouter un contrôle** : écrire `controle_x(ctx)` dans `valider.py`, l'ajouter à `CONTROLES`, ajouter une ligne à `CAS` dans `tests/test_valider.py`.
- **Ajouter un champ au pack** : `pack.py` (`CHAMPS_*`, `OBLIGATOIRES_*`, et `champs_affiches` s'il est affiché) + `schema/pack.schema.json` (sinon `test_schema.py` échoue) + usage dans `generer.py` TOUJOURS via `surete.echapper` ou `surete.nettoyer`.
- **Permettre une balise** : `surete.BALISES` (+ prompt). Ne jamais ajouter d'attribut autre que `class`.
- **Ajouter une fonction à la page** : JS dans le script existant du gabarit (après `const D=…;`), logique pure dans `PP` + test node dans `tests/test_fonctions.py`, vérification navigateur dans `verifier_page.mjs`. Jamais de `<script>` en plus, jamais de `on…=` (CSP).
- **localStorage** : clé du pack `D.key` (progression QCM) ; `D.key+':chrono'` (épreuve en cours, reprise après rechargement) ; `D.key+':partiels'` (10 derniers essais). Toujours via `PP.lire/ecrire` (try/catch) ; on n'écrit l'historique que si la clé est vide ou déjà un tableau. Points du QCM recalculés depuis `ans[i].sel` (rien à convertir) ; essais de `:partiels` d'avant 1.2 (sans `bareme`) lus par `PP.histo` comme `tout_ou_rien`, `pts = ok`, réécrits ainsi au prochain essai.
- **Focus** : tout `:focus-visible` a un contour de 3 px (Chromium rend focalisable tout conteneur qui défile). `.opt .t` absorbe le débord de 1 à 5 px des formules (indices, racines, `\dfrac`) : sinon chaque option-formule devient un arrêt de tabulation.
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
