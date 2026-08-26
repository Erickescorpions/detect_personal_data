from pathlib import Path
import secrets
import shutil


def generate_secret_key():
    return secrets.token_hex(32)


env_path = Path(".env")
env_example_path = Path(".env.example")


if not env_path.exists():

    print("Archivo .env no encontrado. " "Se creará a partir de .env.example.")

    if not env_example_path.exists():
        raise FileNotFoundError("No se encontró el archivo .env.example.")

    shutil.copy(env_example_path, env_path)

    print(f"Archivo .env creado en: {env_path.resolve()}")

# Leer el contenido del .env
with env_path.open("r", encoding="utf-8") as file:
    lines = file.readlines()

secret_key_found = False
secret_key = generate_secret_key()

for i, line in enumerate(lines):

    if line.startswith("SECRET_KEY="):
        lines[i] = f"SECRET_KEY={secret_key}\n"
        secret_key_found = True
        break

if not secret_key_found:
    lines.append(f"\nSECRET_KEY={secret_key}\n")

with env_path.open("w", encoding="utf-8") as file:
    file.writelines(lines)

print("SECRET_KEY generada correctamente.")
