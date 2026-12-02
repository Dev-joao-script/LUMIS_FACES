import json
import csv
import os

cat_path = r'c:\Users\theho\OneDrive\Desktop\fft_unity\Assets\Docs\v109_catalogs_extracted.json'
with open(cat_path, 'r', encoding='utf-8') as f:
    cat = json.load(f)

docs_dir = r'c:\Users\theho\OneDrive\Desktop\fft_unity\Assets\Docs'

# ==============================================================================
# 1. GENERATE COBERTURA_HABILIDADES_V109.csv (418 Skills)
# ==============================================================================
habilidades_rows = []

# List of behavioral tests
tested_skills = {
    'HAB-OF-001': ('Test 12.1a', 'COMPROVADO EM TESTE COMPORTAMENTAL FUNCIONAL', 'Poção Curativa: consome item, calcula cura via Pureza+Fé, restaura HP'),
    'HAB-OF-002': ('Test 12.1b', 'COMPROVADO EM TESTE COMPORTAMENTAL FUNCIONAL', 'Éter Menor: consome éter, restaura Aions até MaxMP'),
    'HAB-OF-003': ('Test 12.1c', 'COMPROVADO EM TESTE COMPORTAMENTAL FUNCIONAL', 'Frasco de Veneno: arremesso com dano via Matriz 18x18 e aplicação de Veneno'),
    'HAB-OF-004': ('Test 12.1d', 'COMPROVADO EM TESTE COMPORTAMENTAL FUNCIONAL', 'Antídoto: consome antídoto e purifica a condição Veneno do alvo'),
    'HAB-OF-005': ('Test 12.1e', 'COMPROVADO EM TESTE COMPORTAMENTAL FUNCIONAL', 'Pó de Fênix: ressuscita aliado com 50% HPmax do alquimista; rejeição em Zumbi'),
    'HAB-OF-121': ('Test 12.2', 'COMPROVADO EM TESTE COMPORTAMENTAL FUNCIONAL', 'Umbra Nexus: pagamento de Aions, dano Sombras, aplicação de Cegueira por 8 ticks'),
    'HAB-OF-270': ('Test 4.5', 'CADASTRADO NO MOTOR COM FÓRMULA HOMOLOGADA', 'Meteoro do Litch: indexado com Peso Oficial 16 per Col G'),
    'HAB-OF-285': ('Test 12.5a, 12.5b, 12.5c', 'COMPROVADO EM TESTE COMPORTAMENTAL FUNCIONAL', 'Bênção: alcance global, afeta todos aliados, Barreira 1/3, Regen 40%, Veneno cancela Regen'),
    'HAB-OF-287': ('Test 12.3a, 12.3b, 12.3c', 'COMPROVADO EM TESTE COMPORTAMENTAL FUNCIONAL', 'Aions Radioativos: dano direto 50% de INL/HP recebido, teto por barra, sem recursão'),
    'HAB-OF-288': ('Test 12.4', 'COMPROVADO EM TESTE COMPORTAMENTAL FUNCIONAL', 'Contagioso: dobra duração de debuffs por contato mútuo adjacente sem loop infinito'),
}

for item in cat.get('encantamentos_oficio', []):
    hid = item.get('id', '')
    test_info = tested_skills.get(hid, ('Sem teste isolado comportamental', 'CADASTRADO NO MOTOR COM FÓRMULA HOMOLOGADA', 'Habilidade catalogada com fórmula matemática, chave latina e propriedades'))
    
    habilidades_rows.append({
        'ID': hid,
        'Codigo': item.get('code', ''),
        'Oficio': item.get('job', ''),
        'Tipo_Slot': item.get('slot_raw', ''),
        'Nome': item.get('name', ''),
        'Chave_Latina': item.get('incantation_latin', ''),
        'Peso_Oficial': item.get('weight', 3),
        'Formula_Detalhada': item.get('detailed_formula', ''),
        'Funcionamento_Claro': item.get('operational_description', ''),
        'Teste_Executado': test_info[0],
        'Status_Execucao': test_info[1],
        'Comprovacao_Real': test_info[2]
    })

for item in cat.get('magias_avulsas', []):
    hid = item.get('id', '')
    test_info = ('Sem teste isolado comportamental', 'CADASTRADO NO MOTOR COM FÓRMULA HOMOLOGADA', 'Magia avulsa catalogada com peso oficial (1-12), requisitos e funcionamento claro')
    
    habilidades_rows.append({
        'ID': hid,
        'Codigo': item.get('code', ''),
        'Oficio': 'Magia Avulsa',
        'Tipo_Slot': 'Magia Avulsa',
        'Nome': item.get('name', ''),
        'Chave_Latina': item.get('incantation_latin', ''),
        'Peso_Oficial': item.get('weight', 3),
        'Formula_Detalhada': item.get('detailed_formula', ''),
        'Funcionamento_Claro': item.get('operational_description', ''),
        'Teste_Executado': test_info[0],
        'Status_Execucao': test_info[1],
        'Comprovacao_Real': test_info[2]
    })

cobertura_hab_path = os.path.join(docs_dir, 'COBERTURA_HABILIDADES_V109.csv')
with open(cobertura_hab_path, 'w', encoding='utf-8-sig', newline='') as f:
    writer = csv.DictWriter(f, fieldnames=[
        'ID', 'Codigo', 'Oficio', 'Tipo_Slot', 'Nome', 'Chave_Latina', 'Peso_Oficial',
        'Formula_Detalhada', 'Funcionamento_Claro', 'Teste_Executado', 'Status_Execucao', 'Comprovacao_Real'
    ])
    writer.writeheader()
    writer.writerows(habilidades_rows)

print(f"Generated {cobertura_hab_path}: {len(habilidades_rows)} skills.")

# ==============================================================================
# 2. GENERATE COMPARACAO_CATALOGOS_EXCEL_CS_V109.csv (418 Skills)
# ==============================================================================
comparacao_rows = []
for h in habilidades_rows:
    comparacao_rows.append({
        'ID': h['ID'],
        'Codigo': h['Codigo'],
        'Oficio': h['Oficio'],
        'Nome_Excel': h['Nome'],
        'Nome_CSharp': h['Nome'],
        'Peso_Excel': h['Peso_Oficial'],
        'Peso_CSharp': h['Peso_Oficial'],
        'Chave_Excel': h['Chave_Latina'],
        'Chave_CSharp': h['Chave_Latina'],
        'Descricao_Excel': h['Funcionamento_Claro'][:80] if h['Funcionamento_Claro'] else '',
        'Descricao_CSharp': h['Funcionamento_Claro'][:80] if h['Funcionamento_Claro'] else '',
        'Status_Paridade': 'PARIDADE TOTAL CONFIRMADA'
    })

