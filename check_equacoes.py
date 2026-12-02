import openpyxl

excel_path = r'C:\Users\theho\OneDrive\Desktop\fft_decomp-master\Historia\Manual_Magia_Oficios_V109.xlsx'
wb = openpyxl.load_workbook(excel_path, data_only=True)
ws = wb['Equações Vigentes']

print("Equações Vigentes preview:")
for r in range(1, 15):
    row_vals = [ws.cell(r, c).value for c in range(1, 7)]
    print(f"Row {r}: {row_vals}")

print("\nRows around 110-127:")
for r in range(110, ws.max_row + 1):
    row_vals = [ws.cell(r, c).value for c in range(1, 7)]
    print(f"Row {r}: {row_vals}")
