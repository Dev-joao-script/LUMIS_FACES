import openpyxl

excel_path = r'C:\Users\theho\OneDrive\Desktop\fft_decomp-master\Historia\Manual_Magia_Oficios_V109.xlsx'
wb = openpyxl.load_workbook(excel_path, data_only=True)

ws = wb['Encantamentos x Ofícios']
print(f"Encantamentos x Ofícios max_row={ws.max_row}, max_column={ws.max_column}")
headers = [ws.cell(1, c).value for c in range(1, 16)]
print("Headers:", headers)

for r in range(2, 6):
    vals = [ws.cell(r, c).value for c in range(1, 15)]
    print(f"\nRow {r}:")
    for i, (h, v) in enumerate(zip(headers, vals), 1):
        v_str = str(v)[:80] + '...' if v and len(str(v)) > 80 else str(v)
        print(f"  Col {i} ({h}): {v_str}")
