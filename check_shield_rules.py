import openpyxl

excel_path = r'C:\Users\theho\OneDrive\Desktop\fft_decomp-master\Historia\Manual_Magia_Oficios_V109.xlsx'
wb = openpyxl.load_workbook(excel_path, data_only=True)

if 'LEIA PRIMEIRO v44' in wb.sheetnames:
    ws = wb['LEIA PRIMEIRO v44']
    print("LEIA PRIMEIRO v44 rows around 10:")
    for r in range(8, 15):
        vals = [ws.cell(r, c).value for c in range(1, 10) if ws.cell(r, c).value is not None]
        print(f"  Row {r}: {vals}")

if 'Mecânicas Gerais' in wb.sheetnames:
    ws = wb['Mecânicas Gerais']
    print("\nMecânicas Gerais rows around 109:")
    for r in range(105, 115):
        vals = [ws.cell(r, c).value for c in range(1, 10) if ws.cell(r, c).value is not None]
        print(f"  Row {r}: {vals}")

if 'Equações Vigentes' in wb.sheetnames:
    ws = wb['Equações Vigentes']
    print("\nEquações Vigentes Eq. 37, 48, 105, 111:")
    for r in [38, 49, 106, 112]: # r-1 is equation number
        vals = [ws.cell(r, c).value for c in range(1, 7)]
        print(f"  Eq {r-1}: {vals}")
