"""Construit pack.json pour « Probas-stats pour l'info : 120 questions pour les partiels » (L2-L3).

Contenu 100 % original : aucun manuel, aucun sujet d'examen, aucun cours (en ligne ou d'un enseignant)
recopié. Le PÉRIMÈTRE seul vient des maquettes publiques de licence relevées dans
catalogue/programmes.md (sources [S14] à [S17], lues le 21/12/2026) : ce sont des noms d'UE ; le découpage
en chapitres est notre synthèse de leurs points communs. Exemples tirés de l'informatique : hachage,
temps d'exécution, files de requêtes, tests A/B, fiabilité de systèmes.

Usage : python construire_pack.py   (écrit pack.json à côté)
La bonne réponse est écrite en premier, puis les options sont mélangées de façon reproductible.
"""
from __future__ import annotations

import json
import random
from pathlib import Path

ICI = Path(__file__).resolve().parent

# Périmètre : intitulés d'UE des maquettes publiques (catalogue/programmes.md, section 3 « Supérieur »).
UGA_L2 = "[S14] UGA, licence info L2 « statistique et calcul des probabilités »"
UGA_L1 = "[S14] UGA, licence info L1 « analyse élémentaire et intro stats-probas »"
UGA_MS = "[S14] UGA, licence info L2 « méthodes statistiques »"
UGA_L3 = "[S14] UGA, L3 MIAGE « validation d'algorithmes et modèles statistiques »"
NANT = "[S15] Paris Nanterre, MIAGE L2 « analyse et probabilités S3, S4 »"
DAUPH = "[S16] Dauphine, L3 MIAGE S5 « probabilités et statistiques »"
DAUPH_AD = "[S16] Dauphine, L3 MIAGE S5 « analyse de données »"
LORR = "[S17] Lorraine, M1 MIAGE UE701 « statistiques »"
SRC = {
    "den": f"{UGA_L1} ; {UGA_L2} — dénombrement, probabilités discrètes",
    "cond": f"{UGA_L2} ; {NANT} — conditionnement, indépendance, Bayes",
    "va": f"{UGA_L2} ; {NANT} — variables aléatoires, espérance, variance",
    "loid": f"{UGA_L2} ; {DAUPH} — lois discrètes usuelles",
    "loic": f"{DAUPH} ; {NANT} — lois continues, loi normale",
    "lim": f"{DAUPH} ; {UGA_L2} — sommes de variables, loi des grands nombres, TCL",
    "desc": f"{UGA_MS} ; {DAUPH_AD} — statistique descriptive, corrélation, régression",
    "est": f"{UGA_MS} ; {LORR} — estimation ponctuelle, intervalles de confiance",
    "test": f"{UGA_L3} ; {LORR} — tests d'hypothèses, khi-deux",
}

QUESTIONS: list[dict] = []
INSECABLE = "\u00a0"


def typo(texte: str) -> str:
    """Espaces insécables du français (« », %, ?, :) hors des formules $…$ : pas de « % » seul en début de ligne."""
    morceaux = texte.split("$")
    for i in range(0, len(morceaux), 2):
        m = morceaux[i]
        for a, b in ((" %", INSECABLE + "%"), ("« ", "«" + INSECABLE), (" »", INSECABLE + "»"),
                     (" ?", INSECABLE + "?"), (" :", INSECABLE + ":")):
            m = m.replace(a, b)
        morceaux[i] = m
    return "$".join(morceaux)


def Q(id_, niveau, src, enonce, bonnes, fausses, explication):
    """bonnes : texte (choix unique) ou liste de textes (trèfle ☘, plusieurs bonnes réponses)."""
    multi = isinstance(bonnes, list)
    bonnes = bonnes if multi else [bonnes]
    bonnes = [typo(b.replace(r"\frac", r"\dfrac")) for b in bonnes]
    fausses = [typo(f.replace(r"\frac", r"\dfrac")) for f in fausses]
    enonce, explication = typo(enonce), typo(explication)
    options = bonnes + fausses
    rnd = random.Random(id_)
    rnd.shuffle(options)
    QUESTIONS.append({
        "id": id_, "niveau": niveau, "multi": multi, "enonce": enonce, "options": options,
        "reponses": bonnes, "explication": explication, "source": SRC[src],
    })


TAB_AB = ("<table><tr><th></th><th>Clic</th><th>Pas de clic</th><th>Total</th></tr>"
          "<tr><th>Version A</th><td>50</td><td>950</td><td>1 000</td></tr>"
          "<tr><th>Version B</th><td>80</td><td>920</td><td>1 000</td></tr>"
          "<tr><th>Total</th><td>130</td><td>1 870</td><td>2 000</td></tr></table>")
TAB_SIMPSON = ("<table><tr><th></th><th>Ordinateur</th><th>Mobile</th><th>Total</th></tr>"
               "<tr><th>A</th><td>81/87</td><td>192/263</td><td>273/350</td></tr>"
               "<tr><th>B</th><td>234/270</td><td>55/80</td><td>289/350</td></tr></table>")
SERIE10 = "3 ; 4 ; 4 ; 5 ; 6 ; 7 ; 9 ; 12 ; 20 ; 55"

# ---------------------------------------------------------------------------
# NIVEAU 0 — Je reconnais (30)
# ---------------------------------------------------------------------------
Q("d0-01", 0, "den", "Une clé de chiffrement fait 8 bits ; on la tire au hasard, toutes les clés étant équiprobables. Quelle est la probabilité de tomber sur une clé donnée ?",
  r"$\frac{1}{256}$", [r"$\frac{1}{8}$", r"$\frac{1}{16}$", r"$\frac{1}{64}$"],
  r"Chaque bit vaut 0 ou 1 : il y a $2^8 = 256$ clés équiprobables, d'où $\frac{1}{256}$. « $\frac{1}{8}$ » compte les bits au lieu des clés ; « $\frac{1}{16}$ » vaut $2^{-4}$ (clé de 4 bits) ; « $\frac{1}{64}$ » calcule $8^2 = 64$ au lieu de $2^8 = 256$ (confusion entre base et exposant).")
Q("d0-02", 0, "den", "On choisit 3 serveurs parmi 10 pour former un groupe (l'ordre ne compte pas). Combien de groupes différents ?",
  "120", ["720", "30", "1 000"],
  r"$\binom{10}{3} = \frac{10 \times 9 \times 8}{3 \times 2 \times 1} = 120$. « 720 » compte les listes ordonnées $10 \times 9 \times 8$ : chaque groupe y figure $3! = 6$ fois. « 1 000 » $= 10^3$ autorise à choisir deux fois le même serveur ; « 30 » multiplie $10 \times 3$.")
Q("d0-03", 0, "den", "Combien de mots de passe de 4 caractères peut-on former avec les 26 lettres minuscules, répétitions permises ?",
  r"$26^{4}$", [r"$4^{26}$", r"$\binom{26}{4}$", r"$26 \times 4$"],
  r"4 positions, 26 choix pour chacune : $26 \times 26 \times 26 \times 26 = 26^4 = 456\,976$. « $4^{26}$ » inverse base et exposant ; « $\binom{26}{4}$ » interdit les répétitions et ignore l'ordre (« abcd » = « dcba ») ; « $26 \times 4$ » multiplie au lieu d'élever à la puissance.")
Q("d0-04", 0, "den", "Un ordonnanceur range 6 tâches distinctes dans une file. Combien d'ordres possibles ?",
  "720", ["36", "21", "46 656"],
  r"6 choix pour la tête de file, puis 5, puis 4… : $6! = 720$. « 36 » $= 6^2$ ; « 21 » $= 1 + 2 + \dots + 6$ ; « 46 656 » $= 6^6$ permettrait de placer plusieurs fois la même tâche.")

Q("c0-01", 0, "cond", r"Deux événements indépendants vérifient $P(A) = 0{,}5$ et $P(B) = 0{,}4$. Que vaut $P(A \cap B)$ ?",
  "0,2", ["0,9", "0,1", "0,45"],
  r"Indépendance : $P(A \cap B) = P(A) \times P(B) = 0{,}5 \times 0{,}4 = 0{,}2$. « 0,9 » additionne (c'est $P(A \cup B)$ pour des événements incompatibles, ce qu'ils ne sont pas) ; « 0,1 » soustrait ; « 0,45 » fait la moyenne.")
Q("c0-02", 0, "cond", r"On sait que $P(A \cap B) = 0{,}12$ et $P(B) = 0{,}3$. Que vaut $P(A \mid B)$ ?",
  "0,4", ["0,036", "0,18", "0,42"],
  r"$P(A \mid B) = \frac{P(A \cap B)}{P(B)} = \frac{0{,}12}{0{,}3} = 0{,}4$. « 0,036 » multiplie au lieu de diviser ; « 0,18 » soustrait ; « 0,42 » additionne.")
Q("c0-03", 0, "cond", r"Pour deux événements $A$ et $B$ quelconques, avec $P(B) > 0$, quelles égalités sont toujours vraies ?",
  [r"$P(A \cap B) = P(B)\,P(A \mid B)$", r"$P(\overline{A}) = 1 - P(A)$", r"$P(A \cup B) = P(A) + P(B) - P(A \cap B)$"],
  [r"$P(A \cup B) = P(A) + P(B)$", r"$P(A \mid B) = P(B \mid A)$"],
  r"Les trois bonnes égalités sont la définition de $P(A \mid B)$, l'événement contraire et la formule du crible. « $P(A) + P(B)$ » n'est juste que si $A$ et $B$ sont incompatibles (sinon $A \cap B$ est compté deux fois). « $P(A \mid B) = P(B \mid A)$ » est faux en général : la formule de Bayes donne $P(A \mid B) = P(B \mid A)\,\frac{P(A)}{P(B)}$.")
Q("c0-04", 0, "cond", r"$A$ et $B$ sont incompatibles, avec $P(A) = 0{,}3$ et $P(B) = 0{,}5$. Que vaut $P(A \cup B)$ ?",
  "0,8", ["0,15", "0,65", "0,2"],
  r"Incompatibles : $P(A \cap B) = 0$, donc $P(A \cup B) = 0{,}3 + 0{,}5 = 0{,}8$. « 0,15 » est le produit, qui supposerait $A$ et $B$ indépendants ; or deux événements incompatibles de probabilités non nulles ne le sont jamais ($0 \neq 0{,}15$). « 0,65 » retire ce produit à tort ; « 0,2 » soustrait.")

Q("v0-01", 0, "va", "Le nombre X de reconnexions d'un client prend les valeurs 0, 1, 2 avec les probabilités 0,5 ; 0,3 ; 0,2. Que vaut E(X) ?",
  "0,7", ["1", "0,5", "0,4"],
  r"$E(X) = \sum x_i\,p_i = 0 \times 0{,}5 + 1 \times 0{,}3 + 2 \times 0{,}2 = 0{,}7$. « 1 » est la moyenne des valeurs 0, 1, 2 sans tenir compte des probabilités ; « 0,5 » est $P(X \geq 1)$ ; « 0,4 » oublie le terme $1 \times 0{,}3$.")
Q("v0-02", 0, "va", r"On sait que $E(X) = 3$. Que vaut $E(2X + 5)$ ?",
  "11", ["6", "8", "16"],
  r"Linéarité : $E(aX + b) = a\,E(X) + b = 2 \times 3 + 5 = 11$. « 6 » oublie le $+5$ ; « 8 » oublie le facteur 2 ; « 16 » calcule $2 \times (3 + 5)$ : le 2 ne multiplie pas la constante.")
Q("v0-03", 0, "va", r"On sait que $V(X) = 4$. Que vaut $V(3X - 1)$ ?",
  "36", ["12", "11", "35"],
  r"$V(aX + b) = a^2\,V(X) = 9 \times 4 = 36$ : décaler toutes les valeurs ne change pas leur dispersion. « 12 » oublie le carré ; « 11 » applique la règle de l'espérance ($3 \times 4 - 1$) ; « 35 » garde la constante $-1$.")
Q("v0-04", 0, "va", "Un temps d'exécution X a pour variance V(X) = 9 ms². Son écart-type vaut :",
  "3 ms", ["81 ms", "4,5 ms", "9 ms"],
  r"$\sigma = \sqrt{V(X)} = \sqrt{9} = 3$ ms : l'écart-type a l'unité de X, la variance son carré. « 81 » élève au carré au lieu de prendre la racine ; « 4,5 » divise par 2 ; « 9 » confond variance (en ms²) et écart-type (en ms).")

Q("l0-01", 0, "loid", "Chaque paquet est perdu avec probabilité 0,1, indépendamment des autres. On envoie 20 paquets. Le nombre de paquets perdus suit la loi :",
  r"$\mathcal{B}(20 ; 0{,}1)$", [r"$\mathcal{B}(0{,}1 ; 20)$", r"$\mathcal{P}(0{,}1)$", r"$\mathcal{G}(0{,}1)$"],
  r"20 épreuves de Bernoulli indépendantes, de même paramètre 0,1 : on compte les pertes, c'est la binomiale $\mathcal{B}(n ; p)$ avec $n = 20$ et $p = 0{,}1$. « $\mathcal{B}(0{,}1 ; 20)$ » inverse $n$ et $p$ (une probabilité ne vaut pas 20) ; « $\mathcal{G}(0{,}1)$ » décrit le rang de la première perte, pas le nombre de pertes ; « $\mathcal{P}(0{,}1)$ » a pour moyenne 0,1 au lieu de $20 \times 0{,}1 = 2$.")
Q("l0-02", 0, "loid", r"$X$ suit la loi binomiale $\mathcal{B}(10 ; 0{,}3)$. Que vaut $E(X)$ ?",
  "3", ["2,1", "0,3", "7"],
  r"$E(X) = np = 10 \times 0{,}3 = 3$. « 2,1 » est la variance $np(1 - p)$ ; « 0,3 » est l'espérance d'une seule épreuve ; « 7 » $= n(1 - p)$ est le nombre moyen d'échecs.")
