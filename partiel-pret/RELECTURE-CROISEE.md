# Relecture croisée du swarm (21/12/2026)

Relecteur : agent de relecture croisée. Je n'ai rien modifié ailleurs que dans ce fichier.
Lu : BRIEF.md (avec la mise à jour), les 5 RESUME.md, plus catalogue/RESUME.md, business/modele.md, business/couts.md, site/config.js, site/NOTES-prix.md, site/MISE-EN-LIGNE.md, les 5 pages HTML du site, recherche/legal.md, contenu/ (stratégie, bouche-à-oreille, 6 scripts, calendrier) et catalogue/gamme.md.
Une seule recherche web, sur le seuil de la note (facture) pour les particuliers (point 1).

---

## 1. Prix : trois grilles différentes aujourd'hui

### Ce qui se contredit
| Source | « Ton cours → ta page » | Packs par niveau |
|---|---|---|
| business/modele.md:10-12 | Essai 9 € (30 questions) · Pack cours 19 € (≤ 100 diapos, 24 h) · Pack partiel 49 € (3 cours, **48 h**) | 12 € (exemple Gumroad) |
| site/config.js:240-266 et NOTES-prix.md | 1 cours 15 € · 3 cours 39 € · Semestre 6 cours 69 € (≤ **80 pages**, 24 h) | Brevet 7 € · Spé 1re 9 € · Spé Tle 9 € · L1 9 € |
| catalogue/gamme.md:57-119 | — | Brevet automatismes **6 €** · 1re (EAM) **7 €** · Tle 9 € · probas-stats L2-L3 9 € · ML M1 **12 €** · vente sur **Payhip** |
| contenu/ | `[PRIX]` et `[PRIX LANCEMENT]` (bouche-a-oreille.md:4, 34, 41, 74, 99 ; strategie.md:112) | — |

Autres écarts :
- cgv.html, article 3, parle d'un « Pack partiels ». L'offre s'appelle « Semestre — 6 cours » dans config.js.
- Le site n'a pas d'« Essai ». La démo gratuite (40 questions) joue ce rôle.

### Le taux de cotisations retenu
**25,6 %.** C'est le taux BNC (activité libérale non réglementée) de la fiche Service-Public F36232, lue le 21/12/2026. business/ le retient par prudence, parce que la catégorie BIC ou BNC n'est pas tranchée.
- Pour comparer : en BIC (21,2 %), le net monte d'environ 6 %. Avec l'ACRE (19,2 %), d'environ 9 %.
- NOTES-prix.md:38 calcule avec « environ 21 % » et trouve 11,40 €. Le calcul exact donne 11,35 € (BIC), ou 10,69 € au taux de 25,6 %.

Formule utilisée : net = prix − (1,5 % × prix + 0,25 €) − 25,6 % × prix, soit **0,729 × prix − 0,25 €**.

### Le problème des prix actuels du site
Ils sont tous très **sous 15 €/h** à 60 min par cours (couts.md : 60 à 80 min au début) :
- 15 € → 10,69 € net → 10,7 €/h ;
- 39 € pour 3 cours → 9,4 €/h ;
- 69 € pour 6 cours → 8,3 €/h.

Pour atteindre 15 €/h, le prix par cours doit être d'au moins :
- **20,92 €** à 60 min ;
- 27,78 € à 80 min ;
- 12,35 € à 35 min (après rodage).

### Grille proposée (une seule, pour tout le projet)
| Offre | Prix TTC | Stripe | Cotisations 25,6 % | **Net** | €/h à 60 / 80 / 35 min par cours | Ventes pour 100 / 500 / 1 000 € net par mois |
|---|---|---|---|---|---|---|
| 1 cours, **lancement** (10 premières commandes, contre un avis) | 19 € | 0,53 € | 4,86 € | **13,60 €** | 13,6 / 10,2 / 23,3 | 8 / 37 / 74 |
| **1 cours** (prix normal) | **25 €** | 0,62 € | 6,40 € | **17,98 €** | 18,0 / 13,5 / 30,8 | **6 / 28 / 56** |
| **3 cours** (21,67 € par cours, valable 6 mois) | **65 €** | 1,23 € | 16,64 € | **47,13 €** | 15,7 / 11,8 / 26,9 | **3 / 11 / 22** |
| Semestre 6 cours | **retiré au lancement** | — | — | — | à 119 € : 14,4 €/h à 60 min | à remettre quand le temps passe sous 40 min par cours |
| Pack Brevet (automatismes) | 6 € | 0,34 € | 1,54 € | 4,12 € | sans travail par vente | 25 / 122 / 243 |
| Pack 1re (EAM) | 7 € | 0,35 € | 1,79 € | 4,85 € | idem | 21 / 104 / 207 |
| Pack Tle, L1 ou L2 | 9 € | 0,39 € | 2,30 € | 6,31 € | idem | 16 / 80 / 159 |
| Pack ML (M1) | 12 € | 0,43 € | 3,07 € | 8,50 € | idem | 12 / 59 / 118 |

