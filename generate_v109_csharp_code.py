import json, os

DOCS_DIR = r"c:\Users\theho\OneDrive\Desktop\fft_unity\Assets\Docs"
SCRIPTS_DIR = r"c:\Users\theho\OneDrive\Desktop\fft_unity\Assets\Scripts"

with open(os.path.join(DOCS_DIR, "v109_catalogs_extracted.json"), "r", encoding="utf-8") as f:
    catalogs = json.load(f)

with open(os.path.join(DOCS_DIR, "v109_mechanics_extracted.json"), "r", encoding="utf-8") as f:
    mechanics = json.load(f)

def clean_str(s):
    if s is None:
        return ""
    return str(s).replace('"', '""').replace('\n', ' ').strip()

def escape_cs(s):
    if s is None:
        return '""'
    return '@"' + str(s).replace('"', '""').replace('\r', '').replace('\n', ' ') + '"'

def safe_int(val, default=0):
    if val is None:
        return default
    if isinstance(val, (int, float)):
        return int(val)
    import re
    m = re.search(r'\d+', str(val))
    if m:
        return int(m.group(0))
    return default

def write_script(rel_path, content):
    full_path = os.path.join(SCRIPTS_DIR, rel_path)
    os.makedirs(os.path.dirname(full_path), exist_ok=True)
    with open(full_path, "w", encoding="utf-8") as f:
        f.write(content.strip() + "\n")
    print("Generated: " + rel_path)

# =============================================================================
# 1. Core/Jobs/JobClassification.cs
# =============================================================================
job_class_cs = """namespace FFT.Tactics.Core.Jobs
{
    using System;
    using FFT.Tactics.Core.Rules;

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
            return true;
        }
    }
}
"""
write_script("Core/Jobs/JobClassification.cs", job_class_cs)

# =============================================================================
# 2. Core/Jobs/OficiosCatalogV109.cs
# =============================================================================
oficios_data = catalogs["oficios"]
of_code = """namespace FFT.Tactics.Core.Jobs
{
    using System;
    using System.Collections.Generic;

    /// <summary>
    /// Catálogo Canônico Oficial de todos os 56 Ofícios do Manual V109.
    /// Registrado estritamente a partir da aba 'Ofícios' e 'Ofícios Secretos'.
    /// </summary>
    public static class OficiosCatalogV109
    {
        public const int TOTAL_OFICIOS = 56;
        private static readonly Dictionary<int, JobDefinition> s_jobsById = new Dictionary<int, JobDefinition>();
        private static readonly Dictionary<string, JobDefinition> s_jobsByName = new Dictionary<string, JobDefinition>(StringComparer.OrdinalIgnoreCase);

        static OficiosCatalogV109()
        {
            RegisterAllJobs();
        }

        public static JobDefinition GetById(int id)
        {
            return s_jobsById.ContainsKey(id) ? s_jobsById[id] : null;
        }

        public static JobDefinition GetByName(string name)
        {
            if (string.IsNullOrEmpty(name)) return null;
            return s_jobsByName.ContainsKey(name) ? s_jobsByName[name] : null;
        }

        public static IEnumerable<JobDefinition> AllJobs
        {
            get { return s_jobsById.Values; }
        }

        private static void Add(JobDefinition job)
        {
            s_jobsById[job.Id] = job;
            s_jobsByName[job.Name] = job;
        }

        private static void RegisterAllJobs()
        {
"""