Q("l0-03", 0, "loid", r"Le nombre de requêtes reçues en une seconde suit la loi de Poisson $\mathcal{P}(4)$. Que vaut sa variance ?",
  "4", ["2", "16", r"$\frac{1}{4}$"],
  r"Pour $\mathcal{P}(\lambda)$, espérance et variance valent toutes deux $\lambda = 4$. « 2 » est l'écart-type $\sqrt{4}$ ; « 16 » élève $\lambda$ au carré ; « $\frac{1}{4}$ » est le temps moyen entre deux requêtes (loi exponentielle de paramètre 4), une autre grandeur.")
Q("l0-04", 0, "loid", r"Chaque tentative de connexion réussit avec probabilité $\frac{1}{5}$, indépendamment. On recommence jusqu'au premier succès. Nombre moyen de tentatives (succès compris) ?",
  "5", [r"$\frac{1}{5}$", "4", "25"],
  r"Le rang du premier succès suit la loi géométrique $\mathcal{G}(p)$ sur $\{1, 2, \dots\}$ : $E = \frac{1}{p} = 5$. « $\frac{1}{5}$ » est $p$ lui-même ; « 4 » $= \frac{1 - p}{p}$ compte seulement les échecs avant le succès ; « 25 » $= \frac{1}{p^2}$.")

Q("k0-01", 0, "loic", "Un délai X suit la loi uniforme sur [0 ; 10] (en ms). Que vaut P(2 ≤ X ≤ 5) ?",
  "0,3", ["0,5", "0,2", "3"],
  r"Densité $\frac{1}{10}$ sur $[0 ; 10]$ : $P(2 \leq X \leq 5) = \frac{5 - 2}{10} = 0{,}3$. « 0,5 » est $P(X \leq 5)$ ; « 0,2 » est $P(X \leq 2)$ ; « 3 » oublie de diviser par la longueur 10 (une probabilité ne dépasse jamais 1).")
Q("k0-02", 0, "loic", r"La durée entre deux pannes suit la loi exponentielle de paramètre $\lambda = 2$ (pannes par jour). Durée moyenne entre deux pannes ?",
  r"$\frac{1}{2}$ jour", ["2 jours", "4 jours", r"$\frac{1}{4}$ jour"],
  r"$E(X) = \frac{1}{\lambda} = \frac{1}{2}$ jour : $\lambda$ est un taux (2 pannes par jour), la durée moyenne est son inverse. « 2 jours » confond taux et durée ; « $\frac{1}{4}$ » est la variance $\frac{1}{\lambda^2}$ ; « 4 » $= \lambda^2$.")
Q("k0-03", 0, "loic", r"$Z$ suit la loi normale centrée réduite $\mathcal{N}(0 ; 1)$. Que vaut $P(Z \leq 0)$ ?",
  r"$\frac{1}{2}$", ["0", "1", "0,68"],
  r"La densité est symétrique par rapport à 0, donc $\Phi(0) = \frac{1}{2}$. « 0 » confond avec $P(Z = 0)$, nulle pour une loi continue ; « 1 » voudrait dire que $Z$ n'est jamais positive ; « 0,68 » est $P(-1 \leq Z \leq 1)$.")
Q("k0-04", 0, "loic", r"Pour quelle valeur de $c$ la fonction $f$ définie par $f(x) = cx$ sur $[0 ; 2]$ et $f(x) = 0$ ailleurs est-elle une densité de probabilité ? (On donne $\int_0^2 x\,dx = 2$.)",
  r"$c = \frac{1}{2}$", [r"$c = 2$", r"$c = 1$", r"$c = \frac{1}{4}$"],
  r"Il faut $f \geq 0$ et $\int_0^2 cx\,dx = c \times \frac{2^2}{2} = 2c = 1$, donc $c = \frac{1}{2}$. Avec « $c = 1$ » l'aire vaut 2 ; avec « $c = 2$ » elle vaut 4 ; « $c = \frac{1}{4}$ » donne une aire de $\frac{1}{2}$ : il divise deux fois par 2 (le $\frac{1}{2}$ de la primitive $\frac{x^2}{2}$ est déjà compté dans $\int_0^2 x\,dx = 2$).")
Q("k0-05", 0, "loic", r"$X$ suit une loi normale d'espérance 100 et d'écart-type 15. Quelle variable suit la loi $\mathcal{N}(0 ; 1)$ ?",
  r"$\frac{X - 100}{15}$", [r"$\frac{X - 15}{100}$", r"$\frac{X - 100}{225}$", r"$X - 100$"],
  r"On centre (on retire l'espérance) puis on réduit (on divise par l'écart-type). « $\frac{X - 15}{100}$ » échange $\mu$ et $\sigma$ ; « $\frac{X - 100}{225}$ » divise par la variance $15^2$ ; « $X - 100$ » est centrée mais garde un écart-type de 15.")

Q("t0-01", 0, "lim", r"$X_1, \dots, X_n$ sont indépendantes, de même loi, de variance $\sigma^2$. Que vaut la variance de la moyenne $\overline{X}_n = \frac{X_1 + \dots + X_n}{n}$ ?",
  r"$\frac{\sigma^2}{n}$", [r"$\sigma^2$", r"$\frac{\sigma}{n}$", r"$\frac{\sigma^2}{n^2}$"],
  r"Indépendance : $V(X_1 + \dots + X_n) = n\sigma^2$, puis $V\left(\frac{S}{n}\right) = \frac{V(S)}{n^2} = \frac{\sigma^2}{n}$. « $\sigma^2$ » oublie que la moyenne lisse les fluctuations ; « $\frac{\sigma^2}{n^2}$ » oublie que la somme a pour variance $n\sigma^2$ ; « $\frac{\sigma}{n}$ » mélange écart-type et variance (l'écart-type de la moyenne est $\frac{\sigma}{\sqrt{n}}$).")
Q("t0-02", 0, "lim", r"Les temps d'exécution successifs d'un programme sont indépendants, de même loi, d'espérance 12 ms et de variance finie. D'après la loi des grands nombres, quand $n \to +\infty$, la moyenne des $n$ premiers temps tend vers :",
  "12 ms", ["0 ms", r"$+\infty$", r"$\frac{12}{n}$ ms"],
  r"La loi (faible) des grands nombres : $\overline{X}_n$ converge (en probabilité) vers l'espérance commune, 12 ms. « 0 » et « $\frac{12}{n}$ » confondent la moyenne avec l'écart $\overline{X}_n - \mu$ ou divisent une seule mesure par $n$ ; une limite ne peut pas dépendre de $n$. « $+\infty$ » confond moyenne et somme : c'est la somme des temps qui grandit sans borne.")

Q("s0-01", 0, "desc", "Temps de réponse d'un service (ms), dans l'ordre d'arrivée : 12 ; 15 ; 11 ; 40 ; 12. Quelle est la médiane ?",
  "12 ms", ["18 ms", "11 ms", "13,5 ms"],
  "On range d'abord : 11 ; 12 ; 12 ; 15 ; 40. La valeur du milieu est 12. « 18 » est la moyenne (90 ÷ 5), tirée vers le haut par la valeur 40 ; « 11 » est la valeur du milieu de la liste non rangée ; « 13,5 » est la moyenne de 12 et 15.")
Q("s0-02", 0, "desc", "Nombre de commits par jour sur 4 jours : 2 ; 3 ; 4 ; 11. Quelle est la moyenne ?",
  "5", ["3,5", "20", "6,5"],
  r"$\frac{2 + 3 + 4 + 11}{4} = \frac{20}{4} = 5$. « 3,5 » est la médiane (moyenne de 3 et 4) ; « 20 » est la somme, non divisée ; « 6,5 » est le milieu entre le minimum et le maximum, $\frac{2 + 11}{2}$.")
Q("s0-03", 0, "desc", "Quelle est la variance (en divisant par l'effectif n) de la série 1 ; 3 ; 5 ?",
  r"$\frac{8}{3}$", ["4", r"$\frac{4}{3}$", r"$\sqrt{\frac{8}{3}}$"],
  r"Moyenne 3 ; écarts $-2$, 0, 2 ; carrés 4, 0, 4 ; moyenne des carrés $\frac{8}{3}$. « 4 » divise par $n - 1 = 2$ (variance corrigée, utilisée pour estimer) ; « $\frac{4}{3}$ » est l'écart absolu moyen $\frac{2 + 0 + 2}{3}$ ; « $\sqrt{\frac{8}{3}}$ » est l'écart-type.")

Q("e0-01", 0, "est", "Test A/B : sur 400 visiteurs de la version B, 100 cliquent. Quelle est l'estimation ponctuelle de la probabilité de clic de la version B ?",
  "0,25", ["0,75", "4", "100"],
  r"La fréquence observée estime la proportion : $\hat p = \frac{100}{400} = 0{,}25$. « 0,75 » est la proportion de non-clics ; « 4 » $= \frac{400}{100}$ renverse le quotient ; « 100 » est un effectif, pas une proportion.")
Q("e0-02", 0, "est", r"Échantillon de 4 temps de compilation (s) : 2 ; 4 ; 6 ; 8. Que vaut la variance corrigée $s^2$ (somme des carrés des écarts divisée par $n - 1$) ?",
  r"$\frac{20}{3}$", ["5", "20", r"$\sqrt{\frac{20}{3}}$"],
  r"Moyenne 5 ; carrés des écarts 9, 1, 1, 9, de somme 20 ; $s^2 = \frac{20}{4 - 1} = \frac{20}{3}$. « 5 » divise par $n = 4$ (estimateur biaisé de la variance) ; « 20 » oublie de diviser ; « $\sqrt{\frac{20}{3}}$ » est $s$, l'écart-type corrigé.")

Q("h0-01", 0, "test", r"On fait un test au niveau $\alpha = 5\,\%$. Si $H_0$ est vraie, quelle est la probabilité de la rejeter à tort ?",
  "0,05", ["0,95", "0,025", "0,975"],
  r"C'est la définition du niveau : le risque de première espèce vaut $\alpha = 0{,}05$. « 0,95 » est la probabilité de ne pas rejeter $H_0$ quand elle est vraie ; « 0,025 » est la part de chaque queue dans un test bilatéral ; « 0,975 » est l'ordre du quantile $1{,}96 = \Phi^{-1}(0{,}975)$.")
Q("h0-02", 0, "test", "Un test donne une p-valeur de 0,03. Quelles décisions sont correctes ?",
  [r"rejet de $H_0$ au niveau 5 %", r"rejet de $H_0$ au niveau 10 %", r"non-rejet de $H_0$ au niveau 1 %"],
  [r"rejet de $H_0$ au niveau 1 %", r"non-rejet de $H_0$ au niveau 5 %"],
  r"Règle : on rejette $H_0$ au niveau $\alpha$ quand la p-valeur est inférieure ou égale à $\alpha$. $0{,}03 \leq 0{,}05$ et $0{,}03 \leq 0{,}10$ : rejet ; $0{,}03 > 0{,}01$ : pas de rejet au niveau 1 %. Attention : la p-valeur n'est pas la probabilité que $H_0$ soit vraie ; c'est la probabilité, sous $H_0$, d'observer un résultat au moins aussi extrême.")

# ---------------------------------------------------------------------------
# NIVEAU 1 — Je comprends (30)
# ---------------------------------------------------------------------------
Q("d1-01", 1, "den", "Une table de hachage a 10 cases. On insère 2 clés ; chacune tombe dans une case au hasard, uniformément et indépendamment. Probabilité qu'elles tombent dans la même case ?",
  r"$\frac{1}{10}$", [r"$\frac{1}{100}$", r"$\frac{1}{5}$", r"$\frac{1}{2}$"],
  r"Quelle que soit la case de la clé $a$, la clé $b$ tombe dessus avec probabilité $\frac{1}{10}$ (10 couples favorables sur 100). « $\frac{1}{100}$ » est la probabilité que les deux tombent dans une case fixée à l'avance ; « $\frac{1}{5}$ » ajoute $\frac{1}{10}$ pour chaque clé ; « $\frac{1}{2}$ » traite « collision » et « pas de collision » comme équiprobables.")
Q("d1-02", 1, "den", "Combien de mots distincts obtient-on en permutant les lettres de « ARBRE » ?",
  "60", ["120", "30", "20"],
  r"$5! = 120$ permutations, mais échanger les deux R redonne le même mot : $\frac{5!}{2!} = 60$. « 120 » oublie les R identiques ; « 30 » divise par $2! \times 2!$ comme s'il y avait deux lettres doublées ; « 20 » $= 5 \times 4$.")
Q("d1-03", 1, "den", "Combien de mots binaires de longueur 8 contiennent exactement trois bits à 1 ?",
  "56", ["336", "24", "256"],
  r"On choisit les 3 positions des 1 parmi 8 : $\binom{8}{3} = \frac{8 \times 7 \times 6}{6} = 56$. « 336 » $= 8 \times 7 \times 6$ compte les positions dans l'ordre (chaque mot 6 fois) ; « 24 » $= 8 \times 3$ ; « 256 » $= 2^8$ compte tous les mots.")

Q("c1-01", 1, "cond", "Un serveur reçoit 70 % de requêtes légères, dont 1 % échouent, et 30 % de requêtes lourdes, dont 5 % échouent. Quelle proportion de toutes les requêtes échoue ?",
  "2,2 %", ["6 %", "3 %", "1,5 %"],
  r"Probabilités totales : $0{,}7 \times 0{,}01 + 0{,}3 \times 0{,}05 = 0{,}007 + 0{,}015 = 0{,}022$. « 6 % » additionne les deux taux ; « 3 % » fait leur moyenne sans pondérer par 70 % et 30 % ; « 1,5 % » ne garde que les requêtes lourdes.")
