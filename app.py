#!/usr/bin/env python3
"""ISAAC DEV — terminal programming assistant prototype for Termux.
Uses a local llama-server; generated code is saved, never executed.
"""
from __future__ import annotations
import json
import os
import re
import shutil
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.request
import zipfile
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parent
BRAND = os.environ.get("ISAAC_BRAND", "ISAAC DEV")
MODEL = Path(os.environ.get("ISAAC_MODEL", str(Path.home() / "Isaac/models/modelo-local.gguf"))).expanduser()
SERVER = os.environ.get("LLAMA_SERVER", "llama-server")
PORT = int(os.environ.get("ISAAC_PORT", "8090"))
OUTPUT = ROOT / "proyectos"
MAX_FILES, MAX_FILE, MAX_TOTAL = 8, 700_000, 1_800_000
SERVER_PROC = None

RED = "\033[91m"
GREEN = "\033[92m"
CYAN = "\033[96m"
YELLOW = "\033[93m"
DIM = "\033[2m"
RESET = "\033[0m"

SYSTEM = (
    "Eres un asistente de programación que responde en español claro y directo. "
    "Ayuda a explicar, escribir y corregir código. No afirmes que ejecutaste nada. "
    "No pidas ni reveles tokens o contraseñas. El usuario controla su teléfono: nunca ejecutes comandos. "
    "Si el usuario solicita un proyecto, devuelve archivos completos con el formato "
    '<file name="ruta/archivo.ext">contenido</file>, máximo 8 archivos, rutas relativas; '
    "sin markdown alrededor de las etiquetas. Para juegos o interfaces prefiere HTML/CSS/JS local."
)


def say(text=""):
    print(text, flush=True)


def clear():
    print("\033[2J\033[H", end="")


def header():
    clear()
    print(RED + r"""
██╗███████╗ █████╗  █████╗  ██████╗
██║██╔════╝██╔══██╗██╔══██╗██╔════╝
██║███████╗╚█████╔╝╚██████╔╝██║     
██║╚════██║██╔══██╗██╔══██║██║     
██║███████║╚█████╔╝██║  ██║╚██████╗
╚═╝╚══════╝ ╚════╝ ╚═╝  ╚═╝ ╚═════╝
""" + RESET)
    print(CYAN + f"           {BRAND}  |  TERMUX" + RESET)
    print(DIM + "     Programación local · prototipo v0.1" + RESET)
    print("─" * 40)


def server_ready():
    try:
        with urllib.request.urlopen(f"http://127.0.0.1:{PORT}/health", timeout=2) as r:
            return r.status == 200
    except Exception:
        return False


def start_server():
    global SERVER_PROC
    if server_ready():
        return True
    if not shutil.which(SERVER):
        say(RED + f"No encuentro {SERVER}. En Termux instala llama-cpp: pkg install llama-cpp" + RESET)
        return False
    if not MODEL.is_file():
        say(RED + f"No encuentro el modelo: {MODEL}" + RESET)
        say("Ajusta ISAAC_MODEL o copia el GGUF a ~/Isaac/models/modelo-local.gguf")
        return False
    try:
        SERVER_PROC = subprocess.Popen(
            [SERVER, "--model", str(MODEL), "--host", "127.0.0.1", "--port", str(PORT),
             "--ctx-size", "2048", "--threads", "2", "--n-gpu-layers", "0"],
            stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            start_new_session=True,
        )
    except Exception as e:
        say(RED + f"No se pudo iniciar el motor local: {e}" + RESET)
        return False
    say(YELLOW + "Iniciando el modelo local; la primera carga puede tardar..." + RESET)
    for _ in range(180):
        if server_ready():
            return True
        if SERVER_PROC.poll() is not None:
            break
        time.sleep(2)
    say(RED + "El modelo no respondió. Revisa la memoria disponible y que el GGUF funcione." + RESET)
    return False


def ask_model(prompt, history=None, max_tokens=1000):
    if not start_server():
        return None
    messages = [{"role": "system", "content": SYSTEM}]
    if history:
        messages.extend(history[-8:])
    messages.append({"role": "user", "content": prompt})
    payload = json.dumps({"messages": messages, "max_tokens": max_tokens,
                          "temperature": 0.35, "top_p": 0.9, "stream": False}).encode()
    req = urllib.request.Request(
        f"http://127.0.0.1:{PORT}/v1/chat/completions", data=payload,
        headers={"Content-Type": "application/json"}, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=600) as res:
            obj = json.loads(res.read().decode())
        return obj["choices"][0]["message"]["content"].strip()
    except Exception as e:
        say(RED + f"Error consultando el modelo local: {e}" + RESET)
        return None


