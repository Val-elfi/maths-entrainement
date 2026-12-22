> **EN PAUSE (22/12/2026) : pas de vente pour l'instant.** Décision de l'utilisateur : on construit le produit
> d'abord, la monétisation viendra après. Ne crée ni formulaire de commande, ni lien de paiement, ni compte Stripe/Tally
> en suivant ce guide. `index.html` et `config.js` montrent encore une offre payante (15 / 39 / 69 €, packs 7-9 €) :
> ils sont gardés tels quels pour plus tard, mais **ne doivent pas être publiés en l'état**. La vitrine publique
> actuelle, sans prix ni collecte, est `../packs/index.html` (générée par `../packs/construire_index.py`).

# Mettre le site en ligne — pas à pas

Tout est gratuit sauf le nom de domaine (optionnel). Compte environ 1 h 30 la première fois.
Les noms de boutons des sites externes peuvent changer légèrement : cherche le libellé le plus proche.

Ordre conseillé : **A. formulaire → B. paiement → C. remplir le site → D. publier → E. domaine (optionnel)**.

---

## A. Le formulaire de dépôt du cours

### Solution 1 (recommandée) : Tally.so
Gratuit, pas besoin de compte Google pour le client. Limite : **10 Mo par fichier** en gratuit ([aide Tally](https://tally.so/help/file-uploads)).

1. Va sur **tally.so** → **Sign up** (inscription gratuite, avec ton e-mail pro).
2. Clique **Create form** → **Start from scratch**. Titre : `Dépose ton cours — Partiel Prêt`.
3. Sous le titre, tape `/` puis choisis **Text** et colle :
   `Utilise la même adresse e-mail que pour le paiement. Un formulaire par cours.`
4. Ajoute les champs, un par un (tape `/` puis le type indiqué). Mets-les tous en **Required** (obligatoire) sauf le dernier :

| # | Type Tally | Libellé exact | Réglages |
|---|---|---|---|
| 1 | Short answer | Prénom | — |
| 2 | Email | E-mail (le même que pour le paiement) | — |
| 3 | Dropdown | Offre achetée | 1 cours / 3 cours / Semestre — 6 cours |
| 4 | Dropdown | Matière | Mathématiques / Statistiques / Informatique / Économie / Gestion / Finance / Autre |
| 5 | Short answer | Intitulé exact du cours | ex. « Algèbre linéaire 2 » |
| 6 | Dropdown | Niveau | L1 / L2 / L3 / M1 / M2 / BUT / BTS / École d'ingénieurs / École de commerce / Autre |
| 7 | Date | Date du partiel | — |
| 8 | File upload | Ton cours en PDF (10 Mo max) | si l'option existe, limite aux fichiers PDF |
| 9 | Checkboxes | Usage personnel | une seule case : `Je confirme que c'est mon cours, fourni dans le cadre de mes études, et que la page de révision est pour mon usage personnel.` |
| 10 | Checkboxes | Renonciation au délai de rétractation | une seule case : `Je demande que la fabrication de ma page commence tout de suite, avant la fin du délai de rétractation de 14 jours, et je reconnais perdre mon droit de rétractation une fois la page livrée (contenu numérique personnalisé).` |
| 11 | Checkboxes | Données personnelles | une seule case : `J'accepte que mon cours soit traité (y compris par un outil d'IA) pour fabriquer ma page. Il sera supprimé au plus tard 30 jours après la livraison.` |
| 12 | Checkboxes | Âge | une seule case : `Je suis majeur, ou un parent est d'accord et a lui-même fait le paiement.` |
| 13 | Long answer | Remarques (facultatif) | chapitres à privilégier, notations du prof… |

5. Tout en bas, ajoute un bloc **Text** : `Données : utilisées uniquement pour ta commande. Détails : [lien vers confidentialite.html]. Contact : [ton e-mail].` (mets le lien après l'étape D).
6. En haut à droite : **Publish**. Copie le lien affiché (forme `https://tally.so/r/xxxxxx`).
7. Onglet **Integrations** ou **Settings** → active la **notification par e-mail** à chaque réponse (pour ne rater aucune commande).
8. **Suppression RGPD** : chaque semaine, dans **Submissions**, supprime les réponses livrées depuis plus de 30 jours (et le PDF sur ton ordinateur).

### Solution 2 : Google Forms
Gratuit, fichiers rangés dans ton Google Drive. **Inconvénient** : le client **doit se connecter à un compte Google** pour envoyer un fichier (règle de Google), ce qui fait perdre des commandes.

1. **forms.google.com** → **Vide** (formulaire vierge). Titre identique.
2. Ajoute les mêmes 13 champs : Réponse courte, Liste déroulante, Date, **Importation de fichier** (réglages : types « PDF », 1 fichier, taille max 10 Mo), Cases à cocher (cochées « Obligatoire »).
3. ⚙ **Paramètres** → **Réponses** → **Collecter les adresses e-mail** : « Vérifiées ».
4. **Envoyer** → icône lien → **Raccourcir l'URL** → **Copier**.
5. Suppression RGPD : les PDF sont dans Drive, dossier `Dépose ton cours (File responses)` : supprime-les 30 jours après livraison, puis vide la corbeille.

### Formulaire n° 2 : liste d'attente des packs par niveau (Tally, 3 min)
Les packs (brevet, spécialité 1re/Tle, L1) sont affichés « en préparation » : le bouton mène à ce formulaire.
1. Tally → **Create form** → titre `Être prévenu de la sortie d'un pack`.
2. Champs (tous obligatoires) : **Email** `E-mail (celui d'un adulte si l'élève a moins de 15 ans)` ; **Checkboxes** `Packs qui m'intéressent` (Brevet / Spécialité 1re / Spécialité Terminale / L1 / Autre niveau) ; **Checkboxes** une case `Je suis majeur, ou je suis le parent de l'élève.`
3. Bloc **Text** : `Ton e-mail sert seulement à t'annoncer la sortie du pack, puis il est supprimé.`
4. **Publish** → copie le lien → `listeAttente` dans `config.js`.
5. Rien d'autre : ne demande ni nom, ni âge, ni établissement de l'enfant.

Quand un pack est prêt : crée son lien de paiement (partie B), mets-le dans `config.js` (`lien`) et passe `disponible: true`. Livraison la plus simple : Stripe envoie le reçu, tu envoies le fichier par e-mail à la main (ou, plus tard, redirection vers une page de téléchargement à l'adresse difficile à deviner).

---

## B. Les liens de paiement (Stripe Payment Links)
Pas d'abonnement ; frais par paiement : 1,5 % + 0,25 € pour une carte européenne standard ([tarifs Stripe](https://stripe.com/fr/pricing), à revérifier).
Prérequis : ton **SIRET** de micro-entrepreneur, une pièce d'identité, ton **IBAN**.

1. **stripe.com/fr** → **Commencer** → crée le compte → **Activer les paiements** : type d'entreprise « Entreprise individuelle », SIRET, IBAN, identité.
2. **Paramètres** → **Informations publiques** : nom affiché `Partiel Prêt`, e-mail de support, et **URL des conditions d'utilisation** = `https://TON-SITE/cgv.html` (après l'étape D).
3. **Catalogue de produits** → **Ajouter un produit** : nom `Partiel Prêt — 1 cours`, prix `15,00 €`, **Paiement unique**. Recommence pour `3 cours` (39 €) et `Semestre — 6 cours` (69 €).
4. **Liens de paiement** → **Créer** → choisis le produit « 1 cours ». Dans les options :
   - **Exiger que les clients acceptent vos conditions d'utilisation** : coché.
   - **Après le paiement** → **Ne pas afficher de page de confirmation, rediriger vers votre site** → `https://TON-SITE/merci.html`.
   - Laisse la collecte de l'adresse e-mail active (elle l'est par défaut).
5. **Créer le lien** → copie l'URL (forme `https://buy.stripe.com/...`). Fais pareil pour les 2 autres offres.
6. Teste d'abord en **mode test** (interrupteur en haut à droite) avec la carte `4242 4242 4242 4242`, date future, CVC quelconque.

Alternative si Stripe refuse ou tarde : lien de paiement **SumUp** ou **PayPal** (mêmes principes, frais différents, à vérifier).

---

## C. Remplir le site (un seul fichier)
Ouvre `site/config.js` avec un éditeur de texte et remplace :
- `CONTACT_EMAIL@exemple.fr` → ton e-mail de contact ;
- `LIEN_PAIEMENT_1_COURS`, `LIEN_PAIEMENT_3_COURS`, `LIEN_PAIEMENT_SEMESTRE_6_COURS` → les 3 liens Stripe ;
- `LIEN_FORMULAIRE_DEPOT` → le lien Tally du dépôt ;
- `LIEN_FORMULAIRE_LISTE_ATTENTE` → le lien Tally de la liste d'attente ;
- `LIEN_PAIEMENT_PACK_...` : seulement quand un pack est prêt (sinon laisse tel quel, `disponible: false`).
- Les prix, si tu les changes (pense à changer aussi les prix dans Stripe).

Puis remplis les `[À COMPLÉTER : …]` (en rouge) dans `mentions-legales.html`, `cgv.html`, `confidentialite.html` : nom, adresse, SIRET, téléphone, médiateur de la consommation, prestataires. Ouvre `index.html` dans ton navigateur : l'encadré rose « Mode aperçu » doit avoir disparu.

**Médiateur de la consommation** : obligatoire dès que tu vends à des particuliers (article L612-1 du Code de la consommation). Il faut adhérer à un médiateur (souvent payant, quelques dizaines d'euros par an, **à vérifier**). Liste officielle : [economie.gouv.fr/mediation-conso](https://www.economie.gouv.fr/mediation-conso).

**IA et confidentialité** : si tu fabriques les pages avec l'abonnement grand public Claude (claude.ai) plutôt qu'avec l'API, vérifie dans les réglages de confidentialité de ton compte si tes conversations peuvent servir à l'entraînement, et désactive-le. Adapte ensuite la phrase sur l'IA dans `confidentialite.html`.

---

## D. Publier sur Cloudflare Pages (gratuit)
1. Dans un terminal : `bash /home/user/partiel-pret/site/preparer-publication.sh`. Ça crée `site/a-publier/` avec seulement les fichiers du site (sans ces notes ni les captures) et te prévient s'il reste des liens ou des `[À COMPLÉTER]`.
2. **dash.cloudflare.com** (ton compte Cloudflare) → menu **Workers et Pages** (ou **Compute**) → **Créer** → onglet **Pages** → **Importer des ressources** (Upload assets / Direct Upload).
3. Nom du projet : `partiel-pret` → **Créer le projet**.
4. Glisse le **dossier** `a-publier` → **Déployer le site**.
5. Ton site est en ligne à `https://partiel-pret.pages.dev` (ou un nom proche si pris). Ouvre-le, clique chaque bouton.
6. Pour une mise à jour : relance l'étape 1, puis dans le projet → **Créer un déploiement** → glisse à nouveau le dossier.
7. Retourne dans Stripe (B.2 et B.4) et Tally (A.5) pour mettre les vraies adresses `cgv.html`, `merci.html`, `confidentialite.html`.

Alternative : GitHub Pages (dépôt public → Settings → Pages → branche `main`). Change alors l'hébergeur dans les mentions légales.

---

## E. Nom de domaine (optionnel, payant)
- **Gratuit** : un sous-domaine de ton domaine actuel, ex. `revision.ton-domaine.fr`. Dans le projet Pages → **Domaines personnalisés** → **Configurer un domaine** → saisis-le → Cloudflare crée l'enregistrement DNS (ton domaine est déjà chez Cloudflare).
- **Payant** : un domaine dédié.
  - `.com` chez Cloudflare Registrar, vendu à prix coûtant : 8,03 $/an au lancement en 2018 ([blog Cloudflare](https://blog.cloudflare.com/cloudflare-registrar/)), aujourd'hui autour de **10 à 11 $/an, à vérifier** sur domains.cloudflare.com.
  - `.fr` : pas confirmé chez Cloudflare Registrar ; chez un registraire français (OVHcloud, Gandi…), compte **environ 7 à 15 €/an, à vérifier**, renouvellement compris.
  - Achat → puis même manip **Domaines personnalisés**.

---

## Avant d'ouvrir : vérification rapide
- [ ] Paiement test réussi → arrivée sur `merci.html`.
- [ ] Formulaire test envoyé avec un PDF → notification reçue.
- [ ] Plus aucun `LIEN_` ni `[À COMPLÉTER]` (le script te le dit).
- [ ] `demo.html` présent (sinon le bouton « Voir une démo » mène à une page introuvable).
- [ ] Stripe repassé en **mode production**.
