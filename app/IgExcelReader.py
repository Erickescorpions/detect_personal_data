import openpyxl as px
import pandas as pd
import unicodedata

def normalize(text: str) -> str:
    text = text.strip().upper()
    text = unicodedata.normalize('NFKD', text)
    return "".join(c for c in text if not unicodedata.combining(c))


class IgExcelReader:

    @staticmethod
    def get_sheet_names(file_path: str) -> list[str]:
        sheet_names = []
        try:
            workbook = px.load_workbook(file_path)
            sheet_names = workbook.sheetnames

            # quitamos las hojas que no nos interesan
            if 'cat' in sheet_names:
                sheet_names.remove('cat')
            if 'TA' in sheet_names:
                sheet_names.remove('TA')

            return sheet_names
        except FileNotFoundError as e:
            raise Exception("The specified Excel file was not found.")
        except Exception as e:
            raise Exception("An error occurred: " + str(e))

    @staticmethod
    def read(file_path: str) -> dict:
        try:
            workbook = px.load_workbook(file_path)
            sheet_names = workbook.sheetnames

            # quitamos las hojas que no nos interesan
            if 'cat' in sheet_names:
                sheet_names.remove('cat')
            if 'TA' in sheet_names:
                sheet_names.remove('TA')

            filas_por_hoja = {}

            for sheet in sheet_names:
                ws = workbook[sheet]
                total_filas = ws.max_row
                filas_por_hoja[sheet] = total_filas

            # Segun el formato al inicio de cada hoja no nos interesan las primeras 14 filas
            # Segun el formato al final de cada hoja no nos interesan las ultimas 12 filas
            filas_utiles_por_hoja = {sheet: filas - 14 -
                                     12 for sheet, filas in filas_por_hoja.items()}

            # leemos las hojas en dataframes de pandas
            dataframes = {}
            for sheet in sheet_names:
                df = pd.read_excel(file_path, sheet_name=sheet,
                                   skiprows=14, nrows=filas_utiles_por_hoja[sheet], header=None)
                dataframes[sheet] = df

            return dataframes

        except FileNotFoundError as e:
            print("The specified Excel file was not found.", e)
        except Exception as e:
            print("An error occurred:", e)

    @staticmethod
    def read_per_sheet(file_path: str, sheet_name: str) -> pd.DataFrame:
        try:
            workbook = px.load_workbook(file_path)
            ws = workbook[sheet_name]
            rows_count = ws.max_row - 14 - 12

            df = pd.read_excel(file_path, sheet_name=sheet_name, skiprows=14,
                               nrows=rows_count, header=None)
            return df
        except FileNotFoundError as e:
            print("The specified Excel file was not found.", e)
        except Exception as e:
            print("An error occurred:", e)

    @staticmethod
    def get_metadata_information(file_path: str):
        try:
            catalog_areas = []
            workbook = px.load_workbook(file_path)

            for sheet_name in workbook.sheetnames:
                if sheet_name in {"cat", "TA"}:
                    continue

                ws = workbook[sheet_name]

                # Buscamos la fila donde esté el encabezado "Área"
                for i in range(1, 12):
                    raw_value = ws[f"A{i}"].value
                    if not raw_value:
                        continue

                    value = normalize(raw_value)

                    if value.startswith("AREA PRODUCTORA"):
                        # buscamos el valor de la columna desde la fila C
                        for j in range(0, 10):
                            letter = chr(ord('B') + j)
                            col_value = ws[f"{letter}{i}"].value
                            if col_value:
                                col_value = normalize(col_value)
                                catalog_areas.append(col_value.strip())
                                break

            print("Catalog areas found:", catalog_areas)

            return {
                "catalog_areas": list(catalog_areas)
            }

        except FileNotFoundError as e:
            print("The specified Excel file was not found", e)
        except Exception as e:
            print("An error occurred:", e)