### Pourquoi cette grille
- **Un cours particulier de maths coûte environ 21-22 €/h** (Superprof, NOTES-prix.md). Une page réutilisable jusqu'au partiel peut valoir 25 €.
- **Des fiches humaines se vendent 17 à 35 $ pour 10 pages** (ComeUp, recherche/RESUME.md). Pour 80 pages, 25 € reste bas.
- **NotebookLM est gratuit** (recherche/RESUME.md). Inutile de monter plus haut sans avis clients.
- **Le coût en temps** : 25 € est le premier prix rond qui passe 15 €/h dès 60 min par cours. Le lancement à 19 € est assumé comme un test sous 15 €/h. Il est limité à 10 commandes, le temps de chronométrer.
- **Les packs reprennent catalogue/gamme.md**, qui est sourcé (ABC Brevet 6,49 €, ABC du Bac 7,99-8,90 €, Prépabac 9,99-12,90 €). Le site doit s'aligner sur le catalogue (brevet 7 € → 6 €, 1re 9 € → 7 €).
- **Essai à 9 € : à supprimer.** À 30 min de travail, il rapporte 12,6 €/h. La démo gratuite fait déjà ce travail.

### En heures
1 000 € net par mois demandent :
- 56 cours à 25 € = **56 h** à 60 min ;
- ou 22 offres « 3 cours » = **66 h**.

C'est plus que les ≈ 50 h par mois disponibles (modele.md:52). 1 000 € par mois reste impossible à la main. Il faut les packs, ou passer à environ 35 min par cours.

