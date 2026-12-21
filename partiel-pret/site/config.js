/*
 * CONFIGURATION UNIQUE DU SITE — c'est le SEUL fichier à modifier pour les prix et les liens.
 * Après modification : enregistre, puis republie le site (voir MISE-EN-LIGNE.md).
 *
 * - prix : en euros, nombre entier ou décimal (ex. 14.5). Affichage automatique « 14,50 € ».
 * - lien : le lien de paiement créé chez Stripe (ou autre). Tant qu'il commence par « LIEN_ »,
 *   le bouton est désactivé et un message « à configurer » s'affiche sur la page.
 * - formulaire : le lien public de ton formulaire Tally (ou Google Forms).
 */
window.PARTIEL_PRET = {
  nomDuSite: "Partiel Prêt",
  contact: "CONTACT_EMAIL@exemple.fr",
  prixDeLancement: true, // true = affiche la mention « prix de lancement » sous chaque prix

  offres: {
    un: {
      nom: "1 cours",
      prix: 15,
      lien: "LIEN_PAIEMENT_1_COURS"
    },
    trois: {
      nom: "3 cours",
      prix: 39,
      lien: "LIEN_PAIEMENT_3_COURS"
    },
    pack: {
      nom: "Semestre — 6 cours",
      prix: 69,
      lien: "LIEN_PAIEMENT_SEMESTRE_6_COURS"
    }
  },

  formulaire: "LIEN_FORMULAIRE_DEPOT",

  /*
   * Packs par niveau (contenu original, aligné sur les programmes).
   * disponible: false  -> le bouton devient « Être prévenu de la sortie » et mène à listeAttente.
   * disponible: true   -> le bouton « Acheter » mène au lien de paiement du pack.
   */
  packs: {
    brevet: { nom: "Brevet — maths 3e",              prix: 7, disponible: false, lien: "LIEN_PAIEMENT_PACK_BREVET" },
    spe1:   { nom: "Spécialité maths — 1re",         prix: 9, disponible: false, lien: "LIEN_PAIEMENT_PACK_SPE_1RE" },
    speT:   { nom: "Spécialité maths — Terminale",   prix: 9, disponible: false, lien: "LIEN_PAIEMENT_PACK_SPE_TLE" },
    l1:     { nom: "Maths L1 — analyse et algèbre",  prix: 9, disponible: false, lien: "LIEN_PAIEMENT_PACK_L1" }
  },
  listeAttente: "LIEN_FORMULAIRE_LISTE_ATTENTE"
};
