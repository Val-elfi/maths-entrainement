# Prompt : fabriquer un pack (texte du cours → pack.json)

À coller dans une conversation Claude (ou à donner à un agent) **avec** le fichier `texte.json`
produit par `python -m partiel_pret extraire cours.pdf -o texte.json`.
Format de sortie : `schema/pack.schema.json`. Après génération : `valider`, corriger, relire (section B).

Deux usages :
- **Mode cours** (offre « ton cours → ta page ») : `type_source` = `page` ou `diapo`, tout vient du cours fourni.
- **Mode programme** (packs originaux par niveau, 6e → M2) : pas de cours d'enseignant. Contenu écrit
  par nous, aligné sur le programme officiel. `type_source` = `programme`, `source` = référence au programme
  (ex. « BO 2019, 1re spécialité, Second degré »). Ne jamais recopier un manuel, un site ou un cours.

---

## A. Le prompt (à copier tel quel, remplir les crochets)

```
Tu fabriques un pack de révision au format JSON « partiel-pret/pack@1 ».

ENTRÉES
- Texte du cours, page par page : [coller texte.json, ou « voir fichier joint »]
- Niveau scolaire : [6e | 5e | 4e | 3e | 2nde | 1re | Tle | L1 | L2 | L3 | M1 | M2]
- Prénom de l'élève (pied de page, facultatif) : [prénom ou vide]
- Mode : [cours | programme]

RÈGLE D'OR
Uniquement le contenu fourni (mode cours) ou le programme officiel du niveau (mode programme).
Rien d'inventé, aucune notion hors programme, aucune note promise. Dans le doute sur un point : ne pas
en faire une question.

SORTIE : un seul objet JSON, rien autour, avec :
- "format": "partiel-pret/pack@1", "titre", "sous_titre" (1 phrase), "matiere", "niveau_etudes" (texte
  libre, ex. « M1 MIAGE »), "niveau_scolaire" (valeur exacte de la liste), "type_source"
  ("page", "diapo" ou "programme").
- "resume": {"sections": [...]} : 4 à 6 sections, chacune {"id","nav","titre","format","contenu"}.
  "format": "markdown" (conseillé) : ## Titre, listes « - », tableaux |a|b|, « > » pour la phrase clé,
  **gras**. Ou "html" avec les classes lead, steps, formulas, scroll. Dernière section : « Formules à
  retenir » (ou « À retenir » au collège). En "html" seulement : lien vers une autre section
  <a href="#id-de-la-section">…</a> ou une page voisine <a href="../dossier/page.html">…</a> (chemin relatif,
  href seul ; jamais http://, // ni javascript:).
- "niveaux": ["Limpide", "Propriétés", "Formules", "Calculs et pièges"]
  (au collège : ["Je reconnais", "Je comprends", "Je sais la règle", "Je calcule"]).
- "questions": environ 100 (25 par niveau ; collège : 15 à 20 par niveau). Chaque question :
  {"niveau": 0-3, "multi": true|false, "enonce", "options": [3 à 5 textes, 6 max],
   "reponses": [texte EXACT de chaque bonne option, copié-collé], "explication", "source"}.
  Facultatif : "groupe" (texte court ≤ 40 caractères, ex. « Chapitre 2 · Limites ») quand le cours a plusieurs
  chapitres ; alors TOUTES les questions en ont un. Le partiel blanc tire une part de chaque chapitre.
  Facultatif : "figure" quand un dessin aide vraiment (droite graduée, courbe, triangle, diagramme) : un objet
  DÉCRIT, jamais du SVG ni une image : {"type": "droite_graduee" | "repere" | "triangle" | "polygone" | "barres"
  | "histogramme" | "boite_moustaches", "alt": …, puis les nombres} (exemples exacts : FIGURES.md). "alt"
  OBLIGATOIRE : ce que montre la figure en 1 ou 2 phrases, avec les données utiles mais SANS la réponse. Textes
  de la figure sans $ (écrire x², π, 1/2) ; plusieurs courbes → un "nom" chacune. L'énoncé dit « la figure
  ci-dessous ». Résumé : "figures": [...] dans la section et [[figure:1]] seul sur sa ligne dans "contenu".
  OBLIGATOIRE : « reponses » contient le TEXTE de l'option, jamais son numéro. Avec des options
  ["1", "2", "3", "4"], la réponse « 3 » s'écrit "3" (texte), pas 2 ni 3 (indices) : le validateur
  refuse ou signale toute réponse en indice sur des options numériques.
- "meta": {"client": prénom ou "", "date": "AAAA-MM-JJ", "version": "1",
  "document_source": titre du cours ou « Programme de [niveau] », "nb_pages": nombre de pages}.

LES 4 NIVEAUX
0 Limpide : définitions, vocabulaire, « à quoi sert ». Une lecture du résumé suffit.
1 Propriétés : ce qui est toujours vrai, conditions, conséquences, vrai/faux déguisés.
2 Formules : reconnaître la bonne formule parmi des formules voisines (erreurs d'indice, de signe,
  de puissance, numérateur/dénominateur inversés).
3 Calculs et pièges : petits calculs faisables de tête ou au brouillon (nombres simples), et pièges
  classiques du chapitre. Chaque calcul est refait deux fois avant d'être écrit.

CHAQUE QUESTION
- Une seule idée testée. Énoncé court, sans double négation.
- "multi": true (trèfle ☘) seulement si 2 bonnes réponses ou plus ; 20 à 30 % des questions au plus.
  Choix unique : exactement 1 bonne réponse.
- Distracteurs PLAUSIBLES : erreurs qu'un élève fait vraiment (confusion de deux notions voisines,
  signe, oubli d'un facteur, mauvaise formule du même chapitre). Jamais d'option absurde ou drôle.
- Longueur : toutes les options d'une question ont à peu près la même longueur et la même forme.
  La bonne réponse ne doit PAS être la plus longue ni la plus précise (le contrôle automatique bloque
  si c'est le cas dans plus de 40 % des questions).
- Pas de « toutes les réponses » / « aucune réponse ». Pas d'options en double.
- "explication" : 1 ou 2 phrases. Pourquoi la bonne est bonne ET d'où vient le piège principal
  (ex. « 1,8 = b·x̄, il faut le retrancher »). Pour un calcul : le calcul en une ligne.
- JAMAIS d'option désignée par sa PLACE (« la dernière option », « la 3e est … », « le 2e choix »,
  « réponse B », « les deux suivantes ») : la page MÉLANGE les options, la place ne veut rien dire.
  Citer le piège par son contenu : « « $e^{-3t}$ » oublie le facteur $a$ ». Le contrôle bloque (erreur).
- Chaque question se suffit à elle-même : en partiel blanc et dans « revoir mes erreurs », les questions
  sont tirées au hasard. Pas de « Même graphe : … », « Avec la même matrice… », « Reprendre l'exemple… »
  sans redonner les données (arcs, matrice, valeurs) dans l'énoncé. Contrôle « à vérifier », bloquant en --strict.
- Un exemple, exercice, automate, grammaire, graphe, code… DU COURS cité dans un énoncé est RECOPIÉ dans
  l'énoncé (données, règles, transitions, code) : pas de « l'exemple 12 », « l'automate du cours », « la grammaire
  vue en cours », « l'exercice 3 du TD », « le tableau donné plus haut » seuls. L'élève n'a pas le cours sous les
  yeux en partiel blanc. Une référence entre parenthèses (« (exemple 9) ») ou un objet nommé par son contenu
  (« l'automate du cours qui reconnaît $\{HELLO\}$ ») est permis. Même contrôle (« à vérifier », bloquant en --strict).
- Barème des ☘ : `meta.bareme_multi` = "partiel" (défaut : +1/k par bonne case cochée, −1/f par fausse case
  cochée, minimum 0, k bonnes et f fausses options) ou "tout_ou_rien". Le barème est affiché dans la page.
- "source" : mode cours = numéro(s) de page ou diapo où l'élève vérifie (« 12 », « 12-13 », « 5, 9 ») ;
  mode programme = partie du programme (« BO 2019, 1re spé, Second degré »).
- Ne pas répéter une même question avec d'autres mots. Couvrir tout le cours, pas seulement le début.

ÉCRITURE
- Français simple, phrases courtes. On tutoie l'élève.
- Formules entre $…$ (LaTeX), décimales à la française : $0{,}6$. Toujours un nombre PAIR de $.
  Un « < » ou « > » de comparaison va DANS une formule : $a<b$.
- HTML permis dans questions/explications : <b>, <i>, <code>, <sub>, <sup>, <br>. Rien d'autre.
  Résumé en HTML : en plus <p>, <ul>/<ol>/<li>, <table>…<td>, <div>, <span>, <small>, <h3>.
  AUCUN attribut sauf class (pas de style, href, title, on…). AUCUN commentaire <!-- -->.
  Chaque balise ouverte est fermée. Jamais de $ à l'intérieur d'une balise.
- Libellés (matière, niveau d'études, noms des niveaux, source) : texte simple, sans HTML.
- LaTeX : seulement des commandes connues de KaTeX ; \left et \right par paires ; pas de \href ni \url.

ADAPTER AU NIVEAU SCOLAIRE
- 6e – 5e : vocabulaire du quotidien, nombres entiers et décimaux simples, fractions simples.
  Presque pas de LaTeX : $\frac{3}{4}$, $2 \times 5$, $x$ au plus. Pas de lettres grecques.
- 4e – 3e : calcul littéral simple, puissances, Pythagore, Thalès, fonctions affines, probabilités
  simples. LaTeX léger : \frac, \sqrt, ^, \times, \le. INTERDIT : \sum, \int, \lim, \operatorname,
  \mathbb, matrices (le validateur le signale).
- 2nde – 1re – Tle : notations du lycée (f'(x), suites u_n, \lim en Tle, vecteurs, \mathbb{R}).
  Vocabulaire du programme et du bac ; pièges de copie de bac.
- L1 – L3 : notations universitaires complètes, rigueur des hypothèses (« pour tout », « il existe »).
- M1 – M2 : notations du cours tel quel, questions de compréhension fine et de choix de méthode.

AVANT DE RENDRE (relis toi-même)
1. Chaque bonne réponse est-elle vraie d'après la page citée ? Chaque distracteur est-il faux ?
2. Chaque calcul refait une 2e fois donne le même résultat ?
3. Bonnes réponses : pas systématiquement la plus longue, et pas toujours en premier.
4. Nombre de $ pair partout ; accolades fermées.
Rends uniquement le JSON.
```

