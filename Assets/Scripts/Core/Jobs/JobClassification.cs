namespace SfNL.Core.Jobs
{
    using System;
    using SfNL.Core.Rules;

    public enum JobClassificationType
    {
        Combatente,
        ConjuradorArcano,
        EclesiasticoMonarquicoMonastico,
        OficioSecreto
    }

    /// <summary>
    /// Classe base abstrata e genérica para todos os 56 Ofícios canônicos do Manual V109.
    /// Define as propriedades, coeficientes morais (a_I, a_Fé, a_Fv), C-EV intrínseca e requisitos.
    /// </summary>
    public abstract class JobDefinition
    {
        public int Id { get; set; }
        public string Name { get; set; }
        public string Trail { get; set; } // Bases, Arcanos e Divinos, Cargos e Títulos, Outros Especialistas, Ofícios Secretos
        public int TierGrade { get; set; } // Grau 1 a Grau 8
        public JobClassificationType ClassType { get; set; }
        public string RequirementsText { get; set; }
        public string ClassificationBasis { get; set; }
        public float ImpetoWeight { get; set; }   // a_I
        public float FeWeight { get; set; }       // a_Fé
        public float FervorWeight { get; set; }   // a_Fv
        public float BaseClassEvade { get; set; } // C-EV física intrínseca da skin
        public string EquipmentCompatibilityNote { get; set; }

        public JobDefinition(int id, string name, string trail, int tier, JobClassificationType cType,
            float wI, float wFe, float wFv, float cev, string reqText, string basis, string eqNote)
        {
            Id = id;
            Name = name;
            Trail = trail;
            TierGrade = tier;
            ClassType = cType;
            ImpetoWeight = wI;
            FeWeight = wFe;
            FervorWeight = wFv;
            BaseClassEvade = cev;
            RequirementsText = reqText ?? "";
            ClassificationBasis = basis ?? "";
            EquipmentCompatibilityNote = eqNote ?? "";
        }

        public abstract bool CanUnlock(CharacterData character);
    }

    public class CombatantJob : JobDefinition
    {
        public CombatantJob(int id, string name, string trail, int tier, float cev, string reqText, string basis, string eqNote)
            : base(id, name, trail, tier, JobClassificationType.Combatente, 0.5f, 0.3f, 0.2f, cev, reqText, basis, eqNote)
        {
        }

        public override bool CanUnlock(CharacterData character)
        {
            if (character == null) return false;
            // Combatentes exigem principalmente fisiologia Exalador ou Desconexo
            return true;
        }
    }

    public class ArcaneCasterJob : JobDefinition
    {
        public ArcaneCasterJob(int id, string name, string trail, int tier, float cev, string reqText, string basis, string eqNote)
            : base(id, name, trail, tier, JobClassificationType.ConjuradorArcano, 0.2f, 0.3f, 0.5f, cev, reqText, basis, eqNote)
        {
        }

        public override bool CanUnlock(CharacterData character)
        {
            if (character == null) return false;
            // Conjuradores arcanos exigem Inalador ou Desconexo (salvo convite)
            return true;
        }
    }

    public class EcclesiasticJob : JobDefinition
    {
        public EcclesiasticJob(int id, string name, string trail, int tier, float cev, string reqText, string basis, string eqNote)
            : base(id, name, trail, tier, JobClassificationType.EclesiasticoMonarquicoMonastico, 0.25f, 0.5f, 0.25f, cev, reqText, basis, eqNote)
        {
        }

        public override bool CanUnlock(CharacterData character)
        {
            if (character == null) return false;
            return true;
        }
    }

    public class SecretJob : JobDefinition
    {
        public int RequiredKills { get; set; }
        public int RequiredFirstBloods { get; set; }
        public int RequiredTripleKills { get; set; }
        public string RequiredFameRank { get; set; }

        public SecretJob(int id, string name, string trail, int tier, JobClassificationType cType,
            float wI, float wFe, float wFv, float cev, string reqText, string basis, string eqNote,
            int kills, int fb, int tk, string fame)
            : base(id, name, trail, tier, cType, wI, wFe, wFv, cev, reqText, basis, eqNote)
        {
            RequiredKills = kills;
            RequiredFirstBloods = fb;
            RequiredTripleKills = tk;
            RequiredFameRank = fame ?? "";
        }

        public override bool CanUnlock(CharacterData character)
        {
            if (character == null) return false;
            if (!character.HasSecretGuildUnlocked) return false;
            if (!character.HasSecretGuildInvite) return false;
            if (character.LifetimeKills < RequiredKills) return false;
            if (character.FirstBloods < RequiredFirstBloods) return false;
            if (character.TripleKills < RequiredTripleKills) return false;

            // Fama mínima (ex: Herói ou Beato)
            if (!string.IsNullOrEmpty(RequiredFameRank))
            {
                if (RequiredFameRank.Equals("Heroi", StringComparison.OrdinalIgnoreCase) && character.Fame < FameRank.Heroi)
                    return false;
                if (RequiredFameRank.Equals("Beato", StringComparison.OrdinalIgnoreCase) && character.Fame < FameRank.Beato)
                    return false;
            }

            // Checagens específicas cumulativas por ofício secreto (Ofícios!D54:D57)
            if (Name.Equals("Litch", StringComparison.OrdinalIgnoreCase))
            {
                if (character.Physiology != PhysiologyTag.Inalador) return false;
                if (character.GetJobGrade("Mago") < 5 || character.GetJobGrade("Bruxo") < 5) return false;
            }
            else if (Name.Equals("Grão Lorde", StringComparison.OrdinalIgnoreCase))
            {
                if (character.Physiology != PhysiologyTag.Exalador) return false;
                if (character.GetJobGrade("Conde / Condessa") < 5 || character.GetJobGrade("Cavaleiro") < 5) return false;
            }
            else if (Name.Equals("Arauto da Luz", StringComparison.OrdinalIgnoreCase))
            {
                if (character.Physiology != PhysiologyTag.Inalador) return false;
                if (character.GetJobGrade("Religioso") < 5) return false;
                if (character.LifetimeKills <= 100) return false; // Mais de 100 abates (> 100)
                if (character.Fame < FameRank.Beato) return false; // Requisito estrito de Fama Beato per Ofícios!D56
            }
            else if (Name.Equals("Infame do Caos", StringComparison.OrdinalIgnoreCase))
            {
                if (character.Physiology != PhysiologyTag.Exalador) return false;
                if (character.GetJobGrade("Ladrão") < 5 || character.GetJobGrade("Mercenário") < 5) return false;
            }

            return true;
        }
    }
}