Q("c1-02", 1, "cond", r"On sait que $P(A) = 0{,}5$, $P(B) = 0{,}4$ et $P(A \cap B) = 0{,}2$. Quelles affirmations sont vraies ?",
  [r"$A$ et $B$ sont indépendants", r"$P(A \mid B) = 0{,}5$", r"$P(A \cup B) = 0{,}7$"],
  [r"$A$ et $B$ sont incompatibles", r"$P(A \cup B) = 0{,}9$"],
  r"$P(A)\,P(B) = 0{,}2 = P(A \cap B)$ : indépendants. $P(A \mid B) = \frac{0{,}2}{0{,}4} = 0{,}5 = P(A)$, ce qui redit l'indépendance. $P(A \cup B) = 0{,}5 + 0{,}4 - 0{,}2 = 0{,}7$. « Incompatibles » exigerait $P(A \cap B) = 0$ ; « 0,9 » oublie de retirer $P(A \cap B)$.")
Q("c1-03", 1, "cond", "Un cinquième des courriels reçus sont des spams. Le filtre signale 90 % des spams et 5 % des courriels légitimes. Un courriel est signalé : probabilité que ce soit un spam ?",
  r"$\frac{9}{11}$", ["0,9", r"$\frac{9}{50}$", r"$\frac{11}{50}$"],
  r"$P(\text{spam} \cap \text{signalé}) = 0{,}2 \times 0{,}9 = 0{,}18$ ; $P(\text{signalé}) = 0{,}18 + 0{,}8 \times 0{,}05 = 0{,}22$ ; Bayes : $\frac{0{,}18}{0{,}22} = \frac{9}{11} \approx 0{,}82$. « 0,9 » est $P(\text{signalé} \mid \text{spam})$, la probabilité inverse ; « $\frac{9}{50}$ » $= 0{,}18$ n'est pas encore divisé ; « $\frac{11}{50}$ » $= 0{,}22$ est $P(\text{signalé})$.")
Q("c1-04", 1, "cond", "Un service a besoin d'une base de données (fiabilité 0,9) et d'un cache (fiabilité 0,8), indépendants : il marche seulement si les deux marchent (montage en série). Fiabilité du service ?",
  "0,72", ["0,98", "0,85", "0,8"],
  r"En série, il faut les deux : $0{,}9 \times 0{,}8 = 0{,}72$, moins que chaque composant. « 0,98 » est le montage en parallèle ; « 0,85 » est une moyenne ; « 0,8 » (« le maillon le plus faible ») oublie que la base peut aussi tomber.")
Q("c1-05", 1, "cond", "Deux serveurs indépendants, de fiabilités 0,9 et 0,8, sont montés en parallèle : le service marche si au moins l'un des deux marche. Fiabilité du service ?",
  "0,98", ["0,72", "1,7", "0,9"],
  r"Le service tombe seulement si les deux tombent : $0{,}1 \times 0{,}2 = 0{,}02$, d'où $1 - 0{,}02 = 0{,}98$. « 0,72 » est le montage en série ; « 1,7 » additionne (une probabilité ne dépasse pas 1) ; « 0,9 » ne garde que le meilleur serveur et oublie le gain de la redondance.")

Q("v1-01", 1, "va", "X prend les valeurs 0, 1, 2 avec les probabilités 0,25 ; 0,5 ; 0,25. Que vaut V(X) ?",
  "0,5", ["1,5", "1", r"$\frac{\sqrt{2}}{2}$"],
  r"$E(X) = 1$ ; $E(X^2) = 0 \times 0{,}25 + 1 \times 0{,}5 + 4 \times 0{,}25 = 1{,}5$ ; $V(X) = E(X^2) - E(X)^2 = 0{,}5$. « 1,5 » est $E(X^2)$ sans retirer $E(X)^2$ ; « 1 » est $E(X)$ ; « $\frac{\sqrt{2}}{2}$ » est l'écart-type.")
Q("v1-02", 1, "va", "Un script lance 100 requêtes ; chacune échoue avec probabilité 0,02 (les échecs ne sont pas forcément indépendants). Espérance du nombre d'échecs ?",
  "2", ["0,02", "98", "1,96"],
  r"Le nombre d'échecs est une somme de 100 indicatrices d'espérance 0,02. La linéarité de l'espérance ne demande aucune indépendance : $E = 100 \times 0{,}02 = 2$. « 0,02 » est l'espérance pour une seule requête ; « 98 » le nombre moyen de succès ; « 1,96 » $= 100 \times 0{,}02 \times 0{,}98$ est la variance dans le cas indépendant.")
Q("v1-03", 1, "va", "X et Y sont indépendantes, avec V(X) = 4 et V(Y) = 9. Que vaut V(X − Y) ?",
  "13", ["−5", "5", "1"],
  r"$V(X - Y) = V(X) + (-1)^2\,V(Y) = 4 + 9 = 13$ : les variances s'ajoutent, même pour une différence. « −5 » soustrait (une variance n'est jamais négative) ; « 5 » est l'écart $9 - 4$ ; « 1 » $= (3 - 2)^2$ soustrait les écarts-types.")
Q("v1-04", 1, "va", r"On a $V(X) = V(Y) = 4$ et $\mathrm{Cov}(X, Y) = 2$. Que vaut $V(X + Y)$ ?",
  "12", ["8", "10", "16"],
  r"$V(X + Y) = V(X) + V(Y) + 2\,\mathrm{Cov}(X, Y) = 4 + 4 + 4 = 12$. « 8 » oublie la covariance (juste seulement si elle est nulle) ; « 10 » ne la compte qu'une fois ; « 16 » $= (2 + 2)^2$ correspond à une corrélation parfaite, $\mathrm{Cov} = 4$.")

Q("l1-01", 1, "loid", r"Un mot de 4 bits est tiré au hasard ; le nombre $X$ de bits à 1 suit $\mathcal{B}(4 ; \frac{1}{2})$. Que vaut $P(X = 2)$ ?",
  r"$\frac{3}{8}$", [r"$\frac{1}{2}$", r"$\frac{1}{4}$", r"$\frac{1}{16}$"],
  r"$P(X = 2) = \binom{4}{2}\left(\frac{1}{2}\right)^4 = \frac{6}{16} = \frac{3}{8}$. « $\frac{1}{2}$ » raisonne « 2 sur 4 » ; « $\frac{1}{4}$ » $= \left(\frac{1}{2}\right)^2$ oublie les deux autres bits et le coefficient ; « $\frac{1}{16}$ » est la probabilité d'un seul mot précis (0011), sans compter les 6 placements possibles.")
Q("l1-02", 1, "loid", r"Le nombre de requêtes par milliseconde suit $\mathcal{P}(2)$. Que vaut $P(X = 0)$ ?",
  r"$e^{-2}$", ["0", r"$2e^{-2}$", r"$1 - e^{-2}$"],
  r"$P(X = k) = e^{-\lambda}\frac{\lambda^k}{k!}$ ; pour $k = 0$ : $e^{-2} \approx 0{,}135$. « 0 » : une loi de Poisson donne toujours une probabilité positive à 0 ; « $2e^{-2}$ » est $P(X = 1)$ ; « $1 - e^{-2}$ » est $P(X \geq 1)$.")
Q("l1-03", 1, "loid", "Chaque tentative réussit avec probabilité 0,25, indépendamment. Probabilité que le premier succès arrive exactement à la tentative n° 3 ?",
  r"$\frac{9}{64}$", [r"$\frac{1}{64}$", r"$\frac{27}{64}$", r"$\frac{3}{16}$"],
  r"Échec, échec, succès : $0{,}75^2 \times 0{,}25 = \frac{9}{16} \times \frac{1}{4} = \frac{9}{64}$. « $\frac{1}{64}$ » $= 0{,}25^3$ compte trois succès ; « $\frac{27}{64}$ » $= 0{,}75^3$ trois échecs ; « $\frac{3}{16}$ » $= 0{,}75 \times 0{,}25$ est un succès à la tentative n° 2.")
Q("l1-04", 1, "loid", r"$X$ suit $\mathcal{B}(50 ; 0{,}1)$. Quelles affirmations sont vraies ?",
  [r"$E(X) = 5$", r"$V(X) = 4{,}5$", r"$P(X = 51) = 0$"], [r"$V(X) = 5$", r"$\sigma(X) = 4{,}5$"],
  r"$E(X) = np = 5$ ; $V(X) = np(1 - p) = 5 \times 0{,}9 = 4{,}5$ ; et $X \leq 50$, donc $P(X = 51) = 0$. « $V(X) = 5$ » applique la règle de Poisson (espérance = variance) ; « $\sigma(X) = 4{,}5$ » confond écart-type et variance : $\sigma = \sqrt{4{,}5} \approx 2{,}12$.")
Q("l1-05", 1, "loid", "Un fichier compte 1 000 blocs ; chaque bloc est corrompu avec probabilité 0,002, indépendamment. La loi du nombre de blocs corrompus est très proche de :",
  r"$\mathcal{P}(2)$", [r"$\mathcal{P}(0{,}002)$", r"$\mathcal{P}(1\,000)$", r"$\mathcal{G}(0{,}002)$"],
  r"La loi exacte est $\mathcal{B}(1\,000 ; 0{,}002)$ ; avec $n$ grand et $p$ petit, elle est proche de $\mathcal{P}(np) = \mathcal{P}(2)$. « $\mathcal{P}(0{,}002)$ » prend $p$ au lieu de $np$ ; « $\mathcal{P}(1\,000)$ » prend $n$ ; « $\mathcal{G}(0{,}002)$ » décrit le rang du premier bloc corrompu, pas leur nombre.")

Q("k1-01", 1, "loic", r"La durée de vie d'un disque (en années) suit la loi exponentielle de paramètre $\lambda = 0{,}2$. Probabilité qu'il dure plus de 5 ans ?",
  r"$e^{-1}$", [r"$1 - e^{-1}$", r"$e^{-5}$", r"$e^{-0{,}2}$"],
  r"$P(X > t) = e^{-\lambda t} = e^{-0{,}2 \times 5} = e^{-1} \approx 0{,}37$. « $1 - e^{-1}$ » est $P(X \leq 5)$, la panne avant 5 ans ; « $e^{-5}$ » oublie $\lambda$ ; « $e^{-0{,}2}$ » oublie $t$.")
Q("k1-02", 1, "loic", r"Le temps avant panne d'un serveur suit la loi exponentielle de paramètre $\lambda$ (par heure). Le serveur fonctionne déjà depuis 100 h. Probabilité qu'il tienne encore au moins 10 h ?",
  r"$e^{-10\lambda}$", [r"$e^{-110\lambda}$", r"$e^{-100\lambda}$", r"$1 - e^{-10\lambda}$"],
  r"$P(X > 110 \mid X > 100) = \frac{e^{-110\lambda}}{e^{-100\lambda}} = e^{-10\lambda}$ : la loi exponentielle est sans mémoire, le passé ne compte pas. « $e^{-110\lambda}$ » oublie de conditionner ; « $e^{-100\lambda}$ » est la probabilité d'avoir déjà tenu 100 h ; « $1 - e^{-10\lambda}$ » est la probabilité de tomber en panne dans les 10 h.")
Q("k1-03", 1, "loic", r"$X$ suit une loi normale d'espérance 50 et de variance 16. Avec $\Phi$ la fonction de répartition de $\mathcal{N}(0 ; 1)$, $P(X \leq 58)$ vaut :",
  r"$\Phi(2)$", [r"$\Phi(8)$", r"$\Phi(0{,}5)$", r"$\Phi(14{,}5)$"],
  r"$\sigma = \sqrt{16} = 4$ et $\frac{58 - 50}{4} = 2$, donc $P(X \leq 58) = \Phi(2)$. « $\Phi(8)$ » centre sans réduire ; « $\Phi(0{,}5)$ » divise par la variance 16 au lieu de l'écart-type ; « $\Phi(14{,}5)$ » $= \Phi\left(\frac{58}{4}\right)$ réduit sans centrer.")
Q("k1-04", 1, "loic", r"$X$ suit une loi continue de fonction de répartition $F$, et $a < b$. Que vaut $P(a < X \leq b)$ ?",
  r"$F(b) - F(a)$", [r"$F(a) - F(b)$", r"$F(b)$", r"$1 - F(a)$"],
  r"$P(a < X \leq b) = P(X \leq b) - P(X \leq a) = F(b) - F(a)$. « $F(a) - F(b)$ » est négatif ($F$ est croissante) ; « $F(b)$ » compte aussi les valeurs $\leq a$ ; « $1 - F(a)$ » $= P(X > a)$ compte aussi les valeurs $> b$.")

Q("t1-01", 1, "lim", "On sait que E(X) = 10 et V(X) = 4. L'inégalité de Bienaymé-Tchebychev majore P(|X − 10| ≥ 4) par :",
  r"$\frac{1}{4}$", ["1", r"$\frac{1}{2}$", r"$\frac{1}{16}$"],
  r"$P(|X - E(X)| \geq a) \leq \frac{V(X)}{a^2} = \frac{4}{4^2} = \frac{1}{4}$. « 1 » divise par $a$ au lieu de $a^2$ ; « $\frac{1}{2}$ » $= \frac{\sigma}{a}$ ; « $\frac{1}{16}$ » $= \frac{1}{a^2}$ oublie la variance.")
Q("t1-02", 1, "lim", "Un lot exécute 100 tâches indépendantes ; chaque durée a pour espérance 2 s et pour écart-type 0,5 s. Écart-type de la durée totale ?",
  "5 s", ["50 s", "25 s", "0,05 s"],
  r"Ce sont les variances qui s'ajoutent : $V(S) = 100 \times 0{,}5^2 = 25$ s², donc $\sigma_S = 5$ s. « 50 s » additionne les écarts-types ; « 25 s » est la variance (en s²) ; « 0,05 s » $= \frac{0{,}5}{\sqrt{100}}$ est l'écart-type de la durée moyenne, pas de la durée totale.")

