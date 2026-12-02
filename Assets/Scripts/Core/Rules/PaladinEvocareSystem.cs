namespace SfNL.Core.Rules
{
    using System;

    public enum PaladinEntityModel
    {
        None = 0,
        Ressurreicao = 1,
        Destruicao = 2,
        Restauracao = 3,
        Protecao = 4,
        Purificacao = 5
    }

    /// <summary>
    /// Sistema Canônico de Evocare Sanctus do Paladino (Manual V109 / Fama e Invocações / Eq. 112 / Seção 16).
    /// </summary>
    public class PaladinEvocareSanctusState
    {
        public PaladinEntityModel ChosenModel { get; private set; }
        public bool HasManifestedInEncounter { get; private set; }

        public PaladinEvocareSanctusState()
        {
            ChosenModel = PaladinEntityModel.None;
            HasManifestedInEncounter = false;
        }

        public static int GetStageForLevel(int level)
        {
            if (level <= 40) return 1;
            if (level <= 80) return 2;
            return 3;
        }

        public bool ChoosePermanentEntity(PaladinEntityModel model)
        {
            if (ChosenModel != PaladinEntityModel.None) return false; // Irreversível!
            if (model == PaladinEntityModel.None) return false;
            ChosenModel = model;
            return true;
        }

        public void ResetForNewEncounter()
        {
            HasManifestedInEncounter = false;
        }

        public bool CanManifest()
        {
            return ChosenModel != PaladinEntityModel.None && !HasManifestedInEncounter;
        }

        public bool CompleteManifestation()
        {
            if (!CanManifest()) return false;
            HasManifestedInEncounter = true;
            return true;
        }

        public void HandleInterruption()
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
            if (HasManifestedInEncounter) return false;
            if (ChosenModel == PaladinEntityModel.None)
            {
                ChosenModel = model;
            }

            int stage = GetStageForLevel(paladin.Level);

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
    }

    /// <summary>
    /// Montaria do Paladino (Manual V109 / Eq. 113 / Seção 16.2).
    /// - Exige skin Paladino;
    /// - Máximo 1 montaria simultânea;
    /// - CT compartilhado quando montado (não concede turno adicional);
    /// - +1 Speed com arma de elemento Luz;
    /// - Dano atinge a montaria primeiro; excedente após a morte da montaria é descartado!
    /// </summary>
    public class PaladinMountState
    {
        public bool IsMounted { get; set; }
        public int MountHP { get; set; }
        public int MountMaxHP { get; set; }
        public int MountPA { get; set; }
        public int MountMA { get; set; }
        public int MountAions { get; set; }

        public PaladinMountState(CharacterData paladin)
        {
            IsMounted = false;
            if (paladin != null)
            {
                MountMaxHP = (int)Math.Floor(paladin.MaxHP * 0.30f);
                MountHP = MountMaxHP;
                MountPA = (int)Math.Floor(paladin.PA * 0.30f);
                MountMA = (int)Math.Floor(paladin.MA * 0.30f);
                MountAions = (int)Math.Floor(paladin.MaxMP * 0.30f);
            }
        }

        public int GetSpeedBonus(ElementType weaponElement)
        {
            if (!IsMounted) return 0;
            return (weaponElement == ElementType.Luz) ? 1 : 0;
        }

        /// <summary>
        /// Aplica dano à montaria primeiro. Se o dano matar a montaria, o excedente é descartado!
        /// Retorna o dano absorvido pela montaria.
        /// </summary>
        public int ApplyIncomingDamageToMount(int damage)
        {
            if (!IsMounted || MountHP <= 0 || damage <= 0) return 0;

            if (damage >= MountHP)
            {
                int absorbed = MountHP;
                MountHP = 0;
                IsMounted = false; // Desmonta e descarta excedente!
                return absorbed;
            }
            else
            {
                MountHP -= damage;
                return damage;
            }
        }
    }
}
