#!/data/data/com.termux/files/usr/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
if ! command -v python >/dev/null 2>&1; then
  echo "Falta Python. Instálalo con: pkg install python"
  exit 1
fi
if ! command -v llama-server >/dev/null 2>&1; then
  echo "Falta llama-server. Instálalo con: pkg install llama-cpp"
  exit 1
fi
if [ ! -f "${ISAAC_MODEL:-$HOME/Isaac/models/modelo-local.gguf}" ]; then
  echo "No hallé el modelo en $HOME/Isaac/models/modelo-local.gguf"
  echo "Si está en otra ruta, inicia así: ISAAC_MODEL=/ruta/modelo.gguf python app.py"
  exit 1
fi
exec python app.py