Q("s1-01", 1, "desc", f"Dix temps de réponse (ms), rangés : {SERIE10}. Quel est le 9e décile, c'est-à-dire la plus petite valeur telle qu'au moins 90 % des valeurs lui sont inférieures ou égales ?",
  "20 ms", ["55 ms", "12,5 ms", "6,5 ms"],
  "90 % de 10 valeurs = 9 valeurs : le 9e décile est la valeur de rang 9, soit 20 ms (c'est la « latence p90 »). « 55 » est le maximum (100 %) ; « 12,5 » est la moyenne (125 ÷ 10) ; « 6,5 » est la médiane.")
Q("s1-02", 1, "desc", f"Dix temps de réponse (ms) : {SERIE10}. Une erreur de mesure remplace 55 par 550. Quels indicateurs changent ?",
  ["la moyenne", "l'étendue", "l'écart-type"], ["la médiane", "le premier quartile"],
  "La moyenne passe de 12,5 à 62 ; l'étendue de 52 à 547 ; l'écart-type explose : ces trois indicateurs utilisent la valeur de chaque mesure. La médiane (6,5) et le premier quartile (4) ne dépendent que des rangs, et 550 reste la plus grande valeur : ils ne bougent pas. C'est pourquoi on suit la médiane ou p90 plutôt que la moyenne des latences.")
Q("s1-03", 1, "desc", "Trois points (x ; y) : (1 ; 5), (2 ; 3), (3 ; 1). Que vaut le coefficient de corrélation linéaire r ?",
  "−1", ["−2", "1", "0"],
  r"Les points sont exactement alignés sur $y = -2x + 7$, droite décroissante : $r = -1$. « −2 » est la pente, pas $r$ (qui est toujours entre $-1$ et 1) ; « 1 » oublie le signe : la relation est décroissante ; « 0 » signifierait aucune relation linéaire.")

Q("e1-01", 1, "est", r"Sur $n = 100$ requêtes, le temps moyen observé est 200 ms. L'écart-type est connu : $\sigma = 30$ ms. Intervalle de confiance à 95 % du temps moyen (avec $z = 1{,}96$) ?",
  "[194,12 ; 205,88]", ["[141,2 ; 258,8]", "[197 ; 203]", "[199,412 ; 200,588]"],
  r"$\bar x \pm z\frac{\sigma}{\sqrt{n}} = 200 \pm 1{,}96 \times \frac{30}{10} = 200 \pm 5{,}88$. « [141,2 ; 258,8] » oublie de diviser par $\sqrt{n}$ (c'est l'intervalle où tombe une requête, pas la moyenne) ; « [197 ; 203] » oublie le 1,96 ; « [199,412 ; 200,588] » divise par $n$ au lieu de $\sqrt{n}$.")
Q("e1-02", 1, "est", "Pour diviser par 2 la largeur d'un intervalle de confiance (même niveau, même écart-type), il faut multiplier la taille de l'échantillon par :",
  "4", ["2", r"$\sqrt{2}$", r"$\frac{1}{2}$"],
  r"La largeur est proportionnelle à $\frac{1}{\sqrt{n}}$ : $\frac{1}{\sqrt{4n}} = \frac{1}{2\sqrt{n}}$. « 2 » ne divise la largeur que par $\sqrt{2} \approx 1{,}41$ ; « $\sqrt{2}$ » la divise par $2^{1/4}$ ; « $\frac{1}{2}$ » réduit l'échantillon, ce qui élargit l'intervalle.")

Q("h1-01", 1, "test", r"Test unilatéral à droite au niveau 5 % ; sous $H_0$, la statistique $Z$ suit $\mathcal{N}(0 ; 1)$. Quel est le seuil de rejet ?",
  "1,645", ["1,96", "2,326", "0,05"],
  r"On rejette si $Z > z$ avec $P(Z > z) = 0{,}05$, soit $z = \Phi^{-1}(0{,}95) \approx 1{,}645$. « 1,96 » est le seuil bilatéral (2,5 % de chaque côté) ; « 2,326 » le seuil unilatéral à 1 % ; « 0,05 » est le niveau, pas une valeur de $Z$.")
Q("h1-02", 1, "test", r"Un test a un risque de première espèce $\alpha = 0{,}05$ et une puissance de 0,8 contre l'alternative visée. Que vaut le risque de deuxième espèce $\beta$ ?",
  "0,2", ["0,05", "0,95", "0,8"],
  r"Puissance $= 1 - \beta$ (probabilité de rejeter $H_0$ quand $H_1$ est vraie), donc $\beta = 1 - 0{,}8 = 0{,}2$. « 0,05 » est $\alpha$, l'autre erreur ; « 0,95 » $= 1 - \alpha$ ; « 0,8 » est la puissance elle-même.")

# ---------------------------------------------------------------------------
# NIVEAU 2 — J'applique (30)
# ---------------------------------------------------------------------------
Q("d2-01", 2, "den", "On insère 3 clés dans une table de 10 cases (hachage uniforme, indépendant). Probabilité qu'il n'y ait aucune collision ?",
  "0,72", ["0,7", "0,729", "0,28"],
  r"Toutes dans des cases différentes : $\frac{10 \times 9 \times 8}{10^3} = 0{,}72$. « 0,7 » $= 1 - \frac{3}{10}$ ne compte pas correctement les paires ; « 0,729 » $= 0{,}9^3$ fait comme si chaque clé n'avait qu'une case à éviter ; « 0,28 » est la probabilité d'au moins une collision.")
Q("d2-02", 2, "den", "On insère 20 clés dans une table de 100 cases (hachage uniforme, indépendant). Espérance du nombre de paires de clés en collision ?",
  "1,9", ["0,2", "4", "3,8"],
  r"Il y a $\binom{20}{2} = 190$ paires, chacune en collision avec probabilité $\frac{1}{100}$ ; par linéarité, $E = 190 \times \frac{1}{100} = 1{,}9$. « 0,2 » $= \frac{n}{m}$ ; « 4 » $= \frac{n^2}{m}$ compte les couples, y compris une clé avec elle-même ; « 3,8 » $= \frac{n(n - 1)}{m}$ compte chaque paire deux fois.")
Q("d2-03", 2, "den", "Un code PIN de 4 chiffres (0 à 9) est tiré uniformément. Probabilité qu'au moins deux de ses chiffres soient identiques ?",
  "0,496", ["0,504", "0,6", "0,1"],
  r"Événement contraire, tous différents : $\frac{10 \times 9 \times 8 \times 7}{10^4} = 0{,}504$ ; donc $1 - 0{,}504 = 0{,}496$. « 0,504 » est la probabilité que tous soient différents ; « 0,6 » additionne $\frac{1}{10}$ pour chacune des 6 paires et compte plusieurs fois les codes à plusieurs égalités ; « 0,1 » ne regarde qu'une paire.")

Q("c2-01", 2, "cond", "1 % des connexions sont malveillantes. Un détecteur en signale 99 %, et signale à tort 2 % des connexions saines. Une connexion est signalée : probabilité qu'elle soit malveillante ?",
  r"$\frac{1}{3}$", ["0,99", "0,98", "0,01"],
  r"$P(M \cap S) = 0{,}01 \times 0{,}99 = 0{,}0099$ ; $P(S) = 0{,}0099 + 0{,}99 \times 0{,}02 = 0{,}0297$ ; $P(M \mid S) = \frac{0{,}0099}{0{,}0297} = \frac{1}{3}$. Les attaques sont rares : les fausses alertes sont deux fois plus nombreuses que les vraies. « 0,99 » est $P(S \mid M)$ ; « 0,98 » est la probabilité qu'une connexion saine ne soit pas signalée ; « 0,01 » est $P(M)$ avant le signal.")
Q("c2-02", 2, "cond", r"On tire deux bits $b_1$ et $b_2$ uniformes et indépendants. $A$ : « $b_1 = 1$ » ; $B$ : « $b_1 \oplus b_2 = 1$ » (ou exclusif). Quelles affirmations sont vraies ?",
  [r"$P(B) = \frac{1}{2}$", r"$P(A \cap B) = \frac{1}{4}$", r"$A$ et $B$ sont indépendants"],
  [r"$A$ et $B$ sont incompatibles", r"$P(B \mid A) = 1$"],
  r"4 issues équiprobables 00, 01, 10, 11. $B = \{01, 10\}$ : $P(B) = \frac{1}{2}$ ; $A \cap B = \{10\}$ : $\frac{1}{4} = P(A)\,P(B)$, donc indépendants. C'est le principe du masque jetable : le résultat du XOR ne dit rien du bit $b_1$. « Incompatibles » est faux car 10 est dans $A$ et dans $B$ ; $P(B \mid A) = \frac{1/4}{1/2} = \frac{1}{2}$, pas 1.")
Q("c2-03", 2, "cond", "Un système : un routeur (fiabilité 0,9) en série avec un bloc de deux serveurs en parallèle (fiabilité 0,8 chacun). Tout est indépendant. Fiabilité du système ?",
  "0,864", ["0,576", "0,96", "0,72"],
  r"Bloc parallèle : $1 - 0{,}2^2 = 0{,}96$ ; puis série avec le routeur : $0{,}9 \times 0{,}96 = 0{,}864$. « 0,576 » $= 0{,}9 \times 0{,}8 \times 0{,}8$ met tout en série ; « 0,96 » oublie le routeur ; « 0,72 » ne garde qu'un serveur.")
Q("c2-04", 2, "cond", "Un job lance 5 tâches indépendantes ; chacune échoue avec probabilité 0,1. Probabilité qu'au moins une tâche échoue ?",
  r"$1 - 0{,}9^{5}$", [r"$0{,}1 \times 5$", r"$0{,}1^{5}$", r"$1 - 0{,}1^{5}$"],
  r"Contraire : aucune tâche n'échoue, probabilité $0{,}9^5$ ; d'où $1 - 0{,}9^5 \approx 0{,}41$. « $0{,}1 \times 5$ » additionne et compte plusieurs fois les cas à deux échecs (avec 11 tâches, il dépasserait 1) ; « $0{,}1^5$ » est la probabilité que toutes échouent ; « $1 - 0{,}1^5$ » celle qu'au moins une réussisse.")

Q("v2-01", 2, "va", "Un algorithme randomisé termine en 1 ms avec probabilité 0,9, et en 100 ms sinon. Temps moyen d'exécution ?",
  "10,9 ms", ["50,5 ms", "1 ms", "90,1 ms"],
  r"$E(T) = 0{,}9 \times 1 + 0{,}1 \times 100 = 0{,}9 + 10 = 10{,}9$ ms : le cas rare pèse lourd. « 50,5 » fait la moyenne des deux durées sans les probabilités ; « 1 ms » est seulement le cas le plus fréquent ; « 90,1 » inverse les probabilités.")
Q("v2-02", 2, "va", "X suit une loi de Bernoulli de paramètre p. Pour quelle valeur de p la variance V(X) est-elle maximale ?",
  r"$p = \frac{1}{2}$", [r"$p = 1$", r"$p = 0$", r"$p = \frac{1}{4}$"],
  r"$V(X) = p(1 - p)$, parabole maximale en $p = \frac{1}{2}$ (où elle vaut $\frac{1}{4}$). « $p = 1$ » et « $p = 0$ » donnent $V = 0$ : $X$ est alors constante ; « $\frac{1}{4}$ » est la valeur maximale de la variance, pas le paramètre qui la donne.")
Q("v2-03", 2, "va", "On mélange au hasard (permutation uniforme) une liste de 10 éléments distincts. Nombre moyen d'éléments restés à leur place ?",
  "1", ["0", r"$\frac{1}{10}$", "5"],
  r"Le nombre de points fixes est la somme de 10 indicatrices ; chaque élément reste en place avec probabilité $\frac{1}{10}$ ; par linéarité, $E = 10 \times \frac{1}{10} = 1$, sans avoir besoin de l'indépendance. « 0 » confond « en moyenne » et « le plus souvent » ; « $\frac{1}{10}$ » est la probabilité pour un seul élément ; « 5 » suppose qu'un élément sur deux reste en place.")
Q("v2-04", 2, "va", "X et Y sont indépendantes, de variance 1 chacune. Quelles égalités sont vraies ?",
  [r"$\mathrm{Cov}(X, Y) = 0$", r"$V(X + Y) = 2$", r"$V(X - Y) = 2$"], [r"$V(X - Y) = 0$", r"$V(2X) = 2$"],
  r"Indépendantes, donc covariance nulle ; $V(X \pm Y) = V(X) + V(Y) = 2$. « $V(X - Y) = 0$ » soustrait les variances ; « $V(2X) = 2$ » oublie le carré : $V(2X) = 4\,V(X) = 4$. Ne confonds pas $2X$ (une variable doublée) et $X + Y$ (deux variables indépendantes).")

Q("l2-01", 2, "loid", r"$X$ suit $\mathcal{B}(3 ; 0{,}2)$. Que vaut $P(X \leq 1)$ ?",
  "0,896", ["0,384", "0,512", "0,104"],
  r"$P(X = 0) = 0{,}8^3 = 0{,}512$ et $P(X = 1) = 3 \times 0{,}2 \times 0{,}8^2 = 0{,}384$ ; somme $0{,}896$. « 0,384 » et « 0,512 » n'en gardent qu'un terme ; « 0,104 » est $P(X \geq 2)$.")
Q("l2-02", 2, "loid", r"Deux files reçoivent indépendamment des requêtes : $X \sim \mathcal{P}(3)$ et $Y \sim \mathcal{P}(5)$ par seconde. Loi du total $X + Y$ ?",
  r"$\mathcal{P}(8)$", [r"$\mathcal{P}(15)$", r"$\mathcal{P}(4)$", r"$\mathcal{B}(8 ; 0{,}5)$"],
  r"La somme de deux variables de Poisson indépendantes suit la loi de Poisson de paramètre $3 + 5 = 8$. « $\mathcal{P}(15)$ » multiplie les paramètres ; « $\mathcal{P}(4)$ » fait leur moyenne ; « $\mathcal{B}(8 ; 0{,}5)$ » ne dépasse jamais 8, alors que $X + Y$ le peut.")
