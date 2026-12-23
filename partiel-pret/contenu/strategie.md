# Stratégie de contenu — Partiel Prêt (30 jours à partir du 24/12/2026)

Cap du 21/12 (23 h 15, voir `../BRIEF.md`) : **pas de vente pour l'instant**. Pas de prix, pas de commande,
pas de paiement, pas de finance. On construit le produit : les **packs de révision gratuits** (`packs/index.html`, noté
`[LIEN PACKS]` dans les scripts). Les vidéos servent à : 1) faire connaître les packs, 2) obtenir des retours et des
signalements d'erreurs, 3) savoir quelles notions intéressent. Budget : **~30 min par jour**, 0 € dépensé.
La cible va **de la 6e au master** pour les notions ; les packs vont aujourd'hui de la 6e à la L3.

## 0. Deux publics, une seule destination

| | **Étudiants (L1 → M2), majeurs** | **Élèves (6e → terminale) + leurs parents** |
|---|---|---|
| Ce qu'on montre | packs Probas-stats (L2-L3), Algèbre linéaire (L1-L2), la démo (régression, ACP) | packs 6e, Brevet, Seconde, Première, Terminale |
| Moment utile | partiels (janvier, mai-juin) | brevet blanc / bac blanc (dates selon l'établissement), épreuves de juin |
| Vidéos | scripts 01-12 | scripts 13-16, 19-22 (collège, lycée) ; 17-18, 23-24 (« du collège au master », tous publics) |
| Ton | complice, entre étudiants | clair, rassurant, jamais anxiogène (pas de « tu vas rater », pas de compte à rebours) ; lisible par un parent |
| Plateformes | TikTok, Instagram, Shorts | Shorts et Instagram ; **Instagram/Facebook** (repost du Reel) pour les parents |
| Appel à l'action | « lien en bio » → page des packs | **uniquement « lien en bio » → page des packs** |

Règle simple : **toute vidéo envoie vers la page des packs, jamais vers les messages privés.** La page des packs n'a
ni formulaire, ni compte, ni collecte, ni lien social (vérifié par l'agent packs le 22/12, `packs/RESUME.md`).
Attention : `site/index.html` montre encore l'ancienne offre payante (en pause) : **ne pas** mettre ce lien en bio.

## 1. Les 3 piliers (et leur poids)

| Pilier | Ce que c'est | Pourquoi | Part |
|---|---|---|---|
| **A. « Une notion en 45 s »** | une notion de la 6e au master, une formule, un exemple calculé, un piège ; chaque script cite le pack qui prolonge la notion ; sous-série « du collège au master » (même idée à 3 niveaux) | prouve qu'on maîtrise ; contenu qu'on sauvegarde | 60 % |
| **B. « Coulisses »** | comment une page est faite et vérifiée (calculs refaits par programme, relecture), comment réviser avec ses erreurs | rassure sur la fiabilité ; montre le produit sans publicité | 20 % |
| **C. « Dans ce monde… »** | histoire animée Fredon (règle étrange + retournement) sur le thème des révisions | portée (style des vidéos 3 et 4), peu de temps humain | 20 % |

Fil conducteur : **« les erreurs, c'est en révisant qu'il faut les faire »** (= le mode « Revoir mes erreurs » des packs).

## 2. Plateformes prioritaires

1. **TikTok** (priorité 1) : la page « Pour toi » montre des vidéos à des gens qui ne te suivent pas. Limite : le lien
   cliquable en bio n'arrive qu'à partir d'un certain nombre d'abonnés (seuil exact **à vérifier** dans l'appli) → au
   début, « lien sur mon Instagram (même nom) ».
2. **Instagram Reels** (priorité 1 bis) : lien en bio dès le départ. Même fichier vidéo que TikTok.
3. **YouTube Shorts** (priorité 2, repost du même fichier) : les vidéos restent trouvables par la recherche longtemps.
4. **Facebook (Reels)** : seulement en repost automatique des Reels Instagram, pour toucher les parents. Pas de groupe démarché.
Pas de LinkedIn ni X ce mois-ci. Part d'audience 18-24 ans par plateforme en France : **à vérifier** (pas de chiffre sourcé ici).

## 3. Rythme (tenable à 30 min/jour)

- **≈ 1 vidéo par jour**, publiée sur les 3 plateformes (même fichier, légende adaptée).
- Jours « tournage par lot » : 2 notions d'un coup (même fond, même feuille).
- Histoires Fredon : `fredon story render` tourne seul ; ton temps = relire la vidéo + publier.
- **10 min par jour = répondre** aux commentaires (questions de maths, erreurs signalées). Une erreur signalée = on
  vérifie dans le pack et on corrige ; on remercie publiquement.
Le détail jour par jour : `calendrier-30-jours.md`.

## 4. Formats de tournage (du moins cher au plus cher en temps)

| Format | Temps | Matériel |
|---|---|---|
| Écran + voix : capture d'une page de pack (KaTeX propre), voix off | 15-20 min | téléphone, CapCut (gratuit) |
| Tableau blanc / feuille + main + voix | 20-25 min | feuille, feutre, téléphone posé |
| Face caméra + texte à l'écran | 25-30 min | téléphone, lumière fenêtre |
| Histoire Fredon | 10 min humain (+ rendu machine) | PC, `fredon` |

Sous-titres incrustés **toujours**. Une formule à l'écran = écrite proprement (capture d'un pack).

## 5. Zones sûres en 9:16 (1080 × 1920)

Règle de la vidéo 2 (@_moitra_) : **yeux et texte au centre ; rien en bas (description, son) ni sur la bande de
droite (cœur, commentaires, partage)**.

| Bord | Instagram / Facebook Reels | TikTok | **À retenir (une seule maquette pour tout)** |
|---|---|---|---|
| Haut | 14 % ≈ 270 px | ≈ 240 px | **270 px** |
| Bas | 35 % ≈ 672 px | ≈ 660 px | **680 px** |
| Gauche | 6 % ≈ 65 px | ≈ 120 px | **120 px** |
| Droite | 6 % ≈ 65 px (+ colonne de boutons) | ≈ 120 px + colonne de boutons | **180 px** |

→ **Zone utile : de x = 120 à x = 900, de y = 270 à y = 1240** (780 × 970 px). Titre vers y ≈ 300-450 ; sous-titres
vers y ≈ 1000-1200, pas plus bas.

Sources (consultées le 21/12/2026, sites tiers qui citent les guides publicitaires de Meta et le modèle de TikTok ;
**à revérifier** dans les modèles officiels) :
- Socialync, Facebook Reels / Instagram Reels : https://www.socialync.io/tools/safe-zones/facebook-reels et
  https://www.socialync.io/tools/safe-zones/instagram-reels (14 % / 35 % / 6 %)
- Lilach Bullock, guide des zones sûres Reels : https://www.lilachbullock.com/instagram-reels-safe-zone/ (≈ 270 / 672 / 65 px)
- Socialync, TikTok : https://www.socialync.io/tools/safe-zones/tiktok (240 / 660 / 120 px)
- TikTok Ads, spécifications : https://ads.tiktok.com/help/article/tiktok-reservation-topview (la zone varie avec la légende)
Fredon rend déjà en 1080 × 1920 et contrôle le cadrage (`preview`, ligne « ! cadrage »).

## 6. Appel à l'action (CTA)

Un seul CTA par vidéo, à la fin, ~2 s, lié à ce qu'on vient d'apprendre.
- **CTA principal** : « Pour t'entraîner, le pack [nom] est gratuit : lien en bio. » (lien en bio = `[LIEN PACKS]`)
- **CTA sans lien** (1 vidéo sur 3) : « Sauvegarde pour ton partiel » / « Envoie à ton binôme de TD ».
- **CTA retour** (coulisses, adultes) : « Tu vois une erreur ? Dis-le en commentaire, je corrige. » Réponse en public.
- **TikTok sans lien** : « Lien sur mon Instagram (même nom). »
Plus de « commente COURS » ni de réponse type en message privé : il n'y a rien à vendre, rien à envoyer en privé.
Ne jamais demander de commenter pour « voter » ou « taguer 3 amis » (appât à interactions).

## 7. Éviter le spam, respecter les règles

- **Aucun message privé non sollicité**, aucun commentaire publicitaire sous les vidéos des autres, aucun tag de gens
  qui n'ont rien demandé.
- **Pas de faux comptes, pas d'abonnés ni de vues gonflés, pas de faux avis.**
- **Un témoignage = accord écrit d'une personne majeure**, prénom seulement si elle le veut. Jamais d'un mineur.
- **IA** : histoires Fredon (voix et images de synthèse) → étiquette « contenu généré par IA » sur TikTok, Instagram et
  YouTube ; dire que les packs sont écrits avec l'aide de l'IA, vérifiés par programme, pas encore relus par un enseignant.
- **Pas de promesse de note ni de réussite** (« tu auras 20 » interdit ; « révise plus vite » OK).
- **Pas de cours réel d'un prof à l'écran** : uniquement nos packs et notre démo. Pas de logo d'université ni d'établissement.
- **Intégrité** : une aide pour réviser, pas pour tricher ; aucune vidéo « réponses du contrôle de X ».
- **Musique** : bibliothèque de sons de l'appli ou rien.
- **Rythme humain** : 2-3 publications par jour et par plateforme au plus ; pas de vidéo identique postée deux fois.
- Ne pas dire « validé par l'Éducation nationale » ; « aligné sur le programme officiel » seulement pour les packs dont
  le `RESUME.md` cite le BO vérifié (6e, Brevet, Seconde, Première, Tle).

## 8. Public mineur (collège, lycée) : règles de prudence

- **Aucune collecte de données** : pas de formulaire, pas de concours, pas de quiz qui demande un prénom ou une classe.
  La page des packs ne collecte rien (réponses gardées sur l'appareil). En France, un mineur de moins de 15 ans ne peut
  pas consentir seul au traitement de ses données pour un service en ligne (loi Informatique et Libertés, art. 45 ;
  RGPD art. 8) : raison de plus pour ne rien collecter.
- **Aucun message privé vers un mineur.** On n'écrit jamais en premier. Si un élève écrit en privé : un seul message court
  qui renvoie vers la page, sans poursuivre la conversation :
  > Merci ! Tout est sur la page des packs (lien en bio), c'est gratuit et sans compte 🙂
  On ne demande ni âge, ni établissement, ni photo, ni numéro.
- **Pas de « commente [mot] »** sur les vidéos collège/lycée ni « du collège au master » : CTA vers la page uniquement.
  Une question de maths en commentaire public : on répond en public, sur la maths.
- **Pas de ciblage trompeur** : pas de fausse urgence, pas de promesse de note, pas de comparaison humiliante entre élèves,
  rien d'anxiogène (scripts 19-22 écrits pour 11-15 ans : « c'est normal d'hésiter »).
- **Rien sur les élèves eux-mêmes à l'écran** : pas de copie réelle, pas de visage d'enfant, pas de nom d'établissement.
- **Paramètres des plateformes** : TikTok et Instagram limitent déjà les messages pour les comptes d'ados (âges et
  réglages exacts **à vérifier** dans leurs pages d'aide). On ne cherche pas à les contourner.

## 9. Ce qu'on mesure (chaque dimanche, 5 min)

Par vidéo : vues, % de visionnage complet, sauvegardes, partages, commentaires (questions, erreurs signalées), clics sur
le lien en bio (statistiques de la plateforme ; la page des packs n'a aucun mouchard, donc pas de chiffre de visites :
c'est voulu). Une seule question : quel pilier, quel niveau et quelle notion font cliquer et commenter ? On garde, on coupe
le reste, et on dit à l'agent packs quelles notions reviennent dans les commentaires.
