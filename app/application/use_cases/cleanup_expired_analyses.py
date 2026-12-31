from datetime import datetime, timedelta
import os
from app.database.extensions import db

from app.infrastructure.persistence.analysis_sheet_store import (
    clear_files,
    delete_by_analysis_id,
    get_expired,
)

import logging

logger = logging.getLogger(__name__)


def delete_file(file_path):
    if not file_path:
        return

    try:
        os.remove(file_path)
    except FileNotFoundError:
        pass
    except OSError:
        logger.exception(
            "No se pudo eliminar el archivo: %s",
            file_path,
        )
        raise


def cleanup_expired_analyses():
    expiration_date = datetime.now() - timedelta(minutes=24)
    print(f"Limpiando análisis expirados antes de: {expiration_date}")

    # Buscamos el analisis
    analyses = get_expired(expiration_date)
    print(f"Total de análisis a limpiar: {len(analyses)}")

    for analysis in analyses:
        try:
            # Eliminamos los reportes por hoja
            delete_by_analysis_id(analysis.id)
            print(f"Se eliminaron los reportes de las hojas del análisis {analysis.id}")

            # Eliminamos los archivos asociados
            delete_file(analysis.file)
            print(f"Se eliminó el archivo de entrada del análisis {analysis.id}")
            delete_file(analysis.output_path)
            print(f"Se eliminó el archivo de reporte del análisis {analysis.id}")

            # Limpiar las referencias a los archivos
            clear_files(analysis.id)
            db.session.commit()

        except OSError:
            db.session.rollback()

            logger.exception(
                "No se pudieron limpiar los archivos " "del análisis %s",
                analysis.id,
            )
