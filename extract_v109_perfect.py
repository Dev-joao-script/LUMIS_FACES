import openpyxl
import json
import os

excel_path = r'C:\Users\theho\OneDrive\Desktop\fft_decomp-master\Historia\Manual_Magia_Oficios_V109.xlsx'
wb = openpyxl.load_workbook(excel_path, data_only=True)

# 1. Encantamentos x Ofícios (288 rows)
ws_of = wb['Encantamentos x Ofícios']
encantamentos_oficio = []
for r in range(2, ws_of.max_row + 1):
    oficio = ws_of.cell(r, 1).value
    if not oficio:
        continue
    
    # Col 1 to 15
    item = {
        'id': len(encantamentos_oficio) + 1,
        'code': f'HAB-OF-{len(encantamentos_oficio) + 1:03d}',
        'oficio': str(oficio).strip(),
        'nivel': int(ws_of.cell(r, 2).value or 1),
        'descricao_original': str(ws_of.cell(r, 3).value or '').strip(),
        'chave_latina': str(ws_of.cell(r, 4).value or '').strip(),
        'alvo': str(ws_of.cell(r, 5).value or '').strip(),
        'slot': str(ws_of.cell(r, 6).value or '').strip(),
        'peso_oficial': int(ws_of.cell(r, 7).value or 0),
        'funcionamento_claro': str(ws_of.cell(r, 8).value or '').strip(),
        'formula_detalhada': str(ws_of.cell(r, 9).value or '').strip(),
        'exemplo_calculo': str(ws_of.cell(r, 10).value or '').strip(),
        'matriz_elemento': str(ws_of.cell(r, 11).value or '').strip(),
        'item_obrigatorio': str(ws_of.cell(r, 12).value or '').strip(),
        'unidade_criada': str(ws_of.cell(r, 13).value or '').strip(),
        'ativacao_ct': str(ws_of.cell(r, 14).value or '').strip(),
        'custo_po': int(ws_of.cell(r, 15).value or 0)
    }
    encantamentos_oficio.append(item)

print(f"Extracted {len(encantamentos_oficio)} encantamentos de ofício (expected 288).")

# 2. Magias Avulsas (130 rows)
ws_av = wb['Magias Avulsas']
magias_avulsas = []
weights_dist = {}
for r in range(2, ws_av.max_row + 1):
    nome = ws_av.cell(r, 1).value
    if not nome:
        continue
    
    peso = int(ws_av.cell(r, 7).value or 0)
    weights_dist[peso] = weights_dist.get(peso, 0) + 1
    
    item = {
        'id': 288 + len(magias_avulsas) + 1,
        'code': f'HAB-AV-{len(magias_avulsas) + 1:03d}',
        'nome': str(nome).strip(),
        'origem': str(ws_av.cell(r, 2).value or '').strip(),
        'descricao_original': str(ws_av.cell(r, 3).value or '').strip(),
        'chave_latina': str(ws_av.cell(r, 4).value or '').strip(),
        'alvo': str(ws_av.cell(r, 5).value or '').strip(),
        'slot': str(ws_av.cell(r, 6).value or '').strip(),
        'peso_oficial': peso,
        'funcionamento_claro': str(ws_av.cell(r, 8).value or '').strip(),
        'formula_detalhada': str(ws_av.cell(r, 9).value or '').strip(),
        'exemplo_calculo': str(ws_av.cell(r, 10).value or '').strip(),
        'matriz_elemento': str(ws_av.cell(r, 11).value or '').strip(),
        'item_obrigatorio': str(ws_av.cell(r, 12).value or '').strip(),
        'unidade_criada': str(ws_av.cell(r, 13).value or '').strip(),
        'ativacao_ct': str(ws_av.cell(r, 14).value or '').strip()
    }
    magias_avulsas.append(item)

print(f"Extracted {len(magias_avulsas)} magias avulsas (expected 130).")
print("Weights distribution in Magias Avulsas:")
for w in sorted(weights_dist.keys()):
    print(f"  Peso {w}: {weights_dist[w]}")

# 3. Condições (52 rows)
ws_cond = wb['Condições']
condicoes = []
for r in range(2, ws_cond.max_row + 1):
    cid = ws_cond.cell(r, 1).value
    if not cid:
        continue
    condicoes.append({
        'id': str(cid).strip(),
        'condicao': str(ws_cond.cell(r, 2).value or '').strip(),
        'categoria': str(ws_cond.cell(r, 3).value or '').strip(),
        'regra_operacional': str(ws_cond.cell(r, 4).value or '').strip(),
        'formula_parametros': str(ws_cond.cell(r, 5).value or '').strip(),
        'duracao_gatilho': str(ws_cond.cell(r, 6).value or '').strip(),
        'fonte': str(ws_cond.cell(r, 7).value or '').strip(),
        'situacao': str(ws_cond.cell(r, 8).value or '').strip(),
        'ressalva': str(ws_cond.cell(r, 9).value or '').strip()
    })