def chat_mode(title="CHAT DE PROGRAMACIÓN"):
    header()
    say(GREEN + title + RESET)
    say(DIM + "Escribe tu consulta. Usa /salir para volver al menú." + RESET)
    history = []
    while True:
        try:
            prompt = input(CYAN + "\nTú ❯ " + RESET).strip()
        except (EOFError, KeyboardInterrupt):
            return
        if prompt.lower() in ("/salir", "/menu", "salir"):
            return
        if not prompt:
            continue
        answer = ask_model(prompt, history, 1000)
        if answer is None:
            continue
        say(GREEN + "\nISAAC ❯" + RESET)
        say(answer)
        history.extend([{"role": "user", "content": prompt}, {"role": "assistant", "content": answer}])
        history = history[-8:]


def safe_relative(raw):
    path = PurePosixPath(raw.strip().replace("\\", "/"))
    if path.is_absolute() or not path.parts or len(path.parts) > 4:
        raise ValueError("ruta no permitida")
    if any(p in ("", ".", "..") or p.startswith(".") for p in path.parts):
        raise ValueError("ruta no permitida")
    parts = [re.sub(r"[^a-zA-Z0-9_.-]", "_", p) for p in path.parts]
    return "/".join(parts)


def build_files(raw, name):
    matches = re.findall(r'<file\s+name=["\']([^"\']+)["\']\s*>(.*?)</file>', raw, re.I | re.S)
    if not matches:
        return None, []
    OUTPUT.mkdir(exist_ok=True)
    safe_name = re.sub(r"[^a-zA-Z0-9_-]+", "-", name).strip("-_")[:40] or "proyecto"
    folder = OUTPUT / safe_name
    n = 2
    while folder.exists():
        folder = OUTPUT / f"{safe_name}-{n}"
        n += 1
    folder.mkdir(parents=True)
    files, total = [], 0
    for raw_name, content in matches[:MAX_FILES]:
        try:
            rel = safe_relative(raw_name)
        except ValueError:
            continue
        data = content.encode("utf-8")
        if len(data) > MAX_FILE or total + len(data) > MAX_TOTAL:
            continue
        dest = (folder / rel).resolve()
        if not dest.is_relative_to(folder.resolve()):
            continue
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(data)
        files.append(rel)
        total += len(data)
    if not files:
        return None, []
    archive = folder.with_suffix(".zip")
    with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED) as z:
        for rel in files:
            z.write(folder / rel, f"{folder.name}/{rel}")
    return archive, files


def project_mode(kind):
    header()
    say(GREEN + f"CREAR {kind.upper()}" + RESET)
    name = input("Nombre del proyecto: ").strip() or kind
    idea = input("¿Qué quieres que haga?: ").strip()
    if not idea:
        say("No recibí una descripción.")
        return
    prompt = (f"Diseña y escribe un proyecto pequeño tipo {kind}. Nombre: {name}. Requisitos: {idea}. "
              "Devuelve solo los archivos completos dentro de etiquetas <file name=\"ruta.ext\">contenido</file>. "
              "Para juegos o interfaces usa una app web que funcione en navegador Android, sin librerías externas. "
              "Hasta 4 archivos si es posible. No ejecutes nada ni incluyas comandos peligrosos.")
    say(YELLOW + "Creando archivos con el modelo local; puede tardar un poco..." + RESET)
    answer = ask_model(prompt, max_tokens=1600)
    if not answer:
        return
    archive, files = build_files(answer, name)
    if archive is None:
        say(RED + "El modelo no entregó archivos completos en el formato esperado. Intenta una idea más pequeña." + RESET)
        say("Respuesta del modelo:\n" + answer[:3000])
        return
    say(GREEN + f"\nProyecto creado: {archive}" + RESET)
    say("Archivos: " + ", ".join(files))
    say("No ejecuté el código. Revísalo antes de abrirlo o correrlo.")


def menu():
    while True:
        header()
        print(" [1]  Asistente de programación")
        print(" [2]  Crear una app sencilla")
        print(" [3]  Crear un juego para navegador")
        print(" [4]  Explicar o corregir código")
        print(" [5]  Estado del modelo local")
        print(" [0]  Salir")
        print("─" * 40)
        choice = input("Selecciona una opción ❯ ").strip()
        if choice == "1":
            chat_mode()
        elif choice in ("2", "3"):
            project_mode("app" if choice == "2" else "juego")
            input("\nPresiona Enter para volver al menú...")
        elif choice == "4":
            chat_mode("EXPLICAR / CORREGIR CÓDIGO")
        elif choice == "5":
            header()
            if server_ready():
                say(GREEN + f"Motor local disponible en 127.0.0.1:{PORT}" + RESET)
            else:
                say(YELLOW + "Motor local apagado; se iniciará al elegir una función de IA." + RESET)
            say(f"Modelo configurado: {MODEL}")
            input("\nPresiona Enter para volver...")
        elif choice == "0":
            say("Hasta luego.")
            return
        else:
            say("Opción no válida.")
            time.sleep(1)


if __name__ == "__main__":
    try:
        menu()
    except KeyboardInterrupt:
        say("\nSaliendo de ISAAC DEV.")
    finally:
        if SERVER_PROC and SERVER_PROC.poll() is None:
            SERVER_PROC.terminate()