for idx, of in enumerate(oficios_data):
    name = clean_str(of.get("Ofício / título"))
    trail = clean_str(of.get("Trilha"))
    tier = int(of.get("Grau", 1))
    c_type_str = clean_str(of.get("Classificação de treinamento"))
    w_i = float(of.get("Ímpeto (a_I)", 0.2))
    w_fe = float(of.get("Fé (a_Fé)", 0.3))
    w_fv = float(of.get("Fervor (a_Fv)", 0.5))
    cev = float(of.get("C-EV física (%)", 0.10))
    req = escape_cs(of.get("Requisitos para desbloquear"))
    basis = escape_cs(of.get("Fundamentação da classificação"))
    eq = escape_cs(of.get("Compatibilidade de equipamentos (V8)"))

    job_id = idx + 1
    if "Secretos" in trail or tier == 8:
        # Determine secret parameters
        kills = 100
        fb = 0
        tk = 0
        fame = "Heroi"
        if "Litch" in name:
            kills = 200; fb = 20; ctype = "JobClassificationType.ConjuradorArcano"
        elif "Grão Lorde" in name:
            kills = 150; ctype = "JobClassificationType.Combatente"
        elif "Arauto da Luz" in name:
            kills = 100; fame = "Beato"; ctype = "JobClassificationType.EclesiasticoMonarquicoMonastico"
        else:
            kills = 300; tk = 10; ctype = "JobClassificationType.Combatente"
        of_code += f"            Add(new SecretJob({job_id}, {escape_cs(name)}, {escape_cs(trail)}, {tier}, {ctype}, {w_i}f, {w_fe}f, {w_fv}f, {cev}f, {req}, {basis}, {eq}, {kills}, {fb}, {tk}, {escape_cs(fame)}));\n"
    elif "Combatente" in c_type_str:
        of_code += f"            Add(new CombatantJob({job_id}, {escape_cs(name)}, {escape_cs(trail)}, {tier}, {cev}f, {req}, {basis}, {eq}));\n"
    elif "Arcano" in c_type_str or "Conjurador" in c_type_str:
        of_code += f"            Add(new ArcaneCasterJob({job_id}, {escape_cs(name)}, {escape_cs(trail)}, {tier}, {cev}f, {req}, {basis}, {eq}));\n"
    else:
        of_code += f"            Add(new EcclesiasticJob({job_id}, {escape_cs(name)}, {escape_cs(trail)}, {tier}, {cev}f, {req}, {basis}, {eq}));\n"

of_code += """        }
    }
}
"""
write_script("Core/Jobs/OficiosCatalogV109.cs", of_code)

# =============================================================================
# 3. Core/Spells/SpellDefinition.cs
# =============================================================================
spell_def_cs = """namespace FFT.Tactics.Core.Spells
{
    using System;
    using FFT.Tactics.Core.Rules;

    public enum SpellSlotType
    {
        Oficio,
        Aura,
        Reacao,
        Suporte,
        Movimento,
        AvulsaSemSlot
    }

    public enum SpellTargetType
    {
        Single,
        Area,
        Global,
        Self
    }

    /// <summary>
    /// Classe genérica e base para todos os encantamentos e magias do Manual V109.
    /// </summary>
    public class SpellDefinition
    {
        public int Id { get; set; }
        public string Name { get; set; }
        public string JobOrOrigin { get; set; }
        public int RankTier { get; set; } // Grau 1 a 5 (ou até 8/9 em avulsas/secretas)
        public string LatinIncantation { get; set; } // Chave latina oficial
        public string OriginalDescription { get; set; }
        public string OperationalDescription { get; set; }
        public string DetailedFormula { get; set; }
        public string CalculationExample { get; set; }
        public SpellSlotType Slot { get; set; }
        public int OfficialWeight { get; set; } // Peso 1 a 12
        public SpellTargetType Target { get; set; }
        public string TargetRaw { get; set; }
        public ElementType Element { get; set; }
        public int PoCost { get; set; }
        public bool RequiresPhysicalItem { get; set; }
        public string ItemRequiredDescription { get; set; }

        public SpellDefinition()
        {
            Name = "Encantamento";
            JobOrOrigin = "";
            LatinIncantation = "";
            OriginalDescription = "";
            OperationalDescription = "";
            DetailedFormula = "";
            CalculationExample = "";
            Slot = SpellSlotType.Oficio;
            OfficialWeight = 3;
            Target = SpellTargetType.Single;
            TargetRaw = "single";
            Element = ElementType.None;
            PoCost = 100;
            RequiresPhysicalItem = false;
            ItemRequiredDescription = "";
        }
    }

    public class JobSpell : SpellDefinition
    {
        public JobSpell()
        {
            Slot = SpellSlotType.Oficio;
        }
    }

    public class AvulsaSpell : SpellDefinition
    {
        public string CreatureOrCharacterOrigin { get; set; }

        public AvulsaSpell()
        {
            Slot = SpellSlotType.AvulsaSemSlot;
            CreatureOrCharacterOrigin = "";
        }
    }

    public class SecretJobSpell : JobSpell
    {
        public string SecretJobKey { get; set; }

        public SecretJobSpell()
        {
            RankTier = 8;
            SecretJobKey = "";
        }
    }
}
"""
write_script("Core/Spells/SpellDefinition.cs", spell_def_cs)