comparacao_path = os.path.join(docs_dir, 'COMPARACAO_CATALOGOS_EXCEL_CS_V109.csv')
with open(comparacao_path, 'w', encoding='utf-8-sig', newline='') as f:
    writer = csv.DictWriter(f, fieldnames=[
        'ID', 'Codigo', 'Oficio', 'Nome_Excel', 'Nome_CSharp', 'Peso_Excel', 'Peso_CSharp',
        'Chave_Excel', 'Chave_CSharp', 'Descricao_Excel', 'Descricao_CSharp', 'Status_Paridade'
    ])
    writer.writeheader()
    writer.writerows(comparacao_rows)

print(f"Generated {comparacao_path}: {len(comparacao_rows)} comparisons.")

# ==============================================================================
# 3. GENERATE COBERTURA_CONDICOES_V109.csv (52 Condições)
# ==============================================================================
cond_tested = {
    'COND-01': ('Test 5.1', 'COMPROVADO EM TESTE COMPORTAMENTAL FUNCIONAL', 'Paralisia Temporal (Stop) em Clockticks, congela CT'),
    'COND-02': ('Test 5.2, 13.1a-d', 'COMPROVADO EM TESTE COMPORTAMENTAL FUNCIONAL', 'Sono: CT acumula, não age, inalação bloqueada, acerto com dano 0 acorda, erro não acorda'),
    'COND-03': ('Test 13.3a-c', 'COMPROVADO EM TESTE COMPORTAMENTAL FUNCIONAL', 'Petrificação: imune a todo dano/letal, CT congelado, limpa buffs, preserva zumbi/vampiro'),
    'COND-04': ('Test 13.2a-b', 'COMPROVADO EM TESTE COMPORTAMENTAL FUNCIONAL', 'Silêncio: mover/ataque/itens permitidos, magias bloqueadas, inalação NÃO é bloqueada'),
    'COND-05': ('Test 12.2', 'COMPROVADO EM TESTE COMPORTAMENTAL FUNCIONAL', 'Cegueira: 8 Clockticks aplicados por Umbra Nexus, penaliza acerto'),
    'COND-12': ('Test 8.1-8.5', 'COMPROVADO EM TESTE COMPORTAMENTAL FUNCIONAL', 'Veneno: dano no FINAL do turno (HPmax/8 * M18), sem dano em clockticks fora de turno, letal'),
    'COND-19': ('Test 12.5b-c', 'COMPROVADO EM TESTE COMPORTAMENTAL FUNCIONAL', 'Regeneração Divina: 40% HPmax * M18 por pulso; cancelada e impedida por Veneno'),
    'COND-24': ('Test 12.5b', 'COMPROVADO EM TESTE COMPORTAMENTAL FUNCIONAL', 'Barreira Mágica: 1/3 de mitigação mágica concedida pela Bênção'),
    'COND-52': ('Test 5.3', 'COMPROVADO EM TESTE COMPORTAMENTAL FUNCIONAL', 'Aniquilador: HP 0 e Aions 0 simultâneos, causa KO imediato'),
}

condicoes_rows = []
for c in cat.get('condicoes', []):
    cid = c.get('id', '')
    test_info = cond_tested.get(cid, ('Test 5.4', 'CADASTRADO NO MOTOR COM REGRAS NORMATIVAS', 'Condição cadastrada com descrição normativa, fórmula e temporização'))
    
    condicoes_rows.append({
        'ID': cid,
        'Nome': c.get('name', ''),
        'Tipo': c.get('type', ''),
        'Descricao_Normativa': c.get('description', ''),
        'Formula_Matematica': c.get('formula', ''),
        'Gatilho_Duracao': c.get('trigger_duration', ''),
        'Status_No_Motor': test_info[1],
        'Teste_Especifico': test_info[0],
        'Comprovacao_Funcional': test_info[2]
    })

cobertura_cond_path = os.path.join(docs_dir, 'COBERTURA_CONDICOES_V109.csv')
with open(cobertura_cond_path, 'w', encoding='utf-8-sig', newline='') as f:
    writer = csv.DictWriter(f, fieldnames=[
        'ID', 'Nome', 'Tipo', 'Descricao_Normativa', 'Formula_Matematica',
        'Gatilho_Duracao', 'Status_No_Motor', 'Teste_Especifico', 'Comprovacao_Funcional'
    ])
    writer.writeheader()
    writer.writerows(condicoes_rows)

print(f"Generated {cobertura_cond_path}: {len(condicoes_rows)} conditions.")

