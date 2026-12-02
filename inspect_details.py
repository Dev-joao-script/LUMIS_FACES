import openpyxl, os

wb_path = r'C:\Users\theho\OneDrive\Desktop\Manuais\Manual_Magia_Oficios_V109.xlsx'
wb = openpyxl.load_workbook(wb_path, data_only=True)

def print_sheet(name):
    if name not in wb.sheetnames:
        print("Sheet " + name + " not found!")
        return
    ws = wb[name]
    rows = list(ws.iter_rows(values_only=True))
    non_empty = [r for r in rows if any(c is not None for c in r)]
    print(f"=== SHEET: {name} ({len(non_empty)} rows) ===")
    for idx, r in enumerate(non_empty):
        items = []
        for i, c in enumerate(r):
            if c is not None:
                val = str(c).strip().replace("\n", " ")
                items.append(f"C{i}:{val}")
        line_str = " | ".join(items)
        print(f"R{idx+1}: {line_str[:220]}")
    print()

for s in ['Golens', 'Vampiros', 'Matriz de Poções', 'Tria Dono', 'Spectrum Surgat', 'Sex Sortes', 'Versos Golemista', 'Ofícios Secretos', 'Fama e Invocações']:
    print_sheet(s)