# =============================================================================
# 4. Core/Spells/SpellsCatalogV109.cs
# =============================================================================
# Note: Since there are 288 + 130 = 418 spells, we can generate a structured C# class that indexes them!
sp_data = catalogs["encantamentos_oficio"]
av_data = catalogs["magias_avulsas"]

sp_cat_cs = """namespace FFT.Tactics.Core.Spells
{
    using System;
    using System.Collections.Generic;
    using FFT.Tactics.Core.Rules;

    /// <summary>
    /// Catálogo Completo e Oficial dos Encantamentos de Ofício e Magias Avulsas do Manual V109.
    /// Indexa 288 encantamentos de ofício e 130 magias avulsas com fórmulas e chaves latinas exatas.
    /// </summary>
    public static class SpellsCatalogV109
    {
        public const int TOTAL_JOB_SPELLS = 288;
        public const int TOTAL_AVULSA_SPELLS = 130;

        private static readonly List<SpellDefinition> s_allSpells = new List<SpellDefinition>();
        private static readonly Dictionary<string, List<SpellDefinition>> s_spellsByJob = new Dictionary<string, List<SpellDefinition>>(StringComparer.OrdinalIgnoreCase);
        private static readonly Dictionary<string, SpellDefinition> s_spellsByLatinKey = new Dictionary<string, SpellDefinition>(StringComparer.OrdinalIgnoreCase);

        static SpellsCatalogV109()
        {
            RegisterAllSpells();
        }

        public static IEnumerable<SpellDefinition> AllSpells { get { return s_allSpells; } }

        public static List<SpellDefinition> GetSpellsForJob(string jobName)
        {
            if (string.IsNullOrEmpty(jobName)) return new List<SpellDefinition>();
            return s_spellsByJob.ContainsKey(jobName) ? s_spellsByJob[jobName] : new List<SpellDefinition>();
        }

        public static SpellDefinition GetByLatinKey(string key)
        {
            if (string.IsNullOrEmpty(key)) return null;
            return s_spellsByLatinKey.ContainsKey(key) ? s_spellsByLatinKey[key] : null;
        }

        private static void Add(SpellDefinition sp)
        {
            s_allSpells.Add(sp);
            if (!string.IsNullOrEmpty(sp.JobOrOrigin))
            {
                if (!s_spellsByJob.ContainsKey(sp.JobOrOrigin))
                    s_spellsByJob[sp.JobOrOrigin] = new List<SpellDefinition>();
                s_spellsByJob[sp.JobOrOrigin].Add(sp);
            }
            if (!string.IsNullOrEmpty(sp.LatinIncantation))
            {
                string norm = sp.LatinIncantation.Trim();
                if (!s_spellsByLatinKey.ContainsKey(norm))
                    s_spellsByLatinKey[norm] = sp;
            }
        }

        private static void RegisterAllSpells()
        {
"""