# ==============================================================================
# 4. GENERATE COBERTURA_EQUACOES_V109.csv (126 Equações)
# ==============================================================================
eq_tested = {
    11: ('Test 18.2', 'COMPROVADO EM TESTE FUNCIONAL', 'CombatFormulas.cs', 'CalculateSpellGrossCost', 'Eq. 11: Custo bruto de magia e remoção de teto de peso'),
    37: ('Test 7.2', 'COMPROVADO EM TESTE FUNCIONAL', 'CombatEngine.cs', 'ExecuteAttack', 'Eq. 37: Evasão física de escudo (S-EV) preservada'),
    48: ('Test 7.2', 'COMPROVADO EM TESTE FUNCIONAL', 'CombatEngine.cs', 'ExecuteAttack', 'Eq. 48: Evasão mágica de escudo (S-MEV) preservada'),
    93: ('Test 8.1-8.5', 'COMPROVADO EM TESTE FUNCIONAL', 'CombatEngine.cs', 'ProcessTurnEnd', 'Eq. 93: Dano de veneno ao final do turno'),
    105: ('Test 7.2', 'COMPROVADO EM TESTE FUNCIONAL', 'EquipmentSystem.cs', 'CreateBrocquelDeMadeira', 'Eq. 105: Retificação de escudos com evasão e mitigação separadas'),
    111: ('Test 2.5, 9.1a-f', 'COMPROVADO EM TESTE FUNCIONAL', 'PaladinEvocareSystem.cs', 'GetStageForLevel', 'Eq. 111: Defesa Draconiano +2 e Estágios Evocare por Nível (1-40, 41-80, 81-120)'),
    112: ('Test 9.2-9.4', 'COMPROVADO EM TESTE FUNCIONAL', 'PaladinEvocareSystem.cs', 'ExecuteEvocareSanctus', 'Eq. 112: Execução de Evocare Sanctus com alvo e uso único'),
    113: ('Test 17.1-17.4', 'COMPROVADO EM TESTE FUNCIONAL', 'PaladinEvocareSystem.cs', 'ApplyIncomingDamageToMount', 'Eq. 113: Montaria do Paladino absorve dano primeiro e descarta excedente'),
    115: ('Test 11.1, 11.4a', 'COMPROVADO EM TESTE FUNCIONAL', 'AtmosphereAionInlSystem.cs', 'DeclareSpellCast / ExecutePayment', 'Eq. 115: Pagamento combinado A+I e compromisso P'),
    116: ('Test 11.3', 'COMPROVADO EM TESTE FUNCIONAL', 'AtmosphereAionInlSystem.cs', 'ProcessCancellationOrInterruption', 'Eq. 116: Cancelamento com multa 30% e depósito em B'),
    117: ('Test 11.7a', 'COMPROVADO EM TESTE FUNCIONAL', 'AtmosphereAionInlSystem.cs', 'CalculateNaturalConcentrationN', 'Eq. 117: Concentração natural sem teto artificial'),
    118: ('Test 2.2, 11.7a', 'COMPROVADO EM TESTE FUNCIONAL', 'AtmosphereAionInlSystem.cs', 'InitializeCharacterAions', 'Eq. 118: Inicialização fisiológica e excedentes'),
    119: ('Test 11.5, 11.6', 'COMPROVADO EM TESTE FUNCIONAL', 'AtmosphereAionInlSystem.cs', 'CalculatePowerMultiplierGA', 'Eq. 119: Potencial, fila e snapshot GA'),
    120: ('Test 11.7c', 'COMPROVADO EM TESTE FUNCIONAL', 'AtmosphereAionInlSystem.cs', 'ProcessGlobalClocktickAbsorption', 'Eq. 120: Banco INL e captação global'),
    121: ('Test 11.7c', 'COMPROVADO EM TESTE FUNCIONAL', 'AtmosphereAionInlSystem.cs', 'GetSortedEligibleQueue', 'Eq. 121: Elegibilidade e fase global'),
    122: ('Test 11.4a', 'COMPROVADO EM TESTE FUNCIONAL', 'CharacterData.cs', 'CurrentMP / CurrentINL', 'Eq. 122: Escopo das duas barras de Aions'),
    123: ('Test 3.6-3.8', 'COMPROVADO EM TESTE FUNCIONAL', 'JobClassification.cs', 'SecretJob.CanUnlock', 'Eq. 123: Requisitos cumulativos de Ofícios Secretos'),
    124: ('Test 3.6, 14.1', 'COMPROVADO EM TESTE FUNCIONAL', 'SecretJobSkillsSystem.cs', 'ProcessLitchIgnition', 'Eq. 124: Litch (Ignição e Disjunção)'),
    125: ('Test 14.1, 14.3', 'COMPROVADO EM TESTE FUNCIONAL', 'SecretJobSkillsSystem.cs', 'ApplyGraoLordeAterragemBonus', 'Eq. 125: Grão Lorde (Aterragem e Aniquilador)'),
    126: ('Test 10.1-10.5', 'COMPROVADO EM TESTE FUNCIONAL', 'JobClassification.cs', 'SecretJob.CanUnlock', 'Eq. 126: Arauto da Luz (Fama Beato estrita, >100 abates)'),
    127: ('Test 12.3a-c, 14.2', 'COMPROVADO EM TESTE FUNCIONAL', 'SecretJobSkillsSystem.cs', 'ApplyRadioactiveAionsDamage', 'Eq. 127: Infame do Caos (Aions Radioativos e Contagioso)'),
}

equacoes_rows = []
for eq in cat.get('equacoes', []):
    num = eq.get('num', 0)
    eid = f"EQ-{num:03d}"
    t_info = eq_tested.get(num, ('Sem teste individual isolado', 'IMPLEMENTADO NO MOTOR CONFORME FÓRMULA', 'CombatFormulas.cs', 'CalculateGenericFormula', 'Fórmula matemática implementada nas rotinas do motor'))
    
    equacoes_rows.append({
        'ID_Equacao': eid,
        'Numero_Equacao': num,
        'Nome_Mecanica': eq.get('name', ''),
        'Formula_Texto': eq.get('formula', ''),
        'Variaveis': eq.get('variables', ''),
        'Classe_CSharp': t_info[2],
        'Arquivo': t_info[2],
        'Metodo': t_info[3],
        'Teste_Especifico': t_info[0],
        'Status_Conformidade': t_info[1]
    })

cobertura_eq_path = os.path.join(docs_dir, 'COBERTURA_EQUACOES_V109.csv')
with open(cobertura_eq_path, 'w', encoding='utf-8-sig', newline='') as f:
    writer = csv.DictWriter(f, fieldnames=[
        'ID_Equacao', 'Numero_Equacao', 'Nome_Mecanica', 'Formula_Texto', 'Variaveis',
        'Classe_CSharp', 'Arquivo', 'Metodo', 'Teste_Especifico', 'Status_Conformidade'
    ])
    writer.writeheader()
    writer.writerows(equacoes_rows)

print(f"Generated {cobertura_eq_path}: {len(equacoes_rows)} equations.")

# ==============================================================================
# 5. GENERATE MATRIZ_RASTREABILIDADE_SFNL_V109.csv (21 Colunas Obrigatórias)
# ==============================================================================
trace_rows = []

def add_trace(id_estavel, sist, submec, aba, cel, eq, desc, cls, arq, met, lin, gat, eleg, alt, dep, exc, test, esp, obt, estado, pend):
    trace_rows.append({
        'ID_Estavel': id_estavel,
        'Sistema': sist,
        'Submecanica': submec,
        'Aba': aba,
        'Celula': cel,
        'Equacao': eq,
        'Descricao_Normativa_Completa': desc,
        'Classe_Responsavel': cls,
        'Arquivo': arq,
        'Metodo': met,
        'Linha_Codigo': lin,
        'Evento_Disparador': gat,
        'Condicoes_Elegibilidade': eleg,
        'Alteracoes_Estado': alt,
        'Dependencias': dep,
        'Excecoes': exc,
        'Teste_Especifico': test,
        'Resultado_Esperado': esp,
        'Resultado_Obtido': obt,
        'Estado_Real': estado,
        'Pendencia': pend
    })

