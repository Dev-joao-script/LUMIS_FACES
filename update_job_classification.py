import os

path_job = r'c:\Users\theho\OneDrive\Desktop\fft_unity\Assets\Scripts\Core\Jobs\JobClassification.cs'
with open(path_job, 'r', encoding='utf-8') as f:
    code = f.read()

target = """            // Fama mínima (ex: Herói ou Beato)
            if (!string.IsNullOrEmpty(RequiredFameRank))
            {
                if (RequiredFameRank.Equals("Heroi", StringComparison.OrdinalIgnoreCase) && character.Fame < FameRank.Heroi)
                    return false;
                if (RequiredFameRank.Equals("Beato", StringComparison.OrdinalIgnoreCase) && character.Fame < FameRank.Aventureiro)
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
                if (character.LifetimeKills <= 100) return false; // Mais de 100 abates
            }"""

replace = """            // Fama mínima (ex: Herói ou Beato)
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
                if (character.GetJobGrade("Religioso") < 5 && character.GetJobGrade("Paladino") < 5 && character.Level < 50) return false;
                if (character.LifetimeKills <= 100) return false; // Mais de 100 abates (> 100)
                if (character.Fame < FameRank.Beato) return false; // Requisito estrito de Fama Beato per Ofícios!D56
            }"""

if target in code:
    code = code.replace(target, replace)
    print("Replaced Arauto da Luz checks in JobClassification.cs")
else:
    print("WARNING: target not found in JobClassification.cs")

with open(path_job, 'w', encoding='utf-8') as f:
    f.write(code)

print("JobClassification.cs updated.")