**Gros cours (plus de 40 pages)** : demander le pack en 5 passes pour ne pas perdre en qualité :
1) le résumé seul ; 2) à 5) 25 questions par niveau, en redonnant à chaque passe le résumé et la liste
des énoncés déjà écrits (pour éviter les doublons). Assembler ensuite les 4 listes dans "questions".

**Boucle de correction** : lancer `python -m partiel_pret valider pack.json --texte texte.json`,
coller la sortie à Claude avec « Corrige exactement ces points, rends le JSON complet », recommencer
jusqu'à « Résultat : OK ». Puis `generer`.

---

## B. Relecture humaine en 10 minutes (obligatoire avant livraison)

Chronomètre en main. Ouvrir la page générée **et** le PDF du cours côte à côte.

| Minute | Action | Si problème |
|---|---|---|
| 0 – 1 | `valider --strict` : zéro erreur. Lire chaque ligne « À VÉRIFIER » et décider. | Corriger le JSON, régénérer. |
| 1 – 3 | Onglet Résumé : survoler toutes les sections. Formules lisibles (pas de `$` brut, pas de rouge), rien d'inventé, chapitres dans le bon ordre. Figures : le dessin correspond au texte (points, longueurs, valeurs) et son « alt » le décrit sans donner la réponse. | Corriger la section ou la figure. |
| 3 – 7 | QCM, niveau 4 (le plus risqué) : faire 8 questions de calcul au brouillon. Le résultat doit tomber sur la bonne réponse **et** l'explication doit refaire le même calcul. | Une seule erreur de calcul → refaire **toutes** les questions de calcul. |
| 7 – 9 | 6 questions tirées au hasard dans les niveaux 1 à 3 : ouvrir la page/diapo citée, vérifier que la réponse y est. Vérifier 2 questions à trèfle : toutes les bonnes cochées sont justes. | Source fausse sur 2 questions ou plus → revoir toutes les sources. |
| 9 – 10 | « Revoir mes erreurs » marche (répondre faux exprès une fois), score cohérent, pied de page : bon prénom, mention « Vérifie toujours avec ton cours ». Ouvrir sur téléphone. | Régénérer avec `--pour`. |

Noter dans le suivi de commande : date, durée, nombre de corrections. Ne jamais livrer une page
qui n'a pas passé cette relecture.