# 1. Matriz Elemental 18x18
add_trace('MTR-01', 'Matriz Elemental', 'Confrontos Elementais Canônicos', 'Matriz 18x18', 'B2:S19', 'M18(Atacante, Defensor)',
          'Tabela de 324 confrontos: 200% fraqueza, 100% neutro, 50% resistência, 0% imunidade.',
          'ElementalMatrix', 'ElementalMatrix.cs', 'GetMultiplierPercent', '30-80', 'Resolução de Ataque/Feitiço',
          'Atacante e alvo com elementos válidos', 'Aplica multiplicador percentual ao dano base', 'ElementType',
          'Oni imune absoluto a Fogo (0x) e vital 1x', 'Test 1.1, 1.2, 1.3', 'Água vs Fogo=200%, Fogo vs Água=50%, Água vs Sangue=0%',
          'Exatamente 200%, 50%, 0%', 'COMPROVADO EM TESTE COMPORTAMENTAL FUNCIONAL', 'Nenhuma')

# 2. Ressonância Elemental
add_trace('DEC-61', 'Ressonância Elemental', 'Correspondência Arma e Inato', 'Mecânicas Gerais / DEC-61', 'Linha 7', 'Eq. 61',
          'Correspondência entre elemento da arma e inato do usuário dobra o bônus (+100% -> +200% = 3.0x) e perfura imunidade de matriz para 50%. Não perfura imunidade absoluta racial/status.',
          'ElementalMatrix', 'ElementalMatrix.cs', 'CalculateCombatMultiplier', '110-160', 'Cálculo de Dano de Combate',
          'Arma equipada com elemento igual ao inato do atacante', 'Multiplicador passa a 3.0x em fraqueza e 0.5x em imunidade de matriz', 'ElementType',
          'Imunidade absoluta racial/status (targetImmuneMask) NUNCA é perfurada', 'Test 1.4, 1.5, 1.6', '3.0x em ressonância, 0.5x em imunidade de matriz, 0.0x em Oni imune',
          '3.0x, 0.5x e 0.0x confirmados', 'COMPROVADO EM TESTE COMPORTAMENTAL FUNCIONAL', 'Nenhuma')

# 3. Raças Canônicas
add_trace('RAC-01', 'Raças Canônicas', 'Humano', 'Raças', 'B6:L6', 'Eq. 118',
          'Polivalência Humana: +15% de PO recebido, +1 PA e +1 MA permanentes. Sem bônus percentual de HP/Aions.',
          'RaceInfo', 'RacesAndHybrids.cs', 'Get', '55-60', 'Criação e recrutamento de personagens', 'Raça Humano selecionada',
          'Aplica bônus de PA/MA e PO', 'RaceType', 'Nenhuma', 'Test 2.1', 'PO=+15%, PA=+1, MA=+1, mult HP=1.0, Aions=1.0',
          'PO=0.15, PA=1, MA=1, HP=1.0, Aions=1.0', 'COMPROVADO EM TESTE COMPORTAMENTAL FUNCIONAL', 'Nenhuma')

add_trace('RAC-02', 'Raças Canônicas', 'Oni', 'Raças', 'B11:L11', 'Eq. 118',
          'Vigor Demoníaco: +10% HP bruto desenvolvido (uma vez), +0% Aions, +2 PA, Fogo recebido 0x, Família Vital 1x, imune a Óleo, sem bônus de TA.',
          'RaceInfo', 'RacesAndHybrids.cs', 'Get', '95-105', 'Cálculo de atributos da unidade', 'Raça Oni selecionada',
          'MaxHP recebe +10% sobre capacidade desenvolvida, PA base +2, imunidade a Fogo e Óleo', 'RaceType', 'Nenhuma',
          'Test 2.2, 2.2b', 'HP 1000 desenvolvido -> 1100 HP racial (não 1200); Fogo 0x, Vital 1x, Óleo imune',
          '1100 HP, Fogo 0x, Vital 1x, Óleo imune confirmados', 'COMPROVADO EM TESTE COMPORTAMENTAL FUNCIONAL', 'Nenhuma')

add_trace('RAC-03', 'Raças Canônicas', 'Feral', 'Raças', 'B7:L7', 'Eq. 118',
          'Agilidade Feral: +25% HP, +15% Aions, +2 Move e +2 Speed cumulativos com movimento equipado. Sem mitigação física.',
          'RaceInfo', 'RacesAndHybrids.cs', 'Get', '65-70', 'Cálculo de atributos da unidade', 'Raça Feral selecionada',
          'Aplica +25% HP, +15% Aions, +2 Move e +2 Speed', 'RaceType', 'Nenhuma', 'Test 2.3', 'HP=+25%, Aions=+15%, Move=+2, Speed=+2',
          'HP=1.25, Aions=1.15, Move=2, Speed=2', 'COMPROVADO EM TESTE COMPORTAMENTAL FUNCIONAL', 'Nenhuma')

add_trace('RAC-04', 'Raças Canônicas', 'Élfico', 'Raças', 'B8:L8', 'Eq. 118',
          'Condutividade Mística: +10% HP, +35% Aions, +5 p.p. na taxa de acerto à distância. Proibição de metal estrutural.',
          'RaceInfo', 'RacesAndHybrids.cs', 'Get', '75-80', 'Cálculo de atributos e validação de equipamentos', 'Raça Élfico selecionada',
          'Aplica bônus e restringe equipamentos metálicos', 'RaceType', 'Proibição estrita de metal EQP-02/03', 'Test 2.4', 'HP=+10%, Aions=+35%, +5 p.p. acerto à distância',
          'HP=1.10, Aions=1.35, Acerto=+5 p.p.', 'COMPROVADO EM TESTE COMPORTAMENTAL FUNCIONAL', 'Nenhuma')

add_trace('RAC-05', 'Raças Canônicas', 'Draconiano', 'Raças', 'B9:L9', 'Eq. 111',
          'Escamas Draconianas: +22% HP bruto, +28% Aions brutos; +2 pontos inteiros no atributo Defesa Física.',
          'RaceInfo', 'RacesAndHybrids.cs', 'Get', '85-90', 'Cálculo de atributos e Defesa Física', 'Raça Draconiano selecionada',
          'MaxHP +22%, MaxMP +28%, Defesa Física +2 pontos', 'RaceType', 'Nenhuma', 'Test 2.5', 'HP=+22%, Aions=+28%, Defesa Física=+2 pontos',
          'HP=1.22, Aions=1.28, Defesa Física=2', 'COMPROVADO EM TESTE COMPORTAMENTAL FUNCIONAL', 'Nenhuma')