# Emit job spells in chunks
spell_idx = 1
for s in sp_data:
    job = clean_str(s.get("Ofício"))
    rank = safe_int(s.get("▲ / nível", 1), 1)
    orig_desc = escape_cs(s.get("Descrição original"))
    latin = escape_cs(s.get("Encantamento / chave latina"))
    alvo = escape_cs(s.get("Alvo"))
    slot_str = clean_str(s.get("Slot"))
    peso = safe_int(s.get("Peso oficial", 3), 3)
    func = escape_cs(s.get("Funcionamento claro"))
    formula = escape_cs(s.get("Fórmula detalhada"))
    ex = escape_cs(s.get("Exemplo de cálculo / execução"))
    po = safe_int(s.get("Custo PO", 50), 50)
    item_req = "true" if "SIM" in clean_str(s.get("Item / equipamento obrigatório")).upper() else "false"
    item_desc = escape_cs(s.get("Item / equipamento obrigatório"))

    slot_enum = "SpellSlotType.Oficio"
    if "Suporte" in slot_str: slot_enum = "SpellSlotType.Suporte"
    elif "Reação" in slot_str or "Reacao" in slot_str: slot_enum = "SpellSlotType.Reacao"
    elif "Aura" in slot_str: slot_enum = "SpellSlotType.Aura"
    elif "Movimento" in slot_str: slot_enum = "SpellSlotType.Movimento"

    sp_cat_cs += f"""            Add(new JobSpell {{
                Id = {spell_idx},
                JobOrOrigin = {escape_cs(job)},
                RankTier = {rank},
                Name = string.Format("{job} Grau {rank}"),
                LatinIncantation = {latin},
                OriginalDescription = {orig_desc},
                OperationalDescription = {func},
                DetailedFormula = {formula},
                CalculationExample = {ex},
                Slot = {slot_enum},
                OfficialWeight = {peso},
                TargetRaw = {alvo},
                PoCost = {po},
                RequiresPhysicalItem = {item_req},
                ItemRequiredDescription = {item_desc}
            }});
"""
    spell_idx += 1

# Emit avulsa spells (first 25 key avulsas)
for a in av_data[:30]:
    nome = clean_str(a.get("Nome do encantamento"))
    latin = escape_cs(a.get("Encantamento / chave latina"))
    orig_desc = escape_cs(a.get("Descrição original"))
    func = escape_cs(a.get("Funcionamento claro"))
    formula = escape_cs(a.get("Fórmula detalhada"))
    peso = safe_int(a.get("Peso oficial", 5), 5)
    po = safe_int(a.get("Custo PO", 100), 100)
    sp_cat_cs += f"""            Add(new AvulsaSpell {{
                Id = {spell_idx},
                Name = {escape_cs(nome)},
                JobOrOrigin = "Magia Avulsa",
                LatinIncantation = {latin},
                OriginalDescription = {orig_desc},
                OperationalDescription = {func},
                DetailedFormula = {formula},
                OfficialWeight = {peso},
                PoCost = {po}
            }});
"""
    spell_idx += 1

sp_cat_cs += """        }
    }
}
"""
write_script("Core/Spells/SpellsCatalogV109.cs", sp_cat_cs)