Q("l2-03", 2, "loid", r"Le nombre d'erreurs par page de journal suit $\mathcal{P}(1)$. Que vaut $P(X \geq 2)$ ?",
  r"$1 - 2e^{-1}$", [r"$1 - e^{-1}$", r"$e^{-1}$", r"$\frac{e^{-1}}{2}$"],
  r"$P(X \geq 2) = 1 - P(X = 0) - P(X = 1) = 1 - e^{-1} - e^{-1} = 1 - 2e^{-1} \approx 0{,}26$. « $1 - e^{-1}$ » est $P(X \geq 1)$ ; « $e^{-1}$ » est $P(X = 0)$ (ou $P(X = 1)$) ; « $\frac{e^{-1}}{2}$ » est $P(X = 2)$ seulement.")
Q("l2-04", 2, "loid", "Chaque essai réussit avec probabilité 0,2, indépendamment. Après 4 échecs, quel est le nombre moyen d'essais supplémentaires jusqu'au succès (celui-ci compris) ?",
  "5", ["9", "4", "0,2"],
  r"La loi géométrique est sans mémoire : après 4 échecs, tout recommence, et l'attente moyenne reste $\frac{1}{0{,}2} = 5$. « 9 » $= 4 + 5$ est le nombre total moyen d'essais (déjà faits compris) ; « 4 » $= \frac{1 - p}{p}$ ne compte que les échecs ; « 0,2 » est $p$.")

Q("k2-01", 2, "loic", "Le temps de réponse suit une loi normale d'espérance 500 ms et d'écart-type 100 ms. Quel temps n'est dépassé que par 2,5 % des requêtes ?",
  "696 ms", ["664 ms", "600 ms", "520 ms"],
  r"On cherche $t$ avec $P(T > t) = 0{,}025$ : $t = \mu + 1{,}96\,\sigma = 500 + 196 = 696$ ms. « 664 » utilise $1{,}645$, le quantile à 5 % ; « 600 » $= \mu + \sigma$ laisse environ 16 % au-dessus ; « 520 » multiplie 1,96 par $\sqrt{100} = 10$ au lieu de l'écart-type 100.")
Q("k2-02", 2, "loic", r"$X$ suit $\mathcal{N}(\mu ; \sigma^2)$. $P(\mu - 2\sigma \leq X \leq \mu + 2\sigma)$ vaut environ :",
  "0,95", ["0,68", "0,997", "0,5"],
  r"Repères de la loi normale : environ 68 % à $\pm 1\sigma$, 95 % à $\pm 2\sigma$ (exactement 95 % à $\pm 1{,}96\sigma$), 99,7 % à $\pm 3\sigma$. « 0,68 » correspond à $\pm 1\sigma$ ; « 0,997 » à $\pm 3\sigma$ ; « 0,5 » est $P(X \leq \mu)$.")
Q("k2-03", 2, "loic", r"La durée d'une session suit la loi exponentielle de paramètre $\lambda$. Quelle est sa médiane ?",
  r"$\frac{\ln 2}{\lambda}$", [r"$\frac{1}{\lambda}$", r"$\frac{\lambda}{2}$", r"$\frac{1}{2\lambda}$"],
  r"On résout $1 - e^{-\lambda m} = \frac{1}{2}$ : $m = \frac{\ln 2}{\lambda} \approx \frac{0{,}69}{\lambda}$. « $\frac{1}{\lambda}$ » est l'espérance, plus grande que la médiane car la loi a une longue queue à droite ; « $\frac{1}{2\lambda}$ » est la moitié de l'espérance ; « $\frac{\lambda}{2}$ » n'a même pas l'unité d'une durée.")
Q("k2-04", 2, "loic", "Deux serveurs indépendants ont des durées avant panne exponentielles de paramètres 0,01 et 0,03 (par heure). Durée moyenne avant que l'un des deux tombe en panne ?",
  "25 h", ["50 h", "100 h", r"$\frac{100}{3}$ h"],
  r"$P(\min > t) = e^{-0{,}01t}\,e^{-0{,}03t} = e^{-0{,}04t}$ : le minimum suit la loi exponentielle de paramètre 0,04, d'espérance $\frac{1}{0{,}04} = 25$ h. « 50 h » $= \frac{1}{0{,}02}$ prend la moyenne des taux ; « 100 h » est la durée moyenne du serveur le plus fiable ; « $\frac{100}{3}$ h » celle du moins fiable : la panne la plus précoce arrive plus tôt que chacune des deux.")

Q("t2-01", 2, "lim", "Une durée totale S est la somme de 100 durées indépendantes d'espérance 2 s et d'écart-type 0,5 s. D'après le théorème central limite, P(S ≤ 210) vaut environ :",
  "0,977", ["0,023", "0,579", "0,5"],
  r"$E(S) = 200$, $\sigma_S = \sqrt{100} \times 0{,}5 = 5$ ; $S \approx \mathcal{N}(200 ; 5^2)$ et $P(S \leq 210) \approx \Phi\left(\frac{210 - 200}{5}\right) = \Phi(2) \approx 0{,}977$. « 0,023 » est $P(S > 210)$ ; « 0,579 » $= \Phi(0{,}2)$ prend $\sigma_S = 100 \times 0{,}5 = 50$ (écarts-types additionnés) ; « 0,5 » serait $P(S \leq 200)$.")
Q("t2-02", 2, "lim", "On estime un taux de clics p par la fréquence observée sur n visiteurs indépendants. Avec Bienaymé-Tchebychev et p(1 − p) ≤ 1/4, quel n minimal garantit une erreur inférieure à 0,05 avec probabilité au moins 0,95 ?",
  "2 000", ["385", "100", "20"],
  r"$P(|F - p| \geq 0{,}05) \leq \frac{p(1 - p)}{n \times 0{,}05^2} \leq \frac{1}{4n \times 0{,}0025} = \frac{100}{n}$ ; on veut $\frac{100}{n} \leq 0{,}05$, d'où $n \geq 2\,000$. « 385 » vient de l'approximation normale (TCL), plus fine mais qui n'est pas ce que garantit l'inégalité demandée ; « 100 » s'arrête à $\frac{100}{n} \leq 1$ ; « 20 » $= \frac{1}{0{,}05}$.")

Q("s2-01", 2, "desc", "Points (x ; y) : (0 ; 1), (1 ; 3), (2 ; 4), (3 ; 8). Quelle est la pente de la droite des moindres carrés de y en x ?",
  "2,2", ["2,75", r"$\frac{5}{11}$", r"$\frac{7}{3}$"],
  r"$\bar x = 1{,}5$, $\bar y = 4$ ; $\mathrm{cov}(x, y) = \frac{4{,}5 + 0{,}5 + 0 + 6}{4} = 2{,}75$ ; $V(x) = 1{,}25$ ; pente $a = \frac{\mathrm{cov}(x, y)}{V(x)} = 2{,}2$. « 2,75 » est la covariance seule ; « $\frac{5}{11}$ » renverse le quotient ; « $\frac{7}{3}$ » est la pente entre les points extrêmes, qui ignore les points intermédiaires.")
Q("s2-02", 2, "desc", "Pour les points (0 ; 1), (1 ; 3), (2 ; 4), (3 ; 8), la droite des moindres carrés de y en x a pour pente 2,2. Que vaut son ordonnée à l'origine b ?",
  "0,7", ["1", "4", "−0,7"],
  r"La droite des moindres carrés passe par le point moyen $(\bar x ; \bar y) = (1{,}5 ; 4)$ : $b = \bar y - a\bar x = 4 - 2{,}2 \times 1{,}5 = 0{,}7$. « 1 » est l'ordonnée du point (0 ; 1), par lequel la droite n'a aucune raison de passer ; « 4 » est $\bar y$ ; « −0,7 » est une erreur de signe.")

Q("e2-01", 2, "est", "Test A/B : sur 400 visiteurs de la version B, 80 achètent. Intervalle de confiance à 95 % de la proportion d'achat (approximation normale) ?",
  "[0,161 ; 0,239]", ["[0,18 ; 0,22]", "[0,199 ; 0,201]", "[0,167 ; 0,233]"],
  r"$\hat p = 0{,}2$ ; $\sqrt{\frac{\hat p(1 - \hat p)}{n}} = \sqrt{\frac{0{,}16}{400}} = 0{,}02$ ; $0{,}2 \pm 1{,}96 \times 0{,}02 = 0{,}2 \pm 0{,}039$. « [0,18 ; 0,22] » oublie le 1,96 ; « [0,199 ; 0,201] » divise par $n$ au lieu de $\sqrt{n}$ ; « [0,167 ; 0,233] » utilise 1,645 : c'est l'intervalle à 90 %.")
Q("e2-02", 2, "est", r"$X_1, \dots, X_n$ sont indépendantes, de même loi, de variance $\sigma^2$. Que vaut l'espérance de $\frac{1}{n}\sum_{i=1}^{n} (X_i - \overline{X}_n)^2$ ?",
  r"$\frac{n-1}{n}\sigma^2$", [r"$\sigma^2$", r"$\frac{n}{n-1}\sigma^2$", r"$\frac{\sigma^2}{n}$"],
  r"Les écarts sont pris à $\overline{X}_n$, qui « colle » aux données : on perd un degré de liberté et $E = \frac{n-1}{n}\sigma^2$. D'où la variance corrigée $s^2$, qui divise par $n - 1$ pour être sans biais. « $\sigma^2$ » est l'espérance de $s^2$, pas de cet estimateur ; « $\frac{n}{n-1}\sigma^2$ » applique la correction à l'envers ; « $\frac{\sigma^2}{n}$ » est la variance de $\overline{X}_n$.")
Q("e2-03", 2, "est", r"Échantillon de $n = 16$ temps supposés gaussiens, d'écart-type inconnu estimé par $s$. Pour l'intervalle à 95 % $\bar x \pm t\,\frac{s}{\sqrt{n}}$, quelle valeur de $t$ utilise-t-on ?",
  "2,131", ["1,96", "2,120", "1,753"],
  r"$\sigma$ inconnu et petit échantillon : loi de Student à $n - 1 = 15$ degrés de liberté, quantile 0,975 : $t \approx 2{,}131$. « 1,96 » est le quantile de la loi normale (σ connu ou $n$ grand) ; « 2,120 » prend 16 degrés de liberté au lieu de 15 ; « 1,753 » est le quantile 0,95 (cas unilatéral).")

Q("h2-01", 2, "test", "Test bilatéral : la statistique observée vaut z = 2 et suit N(0 ; 1) sous H0. Quelle est la p-valeur ?",
  "0,0455", ["0,0228", "0,9772", "0,9545"],
  r"Bilatéral : $p = P(|Z| \geq 2) = 2\,(1 - \Phi(2)) \approx 2 \times 0{,}02275 = 0{,}0455$. « 0,0228 » ne compte qu'une queue (test unilatéral) ; « 0,9772 » est $\Phi(2)$ ; « 0,9545 » est $P(|Z| < 2)$, le complémentaire.")
Q("h2-02", 2, "test", r"Test A/B. Version A : 100 conversions sur 1 000 visiteurs ; version B : 130 sur 1 000. Statistique $z$ du test de comparaison des deux proportions (proportion commune $\hat p = 0{,}115$) ?",
  "2,10", ["2,97", "0,03", "1,96"],
  r"$z = \frac{0{,}13 - 0{,}10}{\sqrt{\hat p(1 - \hat p)\left(\frac{1}{1000} + \frac{1}{1000}\right)}} \approx \frac{0{,}03}{0{,}01427} \approx 2{,}10$, au-delà de 1,96 : différence significative à 5 % (bilatéral). « 2,97 » oublie l'un des deux termes $\frac{1}{n_A} + \frac{1}{n_B}$ ; « 0,03 » est la différence brute, non réduite ; « 1,96 » est le seuil auquel on compare, pas la statistique.")
Q("h2-03", 2, "test", "Test du khi-deux d'indépendance sur un tableau de contingence à 3 lignes et 4 colonnes. Nombre de degrés de liberté ?",
  "6", ["12", "11", "7"],
  r"$(\text{lignes} - 1) \times (\text{colonnes} - 1) = 2 \times 3 = 6$. « 12 » compte les cases ; « 11 » $= 12 - 1$ est le cas d'une adéquation à une loi entièrement connue sur 12 classes ; « 7 » additionne lignes et colonnes.")
Q("h2-04", 2, "test", "Test bilatéral : la statistique observée vaut z = 2,3 et suit N(0 ; 1) sous H0. Quelles conclusions sont justes ?",
  ["p-valeur ≈ 0,021", r"rejet de $H_0$ au niveau 5 %", r"non-rejet de $H_0$ au niveau 1 %"],
  [r"rejet de $H_0$ au niveau 1 %", "p-valeur ≈ 0,011"],
  r"$p = 2\,(1 - \Phi(2{,}3)) \approx 2 \times 0{,}0107 = 0{,}021$. $0{,}021 \leq 0{,}05$ : rejet à 5 % ($2{,}3 > 1{,}96$) ; $0{,}021 > 0{,}01$ : pas de rejet à 1 % ($2{,}3 < 2{,}576$). « 0,011 » est la p-valeur unilatérale : elle oublie la seconde queue.")

# ---------------------------------------------------------------------------
# NIVEAU 3 — Je calcule sans piège (30)
# ---------------------------------------------------------------------------
Q("d3-01", 3, "den", "On insère 23 clés dans une table de 365 cases (hachage uniforme, indépendant). Probabilité d'au moins une collision, arrondie au centième ?",
  "0,51", ["0,06", "0,49", "0,69"],
  r"$1 - \frac{365 \times 364 \times \dots \times 343}{365^{23}} \approx 1 - 0{,}493 = 0{,}507$ (paradoxe des anniversaires : les collisions arrivent vers $\sqrt{m}$ clés). « 0,06 » $= \frac{23}{365}$ ; « 0,49 » est la probabilité de n'avoir aucune collision ; « 0,69 » $= \frac{253}{365}$ additionne les probabilités des 253 paires, ce qui n'est qu'une borne supérieure.")