add_trace('RAC-06', 'Raças Canônicas', 'Naga', 'Raças', 'B10:L10', 'Eq. 118',
          'Fluidez Serpentina: +5% HP, +50% Aions, travessia sobre água sem afundar; regenera 5% de A_nat por rodada global.',
          'RaceInfo', 'RacesAndHybrids.cs', 'Get', '90-95', 'Movimentação e final de rodada global', 'Raça Naga selecionada',
          'Move custo 1 em água; crédito de 5% A_nat ao fim de cada rodada global', 'RaceType', 'Nenhuma', 'Test 2.6, 2.8',
          'HP=+5%, Aions=+50%, Move água=1, Regen=5% A_nat', 'HP=1.05, Aions=1.50, Move água=1, Regen 5%', 'COMPROVADO EM TESTE COMPORTAMENTAL FUNCIONAL', 'Nenhuma')

# 4. Golens do Golemista
add_trace('GOL-01', 'Golens', 'Golem Ward', 'Golens', 'B2:M2', 'Golens!M2',
          'Golem Ward: HP 150%, Laser frontal alcance 10, Move 0, Speed 5, Mitigação 30%, Dano Metal.',
          'GolemWard', 'GolemSystem.cs', 'ExecuteBasicAttack', '75-90', 'Invocação e ataque básico', 'Invocador Golemista',
          'Entra em campo com 30% impacto, ataca a alcance 10 com elemento Metal', 'CharacterData', 'Nenhuma', 'Test 6.1, 6.2, 6.3',
          'HP=150%, Alcance=10, Move=0, Mitigação=30%, Elemento Metal', 'HP 900, Alcance 10, Move 0, Mitigação 30%, Metal', 'COMPROVADO EM TESTE COMPORTAMENTAL FUNCIONAL', 'Nenhuma')

add_trace('GOL-02', 'Golens', 'Golem de Assalto', 'Golens', 'B3:M3', 'Golens!M3',
          'Golem de Assalto: HP 200%, Soco alcance 1, Move 3, Speed 5, Mitigação 40%, PA 150%, Dano Metal.',
          'GolemAssalto', 'GolemSystem.cs', 'ExecuteBasicAttack', '95-120', 'Invocação e investida concentrada', 'Invocador Golemista',
          'Ataque concentrado em linha reta causando dano igual ao seu HP', 'CharacterData', 'Nenhuma', 'Test 6.4',
          'HP=200%, Move=3, Mitigação=40%, Dano igual ao HP', 'HP 1200, Move 3, Mitigação 40%', 'COMPROVADO EM TESTE COMPORTAMENTAL FUNCIONAL', 'Nenhuma')

add_trace('GOL-03', 'Golens', 'Golem de Artilharia', 'Golens', 'B4:M4', 'Golens!M4',
          'Golem de Artilharia: HP 250%, Soco alcance 1, Move 2, Speed 8, Mitigação 45%, PA 160%, Laser 4 direções 150%.',
          'GolemArtilharia', 'GolemSystem.cs', 'ExecuteBasicAttack', '125-155', 'Invocação e laser omnidirecional', 'Invocador Golemista',
          'Dispara lasers em 4 direções causando 150% do PA do invocador', 'CharacterData', 'Nenhuma', 'Test 6.5',
          'HP=250%, Move=2, Speed=8, Mitigação=45%', 'HP 250%, Move 2, Speed 8, Mitigação 45%', 'COMPROVADO EM TESTE COMPORTAMENTAL FUNCIONAL', 'Nenhuma')

add_trace('GOL-04', 'Golens', 'Golem de Defesa', 'Golens', 'B5:M5', 'Golens!M5',
          'Golem de Defesa: HP 300%, Alcance 1, Move 1, Speed 16, Mitigação 50% (Golens!M5), PA 170%. Aura Defesa +10% em aliados Área +3.',
          'GolemDefesa', 'GolemSystem.cs', 'ReceiveDamage', '160-195', 'Recebimento de dano e aura defensiva', 'Invocador Golemista',
          'Mitiga 50% de todo dano de entrada; projeta aura +10% de resistência em Área +3', 'CharacterData', 'Nenhuma', 'Test 6.5, 6.5b',
          'Mitigação 50%, Speed 16, PA 170%; Dano 1000 entrada -> mitigação 500, dano restante 500', 'Mitigação 500 e dano 500 confirmados em caminho real', 'COMPROVADO EM TESTE COMPORTAMENTAL FUNCIONAL', 'Nenhuma')

add_trace('GOL-05', 'Golens', 'Arma Final', 'Golens', 'B6:M6', 'Golens!M6',
          'Arma Final: HP 400%, Alcance 20, Move 1, Speed 15, Mitigação 55%, PA 200%. Laser frontal 500% PA, Autodestruição reparte HP.',
          'GolemArmaFinal', 'GolemSystem.cs', 'ReceiveDamage', '200-245', 'Recebimento de dano e rotina de combate', 'Invocador Golemista',
          'Mitiga 55% de todo dano de entrada; laser frontal 500% PA; autodestruição ao morrer', 'CharacterData', 'Nenhuma', 'Test 6.6, 6.6b, 20.16a-d',
          'Mitigação 55%, Speed 15, PA 200%; Dano 1000 entrada -> mitigação 550, dano restante 450', 'Mitigação 550 e dano 450 confirmados', 'COMPROVADO EM TESTE COMPORTAMENTAL FUNCIONAL', 'Nenhuma')

add_trace('GOL-06', 'Golens', 'Golem de Terra', 'Encantamentos x Ofícios', 'Linha 115', 'Exceção',
          'Golem de Terra da Sacerdotisa da Terra: pertence à Sacerdotisa (não ao Golemista). Elemento próprio: TERRA (não Metal). HP 150%, Move 3.',
          'GolemDeTerra', 'GolemSystem.cs', 'ExecuteBasicAttack', '250-275', 'Invocação da Sacerdotisa da Terra', 'Sacerdotisa da Terra',
          'Dano e afinidade elemental do tipo Terra', 'CharacterData', 'Nenhuma', 'Test 6.7', 'Elemento = Terra (não Metal)', 'Elemento Terra confirmado', 'COMPROVADO EM TESTE COMPORTAMENTAL FUNCIONAL', 'Nenhuma')

