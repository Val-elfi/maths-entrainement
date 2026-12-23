# Accessibilité des pages générées (moteur 1.6.0, 23/12/2026 ; audit complet en 1.4.0)

Public : élèves dès le collège et étudiants, dont certains utilisent un lecteur d'écran, le clavier seul, le
zoom à 200 % ou plus, ou ont des troubles DYS. Référence : WCAG 2.2 niveau AA.
Tout est dans `partiel_pret/gabarit/page.html` (CSS + l'unique script de page, CSP par empreintes inchangée),
`partiel_pret/generer.py` (`tableaux_accessibles`) et `partiel_pret/markdown.py` (coin de tableau vide).

## Audit fait (Chromium 1280 / 640 / 390 / 320 px, thèmes clair et sombre)

- **axe-core 4** (WCAG 2.0/2.1/2.2 A et AA + bonnes pratiques) sur chaque vue : QCM avant et après réponse
  (juste, fausse), « Revoir mes erreurs », « À revoir aujourd'hui », Résumé, Partiel blanc (réglages, en cours,
  résultat), impression (`emulateMedia print`), et `packs/index.html`. **Avant** : 7 problèmes ; **après** :
  0 violation sur la démo, `site/demo.html`, les 6 packs et l'index, en clair et en sombre.
- **Arbre d'accessibilité** de Chromium (`ariaSnapshot`) : nom et rôle de chaque option, titres, minuteur.
- **Firefox : pas testé** (`playwright.firefox.launch()` échoue : navigateur non installé dans cet environnement).
  Safari non plus. **Aucun vrai lecteur d'écran** (NVDA, JAWS, VoiceOver) n'a été utilisé.

## Ce qui a été corrigé (1.4)