### Facture obligatoire à 25 € et plus
Une note (facture) est obligatoire pour une prestation de services à un particulier dès **25 € TTC**. Le texte est l'arrêté n° 83-50/A du 3/10/1983, d'après [Que Choisir](https://www.quechoisir.org/lettre-type-prestations-diverses-demande-de-note-detaillee-n1163/) et [Le Coin des entrepreneurs](https://www.lecoindesentrepreneurs.fr/note-de-prestation-de-service-client-particulier/). Le texte n'a pas été lu sur Légifrance.
Conséquence : envoyer une facture à chaque commande, avec « EI », le SIRET et la mention « TVA non applicable, art. 293 B du CGI ». Le reçu Stripe ne suffit pas. Ce point manque dans MISE-EN-LIGNE.md.

---

## 2. Les promesses sont-elles tenables ?

| Promesse | Où | Verdict |
|---|---|---|
| **« en 24 h »** | index.html:7, 11, 157, 321 ; merci.html:50 ; cgv.html:57 ; bouche-a-oreille.md:31 ; strategie.md:110 ; script 07 | **Risqué.** Il faut 60 à 80 min par cours, et l'utilisateur dispose d'environ 12 h par semaine. Il a probablement ses propres examens de M1 en janvier, et les limites de l'abonnement Claude jouent par fenêtres de 5 h. Une offre 6 cours déposée d'un coup pendant les partiels, c'est 6 à 8 h. business/modele.md disait déjà **48 h** pour l'offre multi-cours. Recommandation : « **sous 48 h** » partout, une date annoncée à chaque dépôt, et un plafond de commandes par jour (bouton fermé quand c'est plein). |
| **« remboursé si pas livré »** | index.html:191 et 327 ; cgv.html:64 | Le site et les CGV disent la même chose. Mais avec 24 h, c'est la promesse la plus coûteuse : remboursement, plus les frais Stripe probablement perdus (non vérifié, couts.md:199). À garder seulement avec 48 h et la date annoncée au dépôt. |
| **« 100 questions »** | Le site dit **100** tout court (index.html:7, 11, 74, 121, 156). Les CGV disent « **environ** 100 » (cgv.html:39). contenu/ dit « ~100 ». Le prompt du moteur dit « environ 100, collège 15 à 20 par niveau », soit 60 à 80 (fabriquer-pack.md:41). | **Incohérent.** Un cours de 10 pages ne donne pas 100 bonnes questions. Écrire « **environ 100 questions** (selon la longueur du cours) » partout, CGV comprises. |
| **« hors ligne »** | index.html:48 ; bouche-a-oreille.md:32 | **Vrai** en mode autonome. Le moteur produit ce mode par défaut, la démo a été testée réseau coupé, et site/demo.html n'a plus aucune ressource externe (CSP `default-src 'none'`). La remarque « Google Fonts » de site/RESUME.md est donc **périmée**. Ce n'est plus vrai si on choisit `--cdn`. **Non testé** : l'ouverture d'une pièce jointe .html sur iPhone (l'aperçu de Mail peut ne pas lancer le JavaScript) et Safari. « s'ouvre sur téléphone » reste à prouver sur iOS. |
| « Fiches sur le site » (vidéos collège et lycée) | scripts 13:20 et 27, 14:20 et 26 (« fiches 6e → 3e »), 15:20 et 26, 16:20 et 27, 17:20 (« de la 6e au master »), 18:20 | **Faux à la date de publication.** Le calendrier les publie du 02/01 au 18/01. Les packs sont « en préparation », et rien n'existe pour la 6e-4e. Annoncer un produit qui n'existe pas peut être une pratique commerciale trompeuse. Dire « liste d'attente sur le site » tant qu'aucun pack n'est en vente. |
| Format « 80 pages », « 6 mois » | site et CGV d'accord ; business dit 100 diapos | À aligner sur 80 pages. |

---

## 3. Légal : les pages du site comparées à recherche/legal.md

| Point | État | Gravité |
|---|---|---|
| **Renonciation à la rétractation (L221-28 13°)** | La case existe **seulement dans le formulaire Tally**, après paiement (MISE-EN-LIGNE.md:32). Elle n'est ni sur le site avant le paiement ni dans Stripe, alors que legal.md:78 la veut « avant le lien de paiement ». Les 3 cases du site (index.html et merci.html) ne la contiennent pas. Pourtant la FAQ (index.html:327) affirme « tu as renoncé lors de la commande ». | **Bloquant.** Ajouter le texte dans le message de consentement du Payment Link Stripe (case non pré-cochée), et garder la case Tally. |
| **Confirmation sur support durable** (L221-13, 3e condition) | **Absente** : ni dans les CGV, ni dans MISE-EN-LIGNE.md (seule la notification au vendeur est prévue). Sans elle, l'exception ne tient pas. | **Bloquant.** Prévoir un e-mail type envoyé à chaque dépôt, qui reprend le texte de la case. Vérifier si l'accusé de réception Tally au client est gratuit. |
| Rétractation des **packs** | Ils se vendent par un lien Stripe direct, sans formulaire, donc sans renonciation. Le client garde 14 jours après le téléchargement. cgv.html:60 traite les packs comme du « sur mesure », ce qui est faux. | Important (avant d'ouvrir les packs). |
| Moment de la perte du droit | CGV et Tally : « dès la livraison ». legal.md : « dès que la fabrication commence ». Plus favorable au client, donc acceptable, mais à faire valider. | Mineur. |
| **Médiateur de la consommation** (L612-1) | Emplacement `[À COMPLÉTER]` (cgv.html, article 11). Obligatoire, payant (30 à 80 € par an, à vérifier). | **Bloquant** avant la 1re vente. |
| **TVA 293 B** | Présente dans cgv.html (art. 3) et mentions-legales.html, mais à confirmer. Absente de toute **facture** : aucune facture n'est prévue (voir point 1). | Important. |
| RGPD, confidentialité | Bonne base : finalités, base légale, durées (30 jours, 10 ans, 3 ans), droits, CNIL. Les mentions IA (Anthropic, entraînement, transfert hors UE) sont toutes en `[À COMPLÉTER]`. Manquent : le retrait des noms du PDF avant l'envoi à l'IA (legal.md:122) et la suppression de la conversation Claude après livraison (couts.md:130). | Important. |
| **Mineurs de moins de 15 ans** | confidentialite.html, cgv.html (2 ter), FAQ et case n° 3 sont cohérents. **Contradiction** : confidentialite.html dit « nos messages ne visent pas les enfants ». Or les scripts 13 et 14 visent « élèves de 6e-4e + parents » avec #6eme #5eme (14:28). | Important. |
| **Suppression du PDF** | 30 jours partout (CGV art. 10, confidentialité, FAQ, Tally), conforme à legal.md. Tally et le PC sont couverts (MISE-EN-LIGNE.md). Le compte Claude ne l'est pas. Les corrections gratuites (CGV art. 8) deviennent impossibles après 30 jours. | Mineur. |
| **IA** | Annoncée sur index.html et dans cgv.html (art. 2) : conforme. | OK. |
| Mentions légales | Structure LCEN correcte (EI, SIRET, hébergeur Cloudflare). Le téléphone de l'hébergeur manque. | Mineur. |
| Facturation et « EI » | Dans mentions-legales.html et cgv.html : OK. | OK. |

---

## 4. Maths : 6 scripts recalculés en Python

Tirage au hasard (graine fixe) : 01, 02, 05, 16, plus 14 (collège) et 15 (lycée) imposés.

| Script | Recalcul | Résultat |
|---|---|---|
| 14 (collège, proportionnalité) | 4,50 / 3 = 1,50 ; 7 × 1,50 = 10,50 ; taxi 3 + 2 × 4 = 11 ; 7/2 = 3,5 ≠ 11/4 = 2,75 | **Juste** |
| 15 (lycée, dérivée) | ((3 + h)² − 9) / h = 6 + h (exact en fractions) ; h = 1 ; 0,1 ; 0,01 → 7 ; 6,1 ; 6,01 ; tangente y = 6x − 9 passe par (3 ; 9) | **Juste** |
| 01 (Pearson) | moyennes 3 et 4 ; Σ = 6, 10 et 6 ; r = 6/√60 = 0,7746 ; r(x, x²) sur −2…2 = 0 | **Juste** |
| 02 (ACP) | valeurs propres 1,8 et 0,2 ; vecteurs (1, 1)/√2 et (1, −1)/√2 ; 90 % de l'inertie sur l'axe 1 | **Juste** (la voix dit « covariance », l'écran dit « corrélation » : à harmoniser) |
| 05 (khi-deux) | E = [[20, 30], [20, 30]] ; χ² = 16,67 ; p = 4,46·10⁻⁵ ; seuil 3,841 ; avec la correction de Yates 15,04 (même décision) | **Juste** |
| 16 (lycée, suites) | 100 + 10 × 5 = 150 ; 100 × 1,05¹⁰ = 162,889 | **Juste** |

Script : `/tmp/claude-0/s/791805822842/scratchpad/verif.py`

---

## 5. Dépôt public : informations personnelles

J'ai exclu business/, BRIEF.md et moteur/reference/. Je n'ai trouvé **ni nom réel, ni e-mail personnel, ni SIRET, ni situation fiscale chiffrée, ni famille**. « Tech ou Toc » n'apparaît que dans business/.

Le dépôt GitHub a **déjà été poussé** (branche `partiel-pret`, dernier commit 8887742). Son historique ne contient ni business/, ni BRIEF.md, ni reference/.
En revanche, **les lignes marquées « déjà public » ci-dessous sont dans l'historique**. Les corriger ne les efface pas des anciens commits.

| Fichier:ligne | Info | Déjà public ? | Action |
|---|---|---|---|
| contenu/bouche-a-oreille.md:72 | « Étudiant en **M1 MIAGE** » (formation précise) | oui | Remplacer par « étudiant en info » |
| contenu/bouche-a-oreille.md:67 | « serveur … de MIAGE » | oui | Neutraliser |
| site/MISE-EN-LIGNE.md:100 | « ton compte **techoutoc.com** » (relie au site et donc à l'identité de la micro-entreprise) | oui | Retirer |
| site/MISE-EN-LIGNE.md:112 | « revision.techoutoc.com » | oui | Retirer |
| recherche/legal.md:93 | chemin `/home/user/projet_viby/business/fiches/00-cadre-legal-fiscal.md` + « bourse/APL » (révèle un dépôt privé et un sujet fiscal personnel) | oui | Remplacer par « fiche interne » |
| moteur/schema/pack.schema.json:14 ; moteur/prompts/fabriquer-pack.md:33 | exemple « M1 MIAGE » | oui | Mettre « L2 – L3 » |
| catalogue/programmes.md:176-179, 221-223 ; catalogue/gamme.md:61, 99 | liste de MIAGE précises (Dauphine M1, Nancy M1, Nanterre, Grenoble). Avec la ligne 72 ci-dessus, cela peut désigner l'école de l'utilisateur. | non (catalogue/ pas encore poussé) | Garder si aucune n'est son école ; sinon généraliser |
| contenu/scripts/10, 11, 12 (lignes 11-18) | « dépôt Skill-creation », `fredon` | oui | Faible (relie ses dépôts) ; décision de l'utilisateur |
| moteur/CARTE.md:38 ; site/MISE-EN-LIGNE.md:99 | chemins `/home/user/...` | oui | Sans risque |

Autre point, technique : moteur/tests/test_generer.py:154 lit `reference/revision-maths-3.html`. Ce fichier est exclu du dépôt public, donc **le test échoue** pour un visiteur. Il faut un `skip` si le fichier manque.

---

## 6. À CORRIGER (par priorité)

### Bloquant, avant toute vente
1. **Rétractation** : ajouter la case de renonciation non pré-cochée dans le Payment Link Stripe, plus un **e-mail de confirmation** type qui reprend le texte (support durable). Corriger la FAQ (index.html:327) tant que ce n'est pas fait. *(site)*
2. **Médiateur de la consommation** choisi et inscrit dans les CGV, article 11. *(utilisateur)*
3. **Une seule grille de prix** dans config.js, NOTES-prix.md, business/modele.md, catalogue/gamme.md et contenu/ (`[PRIX]`). *(site, business, contenu)*
4. **Facture à chaque commande** (« EI », SIRET, mention 293 B). C'est obligatoire dès 25 € TTC. Ajouter l'étape dans MISE-EN-LIGNE.md. *(site, business)*
5. **Retirer « M1 MIAGE » et « techoutoc.com »** des fichiers publics, avant le prochain `synchro.sh`. *(contenu, site, moteur)*

### Important
6. Passer « 24 h » à « sous 48 h » partout : site, CGV, merci.html, contenu. Garder le remboursement seulement avec la date annoncée au dépôt.
7. Écrire « environ 100 questions » partout sur le site.
8. Vidéos collège et lycée (13 à 18) : « liste d'attente » à la place de « fiches sur le site », tant qu'aucun pack n'est en vente. Retirer #6eme et #5eme, ou corriger la phrase de confidentialite.html.
9. CGV : renommer « Pack partiels » en « Semestre — 6 cours », ou retirer l'offre. Écrire une clause de rétractation propre aux packs, qui ne sont pas du sur mesure.
10. confidentialite.html : remplir le bloc IA (API ou abonnement, entraînement désactivé, transfert hors UE), et ajouter le retrait des noms et la suppression de la conversation.
11. Tester une page livrée sur iPhone (pièce jointe Mail et Safari) avant de promettre « sur téléphone ».

### Mineur
12. NOTES-prix.md:38 : 11,40 € → 11,35 € (BIC) ou 10,69 € (25,6 %).
13. site/RESUME.md : retirer la remarque Google Fonts, qui est périmée.
14. Script 02 : harmoniser covariance et corrélation.
15. test_generer.py:154 : ajouter un `skip` si le fichier de référence manque.
16. Mentions légales : ajouter le téléphone de Cloudflare.

---

## 7. DÉCISIONS POUR L'UTILISATEUR

1. **Prix de « ton cours → ta page »** : la grille 25 € / 65 € (lancement 19 € pour les 10 premiers) ou rester à 15 / 39 / 69 €.
   → **Recommandation : 25 / 65 / lancement 19 €.** Les prix actuels rapportent entre 8 et 11 €/h.
2. **Délai promis** : 24 h ou 48 h.
   → **Recommandation : 48 h**, avec un plafond de commandes par jour pendant tes propres examens.
3. **Offre 6 cours** : la garder ou la retirer.
   → **Recommandation : la retirer au lancement.** La remettre à environ 119 € quand tu passes sous 40 min par cours.
4. **Médiateur de la consommation** (payant, environ 30 à 80 € par an, à vérifier).
   → **Recommandation : y adhérer avant la 1re vente.** Sinon, faire seulement un test gratuit, sans encaisser.
5. **Plateforme des packs** : Stripe direct ou Payhip (catalogue).
   → **Recommandation : Payhip ou Gumroad pour les packs** (TVA et livraison automatiques), et Stripe seulement pour le sur mesure. Il faut alors vérifier leur gestion de la renonciation.
