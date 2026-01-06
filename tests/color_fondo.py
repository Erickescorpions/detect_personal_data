import openpyxl as px
from openpyxl.styles import PatternFill

file_path = '../app/file/CL_616_IG_2025_1er_trim.xlsm'

workbook = px.load_workbook(file_path, keep_vba=True)
sheet_names = workbook.sheetnames

print("Hojas disponibles:", sheet_names)
sheet = workbook[sheet_names[3]]
celda = sheet['B15']

relleno_amarillo = PatternFill(start_color='FFFFFF00',
                               end_color='FFFFFF00',
                               fill_type='solid')
celda.fill = relleno_amarillo

workbook.save(filename="test.xlsm")