Q("d3-02", 3, "den", "Sur 10 serveurs, 3 sont défaillants. On choisit 2 serveurs distincts au hasard. Probabilité qu'aucun des deux ne soit défaillant ?",
  r"$\frac{7}{15}$", ["0,49", r"$\frac{7}{10}$", r"$\frac{8}{15}$"],
  r"$\frac{\binom{7}{2}}{\binom{10}{2}} = \frac{21}{45} = \frac{7}{15} \approx 0{,}467$ (ou $\frac{7}{10} \times \frac{6}{9}$). « 0,49 » $= 0{,}7^2$ suppose un tirage avec remise ; « $\frac{7}{10}$ » ne tire qu'un serveur ; « $\frac{8}{15}$ » est la probabilité contraire.")
Q("d3-03", 3, "den", "Un lot de 20 puces contient 4 puces défectueuses. On en teste 3, sans remise. Probabilité qu'au moins une soit défectueuse ?",
  r"$\frac{29}{57}$", ["0,6", "0,488", r"$\frac{28}{57}$"],
  r"Contraire : aucune défectueuse, $\frac{\binom{16}{3}}{\binom{20}{3}} = \frac{560}{1140} = \frac{28}{57}$ ; donc $1 - \frac{28}{57} = \frac{29}{57} \approx 0{,}509$. « 0,6 » $= 3 \times \frac{4}{20}$ additionne au lieu de passer par le contraire ; « 0,488 » $= 1 - 0{,}8^3$ suppose un tirage avec remise ; « $\frac{28}{57}$ » est la probabilité contraire.")

Q("c3-01", 3, "cond", "2 % des fichiers sont corrompus. Un test d'intégrité signale 95 % des fichiers corrompus et, à tort, 1 % des fichiers sains. Un fichier est signalé par deux tests indépendants (sachant son état). Probabilité qu'il soit corrompu, au millième ?",
  "0,995", ["0,660", "0,9025", "0,95"],
  r"$P(++ \mid C) = 0{,}95^2 = 0{,}9025$ ; $P(++ \mid \overline{C}) = 0{,}01^2 = 0{,}0001$. Bayes : $\frac{0{,}02 \times 0{,}9025}{0{,}02 \times 0{,}9025 + 0{,}98 \times 0{,}0001} = \frac{0{,}01805}{0{,}018148} \approx 0{,}995$. « 0,660 » est la réponse après un seul test ($\frac{0{,}019}{0{,}0288}$) ; « 0,9025 » est $P(++ \mid C)$, la probabilité inverse ; « 0,95 » est la sensibilité d'un seul test.")
Q("c3-02", 3, "cond", r"Trois serveurs $S_1$, $S_2$, $S_3$ traitent 50 %, 30 % et 20 % des requêtes ; leurs taux d'échec sont 1 %, 2 % et 5 %. Une requête a échoué : probabilité qu'elle ait été traitée par $S_3$ ?",
  r"$\frac{10}{21}$", [r"$\frac{1}{20}$", r"$\frac{1}{5}$", r"$\frac{1}{100}$"],
  r"$P(E) = 0{,}005 + 0{,}006 + 0{,}010 = 0{,}021$ ; $P(S_3 \mid E) = \frac{0{,}010}{0{,}021} = \frac{10}{21} \approx 0{,}48$. « $\frac{1}{20}$ » est $P(E \mid S_3)$ ; « $\frac{1}{5}$ » est $P(S_3)$ avant de savoir que la requête a échoué ; « $\frac{1}{100}$ » est $P(S_3 \cap E)$, pas encore divisé par $P(E)$.")
Q("c3-03", 3, "cond", "Résultats d'un test A/B :" + TAB_AB + "On choisit une vue au hasard parmi les 2 000. Quelles égalités sont vraies ?",
  [r"$P(\text{clic} \mid B) = 0{,}08$", r"$P(B \mid \text{clic}) = \frac{8}{13}$", r"$P(\text{clic}) = 0{,}065$"],
  [r"$P(\text{clic} \cap B) = 0{,}08$", r"$P(\text{clic}) = 0{,}13$"],
  r"$P(\text{clic} \mid B) = \frac{80}{1000}$ (on divise par les vues de B) ; $P(B \mid \text{clic}) = \frac{80}{130} = \frac{8}{13}$ (par les clics) ; $P(\text{clic}) = \frac{130}{2000} = 0{,}065$. « $P(\text{clic} \cap B) = 0{,}08$ » divise par 1 000 au lieu du total 2 000 (la bonne valeur est 0,04) ; « $P(\text{clic}) = 0{,}13$ » additionne les taux des deux versions.")
Q("c3-04", 3, "cond", "Trois répliques indépendantes, de fiabilité 0,9 chacune ; le système marche si au moins 2 des 3 marchent (vote majoritaire). Fiabilité du système ?",
  "0,972", ["0,999", "0,729", "0,243"],
  r"$P(3 \text{ marchent}) + P(\text{exactement } 2) = 0{,}9^3 + 3 \times 0{,}9^2 \times 0{,}1 = 0{,}729 + 0{,}243 = 0{,}972$. « 0,999 » $= 1 - 0{,}1^3$ ne demande qu'une réplique (parallèle) ; « 0,729 » les demande toutes (série) ; « 0,243 » oublie le cas où les trois marchent.")

Q("v3-01", 3, "va", "Le débit X d'un lien vaut 1, 2 ou 4 Mo/s, chacun avec probabilité 1/3. Un fichier de 4 Mo met 4/X secondes à arriver. Durée moyenne de téléchargement ?",
  r"$\frac{7}{3}$ s", [r"$\frac{12}{7}$ s", "2 s", "1 s"],
  r"$E\left(\frac{4}{X}\right) = \frac{1}{3}\left(4 + 2 + 1\right) = \frac{7}{3} \approx 2{,}33$ s. « $\frac{12}{7}$ » $= \frac{4}{E(X)}$ : en général $E\left(\frac{1}{X}\right) \neq \frac{1}{E(X)}$ (ici il est plus grand, inégalité de Jensen) ; « 2 s » est la durée médiane ; « 1 s » est le cas le plus rapide.")
Q("v3-02", 3, "va", "X a pour variance 4. Que vaut V(X + X) ?",
  "16", ["8", "4", "12"],
  r"$X + X = 2X$, donc $V = 2^2 \times 4 = 16$. « 8 » additionne les variances comme pour deux variables indépendantes ; or $X$ est parfaitement corrélée à elle-même : $V(X + X) = 4 + 4 + 2\,\mathrm{Cov}(X, X) = 16$. « 12 » ne compte la covariance qu'une fois ; « 4 » ignore le doublement.")
Q("v3-03", 3, "va", "On sait que E(X) = 3 et V(X) = 2. Que vaut E(X²) ?",
  "11", ["9", "7", "5"],
  r"$V(X) = E(X^2) - E(X)^2$, donc $E(X^2) = V(X) + E(X)^2 = 2 + 9 = 11$. « 9 » $= E(X)^2$ suppose $V = 0$ ; « 7 » $= 9 - 2$ soustrait au lieu d'ajouter ; « 5 » $= 3 + 2$ oublie le carré.")
Q("v3-04", 3, "va", r"$X$ est uniforme sur $\{-1 ; 0 ; 1\}$ et $Y = X^2$. Quelles affirmations sont vraies ?",
  [r"$\mathrm{Cov}(X, Y) = 0$", r"$E(XY) = E(X)\,E(Y)$", r"$V(X + Y) = V(X) + V(Y)$"],
  [r"$X$ et $Y$ sont indépendantes", r"$P(Y = 0 \mid X = 0) = P(Y = 0)$"],
  r"$E(X) = 0$ et $E(XY) = E(X^3) = 0$ : covariance nulle, donc les deux égalités suivantes sont vraies. Mais $Y$ est entièrement déterminée par $X$ : $P(Y = 0 \mid X = 0) = 1$ alors que $P(Y = 0) = \frac{1}{3}$. Covariance nulle n'implique pas indépendance (la covariance ne mesure que le lien linéaire).")

Q("l3-01", 3, "loid", "Un disque a 1 000 secteurs ; chacun est défectueux avec probabilité 0,001, indépendamment. Probabilité qu'aucun secteur ne soit défectueux, au millième ?",
  "0,368", ["0,001", "0,632", "0"],
  r"$0{,}999^{1000} \approx e^{-1} \approx 0{,}368$ (approximation de Poisson de paramètre $np = 1$). « 0,632 » $= 1 - e^{-1}$ est la probabilité d'au moins un secteur défectueux ; « 0,001 » est $p$ ; « 0 » : avec en moyenne un seul défaut, n'en avoir aucun reste fréquent.")
Q("l3-02", 3, "loid", "Chaque essai d'envoi réussit avec probabilité 0,4, indépendamment. Probabilité qu'il faille plus de 3 essais ?",
  "0,216", ["0,064", "0,784", "0,144"],
  r"Plus de 3 essais = les 3 premiers échouent : $0{,}6^3 = 0{,}216$. « 0,064 » $= 0{,}4^3$ ; « 0,784 » est la probabilité de réussir en 3 essais au plus ; « 0,144 » $= 0{,}6^2 \times 0{,}4$ est un succès exactement à l'essai n° 3.")
Q("l3-03", 3, "loid", r"Le nombre de requêtes par minute suit $\mathcal{P}(6)$ ; chaque requête est une erreur avec probabilité $\frac{1}{3}$, indépendamment. Loi du nombre d'erreurs par minute ?",
  r"$\mathcal{P}(2)$", [r"$\mathcal{B}(6 ; \frac{1}{3})$", r"$\mathcal{P}(6)$", r"$\mathcal{P}(18)$"],
  r"Trier un flux de Poisson au hasard (« amincissement ») donne encore une loi de Poisson, de paramètre $6 \times \frac{1}{3} = 2$. « $\mathcal{B}(6 ; \frac{1}{3})$ » fait comme s'il y avait toujours exactement 6 requêtes ; « $\mathcal{P}(6)$ » oublie le tri ; « $\mathcal{P}(18)$ » divise par $\frac{1}{3}$ au lieu de multiplier.")
Q("l3-04", 3, "loid", r"Le nombre de succès $X$ suit $\mathcal{B}(100 ; 0{,}5)$. Que vaut son écart-type ?",
  "5", ["25", "50", "0,5"],
  r"$V(X) = np(1 - p) = 100 \times 0{,}25 = 25$, donc $\sigma = 5$. « 25 » est la variance ; « 50 » est l'espérance $np$ ; « 0,5 » est $p$.")

Q("k3-01", 3, "loic", "Le temps de réponse suit une loi normale d'espérance 200 ms et d'écart-type 20 ms. Que vaut P(180 ≤ T ≤ 240), au millième ?",
  "0,819", ["0,136", "0,477", "0,954"],
  r"$P = \Phi\left(\frac{240 - 200}{20}\right) - \Phi\left(\frac{180 - 200}{20}\right) = \Phi(2) - \Phi(-1) \approx 0{,}977 - 0{,}159 = 0{,}819$. « 0,136 » prend $\Phi(1)$ au lieu de $\Phi(-1)$ ; « 0,477 » $= \Phi(2) - \Phi(0)$ oublie la partie sous la moyenne ; « 0,954 » $= \Phi(2) - \Phi(-2)$ fait comme si l'intervalle était symétrique.")
Q("k3-02", 3, "loic", r"$X$ suit $\mathcal{N}(10 ; 9)$, notation où 9 est la variance. Que vaut $P(X > 16)$, au millième ?",
  "0,023", ["0,977", "0,252", "0,046"],
  r"$\sigma = \sqrt{9} = 3$ ; $\frac{16 - 10}{3} = 2$ ; $P(X > 16) = 1 - \Phi(2) \approx 0{,}023$. « 0,977 » est $\Phi(2) = P(X \leq 16)$ ; « 0,252 » prend 9 pour l'écart-type ($z \approx 0{,}67$) ; « 0,046 » compte les deux queues, $P(|X - 10| > 6)$.")
Q("k3-03", 3, "loic", r"$X$ suit la loi exponentielle de paramètre $\lambda$. Que vaut $P(X \leq E(X))$ ?",
  r"$1 - e^{-1}$", [r"$\frac{1}{2}$", r"$e^{-1}$", r"$1 - e^{-\lambda}$"],
  r"$E(X) = \frac{1}{\lambda}$ et $P\left(X \leq \frac{1}{\lambda}\right) = 1 - e^{-\lambda \times \frac{1}{\lambda}} = 1 - e^{-1} \approx 0{,}63$, quel que soit $\lambda$. « $\frac{1}{2}$ » confond espérance et médiane ; « $e^{-1}$ » est $P(X > E(X))$ ; « $1 - e^{-\lambda}$ » est $P(X \leq 1)$.")
Q("k3-04", 3, "loic", r"$X$ a pour densité $f(x) = 2x$ sur $[0 ; 1]$ (et 0 ailleurs). Que vaut $E(X)$ ?",
  r"$\frac{2}{3}$", [r"$\frac{1}{2}$", "1", r"$\frac{1}{3}$"],
  r"$E(X) = \int_0^1 x \times 2x\,dx = \left[\frac{2x^3}{3}\right]_0^1 = \frac{2}{3}$ : la densité favorise les grandes valeurs. « $\frac{1}{2}$ » est le milieu de l'intervalle (juste pour la loi uniforme) ; « 1 » est $\int_0^1 f$, l'aire totale ; « $\frac{1}{3}$ » $= \int_0^1 x^2\,dx$ oublie le facteur 2.")
