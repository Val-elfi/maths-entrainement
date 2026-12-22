# RÉSUMÉ — agent SITE (21/12/2026)
**Fait** : `index.html` une seule page, deux portes : (1) « ton cours → ta page en 24 h » (supérieur, 15 / 39 / 69 €, dépôt du PDF) ; (2) « packs par niveau » (brevet 7 €, spé 1re et Tle 9 €, L1 9 €), affichés « en préparation » avec bouton « être prévenu ». Encart parents, FAQ (droit d'auteur, triche, note, erreurs, RGPD, délais, remboursement, programmes, parents). Pages `cgv.html`, `mentions-legales.html`, `confidentialite.html`, `merci.html` (après paiement). `demo.html` copiée depuis moteur/exemples.
**Config unique** : `config.js` (prix, liens de paiement, formulaires, statut des packs). Tant qu'un lien commence par `LIEN_`, le bouton est désactivé et un encadré « mode aperçu » s'affiche.
**Mineurs** : case « je suis majeur ou un parent est d'accord et a payé » (3 cases obligatoires avant le dépôt) ; packs payés par un adulte, aucune donnée sur l'enfant ; section « Élèves mineurs » (moins de 15 ans, art. 45 loi Informatique et Libertés).
**Docs** : `MISE-EN-LIGNE.md` (Tally ou Google Forms champ par champ, liste d'attente, Stripe Payment Links, Cloudflare Pages, domaine) ; `NOTES-prix.md` (repères sourcés) ; `preparer-publication.sh` crée `a-publier/` sans les notes.
**Vérifié (Playwright/Chromium)** : 375/768/1280 px, clair et sombre : 0 erreur console, 0 débordement horizontal, 0 lien interne cassé, contraste texte ≥ 4,5:1 partout ; bascule de thème, verrou des cases, injection des prix et liens testés. Captures : `captures/`.
**Pas vérifié** : vrais paiements et formulaires (rien n'est créé) ; textes juridiques non relus par un juriste ; prix Studocu, Quizlet et domaines incertains (marqués « à vérifier ») ; chapitres des packs à recaler sur le BO.
**Tu dois remplir** : dans `config.js`, ton e-mail, 3 liens Stripe et 2 liens Tally. Dans les 3 pages légales, tous les `[À COMPLÉTER]` en rouge : nom, adresse, SIRET, téléphone, médiateur de la consommation (obligatoire, payant), prestataires, dates.
**À décider** : les prix ; « remboursé si pas livré en 24 h » ; 80 pages par cours ; validité 6 mois ; délai de livraison des packs.
**À signaler au moteur** : `demo.html` charge Google Fonts et KaTeX depuis des CDN (adresse IP envoyée à Google, sujet RGPD). Elle n'a pas de lien retour vers le site. Elle compte 40 questions (la page d'accueil le précise).

## Agent CORRECTIONS (21/12/2026) : arrêté sur changement de cap (pas de vente pour l'instant)
**Changé** : rien. L'arrêt est arrivé pendant la lecture, avant toute modification. site/ et contenu/ sont restés tels quels, sans fichier à moitié écrit.
**Laissé de côté (vente)** : les points 1 à 4 de RELECTURE-CROISEE.md : case de renonciation et e-mail de confirmation, modèle de facture, médiateur, grille de prix (config.js montre encore 15 / 39 / 69 €).
**Laissé de côté (hors vente, à relancer si besoin)** : « sous 48 h » et « environ 100 questions » partout ; vidéos collège sans #6eme ni #5eme ; renvois vers des pages qui existent ; Brevet Automatismes « bientôt disponible » ; bloc IA de confidentialite.html.
**Constat** : packs/brevet-automatismes/ n'existe pas encore. Aucune démo brevet n'a été faite.

## Agent VITRINE (22/12/2026)
**Changé** : note « en pause : pas de vente » en tête de `MISE-EN-LIGNE.md` ; la porte « Packs par niveau » de `index.html` mène à `../packs/index.html` (une ligne) ; `demo.html` régénérée (moteur 1.3.1, autonome hors ligne, plus de CDN). **Pas touché** : prix 15/39/69 € et packs 7-9 € de `index.html`/`config.js`, sections offres, commande, FAQ remboursement, CGV : à retirer ou masquer avant toute publication du site.
