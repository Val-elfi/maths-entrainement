# RESUME — moteur (21/12/2026)

**Fait** : paquet `partiel_pret` (Python 3.11+, seule dépendance pypdf) : `extraire` (PDF → texte page par page), `valider` (38 codes de contrôle, rapport en français, erreurs bloquantes / points à vérifier, `--strict`, `--texte` pour vérifier les pages citées), `generer` (page en un fichier, même CSS/JS que la référence, clé localStorage par pack, « Fait pour [prénom] — usage personnel », « Vérifie toujours avec ton cours », lien retour facultatif).
**Fait** : mode autonome par défaut (KaTeX MIT embarqué, polices système, CSP sans réseau : RGPD + hors ligne) ; `--cdn` pour une page légère (~25 Ko). Niveaux scolaires 6e→M2, `type_source` « programme » pour les packs originaux, alerte LaTeX lourd au collège.
**Fait** : schéma JSON, prompt de fabrication adapté au niveau + relecture humaine 10 min, démo originale « Régression linéaire et ACP — bases » (4 sections, 40 questions), `exemples/demo.html` copié dans `site/demo.html`, CARTE.md + graphe graphify.
**Vérifié** : 110 tests pytest (Python 3.13 ; 3.11 : 108 + 2 ignorés faute de jsonschema), un test par contrôle ; chaque chiffre de la démo recalculé en Python (fractions exactes).
**Vérifié** : Chromium/Playwright, réseau coupé : 3 réponses, score 2/3, mode erreurs, sauvegarde après rechargement, clavier, résumé, 92 formules KaTeX sans erreur, aucune erreur console, mobile sans débordement (22/22). Mode CDN aussi (21/21). Captures dans `captures/`, regardées.
**Vérifié** : la page de référence de l'utilisateur, convertie en pack, passe le validateur (seul point : bonne réponse presque toujours en 1re position, sans effet car mélangée à l'affichage).
**Pas vérifié** : prompt testé sur un vrai PDF de cours (aucun fourni ici) ; PDF scannés (pas d'OCR, pages signalées seulement) ; Safari/iOS et Firefox ; poids de page (~680 Ko en autonome) sur mobile lent.
**Pas vérifié** : relecture de la démo par un humain enseignant (calculs vérifiés, formulations non).
**À décider** : garder l'autonome (~680 Ko) ou `--cdn` pour le site ; OCR des scans (payant ou tesseract) ; licence du dépôt public (KaTeX MIT à créditer).