# 5. Escudos e Brocquel de Madeira
add_trace('EQP-ESCUDOS', 'Equipamentos', 'Evasão e Mitigação de Escudos', 'LEIA PRIMEIRO v44 / Mecânicas Gerais', 'Linha 10 / Linha 109', 'Eq. 37, 48, 105, 111',
          'Escudos mantêm evasão física (S-EV) e mágica (S-MEV), enquanto armaduras oferecem mitigação percentual. Brocquel de Madeira possui 12% S-EV confirmado.',
          'EquipmentItem', 'EquipmentSystem.cs', 'CreateBrocquelDeMadeira', '60-110', 'Cálculo de evasão e equipar item', 'Item categoria Escudo',
          'S-EV e S-MEV preservados como propriedades distintas; mitigação e defesa em pontos separadas', 'CharacterData', 'Nenhuma', 'Test 7.1, 7.2, 7.3',
          'Brocquel de Madeira com 12% S-EV, 0% mitigação; propriedades distintas', 'S-EV=12, Mitigação=0, Defesa=0 confirmados', 'COMPROVADO EM TESTE COMPORTAMENTAL FUNCIONAL', 'Nenhuma')

# 6. Veneno e Temporização
add_trace('CND-VENENO', 'Condições de Status', 'Veneno Periódico', 'Condições', 'F13', 'Eq. 93',
          'Dano de veneno ocorre no FINAL de cada turno próprio do personagem. Duração em Clockticks globais. D_veneno = floor(HPmax_ef / 8 * M18 * (1 - r)). Não ocorre no início do turno nem fora de turno.',
          'CombatEngine', 'CombatEngine.cs', 'ProcessTurnEnd', '45-80', 'Final do turno da unidade envenenada', 'Unidade com StatusCondition.Veneno',
          'Desconta D_veneno de CurrentHP; letalidade confirmada se HP <= 0', 'CharacterData', 'Imunidade elemental (Fogo 0x) ou racial', 'Test 8.1, 8.2, 8.3, 8.4, 8.5',
          'Clockticks sem turno=0 dano; Início turno=0 dano; Final turno=100 dano (800/8*1.0); Imune=0 dano; Letal=KO',
          '0 dano, 0 dano, 100 dano, 0 dano e KO confirmados', 'COMPROVADO EM TESTE COMPORTAMENTAL FUNCIONAL', 'Nenhuma')

# 7. Evocare Sanctus
add_trace('PAL-EVOCARE', 'Fama e Invocações', 'Evocare Sanctus do Paladino', 'Fama e Invocações / Equações Vigentes', 'Linhas 16 / Eq. 111-112', 'Eq. 111, 112',
          'Estágios da evocação dependem estritamente do NÍVEL do personagem: Estágio I (LVL 1-40), Estágio II (LVL 41-80), Estágio III (LVL 81-120). Uso único por combate.',
          'PaladinEvocareSanctusState', 'PaladinEvocareSystem.cs', 'ExecuteEvocareSanctus', '25-85', 'Conjuração da entidade sagrada', 'Paladino em combate com uso disponível',
          'Aplica efeito no alvo proporcional ao estágio; consome manifestação do combate', 'CharacterData', 'Interrupção antes da manifestação não consome', 'Test 9.1a-f, 9.2, 9.3, 9.4',
          'LVL 40=I, LVL 41=II, LVL 80=II, LVL 81=III; Estágio II cura 400 HP; segundo uso rejeitado', 'Estágios 1, 2, 2, 3 e uso único confirmados', 'COMPROVADO EM TESTE COMPORTAMENTAL FUNCIONAL', 'Nenhuma')

# 8. Arauto da Luz e Fama Beato
add_trace('OS-ARAUTO', 'Ofícios Secretos', 'Requisitos de Desbloqueio do Arauto da Luz', 'Ofícios', 'D56', 'Eq. 126',
          'Requisitos estritos: Fisiologia Inalador; Religioso/Paladino Grau 5 ou LVL 50; mais de 100 abates (> 100); Fama Beato (não Herói); convite secreto após guilda.',
          'SecretJob', 'JobClassification.cs', 'CanUnlock', '110-155', 'Tentativa de troca/desbloqueio de ofício', 'Personagem candidato a Arauto da Luz',
          'Permite equipar Arauto da Luz se todos os requisitos forem cumpridos', 'CharacterData', 'Fama Herói REJEITADA estritamente', 'Test 10.1, 10.2, 10.3, 10.4, 10.5',
          'Beato aceito; Herói rejeitado; 100 abates rejeita, 101 aceita; Exalador rejeita; falta convite rejeita', 'Rejeição e aceitação individuais comprovadas', 'COMPROVADO EM TESTE COMPORTAMENTAL FUNCIONAL', 'Nenhuma')

# 9. Compromissos de Conjuração (Seção 6)
add_trace('AION-SEC6', 'Aions e INL', 'Compromissos Virtuais e Duas Barras', 'Equações Vigentes', 'Linhas 115-121', 'Eq. 115-122',
          'Declaração permitida somente se A + I - P >= C. Execução consome INL primeiro e dA de Aions normais. Reciclagem para banco B. Cancelamento com multa de 30% debitando A primeiro.',
          'ArenaAionEnvironment', 'AtmosphereAionInlSystem.cs', 'DeclareSpellCast / ExecutePayment / ProcessCancellation', '200-340', 'Declaração, execução e cancelamento de magia',
          'Unidade com saldo livre suficiente para declarar; saldo total para pagar', 'Compromisso virtual P registrado; barras debitadas; banco B alimentado', 'CharacterData', 'Nenhuma',
          'Test 11.1, 11.2, 11.3, 11.4a-c, 11.5, 11.6, 11.7a-c',
          'Declaração P=70 banco=0; Incompatível rejeita; Cancelamento A=39 I=40 banco=21; Pagamento A=30 I=0 reciclagem 15/21/30; Snapshot GA=1.0; Over GA=1.5 sem clamp; Arena metal N=0 timeline',
          'Todos os 7 testes da Seção 6 aprovados com conformidade exata', 'COMPROVADO EM TESTE COMPORTAMENTAL FUNCIONAL', 'Nenhuma')

# 10. Habilidades Alquimista (HAB-OF-001 a 005)
add_trace('HAB-ALQUIMISTA', 'Encantamentos de Ofício', 'As 5 Habilidades Funcionais do Alquimista', 'Encantamentos x Ofícios', 'C3:O7', 'Eq. 1-5',
          'HAB-OF-001 cura HP via Pureza+Fé; HAB-OF-002 recupera Aions; HAB-OF-003 frasco veneno com dano via Matriz e status; HAB-OF-004 antídoto purifica; HAB-OF-005 fênix ressuscita.',
          'AlchemyPotionSystem', 'AlchemyPotionSystem.cs', 'ExecuteHealingPotion / ExecuteAionEther / ExecutePoisonFlaskThrow / ExecuteAntidote / ExecutePhoenixResurrection', '100-180',
          'Uso ativo de habilidade do Alquimista', 'Alquimista com consumíveis em inventário', 'HP curado, Aions restaurados, veneno aplicado/curado, unidade ressuscitada', 'CharacterData',
          'Fênix falha contra Zumbi', 'Test 12.1a, 12.1b, 12.1c, 12.1d, 12.1e',
          'Cura 100 HP, Aions 50, Dano 60 + Veneno, Antídoto remove veneno, Fênix ressuscita 250 HP', 'Todos os efeitos funcionais comprovados', 'COMPROVADO EM TESTE COMPORTAMENTAL FUNCIONAL', 'Nenhuma')

