# 08 — Coulisses : comment je vérifie qu'aucune réponse n'est fausse
Pilier B · 40 s · face caméra + captures · ~30 min
But : la confiance. Un QCM faux = client trompé ; on le montre franchement.

## Accroche (0-2 s)
- Visuel : une question de QCM avec une réponse barrée en rouge.
- Texte : **« Un QCM faux, c'est pire que pas de QCM. »**
- Voix : « Un QCM avec une mauvaise réponse, c'est pire que pas de QCM du tout. »
Variantes : « L'IA se trompe. Voilà comment je la rattrape. » · « 3 contrôles avant de t'envoyer ta page. »

## Déroulé
| t | Visuel | Texte à l'écran | Voix |
|---|---|---|---|
| 0-2 s | réponse barrée | Un QCM faux, c'est pire que pas de QCM. | (accroche) |
| 2-8 s | toi face caméra (centre) | L'IA peut se tromper. | « Je fabrique les pages avec l'aide de l'IA. Et l'IA peut se tromper. Donc trois contrôles. » |
| 8-16 s | capture : correction avec « diapo 12 » | 1. Chaque correction cite la diapo | « Un : chaque correction renvoie à la diapo du cours. Si elle ne colle pas, la question saute. » |
| 16-24 s | capture : un calcul refait (Python / calculatrice) | 2. Les calculs sont refaits par un programme | « Deux : les questions de calcul sont recalculées par un programme, pas juste "relues". » |
| 24-32 s | toi qui coches une liste | 3. Relecture humaine avant envoi | « Trois : je relis avant de t'envoyer. » |
| 32-37 s | bouton « signaler une erreur » (si le moteur le prévoit, sinon texte) | Une erreur ? Tu me la signales, je corrige. | « Et si tu trouves quand même une erreur, tu me l'écris, je corrige. » |
| 37-40 s | page | Lien en bio | « Ton cours en page de révision : lien en bio. » |

Ne montrer que des contrôles qui existent vraiment dans `moteur/` (à vérifier avec l'agent moteur avant tournage).
Remplacer « 3 contrôles » par le vrai nombre.

## Légende
Comment je vérifie les QCM avant de t'envoyer ta page : renvoi à la diapo, calculs refaits par programme,
relecture humaine. Tu trouves une erreur ? Je corrige.

Hashtags : #revision #partiels #IA #etudiant #QCM
