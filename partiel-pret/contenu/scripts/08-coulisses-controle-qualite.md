# 08 — Coulisses : comment je vérifie qu'aucune réponse n'est fausse
Pilier B · 45 s · face caméra + captures · ~30 min
But : la confiance. Un QCM faux, c'est un élève trompé ; on le montre franchement.
**Pack montré** : « 6e — Fractions et nombres décimaux » (gratuit, 96 questions). Chiffres lus dans
`packs/sixieme-fractions-decimaux/RESUME.md` (23/12/2026) : 96/96 questions recalculées, 284/284 réponses faussées exprès
détectées, `valider --strict` 0 erreur, relecture tierce des 88 premières questions + 8 fiches (0 bloquant, 10 corrections
mineures ; les 8 questions ajoutées le 23/12 n'ont pas encore eu de relecture tierce : ne pas dire « tout relu »).
Lien : [LIEN PACKS].

## Accroche (0-2 s)
- Visuel : une question de QCM avec une réponse barrée en rouge.
- Texte : **« Un QCM faux, c'est pire que pas de QCM. »**
- Voix : « Un QCM avec une mauvaise réponse, c'est pire que pas de QCM du tout. »
Variantes : « L'IA se trompe. Voilà comment je la rattrape. » · « 4 contrôles avant de publier un pack. »

## Déroulé
| t | Visuel | Texte à l'écran | Voix |
|---|---|---|---|
| 0-2 s | réponse barrée | Un QCM faux, c'est pire que pas de QCM. | (accroche) |
| 2-8 s | toi face caméra (centre) | L'IA peut se tromper. → 4 contrôles | « J'écris les packs avec l'aide de l'IA. Et l'IA peut se tromper. Donc quatre contrôles. » |
| 8-16 s | capture du terminal : « 96/96 » | 1. Chaque question recalculée par un programme | « Un : un programme refait le calcul de chaque question, option par option. 96 sur 96 pour le pack sixième. » |
| 16-24 s | capture : « 284/284 » | 2. On fausse exprès les réponses : le programme doit les attraper | « Deux : on fausse exprès les réponses, pour vérifier que le programme les attrape. 284 sur 284. » |
| 24-31 s | capture : « 0 erreur » | 3. Un validateur relit la page (formules, liens, hors connexion) | « Trois : un validateur contrôle la page : formules, affichage, fonctionnement hors connexion. » |
| 31-38 s | liste de corrections | 4. Relecture par une IA relectrice : 10 corrections | « Quatre : une relecture, question par question. Dix petites corrections sur le pack sixième. » |
| 38-42 s | toi | Pas encore relu par un enseignant | « Ce qui manque : la relecture d'un enseignant. Je le dis. » |
| 42-45 s | page | Une erreur ? Dis-le en commentaire. | « Tu vois une erreur ? Dis-le en commentaire, je corrige. » |

Ne montrer que des contrôles qui existent dans `packs/` (scripts `verifier_calculs.py`, `valider --strict`,
`verifier_page.mjs`, `packs/RELECTURE-ORIGINAUX.md`). Signalement : en commentaire public seulement, jamais en message privé.

## Légende
Avant de publier un pack : calculs refaits par programme (96/96), réponses faussées exprès pour tester le programme (284/284),
validateur de la page, relecture question par question. Pas encore relu par un enseignant. Tu trouves une erreur ? Commente, je corrige.
Packs gratuits : lien en bio.

Hashtags : #revision #maths #IA #QCM #coulisses