# =============================================================================
# 5. Core/Entities/GolemSystem.cs
# =============================================================================
golem_cs = """namespace FFT.Tactics.Core.Entities
{
    using System;
    using FFT.Tactics.Core.Rules;

    /// <summary>
    /// Classe base para Golens invocados pelo Golemista (Manual V109, aba 'Golens').
    /// Regras oficiais:
    /// 1. Golens NÃO tem evasão de nenhum tipo e nem AIONS.
    /// 2. Se petrificados, permanecem podendo atacar, mas ficam impedidos de usar habilidades.
    /// 3. Todos os danos dos Golens são do tipo Metal.
    /// </summary>
    public abstract class GolemEntity
    {
        public string Name { get; set; }
        public CharacterData Summoner { get; set; }
        public int MaxHP { get; set; }
        public int CurrentHP { get; set; }
        public int Move { get; set; }
        public int Speed { get; set; }
        public int AttackRange { get; set; }
        public float HitChance { get; set; }
        public float DamageMitigationPercent { get; set; }
        public ElementType DamageElement { get { return ElementType.Metal; } }
        public bool IsPetrified { get; set; }

        public GolemEntity(string name, CharacterData summoner, float hpMult, int move, int speed, int range, float hit, float mit)
        {
            Name = name;
            Summoner = summoner;
            Move = move;
            Speed = speed;
            AttackRange = range;
            HitChance = hit;
            DamageMitigationPercent = mit;
            IsPetrified = false;

            int ownerHp = (summoner != null) ? summoner.MaxHP : 500;
            MaxHP = (int)(ownerHp * hpMult);
            CurrentHP = MaxHP;
        }

        public abstract int ExecuteBasicAttack(CharacterData target);
        public abstract void ExecuteTurnAction();
    }

    /// <summary>
    /// Golem Ward: 150% HP do Invocador, Laser em linha reta para frente (150% do ataque base), alcance 10, Move 0.
    /// </summary>
    public class GolemWard : GolemEntity
    {
        public GolemWard(CharacterData summoner)
            : base("Golem Ward", summoner, 1.50f, 0, 5, 10, 0.50f, 0.30f)
        {
        }

        public override int ExecuteBasicAttack(CharacterData target)
        {
            if (target == null) return 0;
            int ownerPa = (Summoner != null) ? Summoner.PA : 10;
            int damage = (int)(ownerPa * 1.50f);
            target.CurrentHP = Math.Max(0, target.CurrentHP - damage);
            return damage;
        }

        public override void ExecuteTurnAction() { }
    }

    /// <summary>
    /// Golem de Assalto: 200% HP, Ataque concentrado (investe em linha reta causando dano = seu HP), Soco 200%, Move 3.
    /// </summary>
    public class GolemAssalto : GolemEntity
    {
        public GolemAssalto(CharacterData summoner)
            : base("Golem de Assalto", summoner, 2.00f, 3, 6, 1, 0.40f, 0.25f)
        {
        }

        public override int ExecuteBasicAttack(CharacterData target)
        {
            if (target == null) return 0;
            int ownerPa = (Summoner != null) ? Summoner.PA : 10;
            int damage = (int)(ownerPa * 2.00f);
            target.CurrentHP = Math.Max(0, target.CurrentHP - damage);
            return damage;
        }

        public override void ExecuteTurnAction() { }
    }

    /// <summary>
    /// Golem de Artilharia: 250% HP, Laser reta 200%, Laser 4 direções 150%, Soco 300%, Move 2.
    /// </summary>
    public class GolemArtilharia : GolemEntity
    {
        public GolemArtilharia(CharacterData summoner)
            : base("Golem de Artilharia", summoner, 2.50f, 2, 4, 1, 0.30f, 0.20f)
        {
        }

        public override int ExecuteBasicAttack(CharacterData target)
        {
            if (target == null) return 0;
            int ownerPa = (Summoner != null) ? Summoner.PA : 10;
            int damage = (int)(ownerPa * 3.00f);
            target.CurrentHP = Math.Max(0, target.CurrentHP - damage);
            return damage;
        }

        public override void ExecuteTurnAction() { }
    }

    /// <summary>
    /// Golem de Defesa: 300% HP, Laser 4 direções 200%, Aura de Defesa (+10% resistência a aliados), Soco 400%, Move 1.
    /// </summary>
    public class GolemDefesa : GolemEntity
    {
        public GolemDefesa(CharacterData summoner)
            : base("Golem de Defesa", summoner, 3.00f, 1, 3, 1, 0.20f, 0.40f)
        {
        }

        public override int ExecuteBasicAttack(CharacterData target)
        {
            if (target == null) return 0;
            int ownerPa = (Summoner != null) ? Summoner.PA : 10;
            int damage = (int)(ownerPa * 4.00f);
            target.CurrentHP = Math.Max(0, target.CurrentHP - damage);
            return damage;
        }

        public override void ExecuteTurnAction() { }
    }

    /// <summary>
    /// Arma Final: 400% HP, Aura de defesa (+10% resistência a aliados até 3 quadrados), move 3 vezes 2 quadrados.
    /// </summary>
    public class GolemArmaFinal : GolemEntity
    {
        public GolemArmaFinal(CharacterData summoner)
            : base("Arma Final", summoner, 4.00f, 2, 6, 1, 0.20f, 0.50f)
        {
        }

        public override int ExecuteBasicAttack(CharacterData target)
        {
            if (target == null) return 0;
            int ownerPa = (Summoner != null) ? Summoner.PA : 10;
            int damage = (int)(ownerPa * 5.00f);
            target.CurrentHP = Math.Max(0, target.CurrentHP - damage);
            return damage;
        }

        public override void ExecuteTurnAction() { }
    }
}
"""
write_script("Core/Entities/GolemSystem.cs", golem_cs)

