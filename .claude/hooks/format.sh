#!/bin/bash
# Formatea automáticamente cada fichero que Claude edita o crea.
# Claude Code le pasa por stdin un JSON con los datos de la edición;
# de ahí sacamos la ruta del fichero con jq.
file=$(jq -r '.tool_input.file_path // empty')
[ -z "$file" ] && exit 0

case "$file" in
  *.py)
    # Python: ruff corrige errores sencillos y formatea
    uvx ruff check --fix --quiet "$file" >/dev/null 2>&1
    uvx ruff format --quiet "$file" >/dev/null 2>&1
    ;;
  *.ts|*.tsx|*.js|*.jsx|*.css|*.json)
    # Frontend: prettier, solo si está instalado en el proyecto
    (cd "$CLAUDE_PROJECT_DIR/frontend" && npx --no-install prettier --write "$file" >/dev/null 2>&1)
    ;;
esac
# Nunca bloqueamos a Claude por un fallo de formato
exit 0
