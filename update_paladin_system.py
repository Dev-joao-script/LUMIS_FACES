import os

path_pal = r'c:\Users\theho\OneDrive\Desktop\fft_unity\Assets\Scripts\Core\Rules\PaladinEvocareSystem.cs'
with open(path_pal, 'r', encoding='utf-8') as f:
    code = f.read()

target = """        public void HandleInterruption()
        {
            // Interrupção ou cancelamento antes da manifestação não consome o uso
        }
    }"""

replace = """        public void HandleInterruption()
        {
            // Interrupção ou cancelamento antes da manifestação não consome o uso
        }

        /// <summary>
        /// Execução Funcional Canônica de Evocare Sanctus:
        /// - Estágios dependem do NÍVEL do personagem per Eq. 111-112:
        ///   Estágio I: LVL 1 a 40;
        ///   Estágio II: LVL 41 a 80;
        ///   Estágio III: LVL 81 a 120.
        /// - Alvo determinado;
        /// - Uso único estrito por combate (HasManifestedInEncounter);
        /// - Interrupção prévia não consome.
        /// </summary>
        public bool ExecuteEvocareSanctus(CharacterData paladin, CharacterData target, PaladinEntityModel model, out int effectValue)
        {
            effectValue = 0;
            if (paladin == null || target == null) return false;
            if (!CanManifest()) return false;

            int stage = GetStageForLevel(paladin.Level);
            ChosenModel = model;

            switch (model)
            {
                case PaladinEntityModel.Restauracao:
                    effectValue = stage * 200;
                    target.CurrentHP = Math.Min(target.MaxHP, target.CurrentHP + effectValue);
                    break;
                case PaladinEntityModel.Destruicao:
                    effectValue = stage * 250;
                    target.CurrentHP = Math.Max(0, target.CurrentHP - effectValue);
                    if (target.CurrentHP == 0) target.EnterKOCondition();
                    break;
                case PaladinEntityModel.Purificacao:
                    target.ActiveStatuses.Remove(StatusCondition.Veneno);
                    target.ActiveStatuses.Remove(StatusCondition.Cegueira);
                    target.ActiveStatuses.Remove(StatusCondition.Silencio);
                    effectValue = stage;
                    break;
                case PaladinEntityModel.Protecao:
                    if (!target.ActiveStatuses.Contains(StatusCondition.Protect))
                        target.ActiveStatuses.Add(StatusCondition.Protect);
                    effectValue = stage;
                    break;
                default:
                    effectValue = stage;
                    break;
            }

            CompleteManifestation();
            return true;
        }
    }"""

if target in code:
    code = code.replace(target, replace)
    print("Added ExecuteEvocareSanctus to PaladinEvocareSystem.cs")
else:
    print("WARNING: target not found in PaladinEvocareSystem.cs")

with open(path_pal, 'w', encoding='utf-8') as f:
    f.write(code)

print("PaladinEvocareSystem.cs updated.")
