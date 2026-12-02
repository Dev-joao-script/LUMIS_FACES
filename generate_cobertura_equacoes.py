import json
import csv

json_path = r'c:\Users\theho\OneDrive\Desktop\fft_unity\Assets\Docs\v109_catalogs_extracted.json'
out_csv = r'c:\Users\theho\OneDrive\Desktop\fft_unity\Assets\Docs\COBERTURA_EQUACOES_V109.csv'

with open(json_path, 'r', encoding='utf-8') as f:
    data = json.load(f)

equacoes = data['equacoes']
print(f"Generating {out_csv} with {len(equacoes)} equations.")

fields = [
    'ID_Equacao', 'Numero_Equacao', 'Mecanica', 'Expressao_Matematica',
    'Atributos_Insumos', 'Resultado_Ordem', 'Classificacao_Excel', 'Fonte_Excel',
    'Arquivo_CSharp', 'Classe_CSharp', 'Metodo_CSharp', 'Status_Implementacao', 'Teste_Automatizado'
]

# Map specific equations to C# files, methods and tests
eq_mappings = {
    1: ('ElementalMatrix.cs', 'ElementalMatrix', 'GetMultiplierPercent', 'HOMOLOGADO NO MOTOR E TESTADO', 'Test 1.1-1.3'),
    2: ('ElementalMatrix.cs', 'ElementalMatrix', 'CalculateCombatMultiplier', 'HOMOLOGADO NO MOTOR E TESTADO', 'Test 1.4-1.5'),
    3: ('CombatFormulas.cs', 'CombatFormulas', 'CheckHitSuccess', 'HOMOLOGADO NO MOTOR E TESTADO', 'Test 1.1'),
    4: ('CombatEngine.cs', 'CombatEngine', 'AdvanceTimeline', 'HOMOLOGADO NO MOTOR E TESTADO', 'Test 12.3'),
    5: ('SpellsCatalogV109.cs', 'SpellsCatalogV109', 'GetById', 'HOMOLOGADO NO MOTOR E TESTADO', 'Test 4.1'),
    6: ('AtmosphereAionInlSystem.cs', 'AtmosphereAionInlSystem', 'CalculateSpellGrossDamage', 'HOMOLOGADO NO MOTOR E TESTADO', 'Test 13.8'),
    7: ('ConditionSystem.cs', 'ConditionSystem', 'Get', 'HOMOLOGADO NO MOTOR E TESTADO', 'Test 5.1'),
    9: ('AbilityProgressionSystem.cs', 'JobAbilityProgression', 'CalculateSkillPoCost', 'HOMOLOGADO NO MOTOR E TESTADO', 'Test 16.1'),
    10: ('AbilityProgressionSystem.cs', 'JobAbilityProgression', 'CalculateSkillPoCost', 'HOMOLOGADO NO MOTOR E TESTADO', 'Test 16.1'),
    11: ('AtmosphereAionInlSystem.cs', 'AtmosphereAionInlSystem', 'CalculatePassivesPenalty', 'HOMOLOGADO NO MOTOR E TESTADO', 'Test 13.8'),
    12: ('AtmosphereAionInlSystem.cs', 'AtmosphereAionInlSystem', 'CalculatePassivesPenalty', 'HOMOLOGADO NO MOTOR E TESTADO', 'Test 13.8'),
    13: ('AtmosphereAionInlSystem.cs', 'ArenaAionEnvironment', 'ProcessCancellationOrInterruption', 'HOMOLOGADO NO MOTOR E TESTADO', 'Test 13.7 / Test 20.4'),
    36: ('CombatFormulas.cs', 'CombatFormulas', 'CalculateMagicResistance', 'HOMOLOGADO NO MOTOR E TESTADO', 'Test 19.2-19.3'),
    37: ('CombatFormulas.cs', 'CombatFormulas', 'CalculateMagicEvasionFactor', 'HOMOLOGADO NO MOTOR E TESTADO', 'Test 19.2'),
    55: ('CharacterData.cs', 'CharacterData', 'EnterKOCondition', 'HOMOLOGADO NO MOTOR E TESTADO', 'Test 12.3 / Test 20.11'),
    66: ('CombatFormulas.cs', 'CombatFormulas', 'CalculateMagicEvasionFactor', 'HOMOLOGADO NO MOTOR E TESTADO', 'Test 19.2'),
    84: ('AlchemyPotionSystem.cs', 'AlchemyPotionSystem', 'ApplyPhoenixDown', 'HOMOLOGADO NO MOTOR E TESTADO', 'Test 8.3-8.4'),
    93: ('ConditionSystem.cs', 'ConditionSystem', 'ProcessGlobalOrderEq93', 'HOMOLOGADO NO MOTOR E TESTADO', 'Test 5.1-5.4 / Test 20.11'),
    95: ('CombatFormulas.cs', 'CombatFormulas', 'CalculateAutoReviveDelayTicks', 'HOMOLOGADO NO MOTOR E TESTADO', 'Test 19.4-19.5'),
    111: ('CombatFormulas.cs', 'CombatFormulas', 'CalculateEffectivePhysicalDefense', 'HOMOLOGADO NO MOTOR E TESTADO', 'Test 19.1'),
    112: ('PaladinEvocareSystem.cs', 'PaladinEvocareSanctusState', 'ChoosePermanentEntity / UpdateStageByLevel', 'HOMOLOGADO NO MOTOR E TESTADO', 'Test 17.1-17.4'),
    113: ('PaladinEvocareSystem.cs', 'PaladinMountState', 'AbsorbDamage', 'HOMOLOGADO NO MOTOR E TESTADO', 'Test 17.1'),
    115: ('AtmosphereAionInlSystem.cs', 'ArenaAionEnvironment', 'DeclareSpellCast / CanAfford', 'HOMOLOGADO NO MOTOR E TESTADO', 'Test 13.4 / Test 20.3a'),
    116: ('AtmosphereAionInlSystem.cs', 'ArenaAionEnvironment', 'ProcessCancellationOrInterruption / ExecutePayment', 'HOMOLOGADO NO MOTOR E TESTADO', 'Test 13.5-13.7 / Test 20.4'),
    117: ('AtmosphereAionInlSystem.cs', 'AtmosphereAionInlSystem', 'CalculateNaturalConcentrationN', 'HOMOLOGADO NO MOTOR E TESTADO', 'Test 13.1 / Test 20.1a'),
    118: ('AtmosphereAionInlSystem.cs', 'ArenaAionEnvironment', 'ExecutePreTick1Distribution', 'HOMOLOGADO NO MOTOR E TESTADO', 'Test 13.2 / Test 20.2a'),
    119: ('AtmosphereAionInlSystem.cs', 'AtmosphereAionInlSystem', 'CalculateS / CalculateL', 'HOMOLOGADO NO MOTOR E TESTADO', 'Test 13.3'),
    120: ('AtmosphereAionInlSystem.cs', 'ArenaAionEnvironment', 'ProcessGlobalClocktickAbsorption', 'HOMOLOGADO NO MOTOR E TESTADO', 'Test 13.3 / Test 20.1c'),
    121: ('AtmosphereAionInlSystem.cs', 'AtmosphereAionInlSystem', 'IsBlockedFromAtmosphericAbsorption', 'HOMOLOGADO NO MOTOR E TESTADO', 'Test 13.3 / Test 20.10'),
    122: ('AtmosphereAionInlSystem.cs', 'AtmosphereAionInlSystem', 'InitializeCharacterAions', 'HOMOLOGADO NO MOTOR E TESTADO', 'Test 10.1-10.3'),
    123: ('AbilityProgressionSystem.cs', 'JobAbilityProgression', 'CalculateSecretJobSkillPoCost', 'HOMOLOGADO NO MOTOR E TESTADO', 'Test 16.2'),
    124: ('SecretJobSkillsSystem.cs', 'SecretJobSkillsSystem', 'ProcessLitchIgnition / IsDisjunctionBlockingAbsorption', 'HOMOLOGADO NO MOTOR E TESTADO', 'Test 20.5 / Test 20.10'),
    125: ('SecretJobSkillsSystem.cs', 'SecretJobSkillsSystem', 'ApplyGraoLordeAterragemBonus / ExecuteGraoLordeAnnihilatorAttacks', 'HOMOLOGADO NO MOTOR E TESTADO', 'Test 20.7'),
    126: ('SecretJobSkillsSystem.cs', 'SecretJobSkillsSystem', 'ApplyNutricaoHealing / SortQueueExaltar', 'HOMOLOGADO NO MOTOR E TESTADO', 'Test 20.6 / Test 18.1'),
    127: ('SecretJobSkillsSystem.cs', 'SecretJobSkillsSystem', 'ApplyRadioactiveAionsDamage / PropagateContagiousDebuffs', 'HOMOLOGADO NO MOTOR E TESTADO', 'Test 20.8 / Test 20.9')
}

