# RÉSUMÉ — pack « Brevet 2027 — Automatismes » (22/12/2026)

**Fait** : `pack.json` original (9 fiches méthode, 120 questions = 4 niveaux × 30, 8 trèfles), écrit dans `construire_pack.py` (source lisible, options mélangées de façon reproductible). Niveau 3e, `type_source` « programme », chaque question cite BO 2020 cycle 4 + thème + automatismes DNB oct. 2025.
**Fait** : `brevet-automatismes.html` (autonome, hors ligne, sans prénom, lien « ← Accueil » vers ../index.html), `fiche-produit.md` (contenu seulement : ni prix ni texte de vente, nouvelle consigne), captures dans `captures/` (8).
**Vérifié** : `verifier_calculs.py` : 111/120 questions recalculées en fractions exactes, chaque option lue telle qu'affichée ; l'ensemble des options justes = les bonnes réponses déclarées (donc aucune question à deux bonnes réponses). Résultat OK.
**Vérifié** : le vérificateur lui-même : 111/111 réponses volontairement faussées sont détectées (test de mutation).
**Vérifié** : `valider --strict` : 0 erreur, 0 point « à vérifier ».
**Vérifié** : Chromium réseau coupé : 22/22 (réponses, score, mode erreurs, sauvegarde, clavier, 129 formules KaTeX sans erreur, mobile, aucune requête, aucune erreur console) + trèfle et calcul π testés à part. Captures 1, 3, 4, 5, 6, 7 regardées.
**Corrigé après captures** : gras Markdown contenant une formule non rendu (4 lignes réécrites) ; fractions trop petites dans les options (passées en \dfrac).
**Pas vérifié** : 9 questions de vocabulaire (justification écrite, liste affichée par le script) ; relecture par un enseignant ; test avec des élèves ; Firefox/Safari.
**Pas vérifié** : formulations des distracteurs comme « erreurs fréquentes » : choisies d'après l'expérience, pas d'après une étude.
**Limite** : pas de figure (lecture graphique en texte : points, tableau de valeurs) ; pas de mode chrono 20 min ni PDF.
**Bug moteur signalé (non corrigé, moteur en relecture)** : `outils/verifier_page.mjs` attend la section `#r-lire` de la démo et plante sur tout autre pack ; contourné avec une copie dans le scratchpad (`#r-geo`).
**À décider** : relecture humaine 10 min (prompt § B) avant toute diffusion ; ajout de figures SVG au moteur ; mode « épreuve 20 min ».