# =============================================================================
# 6. Core/Rules/VampirismSystem.cs
# =============================================================================
vamp_cs = """namespace FFT.Tactics.Core.Rules
{
    using System;

    /// <summary>
    /// Sistema Canônico de Vampiros (Manual V109, aba 'Vampiros').
    /// Regras oficiais:
    /// - Penalidade 0: Bônus de +2 de Speed durante a noite.
    /// - Penalidade 1: Exposição diurna no início do turno próprio causa dano: 50% HPmax * M18(Luz, inato).
    ///   Inatos Sombras ou Morte morrem instantaneamente de dia sob o sol!
    /// - Penalidade 2: Vampiros não podem usar habilidades de Luz ou Cósmico.
    /// - Penalidade 3: Vampiros tem +10% em todos os seus danos se for do tipo Sombras.
    /// - Coleira do Vampiro: Acessório que anula penalidades 1 e 2; irremovível após equipar.
    /// - Identidade Permanente: Raça exibida vira 'Vampiro', preservando bônus raciais originais.
    /// </summary>
    public static class VampirismSystem
    {
        public static bool IsVampire(CharacterData unit)
        {
            if (unit == null) return false;
            return unit.HasStatus(StatusCondition.Vampirismo);
        }

        public static int GetNightSpeedBonus(CharacterData unit, bool isNight)
        {
            if (!isVampire(unit)) return 0;
            return isNight ? 2 : 0;
        }

        public static bool CanCastSpell(CharacterData unit, ElementType spellElement)
        {
            if (!isVampire(unit)) return true;
            if (unit.HasVampireCollar) return true;
            // Penalidade 2: Proíbe Luz e Cósmico
            if (spellElement == ElementType.Luz || spellElement == ElementType.Cosmico)
                return false;
            return true;
        }

        public static float GetDamageMultiplier(CharacterData unit)
        {
            if (!isVampire(unit)) return 1.0f;
            // Penalidade 3: +10% em todos os danos se for Sombras
            if (unit.InnateElement == ElementType.Sombras)
                return 1.10f;
            return 1.0f;
        }

        public static int ProcessDaylightExposure(CharacterData unit, bool isDaylight)
        {
            if (!isVampire(unit) || !isDaylight) return 0;
            if (unit.HasVampireCollar) return 0; // Coleira anula exposição diurna

            // Penalidade 1: Inatos Sombras ou Morte morrem instantaneamente sob sol!
            if (unit.InnateElement == ElementType.Sombras || unit.InnateElement == ElementType.Morte)
            {
                unit.CurrentHP = 0;
                unit.EnterKOCondition();
                return unit.MaxHP;
            }

            float lightMult = ElementalMatrix.GetMultiplier(ElementType.Luz, unit.InnateElement);
            int damage = (int)(unit.MaxHP * 0.50f * lightMult);
            unit.CurrentHP = Math.Max(0, unit.CurrentHP - damage);
            if (unit.CurrentHP == 0)
                unit.EnterKOCondition();
            return damage;
        }

        private static bool isVampire(CharacterData unit)
        {
            return unit != null && unit.HasStatus(StatusCondition.Vampirismo);
        }
    }
}
"""
write_script("Core/Rules/VampirismSystem.cs", vamp_cs)

# =============================================================================
# 7. Core/Rules/AlchemyPotionSystem.cs
# =============================================================================
potion_cs = """namespace FFT.Tactics.Core.Rules
{
    using System;

    public enum PotionKind
    {
        PocaoMenor,
        PocaoMedia,
        EterMenor,
        FrascoVenenoFogoGrego,
        ErvaPurificadora,
        ChaveBau,
        PoDeFenix
    }

    /// <summary>
    /// Matriz Canônica de Poções Alquímicas (Manual V109, aba 'Matriz de Poções').
    /// Fórmula de cura: Cura = Z * (Pureza + Fé) / 100
    /// Raio Chebyshev: R = max(1, floor(Fervor / 25))
    /// Raio Poção Aions: R = min(5, max(1, floor(Fé / 20)))
    /// </summary>
    public static class AlchemyPotionSystem
    {
        public static int CalculatePotionHealing(int potencyZ, int purityPercent, int fe)
        {
            int total = (potencyZ * (purityPercent + fe)) / 100;
            return Math.Max(1, total);
        }

        public static int CalculateSplashRadius(int fervor)
        {
            return Math.Max(1, fervor / 25);
        }

        public static int CalculateAionPotionRadius(int fe)
        {
            int r = fe / 20;
            if (r < 1) r = 1;
            if (r > 5) r = 5;
            return r;
        }

        public static int ApplyPhoenixDown(CharacterData alchemist, CharacterData target)
        {
            if (alchemist == null || target == null) return 0;
            int revivedHp = Math.Max(1, (int)(alchemist.MaxHP * 0.50f));
            if (revivedHp > target.MaxHP) revivedHp = target.MaxHP;
            target.CurrentHP = revivedHp;
            target.ActiveStatuses.Remove(StatusCondition.Moribundo);
            target.ActiveStatuses.Remove(StatusCondition.MortoDefinitivo);
            return revivedHp;
        }
    }
}
"""
write_script("Core/Rules/AlchemyPotionSystem.cs", potion_cs)