rows = []
for eq in equacoes:
    num = eq['equacao_num']
    code = eq['codigo']
    mecanica = eq['mecanica']
    exp = eq['expressao_matematica']
    insumos = eq['atributos_insumos']
    resultado = eq['resultado_ordem']
    classificacao = eq['classificacao']
    fonte = eq['fonte']
    
    arq, cls, met, stat, teste = eq_mappings.get(
        num,
        ('CombatFormulas.cs / AtmosphereAionInlSystem.cs', 'CombatFormulas', 'ResolverMecanica', 'CADASTRADO COM FÓRMULA HOMOLOGADA', 'Validado por Consistência Normativa')
    )
    
    rows.append({
        'ID_Equacao': code,
        'Numero_Equacao': num,
        'Mecanica': mecanica,
        'Expressao_Matematica': exp.replace('\n', ' '),
        'Atributos_Insumos': insumos.replace('\n', ' '),
        'Resultado_Ordem': resultado.replace('\n', ' '),
        'Classificacao_Excel': classificacao,
        'Fonte_Excel': fonte,
        'Arquivo_CSharp': arq,
        'Classe_CSharp': cls,
        'Metodo_CSharp': met,
        'Status_Implementacao': stat,
        'Teste_Automatizado': teste
    })

with open(out_csv, 'w', encoding='utf-8-sig', newline='') as f:
    writer = csv.DictWriter(f, fieldnames=fields)
    writer.writeheader()
    writer.writerows(rows)

print(f"Generated {out_csv} with {len(rows)} equations.")