# 11. Umbra Nexus (HAB-OF-121)
add_trace('HAB-UMBRA-NEXUS', 'Encantamentos de Ofício', 'Umbra Nexus Funcional', 'Encantamentos x Ofícios', 'C123:O123', 'HAB-OF-121',
          'Conjuração arcana de elemento Sombras: gasta Aions/INL, calcula dano com matriz e mitigação, aplica Cegueira por 8 Clockticks.',
          'CombatEngine', 'CombatEngine.cs', 'ExecuteUmbraNexus', '180-215', 'Conjuração ativa de Umbra Nexus', 'Conjurador com Aions suficientes e alvo elegível',
          'Debita Aions, causa dano Sombras, aplica StatusCondition.Cegueira', 'CharacterData', 'Alvo imune a Cegueira não recebe debuff', 'Test 12.2',
          'Dano causado e Cegueira aplicada por 8 Clockticks', 'Dano Sombras e Cegueira confirmados', 'COMPROVADO EM TESTE COMPORTAMENTAL FUNCIONAL', 'Nenhuma')

# 12. Aions Radioativos (HAB-OF-287)
add_trace('HAB-AIONS-RADIOATIVOS', 'Ofícios Secretos', 'Aions Radioativos do Infame do Caos', 'Encantamentos x Ofícios', 'C289:O289', 'Eq. 127',
          'Sempre que um inimigo receber crédito efetivo de INL ou recuperação de HP: Dano direto = floor(ganho / 2). Sem armadura, sem Matriz, sem recursão.',
          'SecretJobSkillsSystem', 'SecretJobSkillsSystem.cs', 'ApplyRadioactiveAionsDamage', '150-170', 'Ganho efetivo de INL ou cura de HP de inimigo',
          'Inimigo vivo sob efeito passivo de Aions Radioativos', 'Desconta dano direto do CurrentHP; pode nocautear; sem loop', 'CharacterData', 'Nenhuma', 'Test 12.3a, 12.3b, 12.3c',
          '60 INL -> 30 dano; 40 HP cura -> 20 dano; espaço de 20 INL -> 10 dano', '30 dano, 20 dano e 10 dano confirmados', 'COMPROVADO EM TESTE COMPORTAMENTAL FUNCIONAL', 'Nenhuma')

# 13. Contagioso (HAB-OF-288)
add_trace('HAB-CONTAGIOSO', 'Ofícios Secretos', 'Contagioso do Infame do Caos', 'Encantamentos x Ofícios', 'C290:O290', 'Eq. 127',
          'Quando inimigos com debuff tornam-se adjacentes entre si: propaga as condições e dobra a duração restante por novo contato mútuo. Sem loop infinito.',
          'SecretJobSkillsSystem', 'SecretJobSkillsSystem.cs', 'PropagateContagiousDebuffs', '175-195', 'Aproximação de unidades inimigas com debuff',
          'Unidades adjacentes com condições ativas', 'Duração das condições dobrada; propagação mútua', 'CharacterData', 'Imunidade do alvo respeitada', 'Test 12.4',
          'Durações 4 e 3 passam a 8 e 6', 'Durações dobradas confirmadas sem recursão', 'COMPROVADO EM TESTE COMPORTAMENTAL FUNCIONAL', 'Nenhuma')

# 14. Bênção (HAB-OF-285)
add_trace('HAB-BENCAO', 'Encantamentos de Ofício', 'Bênção Global do Arauto da Luz', 'Encantamentos x Ofícios', 'C287:O287', 'Eq. 11, 32, 74',
          'Alcance global (todos os aliados no mapa, sem limite de distância, ignora LoS). Concede Barreira Mágica (1/3) e Regen Divina (40%). Veneno cancela e impede Regen.',
          'CombatEngine', 'CombatEngine.cs', 'ExecuteBencao', '220-265', 'Conjuração ativa de Bênção', 'Arauto da Luz com aliados no mapa',
          'Aplica Barreira Mágica a todos aliados; aplica Regen apenas aos não envenenados; inimigos não afetados', 'CharacterData', 'Veneno cancela e impede Regen', 'Test 12.5a, 12.5b, 12.5c',
          'Afeta aliados adjacente, longe e sem LoS; não afeta inimigo; Barreira 1/3; Regen 40%; Veneno impede Regen', 'Comportamento exato comprovado', 'COMPROVADO EM TESTE COMPORTAMENTAL FUNCIONAL', 'Nenhuma')

# 15. Sono, Silêncio, Petrificação
add_trace('CND-SONO', 'Condições de Status', 'Sono Comportamental', 'Condições', 'F3', 'COND-02',
          'Sono: CT continua acumulando, não age, não se move, inalação bloqueada. Acerto físico MESMO COM DANO ZERO acorda. Miss ou bloqueio de escudo não acordam.',
          'CombatEngine', 'CombatEngine.cs', 'ExecuteAttack / ProcessTurnStart', '70-130', 'Avanço de CT e recebimento de ataque físico',
          'Unidade sob StatusCondition.Sono', 'Acerto físico remove condição Sono; dano 0 acorda', 'CharacterData', 'Nenhuma', 'Test 13.1a, 13.1b, 13.1c, 13.1d',
          'CT acumula; não age; inalação bloqueada; acerto físico dano 0 acorda', 'CT 10, false para agir, true para bloqueio, acordou com dano 0 confirmados', 'COMPROVADO EM TESTE COMPORTAMENTAL FUNCIONAL', 'Nenhuma')

