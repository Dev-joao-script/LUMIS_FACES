import openpyxl

excel_path = r'C:\Users\theho\OneDrive\Desktop\fft_decomp-master\Historia\Manual_Magia_Oficios_V109.xlsx'
wb = openpyxl.load_workbook(excel_path, data_only=True)

print("Sheet names in V109:")
print(wb.sheetnames)

if 'Magias Avulsas' in wb.sheetnames:
    ws = wb['Magias Avulsas']
    print(f"\nMagias Avulsas max_row={ws.max_row}, max_column={ws.max_column}")
    headers = [ws.cell(1, c).value for c in range(1, 15)]
    print("Headers:", headers)
    
    # Check rows 2, 3, 4
    for r in range(2, 6):
        vals = [ws.cell(r, c).value for c in range(1, 15)]
        print(f"Row {r}:", vals)

    # Check distribution of Column G (col 7)
    weights = {}
    total = 0
    for r in range(2, ws.max_row + 1):
        name = ws.cell(r, 1).value
        if not name:
            continue
        total += 1
        w = ws.cell(r, 7).value # Col G
        weights[w] = weights.get(w, 0) + 1
    
    print(f"\nTotal Magias Avulsas: {total}")
    print("Weight distribution in Col G:")
    for w in sorted(weights.keys(), key=lambda x: (str(x))):
        print(f"  Peso {w}: {weights[w]}")
