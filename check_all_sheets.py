import openpyxl
import json

excel_path = r'C:\Users\theho\OneDrive\Desktop\fft_decomp-master\Historia\Manual_Magia_Oficios_V109.xlsx'
wb = openpyxl.load_workbook(excel_path, data_only=True)

print("Checking sheets:")
for s in ['Ofícios', 'Golens', 'Matriz de Poções', 'Condições', 'Raças', 'Equações Vigentes', 'Vampiros', 'Compatibilidade equipamentos', 'Ofícios Secretos', 'Regras Aions PO CT']:
    if s in wb.sheetnames:
        ws = wb[s]
        print(f"Sheet '{s}': {ws.max_row} rows, {ws.max_column} cols")
        headers = [ws.cell(1, c).value for c in range(1, min(ws.max_column + 1, 15))]
        print(f"  Headers: {headers}")
    else:
        print(f"Sheet '{s}' NOT FOUND")
