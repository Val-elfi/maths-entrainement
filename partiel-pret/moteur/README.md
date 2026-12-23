# Partiel Prêt — le moteur

Un cours en PDF → une page de révision en **un seul fichier HTML** : résumé du cours + QCM corrigé
(4 niveaux, trèfle ☘ pour les choix multiples, « revoir mes erreurs », sauvegarde automatique),
**partiel blanc chronométré** et **version imprimable / PDF** avec corrigé.
La page marche **sans Internet** et n'envoie rien à personne.

Démo : ouvrir `exemples/demo.html` dans un navigateur.

## Installation (une fois)

Il faut Python 3.11 ou plus. Dans ce dossier :

```bash
pip install pypdf pytest
```

## Les 5 commandes

Toutes se lancent depuis ce dossier (`moteur`).

**1. Lire le cours** — sort le texte de chaque page du PDF :

```bash
python -m partiel_pret extraire cours.pdf -o texte.json
```

**2. Fabriquer le pack** — ouvrir `prompts/fabriquer-pack.md`, copier le prompt dans Claude avec
`texte.json`, enregistrer la réponse dans `pack.json`.

**3. Contrôler le pack** — dit en français ce qui est faux (réponse impossible, formule mal fermée,
page qui n'existe pas, explication qui cite « la dernière option » alors que les options sont mélangées,
énoncé « Même graphe : … » ou « l'exemple 12 du cours » sans ses données, options en double même écrites
autrement comme $x^2$ et $x^{2}$…) :

```bash
python -m partiel_pret valider pack.json --texte texte.json
```

Si « BLOQUÉ » : recoller le rapport à Claude (« corrige exactement ces points »), puis recommencer.
Avant livraison : `valider --strict` (les points « à vérifier » bloquent aussi, et chaque formule est
rendue par le vrai KaTeX si `node` est installé).

**4. Fabriquer la page** — avec le prénom de l'élève en bas de page :

```bash
python -m partiel_pret generer pack.json -o revision.html --pour Léa
```

Options : `--retour-url https://monsite.fr` ajoute un lien « ← Partiel Prêt » ; `--cdn` fait une page
plus légère qui a besoin d'Internet.

**5. Vérifier que tout marche** :

```bash
python -m pytest -q
```

Puis la **relecture humaine de 10 minutes** (fin de `prompts/fabriquer-pack.md`) avant toute livraison.

## Dans la page

- **Partiel blanc** (onglet du même nom) : 10, 20 ou 40 questions (20 par défaut) tirées au hasard dans
  tous les niveaux et mélangées ; 30 s, 1 min (défaut) ou 2 min par question. Rien n'est corrigé avant la
  fin ; à la fin du temps les réponses sont verrouillées et la copie est ramassée. Résultat : note /20,
  temps passé, réussite par niveau, chaque erreur avec son explication et un bouton « Revoir dans le QCM ».
  Les 10 derniers essais restent sur l'appareil (localStorage, rien n'est envoyé). Un rechargement de la
  page en pleine épreuve la reprend avec le même temps limite.
  **Nom selon le public** (1.5) : « Entraînement chronométré » pour un pack de collège ou de lycée
  (`niveau_scolaire` 6e → Tle), « Partiel blanc » au supérieur ; on peut l'imposer avec
  `"meta": {"libelle_examen": "Brevet blanc"}` (texte simple, 40 caractères au plus). « Copie » et note /20
  sont gardées (vocabulaire du collège et du lycée aussi).
- **Chapitres** (1.5, facultatif) : `"groupe": "Chapitre 2 · Limites"` dans chaque question (texte court).
  Le partiel blanc tire alors une part de chaque groupe, proportionnelle à sa taille (au moins une question
  par groupe dès que le partiel en a assez), puis, dans chaque groupe, les niveaux à tour de rôle ; le résultat
  donne le score **par thème** et **par niveau**. Sur 20 000 tirages simulés (7 chapitres, 306 questions),
  aucun chapitre ne manque à 10, 20 ou 40 questions (sans groupe : un chapitre manquait dans 89 %, 29 % et
  1,3 % des partiels). Ajouter des groupes ne remet pas la progression à zéro.
- **Figures** (1.6, facultatif) : droite graduée, repère avec courbes (`"expression": "x^2 - 1"`, sans eval),
  triangle, polygone, barres, histogramme, boîte à moustaches. Le pack les **décrit** (`"figure": {…}` dans une
  question, `"figures": […]` + `[[figure:1]]` dans une section du résumé), le moteur les **dessine** en SVG à la
  génération (aucun script ajouté, aucun SVG venu du pack). Texte alternatif `alt` obligatoire, lisible à 390 px,
  thème clair et sombre, imprimé net. Guide avec un exemple par type : `FIGURES.md`.
