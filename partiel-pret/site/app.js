/* Partiel Prêt — petit script commun : thème clair/sombre, prix et liens tirés de config.js. */
(function () {
  "use strict";
  var racine = document.documentElement;
  var CLE = "pp-theme";

  /* ---------- Thème ---------- */
  function themeSysteme() {
    return window.matchMedia && window.matchMedia("(prefers-color-scheme: dark)").matches ? "sombre" : "clair";
  }
  function appliquerTheme(choix) {
    if (choix === "clair" || choix === "sombre") racine.setAttribute("data-theme", choix);
    else racine.removeAttribute("data-theme");
    var actif = choix || themeSysteme();
    racine.setAttribute("data-theme-actif", actif);
    var bouton = document.querySelector("[data-bouton-theme]");
    if (bouton) {
      bouton.setAttribute("aria-label", actif === "sombre" ? "Passer en thème clair" : "Passer en thème sombre");
      bouton.setAttribute("aria-pressed", actif === "sombre" ? "true" : "false");
    }
  }
  var memorise = null;
  try { memorise = localStorage.getItem(CLE); } catch (e) { /* stockage indisponible : on suit le système */ }
  appliquerTheme(memorise);

  document.addEventListener("DOMContentLoaded", function () {
    appliquerTheme(memorise);
    var bouton = document.querySelector("[data-bouton-theme]");
    if (bouton) {
      bouton.addEventListener("click", function () {
        var suivant = racine.getAttribute("data-theme-actif") === "sombre" ? "clair" : "sombre";
        memorise = suivant;
        try { localStorage.setItem(CLE, suivant); } catch (e) { /* rien */ }
        appliquerTheme(suivant);
      });
    }
    if (window.matchMedia) {
      window.matchMedia("(prefers-color-scheme: dark)").addEventListener("change", function () {
        if (!memorise) appliquerTheme(null);
      });
    }

    /* ---------- Prix et liens ---------- */
    var C = window.PARTIEL_PRET;
    if (!C) return;
    var nonConfigure = [];
    function estPlaceholder(lien) { return !lien || /^LIEN_/.test(lien); }
    function euros(n) {
      var entier = Math.round(n * 100) % 100 === 0;
      return n.toLocaleString("fr-FR", { minimumFractionDigits: entier ? 0 : 2, maximumFractionDigits: 2 }) + "\u00a0€";
    }

    document.querySelectorAll("[data-prix]").forEach(function (el) {
      var o = C.offres[el.getAttribute("data-prix")];
      if (o) el.textContent = euros(o.prix);
    });
    document.querySelectorAll("[data-prix-unitaire]").forEach(function (el) {
      var cle = el.getAttribute("data-prix-unitaire");
      var o = C.offres[cle];
      var n = parseInt(el.getAttribute("data-nb"), 10);
      if (o && n > 0) el.textContent = euros(o.prix / n);
    });
    document.querySelectorAll("[data-nom-offre]").forEach(function (el) {
      var o = C.offres[el.getAttribute("data-nom-offre")];
      if (o) el.textContent = o.nom;
    });
    document.querySelectorAll("[data-lancement]").forEach(function (el) {
      el.hidden = !C.prixDeLancement;
    });
    document.querySelectorAll("[data-contact]").forEach(function (el) {
      el.textContent = C.contact;
      if (el.tagName === "A") el.href = "mailto:" + C.contact;
    });

    function brancher(el, lien, libelle) {
      if (estPlaceholder(lien)) {
        nonConfigure.push(libelle);
        el.setAttribute("aria-disabled", "true");
        el.removeAttribute("href");
        el.setAttribute("role", "link");
        el.setAttribute("title", "Lien pas encore configuré (config.js)");
      } else {
        el.href = lien;
        el.removeAttribute("aria-disabled");
      }
    }
    document.querySelectorAll("[data-payer]").forEach(function (el) {
      var cle = el.getAttribute("data-payer");
      var o = C.offres[cle];
      if (o) brancher(el, o.lien, "paiement «\u00a0" + o.nom + "\u00a0»");
    });
    document.querySelectorAll("[data-formulaire]").forEach(function (el) {
      brancher(el, C.formulaire, "formulaire de dépôt");
    });

    /* Packs par niveau */
    var packs = C.packs || {};
    document.querySelectorAll("[data-prix-pack]").forEach(function (el) {
      var k = packs[el.getAttribute("data-prix-pack")];
      if (k) el.textContent = euros(k.prix);
    });
    document.querySelectorAll("[data-statut-pack]").forEach(function (el) {
      var k = packs[el.getAttribute("data-statut-pack")];
      if (!k) return;
      el.textContent = k.disponible ? "Disponible" : "En préparation";
      el.classList.toggle("rouge", !!k.disponible);
    });
    document.querySelectorAll("[data-acheter-pack]").forEach(function (el) {
      var k = packs[el.getAttribute("data-acheter-pack")];
      if (!k) return;
      if (k.disponible) {
        el.textContent = "Acheter ce pack";
        el.classList.remove("secondaire");
        brancher(el, k.lien, "paiement pack «\u00a0" + k.nom + "\u00a0»");
      } else {
        el.textContent = "Être prévenu de la sortie";
        brancher(el, C.listeAttente, "liste d'attente des packs");
      }
    });

    /* Le bouton de dépôt ne s'active qu'une fois les cases cochées (si le lien est configuré). */
    var cases = document.querySelectorAll("[data-consentement]");
    var depot = document.querySelectorAll("[data-formulaire]");
    function majDepot() {
      var toutCoche = Array.prototype.every.call(cases, function (c) { return c.checked; });
      depot.forEach(function (el) {
        if (estPlaceholder(C.formulaire)) return;
        if (toutCoche) { el.href = C.formulaire; el.removeAttribute("aria-disabled"); el.removeAttribute("title"); }
        else {
          el.removeAttribute("href"); el.setAttribute("aria-disabled", "true"); el.setAttribute("role", "link");
          el.setAttribute("title", "Coche d'abord les deux cases");
        }
      });
      var aide = document.querySelector("[data-aide-depot]");
      if (aide) aide.hidden = toutCoche;
    }
    if (cases.length) {
      cases.forEach(function (c) { c.addEventListener("change", majDepot); });
      majDepot();
    }

    var alerte = document.querySelector("[data-alerte-config]");
    if (alerte && nonConfigure.length) {
      var uniques = nonConfigure.filter(function (v, i, t) { return t.indexOf(v) === i; });
      alerte.textContent = "Mode aperçu : liens pas encore configurés (" + uniques.join(", ") +
        "). Renseigne-les dans config.js avant la mise en ligne.";
      alerte.classList.add("visible");
    }
  });
})();