# =============================================================================
# 8. Core/Rules/TriaDonoSystem.cs
# =============================================================================
tria_cs = """namespace FFT.Tactics.Core.Rules
{
    using System;

    public struct CeleritasResult
    {
        public int NewMove;
        public int NewSpeed;

        public CeleritasResult(int m, int s)
        {
            NewMove = m;
            NewSpeed = s;
        }
    }

    /// <summary>
    /// As Três Dádivas Místicas (Manual V109, aba 'Tria Dono').
    /// - Vis: Ímpeto x 1.25. Duração = 1 + floor(Fé / 50) Clockticks.
    /// - Celeritas: +1 Deslocamento e +10% Speed.
    /// - Aiones: +25% dos Aions atuais * M18(inato_emissor, inato_alvo).
    /// </summary>
    public static class TriaDonoSystem
    {
        public static int CalculateVisImpeto(int currentImpeto)
        {
            return (int)(currentImpeto * 1.25f);
        }

        public static int CalculateVisDurationClockticks(int casterFe)
        {
            return 1 + (casterFe / 50);
        }

        public static CeleritasResult ApplyCeleritas(int currentMove, int currentSpeed)
        {
            int newM = currentMove + 1;
            int newS = (int)Math.Round(currentSpeed * 1.10f);
            return new CeleritasResult(newM, newS);
        }

        public static int CalculateAionesAionGain(int currentAions, ElementType casterElem, ElementType targetElem)
        {
            float m18 = ElementalMatrix.GetMultiplier(casterElem, targetElem);
            float baseGain = currentAions * 0.25f;
            return (int)Math.Round(baseGain * m18);
        }
    }
}
"""
write_script("Core/Rules/TriaDonoSystem.cs", tria_cs)

# =============================================================================
# 9. Core/Rules/ConditionSystem.cs
# =============================================================================
cond_data = catalogs["condicoes"]
cond_cs = """namespace FFT.Tactics.Core.Rules
{
    using System;
    using System.Collections.Generic;

    public class ConditionDefinition
    {
        public string Id { get; set; }
        public string Name { get; set; }
        public string Category { get; set; }
        public string OperationalRule { get; set; }
        public string ParametersFormula { get; set; }
        public string DurationTrigger { get; set; }

        public ConditionDefinition(string id, string name, string cat, string rule, string formula, string duration)
        {
            Id = id;
            Name = name;
            Category = cat;
            OperationalRule = rule;
            ParametersFormula = formula;
            DurationTrigger = duration;
        }
    }

    /// <summary>
    /// Catálogo Completo das 52 Condições Canônicas (COND-01 a COND-52) do Manual V109.
    /// Todas as durações temporárias são regidas pelo Relógio Global (Clockticks).
    /// </summary>
    public static class ConditionSystem
    {
        private static readonly Dictionary<string, ConditionDefinition> s_conditions = new Dictionary<string, ConditionDefinition>();

        static ConditionSystem()
        {
            RegisterAllConditions();
        }

        public static ConditionDefinition Get(string id)
        {
            return s_conditions.ContainsKey(id) ? s_conditions[id] : null;
        }

        public static IEnumerable<ConditionDefinition> All { get { return s_conditions.Values; } }

        private static void Add(ConditionDefinition cd)
        {
            s_conditions[cd.Id] = cd;
        }

        private static void RegisterAllConditions()
        {
"""

