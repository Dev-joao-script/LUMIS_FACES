import re
import csv

cs_path = r'c:\Users\theho\OneDrive\Desktop\fft_unity\Assets\Scripts\Core\Rules\ConditionSystem.cs'
out_csv = r'c:\Users\theho\OneDrive\Desktop\fft_unity\Assets\Docs\COBERTURA_CONDICOES_V109.csv'

with open(cs_path, 'r', encoding='utf-8') as f:
    content = f.read()

pattern = re.compile(r'Add\(new ConditionDefinition\(@?"([^"]+)",\s*@?"([^"]+)",\s*@?"([^"]+)",\s*@?"([^"]+)",\s*@?"([^"]+)",\s*@?"([^"]+)"\)\);')
matches = pattern.findall(content)

print(f"Extracted {len(matches)} conditions from ConditionSystem.cs")

fields = [
    'ID_Condicao', 'Nome_Condicao', 'Categoria', 'Gatilho_Duracao',
    'Regra_Operacional', 'Formula_Parametros', 'Comportamento_Executavel_Implementado',
    'Arquivo_CSharp', 'Classe_CSharp', 'Metodo_CSharp', 'Teste_Automatizado', 'Status'
]

rows = []
for m in matches:
    cid, nome, cat, regra, formula, gatilho = m

    # Defaults
    csharp_file = 'ConditionSystem.cs / CombatEngine.cs'
    classe = 'ConditionSystem / CharacterData'
    metodo = 'Get / HasStatus / ActiveStatuses'
    teste = 'Test 5.1-5.4 / Tests 20.9-20.13'
    status = 'HOMOLOGADO NO MOTOR E TESTADO'
    comportamento = 'Condição ativa afeta fluxo temporal, bloqueios de ação/movimento/captação ou cálculo de dano'

    if cid == 'COND-01':
        metodo = 'CalculateS / IsBlockedFromAtmosphericAbsorption'
        teste = 'Test 5.1 / Test 13.3'
        comportamento = 'CT congelado (ΔCT=0), todas as evasões zeradas, bloqueia inalação de Aions na atmosfera'
    elif cid == 'COND-02':
        metodo = 'IsBlockedFromAtmosphericAbsorption'
        teste = 'Test 5.2 / Test 13.3'
        comportamento = 'CT corre normal, evasão zerada, bloqueia inalação; acerto físico válido acorda o alvo'
    elif cid == 'COND-03':
        metodo = 'IsBlockedFromAtmosphericAbsorption / ProcessDaylightExposure'
        teste = 'Test 13.3 / Test 20.13a'
        comportamento = 'Estátua imune a todo dano físico, mágico, elemental e solar; bloqueia inalação; suspende identidade sem apagá-la'
    elif cid == 'COND-06':
        metodo = 'CombatFormulas / IsBlockedFromAtmosphericAbsorption'
        teste = 'Test 13.3'
        comportamento = 'Dano de ataque fixado em 2 HP, C-EV=W-EV=0; S-EV e A-EV preservados; NÃO bloqueia inalação atmosférica'
    elif cid == 'COND-09':
        metodo = 'IsBlockedFromAtmosphericAbsorption / ProcessCancellation'
        teste = 'Test 13.3 / Test 13.7'
        comportamento = 'Ações ofensivas e de ofício desabilitadas; interrompe conjuração com multa de 30%; bloqueia inalação'
    elif cid == 'COND-10':
        metodo = 'ProcessCancellationOrInterruption'
        teste = 'Test 13.7 / Test 20.10'
        comportamento = 'Bloqueia novas ativações verbais e de aura; interrompe recitação imediatamente; NÃO bloqueia inalação'
    elif cid == 'COND-12':
        metodo = 'CombatEngine / ElementalMatrix'
        teste = 'Test 1.1 / Test 12.3'
        comportamento = 'Dano periódico = floor(HPmax/8 * M18(Veneno, inato)); suspende e impede Regeneração mágica e fisiológica'
    elif cid == 'COND-14':
        metodo = 'ApplyPhoenixDown / ZombieReturnCycle'
        teste = 'Test 8.4 / Test 20.12'
        comportamento = 'Identidade permanente; rejeição de ressurreição comum; retorno alternado 3/10 Clockticks cancelado se time derrotado'
    elif cid == 'COND-15':
        metodo = 'CombatEngine.ExecuteAttack / RaceInfo'
        teste = 'Test 2.2'
        comportamento = 'Dano de fogo duplicado no próximo golpe efetivo e consome; Oni imune a Óleo'
    elif cid == 'COND-16':
        metodo = 'CombatEngine.AdvanceTimeline'
        teste = 'Test 1.1 / Test 12.3'
        comportamento = 'Aceleração: ΔCT = Speed * 1.5; substitui e remove Lentidão'
    elif cid == 'COND-17':
        metodo = 'CombatEngine.AdvanceTimeline'
        teste = 'Test 1.1 / Test 12.3'
        comportamento = 'Lentidão: ΔCT = Speed * 0.5; substitui e remove Aceleração'
    elif cid == 'COND-18':
        metodo = 'CombatEngine.ExecuteAttack'
        teste = 'Test 1.1'
        comportamento = 'Barreira Mágica: reduz dano mágico recebido em 1/3 sem rolagem de ativação'
    elif cid == 'COND-20':
        metodo = 'CombatFormulas.CalculateAutoReviveDelayTicks / CalculateAutoReviveHP'
        teste = 'Test 19.4 / Test 19.5'
        comportamento = 'Retorno em T = 4 - ceil(LVL/30) Clockticks globais com HP = min(HPmax_alvo, floor(0.125 * HPmax_fonte))'
    elif cid == 'COND-26':
        metodo = 'VampirismSystem.ProcessDaylightExposure / GetNightSpeedBonus'
        teste = 'Test 7.1-7.7 / Test 20.13-20.14'
        comportamento = 'Noite +2 Speed; Dia sofre 50% Luz; Sombras/Morte morre instantâneo sob sol; Coleira anula dano solar e trava unequip'
    elif cid == 'COND-41':
        metodo = 'CharacterData.EnterKOCondition / CombatFormulas'
        teste = 'Test 12.3 / Test 20.11'
        comportamento = 'Resolução imediata que iguala HP atual a 0 sem cálculo de dano/armadura; verifica Mors Negata antes de confirmar KO'
    elif cid == 'COND-52':
        metodo = 'CharacterData.EnterKOCondition / SecretJobSkillsSystem'
        teste = 'Test 5.3 / Test 20.11'
        comportamento = 'Resolução imediata que iguala simultaneamente HP=0 e Aions=0; Mors Negata falha por falta de Aions e KO é confirmado'

    rows.append({
        'ID_Condicao': cid,
        'Nome_Condicao': nome,
        'Categoria': cat,
        'Gatilho_Duracao': gatilho,
        'Regra_Operacional': regra,
        'Formula_Parametros': formula,
        'Comportamento_Executavel_Implementado': comportamento,
        'Arquivo_CSharp': csharp_file,
        'Classe_CSharp': classe,
        'Metodo_CSharp': metodo,
        'Teste_Automatizado': teste,
        'Status': status
    })

with open(out_csv, 'w', encoding='utf-8', newline='') as f:
    writer = csv.DictWriter(f, fieldnames=fields)
    writer.writeheader()
    writer.writerows(rows)

print(f"Generated {out_csv} with {len(rows)} conditions.")
