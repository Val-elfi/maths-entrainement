#!/usr/bin/env bash
# Prépare le dossier « a-publier » : uniquement les fichiers du site, sans les notes ni les captures.
# Usage : bash preparer-publication.sh   (depuis n'importe où)
set -euo pipefail
ICI="$(cd "$(dirname "$0")" && pwd)"
SORTIE="$ICI/a-publier"
mkdir -p "$SORTIE"
for f in index.html demo.html merci.html cgv.html mentions-legales.html confidentialite.html \
         style.css config.js app.js _headers; do
  if [ -f "$ICI/$f" ]; then cp "$ICI/$f" "$SORTIE/"; else echo "Absent (ignoré) : $f"; fi
done
if grep -qE '"LIEN_(PAIEMENT_1_|PAIEMENT_3_|PAIEMENT_SEMESTRE|FORMULAIRE)' "$SORTIE/config.js"; then
  echo "ATTENTION : config.js contient encore des liens LIEN_... à remplacer."
fi
if grep -q 'À COMPLÉTER' "$SORTIE"/*.html; then
  echo "ATTENTION : il reste des [À COMPLÉTER] dans les pages :"
  grep -l 'À COMPLÉTER' "$SORTIE"/*.html
fi
echo "Prêt : glisse le dossier $SORTIE dans Cloudflare Pages."