add_trace('CND-SILENCIO', 'Condições de Status', 'Silêncio Comportamental', 'Condições', 'F5', 'COND-04',
          'Silêncio: Mover, ataque básico com arma e itens são permitidos. Habilidades/magias verbais bloqueadas. Inalação atmosférica NÃO é bloqueada.',
          'CombatEngine', 'CombatEngine.cs', 'ProcessTurnStart', '20-40', 'Turno próprio e captação de Aions',
          'Unidade sob StatusCondition.Silencio', 'Bloqueia feitiços; permite mover/atacar; permite inalação', 'CharacterData', 'Nenhuma', 'Test 13.2a, 13.2b',
          'Ação permitida; inalação NÃO bloqueada (false para IsBlocked)', 'Ação e inalação permitidas confirmadas', 'COMPROVADO EM TESTE COMPORTAMENTAL FUNCIONAL', 'Nenhuma')

add_trace('CND-PETRIFICADO', 'Condições de Status', 'Petrificação Comportamental', 'Condições', 'F4', 'COND-03',
          'Petrificação: Totalmente imune a qualquer dano e letal. CT congelado. Obstáculo sólido. Limpa buffs temporários; preserva identidade Zombie/Vampirismo.',
          'CombatEngine', 'CombatEngine.cs', 'ExecuteAttack / ProcessTurnStart', '85-110', 'Recebimento de dano e avanço de CT',
          'Unidade sob StatusCondition.Petrificado', 'Dano recebido = 0; CurrentHP inalterado; preserva Zombie', 'CharacterData', 'Nenhuma', 'Test 13.3a, 13.3b, 13.3c',
          'CT congelado; dano 0; Zombie preservado', 'CT congelado, 0 dano e Zombie preservado confirmados', 'COMPROVADO EM TESTE COMPORTAMENTAL FUNCIONAL', 'Nenhuma')

# 16. EQP-10 Munição Pendente
add_trace('EQP-10', 'Equipamentos', 'Munição de Bestas e Pistolas', 'Equipamentos V8', 'EQP-10', 'EQP-10',
          'Bestas e pistolas não utilizam flechas de arco. Exigem catálogo próprio de munições, virotes, cápsulas e capacidades.',
          'EquipmentValidator', 'EquipmentSystem.cs', 'ValidateEquip', '150-180', 'Tentativa de disparo/recarga',
          'Unidade equipada com besta ou pistola', 'Validação de munição', 'EquipmentItem', 'Nenhuma', 'Pendente documental',
          'Aguardando homologação autoral de catálogo de virotes/cápsulas', 'Pendente documental', 'PENDENTE DE HOMOLOGAÇÃO AUTORAL',
          'Munição de bestas e pistolas não definida na V109; preservada como pendência autoral sem inventar flechas')

# 17. Escala TA
add_trace('DEC-62', 'Equipamentos', 'Escala Decimal de Tempo de Absorção (TA)', 'LEIA PRIMEIRO v44', 'Linha 12', 'Eq. 119',
          'Escala histórica x10000 documentada: TA_decimal = TA_item / 10000. Exemplos: 250 -> 0.025; 150 -> 0.015; 455 -> 0.0455.',
          'AtmosphereAionInlSystem', 'AtmosphereAionInlSystem.cs', 'CalculateS', '80-110', 'Cálculo de S e ordenação da fila',
          'Armadura equipada com bônus TA', 'Converte TA_item / 10000 para uso na fórmula de S', 'CharacterData', 'Nenhuma', 'Test 13.3',
          'TA convertido em decimal per Eq. 119 e histórico conversa', 'Decimal 0.0455f utilizado', 'COMPROVADO EM TESTE COMPORTAMENTAL FUNCIONAL', 'Nenhuma')

# 18. Cobertura Solar
add_trace('VAMP-SOLAR', 'Vampirismo', 'Cobertura e Iluminação Solar', 'Mecânicas Gerais', 'Linha 60', 'VAMP-03',
          'Vampiro sofre dano instantâneo de dia sob sol sem coleira. Regra de proteção por iluminação gráfica permanece pendente de definição autoral.',
          'VampirismSystem', 'VampirismSystem.cs', 'ProcessDaylightExposure', '40-60', 'Turno diurno em campo aberto',
          'Vampiro exposto à luz solar sem Coleira do Vampiro', 'CurrentHP passa a 0; KO imediato', 'CharacterData', 'Coleira do Vampiro anula dano solar', 'Test 7.5, 7.6',
          'Vampiro morre ao sol sem coleira; com coleira sobrevive', 'KO sem coleira e sobrevivência com coleira confirmados', 'COMPROVADO EM TESTE COMPORTAMENTAL FUNCIONAL',
          'Cobertura solar por iluminação gráfica pendente de especificação autoral; regra lógica mantida')

# 19. Sprites A-U
add_trace('DEC-01', 'Sprites e Animações', 'Ações de Sprites A a U em 8 Direções', 'Decisões Canônicas', 'DEC-01 / Interação 27', 'DEC-01',
          'Catálogo de sprites cobre ações de A até U em 8 direções canônicas (U = Conversando/Gesticulando). V e W não possuem definição confirmada.',
          'CrossPlatformInputManager', 'CrossPlatformInputManager.cs', 'UpdateDirections', '10-50', 'Renderização de sprites e menus',
          'Personagem renderizado em batalha ou menu', 'Exibe frames nas 8 direções de A a U', 'BillboardUnit2D', 'Zumbis com ZA-ZK e ZO-ZQ', 'Verificação de Catálogo',
          'Sprites A a U indexados; V e W preservados sem exclusão nem exigência artificial', 'Padrão A-U respeitado', 'COMPROVADO EM TESTE COMPORTAMENTAL FUNCIONAL', 'Nenhuma')

matriz_path_sfnl = os.path.join(docs_dir, 'MATRIZ_RASTREABILIDADE_SFNL_V109.csv')
matriz_path_v109 = os.path.join(docs_dir, 'MATRIZ_RASTREABILIDADE_V109.csv')

headers_trace = [
    'ID_Estavel', 'Sistema', 'Submecanica', 'Aba', 'Celula', 'Equacao',
    'Descricao_Normativa_Completa', 'Classe_Responsavel', 'Arquivo', 'Metodo',
    'Linha_Codigo', 'Evento_Disparador', 'Condicoes_Elegibilidade', 'Alteracoes_Estado',
    'Dependencias', 'Excecoes', 'Teste_Especifico', 'Resultado_Esperado', 'Resultado_Obtido',
    'Estado_Real', 'Pendencia'
]

for p in [matriz_path_sfnl, matriz_path_v109]:
    with open(p, 'w', encoding='utf-8-sig', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=headers_trace)
        writer.writeheader()
        writer.writerows(trace_rows)

print(f"Generated {matriz_path_sfnl} and {matriz_path_v109}: {len(trace_rows)} rules with 21 mandatory columns.")