Q("k3-05", 3, "loic", r"La durée $X$ d'une session (min) a pour fonction de répartition $F(x) = 1 - e^{-x/50}$ pour $x \geq 0$. Que vaut $P(X > 100)$ ?",
  r"$e^{-2}$", [r"$1 - e^{-2}$", r"$e^{-\frac{1}{2}}$", r"$2e^{-2}$"],
  r"$P(X > 100) = 1 - F(100) = e^{-100/50} = e^{-2} \approx 0{,}135$. « $1 - e^{-2}$ » est $F(100) = P(X \leq 100)$ ; « $e^{-\frac{1}{2}}$ » calcule $\frac{50}{100}$ au lieu de $\frac{100}{50}$ ; « $2e^{-2}$ » ajoute un facteur 2 qui ne vient de nulle part.")

Q("t3-01", 3, "lim", r"On mesure $n = 64$ temps indépendants, d'écart-type $\sigma = 16$ ms et d'espérance inconnue $\mu$. D'après le TCL, $P(|\overline{X}_n - \mu| \leq 4)$ vaut environ :",
  "0,95", ["0,68", "0,20", "0,98"],
  r"$\sigma_{\overline{X}} = \frac{16}{\sqrt{64}} = 2$ ; $4 = 2\sigma_{\overline{X}}$, d'où $P \approx 2\Phi(2) - 1 \approx 0{,}95$. « 0,68 » prend 4 ms pour un seul écart-type de $\overline{X}_n$ ; « 0,20 » $\approx 2\Phi(0{,}25) - 1$ oublie le $\sqrt{n}$ et utilise $\sigma = 16$ ; « 0,98 » $\approx \Phi(2)$ ne regarde qu'un côté.")
Q("t3-02", 3, "lim", r"Monte-Carlo : on tire $n = 10\,000$ points uniformes et indépendants dans $[0 ; 1]^2$ ; la proportion $F_n$ de points dans le quart de disque estime $\frac{\pi}{4}$. Écart-type de l'estimateur $4F_n$ de $\pi$, au millième ?",
  "0,016", ["0,004", "0,00027", "1,642"],
  r"$V(F_n) = \frac{p(1 - p)}{n}$ avec $p = \frac{\pi}{4} \approx 0{,}785$ : $p(1 - p) \approx 0{,}1686$ ; $\sigma(4F_n) = 4\sqrt{\frac{0{,}1686}{10\,000}} \approx 4 \times 0{,}0041 = 0{,}016$. « 0,004 » oublie le facteur 4 ; « 0,00027 » est la variance, pas l'écart-type ; « 1,642 » oublie de diviser par $\sqrt{n} = 100$.")

Q("s3-01", 3, "desc", "Équipe A : 10 tests, durée moyenne 30 s. Équipe B : 40 tests, durée moyenne 20 s. Durée moyenne de l'ensemble des 50 tests ?",
  "22 s", ["25 s", "28 s", "1 100 s"],
  r"Moyenne pondérée par les effectifs : $\frac{10 \times 30 + 40 \times 20}{50} = \frac{1\,100}{50} = 22$ s. « 25 » fait la moyenne des deux moyennes, comme si les équipes avaient le même nombre de tests ; « 28 » inverse les poids ; « 1 100 » est la durée totale, non divisée.")
Q("s3-02", 3, "desc", "Des temps de réponse ont une variance de 400 ms². On les convertit en secondes (division par 1 000), puis on ajoute à chacun 0,1 s de latence fixe. Nouvelle variance ?",
  "0,0004 s²", ["0,4 s²", "0,1004 s²", "0,02 s²"],
  r"$V(aX + b) = a^2 V(X)$ : $\left(\frac{1}{1000}\right)^2 \times 400 = 0{,}0004$ s² ; la constante ajoutée ne change rien. « 0,4 » divise par 1 000 au lieu de $1\,000^2$ ; « 0,1004 » ajoute la latence à la variance ; « 0,02 » est l'écart-type en secondes ($\frac{20}{1000}$).")
Q("s3-03", 3, "desc", "Taux de conversion (conversions / visiteurs) d'un test A/B, par appareil :" + TAB_SIMPSON + "Quelles affirmations sont vraies ?",
  ["A convertit mieux que B sur ordinateur", "A convertit mieux que B sur mobile", "B convertit mieux que A au total"],
  ["A convertit mieux que B au total", "A et B ont le même taux au total"],
  r"Ordinateur : $\frac{81}{87} \approx 93\,\%$ contre $\frac{234}{270} \approx 87\,\%$ ; mobile : $\frac{192}{263} \approx 73\,\%$ contre $\frac{55}{80} \approx 69\,\%$ : A gagne dans chaque segment. Au total : $\frac{273}{350} = 78\,\%$ contre $\frac{289}{350} \approx 83\,\%$ : B gagne. C'est le paradoxe de Simpson : A a surtout des visiteurs mobiles, qui convertissent moins. Il faut comparer à segment égal.")

Q("e3-01", 3, "est", "On veut estimer une proportion à ± 0,02 près avec 95 % de confiance (z = 1,96), sans rien savoir de p, en utilisant p(1 − p) ≤ 1/4. Taille d'échantillon minimale ?",
  "2 401", ["9 604", "49", "1 692"],
  r"$1{,}96\sqrt{\frac{1}{4n}} \leq 0{,}02 \iff n \geq \left(\frac{1{,}96}{2 \times 0{,}02}\right)^2 = 49^2 = 2\,401$. « 9 604 » $= \left(\frac{1{,}96}{0{,}02}\right)^2$ oublie le facteur $\frac{1}{4}$ ; « 49 » oublie d'élever au carré ; « 1 692 » utilise 1,645, le quantile du niveau 90 %.")
Q("e3-02", 3, "est", r"Des identifiants sont tirés uniformément sur $[0 ; \theta]$ ; on observe $n$ tirages indépendants $X_1, \dots, X_n$. Que vaut $E(\max X_i)$ ?",
  r"$\frac{n}{n+1}\theta$", [r"$\theta$", r"$\frac{\theta}{2}$", r"$\frac{n+1}{n}\theta$"],
  r"$P(\max \leq x) = \left(\frac{x}{\theta}\right)^n$, densité $\frac{n x^{n-1}}{\theta^n}$, d'où $E = \frac{n}{n+1}\theta$ : le maximum sous-estime $\theta$ (estimateur biaisé), et $\frac{n+1}{n}\max X_i$ est sans biais. « $\theta$ » oublie ce biais ; « $\frac{\theta}{2}$ » est l'espérance d'un seul tirage ; « $\frac{n+1}{n}\theta$ » applique le facteur de correction à l'envers.")

Q("h3-01", 3, "test", "On hache 300 clés dans 3 cases ; effectifs observés : 90, 100, 110. Statistique du khi-deux d'adéquation à la loi uniforme ?",
  "2", ["20", "200", "0,02"],
  r"Effectifs attendus 100 ; $\chi^2 = \sum \frac{(O - E)^2}{E} = \frac{100 + 0 + 100}{100} = 2$. « 200 » oublie de diviser par les effectifs attendus ; « 20 » additionne les écarts absolus $|O - E|$ ; « 0,02 » divise par $E^2$.")
Q("h3-02", 3, "test", "On hache 300 clés dans 3 cases ; effectifs 90, 100, 110. Le test du khi-deux d'adéquation à la loi uniforme donne la statistique 2, à comparer à la loi du khi-deux à 2 degrés de liberté (seuil à 5 % : 5,99). Quelles conclusions sont justes ?",
  [r"non-rejet de $H_0$ au niveau 5 %", r"non-rejet de $H_0$ au niveau 10 %", "p-valeur ≈ 0,37"],
  [r"rejet de $H_0$ au niveau 5 %", "p-valeur ≈ 0,63"],
  r"$2 < 5{,}99$ : on ne rejette pas l'uniformité. Pour 2 degrés de liberté, $P(\chi^2_2 > x) = e^{-x/2}$, donc $p = e^{-1} \approx 0{,}37$, plus grand que 0,05 et que 0,10. « 0,63 » est $P(\chi^2_2 \leq 2)$, le complémentaire. Ne pas rejeter ne prouve pas que le hachage est uniforme : les données sont seulement compatibles avec $H_0$.")
Q("h3-03", 3, "test", r"Test unilatéral ($H_1$ : $\mu > 100$), écart-type connu $\sigma = 15$, $n = 25$ mesures, moyenne observée $\bar x = 106$. Statistique $z$ ?",
  "2", ["0,4", "10", "0,08"],
  r"$z = \frac{\bar x - \mu_0}{\sigma / \sqrt{n}} = \frac{106 - 100}{15 / 5} = 2$ (au-delà de 1,645 : rejet à 5 %). « 0,4 » $= \frac{6}{15}$ oublie le $\sqrt{n}$ ; « 10 » $= \frac{6}{15/25}$ divise par $n$ au lieu de $\sqrt{n}$ ; « 0,08 » $= \frac{6}{15 \times 5}$ multiplie par $\sqrt{n}$ au lieu de diviser.")

