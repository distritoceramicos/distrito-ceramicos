#!/usr/bin/env bash
# Publica la nota de cambios como "issue" en GitHub. GitHub manda un mail al dueño (se lo menciona).
# Uso: scraper/publicar_nota.sh archivo.md "Título"
set -euo pipefail
archivo="$1"; titulo="$2"
[ -s "$archivo" ] || { echo "Sin nota: no se manda mail."; exit 0; }
cuerpo=$(head -c 60000 "$archivo")
[ "$(wc -c < "$archivo")" -gt 60000 ] && cuerpo="$cuerpo"$'\n\n…(la lista sigue; es muy larga para un solo mail)'
printf '%s\n\n---\nAviso automático para @%s\n' "$cuerpo" "${GITHUB_REPOSITORY_OWNER}" > /tmp/nota_final.md
gh issue create --repo "$GITHUB_REPOSITORY" --title "$titulo" --body-file /tmp/nota_final.md