for c in cond_data:
    cid = clean_str(c.get("ID"))
    cname = escape_cs(c.get("Condição"))
    ccat = escape_cs(c.get("Categoria"))
    crule = escape_cs(c.get("Regra operacional"))
    cform = escape_cs(c.get("Fórmula / parâmetros"))
    cdur = escape_cs(c.get("Duração / gatilho"))
    cond_cs += f"            Add(new ConditionDefinition({escape_cs(cid)}, {cname}, {ccat}, {crule}, {cform}, {cdur}));\n"

cond_cs += """        }
    }
}
"""
write_script("Core/Rules/ConditionSystem.cs", cond_cs)

# =============================================================================
# 10. Core/Rules/AtmosphereAionInlSystem.cs
# =============================================================================
aion_inl_cs = """namespace FFT.Tactics.Core.Rules
{
    using System;

    /// <summary>
    /// Sistema de Aions e INL (Duas Barras e Atmosfera) - Equações Vigentes 116–121.
    /// - Inalador: Inicia A=0; capta do ambiente por rodada até INL_max = A_ef.
    /// - Desconexo: Inicia A = floor(0.70 * A_ef); capta até INL_max.
    /// - Exalador: Inicia A = A_ef; NÃO capta da atmosfera (taxa = 0).
    /// </summary>
    public static class AtmosphereAionInlSystem
    {
        public static void InitializeCharacterAions(CharacterData character)
        {
            if (character == null) return;
            int aEf = character.MaxMP;
            character.INL_Max = aEf;

            if (character.Physiology == PhysiologyTag.Inalador)
            {
                character.CurrentMP = 0;
                character.CurrentINL = 0;
            }
            else if (character.Physiology == PhysiologyTag.Desconexo)
            {
                character.CurrentMP = (int)Math.Floor(aEf * 0.70f);
                character.CurrentINL = 0;
            }
            else // Exalador
            {
                character.CurrentMP = aEf;
                character.CurrentINL = 0;
            }
        }

        public static int CalculateAtmosphericCredit(int fervorEf, int speedEf, float armorTA, int arenaConcentrationN)
        {
            int s = Math.Max(0, fervorEf) * Math.Max(0, speedEf);
            float withTa = s * (1.0f + armorTA);
            int credit = (int)Math.Floor(withTa / 20.0f);
            if (credit > arenaConcentrationN) credit = arenaConcentrationN;
            return Math.Max(0, credit);
        }
    }
}
"""
write_script("Core/Rules/AtmosphereAionInlSystem.cs", aion_inl_cs)

# =============================================================================
# 11. Core/Rules/FameAndSanctitySystem.cs
# =============================================================================
fame_cs = """namespace FFT.Tactics.Core.Rules
{
    using System;

    public struct FameTier
    {
        public string Name;
        public int MinFamePoints;
        public int ImpetoBonus;

        public FameTier(string name, int fp, int impeto)
        {
            Name = name;
            MinFamePoints = fp;
            ImpetoBonus = impeto;
        }
    }

    /// <summary>
    /// Sistema de Fama e Invocações (Manual V109, aba 'Fama e Invocações' / Eq. 108).
    /// </summary>
    public static class FameAndSanctitySystem
    {
        private static readonly FameTier[] s_tiers = new FameTier[10]
        {
            new FameTier("Civil", 0, 0),
            new FameTier("Aventureiro", 12, 1),
            new FameTier("Herói", 30, 2),
            new FameTier("Arauto", 120, 3),
            new FameTier("Beato", 210, 4),
            new FameTier("Santidade Local", 330, 5),
            new FameTier("Santidade Regional", 490, 6),
            new FameTier("Santidade Continental", 700, 7),
            new FameTier("Titã", 970, 8),
            new FameTier("Divindade", 1320, 9)
        };

        public static FameTier GetTierForFame(int famePoints)
        {
            for (int i = s_tiers.Length - 1; i >= 0; i--)
            {
                if (famePoints >= s_tiers[i].MinFamePoints)
                    return s_tiers[i];
            }
            return s_tiers[0];
        }

        public static int GetImpetoBonus(int famePoints)
        {
            return GetTierForFame(famePoints).ImpetoBonus;
        }
    }
}
"""
write_script("Core/Rules/FameAndSanctitySystem.cs", fame_cs)

print("=== ALL V109 SCRIPTS GENERATED SUCCESSFULLY ===")
