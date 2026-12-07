# ISAAC DEV — prototipo para Termux

Asistente local de programación para Termux. Los archivos del programa y el modelo quedan guardados en el teléfono.

## Primera instalación

Descomprime Project-VIP en `$HOME/Project-VIP`. Si tu bot ISAAC está usando el modelo, detenlo primero para evitar abrir dos copias a la vez. Instala los paquetes una sola vez y configura el comando: 

```sh
pkg install -y python llama-cpp
cd "$HOME/Project-VIP"
bash instalar.sh
```

Después, para abrir el asistente cuando quieras, escribe exactamente:

```sh
VIP
```

El comando `VIP` inicia los archivos guardados localmente y reutiliza el modelo de `~/Isaac/models/modelo-local.gguf`. No vuelve a descargar el modelo ni reinstala paquetes cada vez. Para usarlo, Termux debe seguir instalado y no debes borrar las carpetas del proyecto o del modelo.

El menú ofrece chat de programación, crear una app sencilla, crear un juego para navegador, explicar/corregir código y revisar el estado del modelo. Los proyectos se guardan en `proyectos/` y se comprimen en ZIP. El programa no ejecuta automáticamente el código generado.

El modelo local Qwen 0.5B es pequeño; pide tareas acotadas y revisa los resultados. La marca ISAAC DEV es provisional. No se incluyen credenciales ni datos del bot de Telegram.
