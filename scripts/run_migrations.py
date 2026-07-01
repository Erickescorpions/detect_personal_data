import os
import pymysql
from dotenv import load_dotenv

load_dotenv()

MIGRATIONS_PATH = "database/migrations"


def get_connection():
    return pymysql.connect(
        host=os.environ.get("DATABASE_HOST", "mysql"),
        user=os.environ.get("DATABASE_USER"),
        password=os.environ.get("DATABASE_PASSWORD"),
        database=os.environ.get("DATABASE_NAME"),
        port=int(os.environ.get("DATABASE_PORT", 3306)),
        autocommit=True,
    )


def run_migrations():
    conn = get_connection()
    cursor = conn.cursor()

    files = sorted(os.listdir(MIGRATIONS_PATH))

    for file in files:
        if file.endswith(".sql"):
            path = os.path.join(MIGRATIONS_PATH, file)
            print(f"Ejecutando {file}...")

            with open(path, "r") as f:
                sql = f.read()

            try:
                for statement in sql.split(";"):
                    stmt = statement.strip()
                    if stmt:
                        cursor.execute(stmt)
            except Exception as e:
                print(f"Error en {file}: {e}")
                conn.close()
                raise

    conn.close()
    print("Migraciones ejecutadas correctamente")


if __name__ == "__main__":
    run_migrations()