- **À revoir aujourd'hui** (onglet, ou lien direct `page.html#revoir`) : révision espacée simple (boîtes de
  Leitner). Chaque réponse corrigée (QCM, « Revoir mes erreurs », partiel blanc ; les questions laissées sans
  réponse au partiel blanc ne comptent pas) est notée sur l'appareil : une question revient 1 jour après une
  erreur, puis 3, 7, 14 et 30 jours après chaque bonne réponse d'affilée. L'onglet repose dans le QCM les
  questions dont la date est arrivée. Données : `<clé-du-pack>:suivi` ; résumé de chaque page vue dans l'index
  commun `partiel-pret:index` (lu par une page d'accueil de la même origine). Rien n'est envoyé.
- **Barème des ☘** (plusieurs bonnes réponses), dans le score du QCM et au partiel blanc, affiché dans la page :
  par défaut « points partiels » : avec k bonnes réponses et f fausses, +1/k par bonne case cochée, −1/f par
  fausse case cochée, jamais moins de 0 (tout cocher rapporte 0). Pour noter tout ou rien : dans le pack,
  `"meta": {"bareme_multi": "tout_ou_rien", …}`. Les essais déjà enregistrés restent lisibles.
- **Imprimer / PDF** (bouton, ou Ctrl+P depuis n'importe quel onglet) : le résumé, puis les questions
  numérotées avec leurs options A, B, C… sans réponse, puis une page « Corrigé » (lettres, réponses,
  explications, source). Les formules s'impriment. Pour un PDF : choisir « Enregistrer au format PDF ».
- **Clavier** : 1 à 6 cocher ; Entrée valider puis suivante ; ← → précédente / suivante ; Tab et Espace
  pour tous les boutons (contour de focus visible) ; Ctrl+P imprimer. Liste dans « Raccourcis clavier »
  sous la carte des questions, avec une case pour couper les touches 1 à 6 (commande vocale, lecteur d'écran).
- **Accessibilité** (depuis 1.4, WCAG 2.2 AA visé) : chaque question est un titre, chaque réponse est lue
  « Réponse 2 : … » (formules dites en français : « x au carré plus 1 »), le verdict est annoncé, le focus suit
  (Valider → Suivante → question suivante), contrastes AA en clair et en sombre, rien n'est coupé au zoom 400 %
  (tableaux et formules larges défilent). Partiel blanc : case **Tiers-temps** (un tiers de temps en plus).
  Détails, limites (pas encore testé avec un vrai lecteur d'écran ni Firefox) et tests : `ACCESSIBILITE.md`.

## Bon à savoir

- Les questions citent leur page : l'élève vérifie dans son cours.
- Mise en page : une ponctuation (« ? », « ; », « : », « » »…) n'est jamais rejetée seule à la ligne après une
  formule, ni un « « » seul en fin de ligne avant (espaces insécables posées à la génération, version 1.3.1).
- Chaque page dit « Vérifie toujours avec ton cours » : une erreur reste possible.
- Niveaux acceptés : 6e, 5e, 4e, 3e, 2nde, 1re, Tle, L1, L2, L3, M1, M2.
- Packs `type_source: "programme"` : la source de chaque correction est précédée de « Programme officiel : »
  (6e → Tle) ou « Référence : » (`niveau_scolaire` L1 → M2, pas de programme national) ; libellé libre
  possible avec `"meta": {"libelle_source": "Maquette :"}` (texte simple).
- Sécurité : le pack peut être écrit par une IA à partir d'un document reçu. Tout texte passe par
  `partiel_pret/surete.py` (liste blanche : quelques balises, aucun attribut sauf `class`), et la page
  n'exécute que ses propres scripts (CSP à empreintes sha256).
- Liens dans le résumé (1.5) : dans une section `"format": "html"` seulement,
  `<a href="../chapitre-2/chapitre-2.html">…</a>` ou `<a href="#r-3">…</a>` : chemin relatif simple (lettres,
  chiffres, `. _ / # -`), `href` seul. Refusés : `http://`, `//site`, `/chemin`, `javascript:`, `data:`, espaces,
  entités… Un lien `#section` reste dans le résumé ; `#examen`, `#qcm` changent d'onglet.
- Vérifier une page dans Chromium : `node outils/verifier_page.mjs page.html captures/ hors-ligne`
  (Playwright ; marche pour tout pack ; teste aussi le partiel blanc avec une horloge accélérée,
  l'impression avec un vrai PDF `captures/impression.pdf`, le focus, les tailles de texte, le mobile et
  l'accessibilité ; avec `AXE_CORE=/chemin/axe.min.js`, ajoute un passage axe-core sur chaque vue).
- Détails techniques : `CARTE.md`. Format du pack : `schema/pack.schema.json`.
