# ISAAC DEV — prototipo para Termux

Asistente local de programación con opciones para conversar, crear apps sencillas y generar juegos para navegador. Prototipo inspirado en una interfaz de consola de programación.

## Requisitos

- Termux de 64 bits (aarch64)
- Python y `llama-server` (`pkg install python llama-cpp`)
- El modelo GGUF local en `~/Isaac/models/modelo-local.gguf` por defecto

## Inicio

Descomprime el proyecto en una carpeta aparte. Si el bot ISAAC ya está usando el modelo, detenlo primero para evitar cargar el modelo dos veces. Luego entra a la carpeta y ejecuta:

```sh
pkg install -y python llama-cpp
bash iniciar.sh
```

Si el modelo está en otra ruta:

```sh
ISAAC_MODEL=/ruta/completa/modelo.gguf python app.py
```

## Menú

1. Asistente de programación
2. Crear una app sencilla
3. Crear un juego para navegador
4. Explicar o corregir código
5. Estado del modelo local
0. Salir

Los proyectos se guardan en `proyectos/` y se empaquetan en ZIP. El programa no ejecuta código generado; revísalo antes de usarlo. El modelo local Qwen 0.5B es pequeño, así que pide tareas acotadas y espera posibles errores.

La marca ISAAC DEV es provisional. No se incluyeron credenciales ni archivos del bot de Telegram.
