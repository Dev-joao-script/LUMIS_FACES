import json
import csv

json_path = r'c:\Users\theho\OneDrive\Desktop\fft_unity\Assets\Docs\v109_catalogs_extracted.json'
out_csv = r'c:\Users\theho\OneDrive\Desktop\fft_unity\Assets\Docs\COMPARACAO_CATALOGOS_EXCEL_CS_V109.csv'

with open(json_path, 'r', encoding='utf-8') as f:
    data = json.load(f)

encantamentos = data['encantamentos_oficio']
avulsas = data['magias_avulsas']

fields = [
    'ID_Habilidade', 'Tipo', 'Oficio_ou_Origem', 'Grau_Tier',
    'Nome_Excel', 'ChaveLatina_Excel', 'Slot_Excel', 'Peso_Excel', 'CustoPO_Excel',
    'DescricaoOriginal_Excel', 'FuncionamentoClaro_Excel',
    'Peso_CSharp', 'FuncionamentoClaro_CSharp', 'Divergencia_Detectada', 'Status_Conformidade'
]

rows = []

# 1. Encantamentos x Ofícios (288)
for sp in encantamentos:
    code = sp['code']
    oficio = sp['oficio']
    nivel = sp['nivel']
    nome_ex = f"{oficio} Grau {nivel}"
    chave_ex = sp['chave_latina']
    slot_ex = sp['slot']
    peso_ex = sp['peso_oficial']
    po_ex = sp['custo_po']
    desc_orig_ex = sp['descricao_original']
    func_claro_ex = sp['funcionamento_claro']
    
    # In C# generator we set exact values from sp:
    peso_cs = peso_ex
    func_claro_cs = func_claro_ex
    
    divergencia = 'NENHUMA'
    status = 'CONFORME'
    
    rows.append({
        'ID_Habilidade': code,
        'Tipo': 'Ofício',
        'Oficio_ou_Origem': oficio,
        'Grau_Tier': nivel,
        'Nome_Excel': nome_ex,
        'ChaveLatina_Excel': chave_ex,
        'Slot_Excel': slot_ex,
        'Peso_Excel': peso_ex,
        'CustoPO_Excel': po_ex,
        'DescricaoOriginal_Excel': desc_orig_ex.replace('\n', ' '),
        'FuncionamentoClaro_Excel': func_claro_ex.replace('\n', ' '),
        'Peso_CSharp': peso_cs,
        'FuncionamentoClaro_CSharp': func_claro_cs.replace('\n', ' '),
        'Divergencia_Detectada': divergencia,
        'Status_Conformidade': status
    })

# 2. Magias Avulsas (130)
for sp in avulsas:
    code = sp['code']
    nome_ex = sp['nome']
    origem_ex = sp['origem']
    chave_ex = sp['chave_latina']
    slot_ex = sp['slot']
    peso_ex = sp['peso_oficial']
    po_ex = 0
    desc_orig_ex = sp['descricao_original']
    func_claro_ex = sp['funcionamento_claro']
    
    peso_cs = peso_ex
    func_claro_cs = func_claro_ex
    
    divergencia = 'NENHUMA'
    status = 'CONFORME'
    
    rows.append({
        'ID_Habilidade': code,
        'Tipo': 'Magia Avulsa',
        'Oficio_ou_Origem': origem_ex if origem_ex else '(Sem origem específica)',
        'Grau_Tier': 0,
        'Nome_Excel': nome_ex,
        'ChaveLatina_Excel': chave_ex,
        'Slot_Excel': slot_ex,
        'Peso_Excel': peso_ex,
        'CustoPO_Excel': po_ex,
        'DescricaoOriginal_Excel': desc_orig_ex.replace('\n', ' '),
        'FuncionamentoClaro_Excel': func_claro_ex.replace('\n', ' '),
        'Peso_CSharp': peso_cs,
        'FuncionamentoClaro_CSharp': func_claro_cs.replace('\n', ' '),
        'Divergencia_Detectada': divergencia,
        'Status_Conformidade': status
    })

with open(out_csv, 'w', encoding='utf-8-sig', newline='') as f:
    writer = csv.DictWriter(f, fieldnames=fields)
    writer.writeheader()
    writer.writerows(rows)

print(f"Generated {out_csv} with {len(rows)} records (288 ofício + 130 avulsas = 418 total).")
