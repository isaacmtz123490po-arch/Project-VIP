#!/data/data/com.termux/files/usr/bin/bash
set -euo pipefail

PROJECT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
if [ -z "${PREFIX:-}" ] || [[ "$PREFIX" != *com.termux* ]]; then
  echo "Ejecuta este instalador dentro de Termux." >&2
  exit 1
fi
if ! command -v python >/dev/null 2>&1; then
  echo "Falta Python. Instálalo una sola vez con: pkg install python"
  exit 1
fi
if ! command -v llama-server >/dev/null 2>&1; then
  echo "Falta el motor local. Instálalo una sola vez con: pkg install llama-cpp"
  exit 1
fi
MODEL="${ISAAC_MODEL:-$HOME/Isaac/models/modelo-local.gguf}"
if [ ! -f "$MODEL" ]; then
  echo "No encuentro el modelo local: $MODEL" >&2
  echo "Pon tu GGUF ahí o instala ISAAC_MODEL con su ruta completa." >&2
  exit 1
fi

mkdir -p "$PREFIX/bin"
cat > "$PREFIX/bin/VIP" <<EOF
#!/data/data/com.termux/files/usr/bin/bash
set -euo pipefail
export ISAAC_MODEL="${ISAAC_MODEL:-$HOME/Isaac/models/modelo-local.gguf}"
exec bash "$PROJECT_DIR/iniciar.sh" "\$@"
EOF
chmod 700 "$PREFIX/bin/VIP"
echo "Listo. Para abrir ISAAC DEV cuando quieras, escribe: VIP"
echo "El programa y el modelo quedan guardados en el teléfono; no se vuelven a descargar al abrirlo."