| Problème trouvé | Gravité | Correction |
|---|---|---|
| Option faite d'une formule seule (« $0{,}6$ », « $\frac{1}{8}$ ») annoncée « 1, bouton » : Chromium **ne compte pas le MathML** dans le nom d'un bouton ou d'un titre | grave (1.1.1, 4.1.2) | Chaque option s'appelle « Réponse k : … » ; dans un bouton, un lien, un titre ou un `<th>`, chaque formule reçoit un `aria-label` en français (`PP.parler` : « x au carré plus 1 », « fraction a plus b sur 2 fin de fraction », « somme pour i égale 1 à n… »). Ailleurs (résumé, explications) le MathML de KaTeX reste lu tel quel |
| ✓ ✗ et numéro de touche lus dans le nom des options ; état après correction donné par la couleur seule | sérieux (1.3.1, 1.4.1) | coche et numéro `aria-hidden` ; état dit en toutes lettres : « (ta réponse, juste) », « (ta réponse, fausse) », « (bonne réponse, non cochée) » ; réponses dans un groupe nommé « Réponses, une seule possible / plusieurs possibles » ; ☘ caché, remplacé par « Plusieurs réponses possibles. » |
| Focus perdu (sur `<body>`) après « Valider », après ← →, à la dernière question, au début du partiel blanc ; Tab repartait du haut de la page | sérieux (2.4.3) | Valider → focus sur « Suivante » (ou la correction) + verdict annoncé (« Mauvaise réponse. Il fallait la réponse 3. ») ; Suivante / Précédente / ← → → focus sur le titre de la nouvelle question ; début d'épreuve → titre de la question 1 ; Réessayer, Retour, « Revoir dans le QCM » → titre de la question ; lien du résumé → titre de la section |
| Pas de titre entre le `h1` et « Toutes les questions » (`h3`) dans le QCM et l'épreuve | modéré (1.3.1) | la question est un titre de niveau 2 (`role="heading" aria-level="2"`, sur un `div` car un énoncé peut contenir paragraphe ou tableau), niveau 4 dans la liste des erreurs du résultat |
| Numéro « Question 2 » rouge sur gris : 4,0:1 ; étiquette blanche sur rouge clair en thème sombre : 3,1:1 | sérieux (1.4.3) | `--red-txt` (#c40f09 / #ff5a4f) pour `.meta b` ; étiquette sur #c0170f en sombre (6,2:1). Test `test_contrastes_texte_aa` : 17 paires texte/fond ≥ 4,5:1 dans les deux thèmes |
| Carte des questions : juste / fausse distinguées par la couleur seule ; question en cours non signalée | sérieux (1.4.1, 4.1.2) | ✓ ou ✗ après le numéro ; `aria-label` « Question 5, fausse / juste / en partie juste » ; `aria-current` sur la question en cours |
| Touches 1 à 6 actives partout (gênent commande vocale et lecteurs d'écran en mode formulaire) | sérieux (2.1.4) | case « Touches 1 à 6 pour cocher » dans « Raccourcis clavier », réglage gardé dans `partiel-pret:reglages` (commun aux pages, jamais écrit sur une valeur étrangère) ; `aria-keyshortcuts` quand elles sont actives |
| Minuteur : `aria-label` remplaçait l'heure ; début d'épreuve et confirmations non annoncés | modéré (4.1.3) | `role="timer"` contenant « Temps restant : 12:34 » ; région `role="status"` : début, 5 min et 1 min restantes, « Appuie encore pour rendre la copie / tout effacer », « Progression effacée » |
| À 320 px (zoom 400 %), formule centrée `$$…$$` trop large coupée (pack 6e) ; boîtes MathML de KaTeX hors des conteneurs défilants | sérieux (1.4.10) | `.katex-display` défile dans son conteneur ; conteneurs qui défilent en `position:relative` ; tableaux HTML bruts (résumé, énoncé, explication) placés dans `div.scroll` par `tableaux_accessibles` |
| `<th>` vide (coin d'un tableau à double entrée), Markdown et HTML | mineur (1.3.1) | devient `<td>` |
| Au zoom 200 %, le titre focalisé au début de l'épreuve restait hors de l'écran | modéré (2.4.11) | focus avec défilement, `scroll-padding-top` agrandi sous la barre collante du chrono à ≤ 560 px |
| Pas d'aménagement de temps au partiel blanc | 2.2.1 (temps essentiel à un examen blanc) | case « Tiers-temps : un tiers de temps en plus », gardée dans `partiel-pret:reglages` |

## Ajouts 1.5 (vérifiés)

- **Nom de l'épreuve selon le public** : « Entraînement chronométré » (6e → Tle) ou « Partiel blanc » (supérieur),
  ou `meta.libelle_examen`. Le même nom est dans l'onglet (nom accessible du lien, avec le temps restant pendant
  l'épreuve), le titre `h2`, la méta de chaque question, le titre du résultat, le bouton « Nouvel… » et les
  annonces `role=status` (« Entraînement chronométré commencé : 20 questions, 20 min 00 s. », « … : plus que
  5 minutes. »). `verifier_page.mjs` contrôle onglet, titre, annonce et résultat. À 390 px l'onglet passe sur
  une 2e ligne de la barre (rien ne déborde, vérifié).
- **Groupes** : nom du groupe dans la méta de la question (texte) ; résultat : titres `h3` « Par thème » et
  « Par niveau » avant leurs barres (le score est aussi écrit « 1/6 », pas seulement la longueur de la barre).
- **Liens du résumé** : soulignés et en couleur (pas la couleur seule, 1.4.1), même contour de focus 3 px ;
  un lien `#section` déplace le focus sur le titre de la section (comme les liens du menu du résumé) ; le texte
  du lien est obligatoire (lien vide refusé par le validateur : un lecteur d'écran ne pourrait pas le nommer).
- axe-core : 0 violation sur la démo (groupes + lien interne), `site/demo.html`, les 7 packs régénérés (5 de collège/lycée : onglet « Entraînement chronométré »).

## Ajouts 1.6 : figures (vérifiés)

- **Nom** : chaque figure est `<svg role="img" aria-label="…">` + `<title>` ; le texte vient du champ `alt`
  **obligatoire** du pack (validé non vide, ≤ 400 caractères, sans `$`) ; le dessin (nombres, lettres) est dans
  un `<g aria-hidden="true">` : le lecteur d'écran lit l'alt, pas « 0 1 2 A B ». La figure est hors du titre de la
  question (titre = énoncé seul), juste dessous. Légende visible facultative (`<figcaption>`, formules lues).
  Consigne aux auteurs : l'alt donne les données utiles pour répondre, jamais la réponse (FIGURES.md).
- **Pas la couleur seule** (1.4.1) : courbes en trait plein / tirets / pointillés / mixte et nommées sur la figure
  (attention `FIGURE_COURBE_SANS_NOM` sinon), points nommés, valeurs écrites au-dessus des barres et des classes,
  angle droit marqué d'un carré, longueurs égales codées par des traits.
- **Contrastes** (1.4.3, 1.4.11) : couleurs par variables du thème (`currentColor`, `--slate`, `--red-txt`, `--ok`)
  sur le fond de la figure (`--bg`) : tracés ≥ 3:1, textes ≥ 4,5:1, contrôlés par `verifier_page.mjs` en clair et
  en sombre ; halo de la couleur du fond derrière chaque nombre posé sur le quadrillage ou une courbe.
- **390 px et zoom** (1.4.4, 1.4.10) : SVG à 100 % de la colonne (460 px au plus), viewBox de 340 unités,
  police 14,5 → texte réel ≥ 13 px dès 305 px de large (315 px dans la carte d'une question à 390 px : 13,4 px ;
  vérifié pour chaque figure du résumé et des questions) ; rien ne déborde à 390, 640 (200 %) et 320 px.
- **Impression** : figures vectorielles (nettes dans le PDF), 9 cm de large, jamais coupées entre deux pages,
  couleurs du thème d'impression.
- axe-core : 0 violation sur la démo (2 figures dans le résumé, 1 dans une question), en clair et en sombre.
- **Limites** : une figure complexe (4 courbes, 20 points) reste résumée par une phrase : pas de tableau de
  données équivalent généré automatiquement ; noms de courbes placés par une heuristique (ils évitent les points,
  pas toujours les autres courbes) ; Firefox / Safari / lecteurs d'écran réels non testés (comme 1.4).

## Conforme (vérifié)

- Langue `lang="fr"` ; titre de page ; repères `header`, `nav`, `main`, `footer` ; onglet courant `aria-current="page"`.
- Clavier seul : tout est atteignable (Tab, Entrée, Espace), aucun piège (tour complet des vues QCM et Résumé),
  contour de focus 3 px à ≥ 3:1 sur chaque arrêt (1.3), ordre de tabulation = ordre visuel.
- Formules : KaTeX en `htmlAndMathml`, la partie visuelle `aria-hidden="true"` (358/358 dans la démo) ; MathML
  présent pour les lecteurs qui le lisent.
- Contrastes AA en thème clair et sombre (axe + test des couleurs du gabarit) ; texte ≥ 13 px.
- Zoom 200 % (640 px) et 320 px : aucune vue ne défile en largeur, rien n'est coupé ; espacement du texte
  agrandi (WCAG 1.4.12 : interligne 1,5, lettres 0,12 em, mots 0,16 em) : aucun texte coupé.
- `prefers-reduced-motion` : la seule animation (bordure des options) n'existe que sous `no-preference` ;
  aucun défilement animé.
- Liens explicites (« ← Accueil », « ← Tous les packs », noms des sections du résumé).
- Impression : nav, QCM et partiel blanc masqués, questions puis corrigé.

## Pas conforme, ou pas vérifié

- **Lecteurs d'écran réels non testés** : tout repose sur l'arbre d'accessibilité de Chromium et axe-core.
  À faire avant d'annoncer « accessible » : NVDA + Chrome/Firefox (Windows), VoiceOver + Safari (iPhone, Mac).
- **Lecture des formules simplifiée** (`PP.parler`) : « 1,2 » lu comme un décimal ; majuscules non distinguées ;
  `\sim` lu « tilde », `\mid` « barre » ; une commande inconnue est lue par son nom. Dans le résumé et les
  explications, la lecture dépend du lecteur d'écran (NVDA a besoin de l'extension MathCAT pour bien lire le
  MathML).
- **Options = boutons bascule** (`aria-pressed`), pas des boutons radio / cases natives : le lecteur dit
  « bouton bascule, enfoncé » et non « bouton radio 2 sur 4 » (choix : ← → servent déjà à changer de question).
  Le nom du groupe dit s'il y a une ou plusieurs réponses.
- **Firefox, Safari, mode contraste élevé de Windows** (`forced-colors`) non testés ; les états restent lisibles
  sans couleur (✓ ✗, pointillés) mais rien n'a été vérifié.
- **Texte seul agrandi** (réglage « taille de police » du navigateur sans zoom) : les tailles sont en px, il
  n'agit pas ; le zoom de la page, lui, marche (1.4.4 satisfait par le zoom).
- **Partiel blanc minuté** : le temps fait partie de l'exercice (exception « essentiel » de 2.2.1) ; on peut
  choisir 2 min par question et le tiers-temps, mais pas « sans limite ». Le QCM, lui, n'est jamais minuté.
- Pas de lien d'évitement (5 onglets avant le contenu ; repères présents) ; la carte des questions fait 40 à
  120 arrêts de tabulation avant « Revoir mes erreurs ».
- DYS : pas de police adaptée au choix, pas de mode « une seule colonne » ; interligne 1,55, texte non justifié.

## Comment tester

```bash
cd moteur
python -m pytest -q                                   # 590 tests (formules lues, contrastes, structure, tableaux, figures)
node outils/verifier_page.mjs page.html captures hors-ligne   # 103 à 110 vérifications (selon groupes, liens internes et figures), dont 14 d’accessibilité 1.4 et 6 de figures
# avec axe-core (facultatif, hors du projet) : 8 passages de plus (111 à 118)
mkdir -p /tmp/axe && (cd /tmp/axe && npm install axe-core)
AXE_CORE=/tmp/axe/node_modules/axe-core/axe.min.js node outils/verifier_page.mjs page.html captures hors-ligne
```
Captures : `13-sombre-qcm.png` (thème sombre), `14-zoom-200.png` (début d'épreuve à 640 px), `15-figure-resume-390.png`, `16-figure-question-390.png`, `17-figure-sombre.png` (figures, 1.6).

À la main (10 min) :
1. Clavier seul, sans souris : Tab jusqu'à une réponse, Espace, Tab jusqu'à « Valider », Entrée → le focus est sur
   « Suivante » ; Entrée → titre de la question suivante. Faire de même au partiel blanc.
2. Lecteur d'écran (NVDA : Insert+F7 liste des titres ; VoiceOver : rotor) : chaque question est un titre ;
   une option « $0{,}6$ » est lue « Réponse 2 : 0,6 » ; après Valider, le verdict est annoncé.
3. Zoom 200 % puis 400 % (Ctrl +) : rien ne dépasse ni n'est coupé ; formules et tableaux larges défilent seuls.
4. Thème sombre du système : texte lisible partout.
5. « Raccourcis clavier » → décocher « Touches 1 à 6 » : la touche 1 ne coche plus rien.
