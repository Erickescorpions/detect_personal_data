import os
import sys
import pymysql
from dotenv import load_dotenv


load_dotenv()

MIGRATIONS_PATH = "database/migrations"

REQUIRED_ENV_VARS = [
    "DATABASE_HOST",
    "DATABASE_USER",
    "DATABASE_PASSWORD",
    "DATABASE_NAME",
]


def validate_environment():
    missing = [var for var in REQUIRED_ENV_VARS if not os.getenv(var)]

    if missing:
        print("❌ Faltan variables de entorno:")
        for var in missing:
            print(f" - {var}")
        sys.exit(1)

def get_connection():
    try:
        return pymysql.connect(
            host=os.environ.get("DATABASE_HOST", "mysql"),
            user=os.environ.get("DATABASE_USER"),
            password=os.environ.get("DATABASE_PASSWORD"),
            database=os.environ.get("DATABASE_NAME"),
            port=int(os.environ.get("DATABASE_PORT", 3306)),
        )
    except pymysql.MySQLError as e:
        print("No fue posible conectarse a la base de datos.")
        print(f"   {e}")
        sys.exit(1)

def check_if_migrations_table_exists(conn):
    cursor = conn.cursor()
    cursor.execute(
        "SELECT COUNT(*) FROM information_schema.tables WHERE table_schema = %s AND table_name = 'migrations'",
        (os.environ.get("DATABASE_NAME"),),
    )
    exists = cursor.fetchone()[0] > 0
    cursor.close()
    return exists

def create_migrations_table(conn):
    cursor = conn.cursor()
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS migrations (
            id INT AUTO_INCREMENT PRIMARY KEY,
            migration VARCHAR(255) UNIQUE,
            executed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """
    )
    conn.commit()
    cursor.close()

def get_executed_migrations(conn):
    cursor = conn.cursor()

    cursor.execute(
        "SELECT migration FROM migrations"
    )

    migrations = {
        row[0]
        for row in cursor.fetchall()
    }

    cursor.close()

    return migrations

def register_migration(conn, migration_name):
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO migrations (migration) VALUES (%s)", (migration_name,)
    )
    cursor.close()

def run_migrations(conn):
    cursor = conn.cursor()

    files = sorted(os.listdir(MIGRATIONS_PATH))
    
    # solo nos quedamos con los archivos .sql
    files = [f for f in files if f.endswith(".sql")]
    executed = get_executed_migrations(conn)

    for file in files:
        path = os.path.join(MIGRATIONS_PATH, file)

        if file in executed:
            print(f"Saltando {file}, ya ejecutado.")
            continue

        print(f"Ejecutando {file}...")

        with open(path, "r") as f:
            sql = f.read()

        try:
            for statement in sql.split(";"):
                stmt = statement.strip()
                if stmt:
                    cursor.execute(stmt)
                    
            register_migration(conn, file)
            conn.commit()
            print(f"✓ {file} ejecutado correctamente")
        except pymysql.MySQLError as e:
            conn.rollback()
            print(f"Error en {file}: {e}")
            raise
    
    cursor.close()
    print("Migraciones ejecutadas correctamente")


if __name__ == "__main__":
    validate_environment()
    connection = get_connection()
    try:
        if(not check_if_migrations_table_exists(connection)):
            create_migrations_table(connection)
        
        run_migrations(connection)
    finally:
        connection.close()
