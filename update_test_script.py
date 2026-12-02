import os

path_test = r'c:\Users\theho\OneDrive\Desktop\fft_unity\generate_comprehensive_tests.py'
with open(path_test, 'r', encoding='utf-8') as f:
    code = f.read()

# Replace poisonedUnit InnateElement
code = code.replace(
    'poisonedUnit.InnateElement = ElementType.Agua;',
    'poisonedUnit.InnateElement = ElementType.Fisico; // Fisico tem M18=1.0x contra Veneno'
)

# Replace targetEnemy InnateElement
code = code.replace(
    'CharacterData targetEnemy = new CharacterData { MaxHP = 400, CurrentHP = 300, InnateElement = ElementType.Agua };',
    'CharacterData targetEnemy = new CharacterData { MaxHP = 400, CurrentHP = 300, InnateElement = ElementType.Fisico }; // Fisico M18=1.0x'
)

# Replace silentUnit
code = code.replace(
    'CharacterData silentUnit = new CharacterData { CurrentMP = 100 };',
    'CharacterData silentUnit = new CharacterData { CurrentMP = 100, Physiology = PhysiologyTag.Inalador, Speed = 10 };'
)

# Replace TOTAL_AVULSAS_SPELLS if still present
code = code.replace('TOTAL_AVULSAS_SPELLS', 'TOTAL_AVULSA_SPELLS')

with open(path_test, 'w', encoding='utf-8') as f:
    f.write(code)

print("generate_comprehensive_tests.py updated.")