# ---------------------------------------------------------------------------
# Fiches méthode (onglet Résumé)
# ---------------------------------------------------------------------------
SECTIONS = [
    ("r-den", "1. Dénombrement", "1. Dénombrement et probabilités discrètes", r"""
- **Équiprobabilité** : $P(A) = \frac{|A|}{|\Omega|}$. Toujours se demander si les issues comptées sont vraiment équiprobables.
- **Compter** : on choisit $k$ objets parmi $n$.

| Ordre ? | Répétition ? | Nombre | Exemple informatique |
|---|---|---|---|
| oui | oui | $n^k$ | mots de passe de $k$ caractères |
| oui | non | $\frac{n!}{(n-k)!}$ | $k$ premières places d'une file |
| non | non | $\binom{n}{k} = \frac{n!}{k!\,(n-k)!}$ | sous-ensembles de $k$ serveurs |
| toutes les places | non | $n!$ | ordres d'exécution de $n$ tâches |

- **Mots avec lettres répétées** : $\frac{n!}{n_1!\,n_2!\cdots}$ (« ARBRE » : $\frac{5!}{2!} = 60$).
- **« Au moins un »** : passer par le contraire, $P(\text{au moins un}) = 1 - P(\text{aucun})$.
- **Hachage** ($n$ clés, $m$ cases, uniforme) : $P(\text{aucune collision}) = \frac{m(m-1)\cdots(m-n+1)}{m^n}$ ; nombre moyen de paires en collision $\binom{n}{2}\frac{1}{m}$. Les collisions apparaissent vers $n \approx \sqrt{m}$ (paradoxe des anniversaires : 23 clés, 365 cases, plus d'une chance sur deux).
"""),
    ("r-cond", "2. Bayes", "2. Conditionnement, indépendance, Bayes", r"""
- $P(A \mid B) = \frac{P(A \cap B)}{P(B)}$, d'où $P(A \cap B) = P(B)\,P(A \mid B)$ (on multiplie le long d'une branche d'arbre).
- **Probabilités totales** : si $B_1, \dots, B_k$ partitionnent $\Omega$, $P(A) = \sum_i P(B_i)\,P(A \mid B_i)$.
- **Bayes** : $P(B_i \mid A) = \frac{P(B_i)\,P(A \mid B_i)}{P(A)}$. Ne jamais confondre $P(A \mid B)$ et $P(B \mid A)$.
- **Cas rare** (spam, intrusion, panne) : même un bon détecteur donne beaucoup de fausses alertes si l'événement est rare. Toujours partir de la proportion de départ $P(B)$.
- **Indépendance** : $P(A \cap B) = P(A)\,P(B)$. **Incompatibles** : $P(A \cap B) = 0$. Deux notions différentes : incompatibles et de probabilités non nulles ⇒ **pas** indépendants.
- **Fiabilité** (composants indépendants de fiabilités $r_i$) :

| Montage | Marche si | Fiabilité |
|---|---|---|
| série | tous marchent | $r_1 r_2 \cdots r_k$ |
| parallèle | au moins un marche | $1 - (1 - r_1)(1 - r_2)\cdots$ |
| $k$ sur $n$ | au moins $k$ marchent | somme de probabilités binomiales |
"""),
    ("r-va", "3. Espérance, variance", "3. Variables aléatoires, espérance, variance", r"""
- **Espérance** : $E(X) = \sum x_i\,p_i$ (discret) ou $\int x f(x)\,dx$ (densité). **Linéarité** : $E(aX + bY + c) = aE(X) + bE(Y) + c$, **même sans indépendance**.
- **Indicatrices** : un nombre d'événements est une somme d'indicatrices ; $E(\mathbf{1}_A) = P(A)$. Exemples : échecs parmi 100 requêtes, collisions, points fixes d'une permutation.
- **Variance** : $V(X) = E\big((X - E(X))^2\big) = E(X^2) - E(X)^2 \geq 0$ ; écart-type $\sigma = \sqrt{V}$ (même unité que $X$).
- $V(aX + b) = a^2 V(X)$ : la constante disparaît, le facteur sort au carré.
- $V(X + Y) = V(X) + V(Y) + 2\,\mathrm{Cov}(X, Y)$ et $V(X - Y) = V(X) + V(Y) - 2\,\mathrm{Cov}(X, Y)$.
- $\mathrm{Cov}(X, Y) = E(XY) - E(X)E(Y)$. Indépendantes ⇒ covariance nulle ; la réciproque est **fausse** ($X$ uniforme sur $\{-1 ; 0 ; 1\}$, $Y = X^2$).
- **Piège** : $E\left(\frac{1}{X}\right) \neq \frac{1}{E(X)}$ et $E(X^2) \neq E(X)^2$ en général.
"""),
    ("r-loid", "4. Lois discrètes", "4. Lois discrètes usuelles", r"""
| Loi | Situation (exemple) | $P(X = k)$ | $E$ | $V$ |
|---|---|---|---|---|
| Bernoulli $\mathcal{B}(p)$ | une requête échoue ou non | $p$ ou $1 - p$ | $p$ | $p(1 - p)$ |
| Binomiale $\mathcal{B}(n ; p)$ | pertes parmi $n$ paquets indépendants | $\binom{n}{k}p^k(1 - p)^{n-k}$ | $np$ | $np(1 - p)$ |
| Géométrique $\mathcal{G}(p)$ | rang du premier succès (tentatives) | $(1 - p)^{k-1}p$, $k \geq 1$ | $\frac{1}{p}$ | $\frac{1 - p}{p^2}$ |
| Poisson $\mathcal{P}(\lambda)$ | requêtes par seconde | $e^{-\lambda}\frac{\lambda^k}{k!}$ | $\lambda$ | $\lambda$ |
| Uniforme sur $\{1, \dots, n\}$ | valeur de hachage | $\frac{1}{n}$ | $\frac{n+1}{2}$ | $\frac{n^2 - 1}{12}$ |

- **Géométrique** : $P(X > k) = (1 - p)^k$ ; **sans mémoire** : après $k$ échecs, l'attente restante a la même loi.
- **Poisson** : somme de Poisson indépendantes = Poisson (paramètres additionnés) ; tri aléatoire d'un flux $\mathcal{P}(\lambda)$ avec probabilité $q$ → $\mathcal{P}(\lambda q)$.
- **Approximation** : $\mathcal{B}(n ; p) \approx \mathcal{P}(np)$ quand $n$ est grand et $p$ petit.
"""),
    ("r-loic", "5. Lois continues", "5. Lois continues, loi normale", r"""
- **Densité** $f \geq 0$, $\int f = 1$ ; $P(a \leq X \leq b) = \int_a^b f$ ; $P(X = a) = 0$. **Répartition** $F(x) = P(X \leq x)$, $P(a < X \leq b) = F(b) - F(a)$.
- **Uniforme** sur $[a ; b]$ : densité $\frac{1}{b - a}$, $E = \frac{a + b}{2}$, $V = \frac{(b - a)^2}{12}$.
- **Exponentielle** $\mathcal{E}(\lambda)$ (durée avant panne, entre deux requêtes) : $P(X > t) = e^{-\lambda t}$, $E = \frac{1}{\lambda}$, $V = \frac{1}{\lambda^2}$, médiane $\frac{\ln 2}{\lambda}$. **Sans mémoire** : $P(X > s + t \mid X > s) = P(X > t)$. Minimum de deux exponentielles indépendantes : exponentielle de paramètre $\lambda_1 + \lambda_2$.
- **Normale** $\mathcal{N}(\mu ; \sigma^2)$ (le 2e paramètre est la **variance**) : $Z = \frac{X - \mu}{\sigma} \sim \mathcal{N}(0 ; 1)$, $P(X \leq x) = \Phi\left(\frac{x - \mu}{\sigma}\right)$, $\Phi(-z) = 1 - \Phi(z)$.

| $z$ | 1 | 1,645 | 1,96 | 2 | 2,326 | 2,576 |
|---|---|---|---|---|---|---|
| $\Phi(z)$ | 0,841 | 0,95 | 0,975 | 0,977 | 0,99 | 0,995 |

- Repères : $\pm 1\sigma$ ≈ 68 %, $\pm 2\sigma$ ≈ 95 %, $\pm 3\sigma$ ≈ 99,7 %.
"""),
    ("r-lim", "6. LGN et TCL", "6. Sommes, loi des grands nombres, TCL", r"""
- $S_n = X_1 + \dots + X_n$ (indépendantes, même loi, espérance $\mu$, variance $\sigma^2$) : $E(S_n) = n\mu$, $V(S_n) = n\sigma^2$, $\sigma(S_n) = \sigma\sqrt{n}$. Ce sont les **variances** qui s'ajoutent, pas les écarts-types.
- **Moyenne** $\overline{X}_n = \frac{S_n}{n}$ : $E = \mu$, $V = \frac{\sigma^2}{n}$, écart-type $\frac{\sigma}{\sqrt{n}}$.
- **Markov** : $P(X \geq a) \leq \frac{E(X)}{a}$ ($X \geq 0$). **Bienaymé-Tchebychev** : $P(|X - E(X)| \geq a) \leq \frac{V(X)}{a^2}$.
- **Loi des grands nombres** : $\overline{X}_n \to \mu$ (en probabilité). C'est ce qui justifie la simulation de Monte-Carlo et l'estimation par une fréquence.
- **TCL** : pour $n$ grand, $\frac{\overline{X}_n - \mu}{\sigma / \sqrt{n}}$ suit approximativement $\mathcal{N}(0 ; 1)$, quelle que soit la loi des $X_i$ (variance finie). Usage : $P(S_n \leq s) \approx \Phi\left(\frac{s - n\mu}{\sigma\sqrt{n}}\right)$.
- Précision : diviser l'erreur par 2 demande **4 fois** plus de données (facteur $\sqrt{n}$).
"""),
    ("r-desc", "7. Statistique descriptive", "7. Statistique descriptive, corrélation, régression", r"""
- **Moyenne** $\bar x$ ; **médiane** (série rangée) ; **quartiles**, **déciles** : la valeur $q$ telle qu'au moins la proportion voulue des valeurs est $\leq q$ (latence « p90 » = 9e décile).
- **Robustesse** : médiane et quantiles ne dépendent que des rangs ; une valeur aberrante déplace la moyenne, l'étendue et l'écart-type. Pour des temps de réponse, suivre la médiane et p90/p99.
- **Moyenne de groupes** : pondérer par les effectifs, $\bar x = \frac{\sum n_g \bar x_g}{\sum n_g}$.
- **Variance** : $\frac{1}{n}\sum (x_i - \bar x)^2$ (description) ; $s^2 = \frac{1}{n-1}\sum (x_i - \bar x)^2$ (estimation). Changement d'unité $y = ax + b$ : $V(y) = a^2 V(x)$.
- **Covariance** $\mathrm{cov}(x, y) = \frac{1}{n}\sum (x_i - \bar x)(y_i - \bar y)$ ; **corrélation** $r = \frac{\mathrm{cov}(x, y)}{\sigma_x \sigma_y} \in [-1 ; 1]$ ; $|r| = 1$ ⇔ points alignés. $r$ mesure le lien **linéaire**, pas la causalité.
- **Droite des moindres carrés** $y = ax + b$ : $a = \frac{\mathrm{cov}(x, y)}{V(x)}$, et elle passe par $(\bar x ; \bar y)$, donc $b = \bar y - a\bar x$.
- **Paradoxe de Simpson** : une version peut gagner dans chaque segment et perdre au total si les segments n'ont pas la même taille. Comparer à segment égal.
"""),
    ("r-est", "8. Estimation", "8. Estimation et intervalles de confiance", r"""
- **Estimateur** $T$ de $\theta$ : sans biais si $E(T) = \theta$. $\overline{X}_n$ est sans biais pour $\mu$, la fréquence $\hat p$ pour $p$, $s^2$ (division par $n - 1$) pour $\sigma^2$. Diviser par $n$ donne $E = \frac{n-1}{n}\sigma^2$ (biais).
- **Intervalle de confiance à 95 %** (forme générale : estimation $\pm$ quantile $\times$ écart-type de l'estimateur) :

| Cas | Intervalle |
|---|---|
| moyenne, $\sigma$ connu (ou $n$ grand) | $\bar x \pm 1{,}96\,\frac{\sigma}{\sqrt{n}}$ |
| moyenne, $\sigma$ inconnu, données gaussiennes | $\bar x \pm t_{n-1}\,\frac{s}{\sqrt{n}}$ (Student, $n - 1$ ddl) |
| proportion ($n$ grand) | $\hat p \pm 1{,}96\sqrt{\frac{\hat p(1 - \hat p)}{n}}$ |

- Niveau 90 % : 1,645 ; 99 % : 2,576. Student à 15 ddl : 2,131 (plus que 1,96 : on paie l'estimation de $\sigma$).
- **Taille d'échantillon** pour une marge $e$ sur une proportion, sans a priori : $n \geq \left(\frac{1{,}96}{2e}\right)^2$ (car $p(1 - p) \leq \frac{1}{4}$).
- **Sens** : la méthode capture le vrai paramètre dans 95 % des échantillons ; ce n'est pas « $\theta$ a 95 % de chances d'être dans cet intervalle-ci ».
"""),
    ("r-test", "9. Tests", "9. Tests d'hypothèses, khi-deux", r"""
- **Démarche** : $H_0$ (rien ne change) contre $H_1$ ; une statistique de loi connue sous $H_0$ ; un niveau $\alpha$ ; une décision.
- **Risques** : 1re espèce $\alpha = P(\text{rejeter } H_0 \mid H_0 \text{ vraie})$ ; 2e espèce $\beta = P(\text{ne pas rejeter} \mid H_1 \text{ vraie})$ ; **puissance** $1 - \beta$.
- **p-valeur** : probabilité, sous $H_0$, d'un résultat au moins aussi extrême que celui observé. On rejette au niveau $\alpha$ si $p \leq \alpha$. Ce **n'est pas** $P(H_0 \text{ vraie})$.
- **Seuils** $\mathcal{N}(0 ; 1)$ à 5 % : bilatéral $|z| > 1{,}96$ ; unilatéral $z > 1{,}645$. À 1 % : 2,576 et 2,326. p-valeur bilatérale $= 2\,(1 - \Phi(|z|))$.
- **Test sur une moyenne** : $z = \frac{\bar x - \mu_0}{\sigma / \sqrt{n}}$.
- **Test A/B** (deux proportions) : $z = \frac{\hat p_B - \hat p_A}{\sqrt{\hat p(1 - \hat p)\left(\frac{1}{n_A} + \frac{1}{n_B}\right)}}$, $\hat p$ = proportion commune.
- **Khi-deux** $\chi^2 = \sum \frac{(O - E)^2}{E}$ : adéquation à $k$ classes → $k - 1$ ddl ; indépendance sur un tableau $\ell \times c$ → $(\ell - 1)(c - 1)$ ddl. Effectifs attendus $\geq 5$. Seuils à 5 % : 3,84 (1 ddl), 5,99 (2 ddl).
- **Ne pas rejeter** $H_0$ ne prouve pas $H_0$ : les données sont seulement compatibles avec elle.
"""),
    ("r-pieges", "À retenir", "À retenir : pièges et périmètre", r"""
| Piège classique | Bonne règle |
|---|---|
| $P(A \mid B) = P(B \mid A)$ | Bayes : $P(A \mid B) = P(B \mid A)\frac{P(A)}{P(B)}$ |
| incompatibles = indépendants | incompatibles : $P(A \cap B) = 0$ ; indépendants : $P(A)P(B)$ |
| $V(X - Y) = V(X) - V(Y)$ | $V(X) + V(Y)$ si indépendantes |
| $\sigma(S_n) = n\sigma$ | $\sigma\sqrt{n}$ : les variances s'ajoutent |
| $\mathcal{N}(10 ; 9)$ : $\sigma = 9$ | $\sigma = \sqrt{9} = 3$ |
| IC : $\bar x \pm 1{,}96\,\sigma$ | $\bar x \pm 1{,}96\,\frac{\sigma}{\sqrt{n}}$ |
| p-valeur = $P(H_0 \text{ vraie})$ | probabilité d'un résultat aussi extrême, sous $H_0$ |
| covariance nulle ⇒ indépendance | faux ($Y = X^2$) |
| $E\left(\frac{1}{X}\right) = \frac{1}{E(X)}$ | faux en général (Jensen) |

**Réflexes de QCM** : vérifier qu'une probabilité est entre 0 et 1 et qu'une variance est positive ; chercher « au moins un » par le contraire ; écrire la formule avant de remplacer ; contrôler l'unité (ms, ms², s).

**Périmètre de ce pack** (pas de programme national dans le supérieur) : thèmes communs aux maquettes publiques de licence informatique et MIAGE de l'université Grenoble Alpes [S14], de Paris Nanterre [S15], de Paris Dauphine-PSL [S16] et de l'université de Lorraine [S17], relevées le 21/12/2026. Ces maquettes donnent des noms d'UE ; le découpage en chapitres, les questions et les exemples sont écrits par nous. Le contenu de ton propre cours peut différer : **vérifie toujours avec ton cours** (notations, définition des quartiles, loi géométrique sur $\{0, 1, \dots\}$ ou $\{1, 2, \dots\}$).
"""),
]


def construire() -> dict:
    sections = [{"id": i, "nav": n, "titre": t, "format": "markdown", "contenu": c.strip()} for i, n, t, c in SECTIONS]
    return {
        "format": "partiel-pret/pack@1",
        "titre": "Probas-stats pour l'info : 120 questions pour les partiels",
        "sous_titre": "Probabilités et statistique de L2-L3 informatique et MIAGE, avec des exemples d'informatique "
                      "(hachage, temps d'exécution, files, tests A/B, fiabilité) : 10 fiches méthode et 120 questions "
                      "corrigées, chaque erreur expliquée.",
        "matiere": "Probabilités et statistiques",
        "niveau_etudes": "L2-L3 informatique, MIAGE, MIASHS",
        "niveau_scolaire": "L2",
        "etiquette": "L2-L3 info · Probas-stats",
        "type_source": "programme",
        "resume": {"sections": sections},
        "niveaux": ["Je reconnais", "Je comprends", "J'applique", "Je calcule sans piège"],
        "questions": QUESTIONS,
        "meta": {
            "client": "",
            "date": "2026-12-22",
            "version": "1",
            "document_source": "maquettes publiques de licence informatique et MIAGE (UGA [S14], Paris Nanterre [S15], "
                               "Dauphine-PSL [S16], Lorraine [S17]) : périmètre seulement, contenu original",
            "licence": "Usage personnel. Reproduction et revente interdites.",
        },
    }


if __name__ == "__main__":
    pack = construire()
    ids = [q["id"] for q in QUESTIONS]
    assert len(ids) == len(set(ids)), "identifiants en double"
    (ICI / "pack.json").write_text(json.dumps(pack, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    from collections import Counter
    print(f"pack.json : {len(QUESTIONS)} questions, par niveau {dict(sorted(Counter(q['niveau'] for q in QUESTIONS).items()))}, "
          f"trèfles {sum(q['multi'] for q in QUESTIONS)}")
