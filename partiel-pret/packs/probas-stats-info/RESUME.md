# RÉSUMÉ — pack « Probas-stats pour l'info (L2-L3) » (22/12/2026)

**Choix** : rang 2 de `catalogue/gamme.md` (partiels de janvier, acheteur majeur) ; périmètre = maquettes publiques [S14]-[S17] de `catalogue/programmes.md`.
**Fait** : `construire_pack.py` → `pack.json` original : 10 fiches, 120 questions (4 × 30), 12 trèfles ☘ (10 %), 2 tableaux HTML ; exemples d'info (hachage, latences, files, pannes, tests A/B, Monte-Carlo). Chaque question cite les maquettes [Sxx] de son thème.
**Fait** : `probas-stats-info.html` (autonome, hors ligne, sans prénom, « ← Accueil » vers ../index.html), `fiche-produit.md` (contenu seul, ni prix ni vente), 21 captures + PDF de 41 pages dans `captures/`.
**Règle respectée** : aucun cours d’enseignant lu ; aucun manuel, sujet ni cours en ligne copié.
**Vérifié (calculs)** : `verifier_calculs.py` : 120/120 questions recalculées option par option (énumération, fractions, sympy ; scipy pour les quantiles), aucune « à relire » ; mutation 348/348 détectées ; `--fausser c1-03` le montre.
**Vérifié (moteur)** : `valider --strict` : 0 erreur, 0 « à vérifier » ; `verifier_page.mjs` hors ligne : 73/73.
**Captures regardées** : QCM, résumé, formules, mobile, partiel blanc, PDF p. 1, tableau A/B (bureau), Simpson (mobile), fiches lois/tests. **Corrigé** : tableau Simpson qui se cassait sur mobile (« 289 / 350 » sur 3 lignes) → « 289/350 ».
**Piège outil** : sympy 1.14 renvoie 0 pour P(X ≤ 1/λ) (loi exponentielle) ; contourné par la fonction de répartition (k3-03).
**Pas vérifié** : contenu réel des UE (les maquettes ne donnent que des noms ; Nanterre date de 2022) ; explications relues par moi seul ; ni enseignant ni étudiants ; Firefox/Safari.
**Limite** : pas de figure (densités, boîtes à moustaches en texte) ; conventions choisies (géométrique sur {1, 2, …}, N(μ ; σ²) précisée dans chaque énoncé).
**Relecture tierce (22/12/2026)** : 90/120 questions relues (niveaux 1-2 en entier, moitié des 3-4, graine 20261224) : 0 bloquant, 0 important, 2 mineurs (k0-04 niveau, d0-01 distracteur), corrigés ensuite (§ 7.3 : intégrale donnée dans l'énoncé ; « 1/64 » au lieu de « 8/256 »), vérificateur et mutation 348/348 OK. Le libellé moteur est réglé : la page affiche « Référence : ». Maquettes [S14]-[S17] non revérifiées. Détail : `packs/RELECTURE-ORIGINAUX.md`.
**À décider** : relecture humaine avant diffusion ; lien depuis `../index.html` (non modifié ici) (libellé « Référence » : réglé par le moteur).