print(f"Extracted {len(condicoes)} condições (expected 52).")

# 4. Equações Vigentes (126 rows)
ws_eq = wb['Equações Vigentes']
equacoes = []
for r in range(2, ws_eq.max_row + 1):
    mecanica = ws_eq.cell(r, 1).value
    if not mecanica:
        continue
    eq_num = r - 1
    equacoes.append({
        'equacao_num': eq_num,
        'codigo': f'EQ-{eq_num:03d}',
        'mecanica': str(mecanica).strip(),
        'expressao_matematica': str(ws_eq.cell(r, 2).value or '').strip(),
        'atributos_insumos': str(ws_eq.cell(r, 3).value or '').strip(),
        'resultado_ordem': str(ws_eq.cell(r, 4).value or '').strip(),
        'classificacao': str(ws_eq.cell(r, 5).value or '').strip(),
        'fonte': str(ws_eq.cell(r, 6).value or '').strip()
    })
print(f"Extracted {len(equacoes)} equações vigentes (expected 126).")

# 5. Ofícios (56 rows)
ws_ofic = wb['Ofícios']
oficios = []
for r in range(2, ws_ofic.max_row + 1):
    nome = ws_ofic.cell(r, 2).value
    if not nome:
        continue
    oficios.append({
        'id': len(oficios) + 1,
        'trilha': str(ws_ofic.cell(r, 1).value or '').strip(),
        'nome': str(nome).strip(),
        'grau': int(ws_ofic.cell(r, 3).value or 1),
        'requisitos': str(ws_ofic.cell(r, 4).value or '').strip(),
        'observacoes': str(ws_ofic.cell(r, 5).value or '').strip(),
        'classificacao': str(ws_ofic.cell(r, 6).value or '').strip(),
        'a_I': float(ws_ofic.cell(r, 7).value or 0.0),
        'a_Fe': float(ws_ofic.cell(r, 8).value or 0.0),
        'a_Fv': float(ws_ofic.cell(r, 9).value or 0.0),
        'fundamentacao': str(ws_ofic.cell(r, 10).value or '').strip(),
        'c_ev': float(ws_ofic.cell(r, 11).value or 0.0),
        'compatibilidade_v8': str(ws_ofic.cell(r, 12).value or '').strip()
    })
print(f"Extracted {len(oficios)} ofícios (expected 56).")

# 6. Golens (5 rows)
ws_gol = wb['Golens']
golens = []
for r in range(2, ws_gol.max_row + 1):
    gname = ws_gol.cell(r, 1).value
    if not gname:
        continue
    golens.append({
        'nome': str(gname).strip(),
        'hp': str(ws_gol.cell(r, 2).value or '').strip(),
        'encantamento_1': str(ws_gol.cell(r, 3).value or '').strip(),
        'encantamento_2': str(ws_gol.cell(r, 4).value or '').strip(),
        'encantamento_3': str(ws_gol.cell(r, 5).value or '').strip(),
        'encantamento_4': str(ws_gol.cell(r, 6).value or '').strip(),
        'ataque_base': str(ws_gol.cell(r, 7).value or '').strip(),
        'chance_acerto': str(ws_gol.cell(r, 8).value or '').strip(),
        'alcance': str(ws_gol.cell(r, 9).value or '').strip(),
        'movimento': str(ws_gol.cell(r, 10).value or '').strip(),
        'speed': str(ws_gol.cell(r, 11).value or '').strip(),
        'pa': str(ws_gol.cell(r, 12).value or '').strip(),
        'mitigacao': str(ws_gol.cell(r, 13).value or '').strip(),
        'obs': str(ws_gol.cell(r, 14).value or '').strip()
    })
print(f"Extracted {len(golens)} golens (expected 5).")

# 7. Matriz de Poções
ws_poc = wb['Matriz de Poções']
pocoes = []
for r in range(2, ws_poc.max_row + 1):
    pname = ws_poc.cell(r, 1).value
    if not pname:
        continue
    pocoes.append({
        'nome': str(pname).strip(),
        'potencia': str(ws_poc.cell(r, 2).value or '').strip(),
        'pureza': str(ws_poc.cell(r, 3).value or '').strip(),
        'efeito': str(ws_poc.cell(r, 4).value or '').strip(),
        'regra_elemental': str(ws_poc.cell(r, 5).value or '').strip()
    })
print(f"Extracted {len(pocoes)} poções.")

# Save master extracted JSON
catalog_data = {
    'encantamentos_oficio': encantamentos_oficio,
    'magias_avulsas': magias_avulsas,
    'condicoes': condicoes,
    'equacoes': equacoes,
    'oficios': oficios,
    'golens': golens,
    'pocoes': pocoes
}

json_path = r'c:\Users\theho\OneDrive\Desktop\fft_unity\Assets\Docs\v109_catalogs_extracted.json'
with open(json_path, 'w', encoding='utf-8') as f:
    json.dump(catalog_data, f, ensure_ascii=False, indent=2)

print(f"Successfully saved master extracted catalogs to {json_path}")
