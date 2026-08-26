# Herramienta de Revision de Instrumentos Archivisticos (HERIA)

Autor: Erick Alejandro Vazquez Sanchez \
Email: erick.vazquezk.wk@gmail.com

## Objetivo

La Herramienta de Revisión de Instrumentos Archivísticos (HERIA) nació como apoyo para las Áreas universitarias de la Universidad Nacional Autónoma de México (UNAM) durante el proceso de publicación de los instrumentos de control archivístico en la Plataforma Nacional de Transparencia y en el Portal de Transparencia Universitario, enfocándose actualmente en la revisión del Inventario General.
Su propósito es apoyar a los responsables de archivo de las áreas universitarias en el proceso de revisión de los instrumentos archivísticos, mediante una revisión automática que ayude a prevenir la publicación de información confidencial o reservada.

## Requerimientos

- python 3.12
- Node.js y npm
- docker engine + docker compose

## Instalación

HERIA puede ejecutarse de dos formas:

- **Desarrollo local**, utilizando un entorno virtual de Python y Docker únicamente para la base de datos.
- **Docker Compose**, ejecutando toda la aplicación mediante contenedores.
### Opción 1. Desarrollo local

Se recomienda esta opción para el desarrollo, ya que permite mantener el autocompletado y las herramientas del editor (por ejemplo, Visual Studio Code).

1. Crear el entorno virtual
    ```
    python -m venv venv
    ```

2. Activar el entorno virtual \
    Linux / macOS
    ```
    source venv/bin/activate
    ```
    Windows (PowerShell)
    ```
    . .\venv\Scripts\activate
    ```
3. Instalar las dependencias
    ```
    pip install -r requirements.txt
    ```

4. Instalar dependencias de Node.js
    ```
    npm install
    ```

5. Configurar el archivo .env
    Modificar los siguientes valores:
    ```
    DATABASE_HOST=localhost
    DATABASE_PORT=3307
    ```
6. Levantar únicamente la base de datos
    ```
    docker compose up -d mysql
    ```
7. Ejecutar las migraciones
    ```
    python scripts/run_migrations.py
    ```

8. Compilar los assets de frontend:
    ```
    npm run build
    ```
    Los estilos utilizan Tailwind CSS y Vite. Los assets deben compilarse después de realizar cambios en los estilos o recursos del frontend.

9.  Iniciar la aplicación
    ```
    flask --app run --debug
    ```

10. Probar la aplicación en el navegador, accediendo a la URL: http://localhost:5000

### Opción 2. Docker Compose
1. Instalar las dependencias de Node.js
    ```
    npm install
    ```
2. Compilar los assets de frontend:
    ```
    npm run build
    ```
3. Configurar el archivo .env
    ```
    DATABASE_HOST=mysql
    DATABASE_PORT=3306
    ```
4. Construir y levantar los contenedores
    ```
    docker compose up -d --build
    ```
5. Ejecutar las migraciones
    ```
    docker exec flask-app python scripts/run_migrations.py
    ```
6. Probar la aplicación en el navegador, accediendo a la URL: http://localhost:5001

## Produccion
1. Crear el entorno virtual
    ```
    python -m venv venv
    ```

2. Activar el entorno virtual

    Linux / macOS
    ```
    source venv/bin/activate
    ```
    Windows (PowerShell)
    ```
    . .\venv\Scripts\activate
    ```
3. Instalar las dependencias
    ```
    pip install -r requirements.txt
    ```

4. Instalar dependencias de Node.js
    ```
    npm install
    ```
5. Configurar el archivo .env
    Por ejemplo, si la base de datos se encuentra en el mismo servidor:
    ```
    APP_ENV=production
    DATABASE_HOST=localhost
    DATABASE_PORT=3306
    DATABASE_NAME=db_name
    DATABASE_USER=db_user
    DATABASE_PASSWORD=db_password
    ```
6. Compilar los assets de frontend:
    ```
    npm run build
    ```
7. Ejecutar las migraciones
    ```
    python scripts/run_migrations.py
    ```
8. Generar secret key para el archivo .env
    ```
    venv/bin/python scripts/generate_secret_key.py
    ```
9. Configurar cron para ejecutar el script de limpieza de análisis expirados diariamente a las 3:00 AM. \
    Abrir el crontab:
    ```
    crontab -e
    ```
    Agregar:
    ```
    0 3 * * * cd [ruta_al_proyecto] && [ruta_al_proyecto]/venv/bin/python -m scripts.cleanup_expired_analyses >> [ruta_al_proyecto]/instance/logs/cleanup.log 2>&1
    ```