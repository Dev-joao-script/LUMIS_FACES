import json
import os

json_path = r'c:\Users\theho\OneDrive\Desktop\fft_unity\Assets\Docs\v109_catalogs_extracted.json'
out_cs = r'c:\Users\theho\OneDrive\Desktop\fft_unity\Assets\Scripts\Core\Spells\SpellsCatalogV109.cs'

with open(json_path, 'r', encoding='utf-8') as f:
    data = json.load(f)

encantamentos = data['encantamentos_oficio']
avulsas = data['magias_avulsas']

print(f"Generating C# SpellsCatalogV109 with {len(encantamentos)} job spells and {len(avulsas)} avulsa spells.")

def escape_cs(s):
    if s is None:
        return '""'
    return '@"' + str(s).replace('"', '""').replace('\r', '').replace('\n', ' ') + '"'

def get_slot_enum(slot_raw):
    s = (slot_raw or '').lower()
    if 'aura' in s: return 'SpellSlotType.Aura'
    if 'reac' in s or 'reaç' in s: return 'SpellSlotType.Reacao'
    if 'suporte' in s: return 'SpellSlotType.Suporte'
    if 'movimento' in s: return 'SpellSlotType.Movimento'
    if 'oficio' in s or 'ofício' in s or 'encantamento' in s: return 'SpellSlotType.Oficio'
    return 'SpellSlotType.AvulsaSemSlot'

def get_target_enum(target_raw):
    t = (target_raw or '').lower()
    if 'todos' in t or 'global' in t or 'mapa' in t: return 'SpellTargetType.Global'
    if 'area' in t or 'área' in t or 'linha' in t or 'cone' in t: return 'SpellTargetType.Area'
    if 'si mesmo' in t or 'proprio' in t or 'próprio' in t: return 'SpellTargetType.Self'
    return 'SpellTargetType.Single'

lines = []
lines.append('namespace SfNL.Core.Spells')
lines.append('{')
lines.append('    using System;')
lines.append('    using System.Collections.Generic;')
lines.append('    using SfNL.Core.Rules;')
lines.append('')
lines.append('    /// <summary>')
lines.append('    /// Catálogo Completo e Oficial dos Encantamentos de Ofício e Magias Avulsas do Manual V109.')
lines.append('    /// Indexa rigorosamente 288 encantamentos de ofício e 130 magias avulsas com fórmulas,')
lines.append('    /// pesos oficiais (1 a 16) e campos operacionais sem perdas.')
lines.append('    /// </summary>')
lines.append('    public static class SpellsCatalogV109')
lines.append('    {')
lines.append('        public const int TOTAL_JOB_SPELLS = 288;')
lines.append('        public const int TOTAL_AVULSA_SPELLS = 130;')
lines.append('        public const int TOTAL_SPELLS = 418;')
lines.append('')
lines.append('        private static readonly List<SpellDefinition> s_allSpells = new List<SpellDefinition>();')
lines.append('        private static readonly Dictionary<int, SpellDefinition> s_spellsById = new Dictionary<int, SpellDefinition>();')
lines.append('        private static readonly Dictionary<string, SpellDefinition> s_spellsByCode = new Dictionary<string, SpellDefinition>(StringComparer.OrdinalIgnoreCase);')
lines.append('        private static readonly Dictionary<string, List<SpellDefinition>> s_spellsByJob = new Dictionary<string, List<SpellDefinition>>(StringComparer.OrdinalIgnoreCase);')
lines.append('        private static readonly Dictionary<string, SpellDefinition> s_spellsByLatinKey = new Dictionary<string, SpellDefinition>(StringComparer.OrdinalIgnoreCase);')
lines.append('')
lines.append('        static SpellsCatalogV109()')
lines.append('        {')
lines.append('            RegisterAllSpells();')
lines.append('        }')
lines.append('')
lines.append('        public static IEnumerable<SpellDefinition> AllSpells { get { return s_allSpells; } }')
lines.append('')
lines.append('        public static SpellDefinition GetById(int id)')
lines.append('        {')
lines.append('            return s_spellsById.ContainsKey(id) ? s_spellsById[id] : null;')
lines.append('        }')
lines.append('')
lines.append('        public static SpellDefinition GetByCode(string code)')
lines.append('        {')
lines.append('            if (string.IsNullOrEmpty(code)) return null;')
lines.append('            return s_spellsByCode.ContainsKey(code) ? s_spellsByCode[code] : null;')
lines.append('        }')
lines.append('')
lines.append('        public static List<SpellDefinition> GetSpellsForJob(string jobName)')
lines.append('        {')
lines.append('            if (string.IsNullOrEmpty(jobName)) return new List<SpellDefinition>();')
lines.append('            return s_spellsByJob.ContainsKey(jobName) ? s_spellsByJob[jobName] : new List<SpellDefinition>();')
lines.append('        }')
lines.append('')
lines.append('        public static SpellDefinition GetByLatinKey(string key)')
lines.append('        {')
lines.append('            if (string.IsNullOrEmpty(key)) return null;')
lines.append('            return s_spellsByLatinKey.ContainsKey(key) ? s_spellsByLatinKey[key] : null;')
lines.append('        }')
lines.append('')
lines.append('        private static void Add(SpellDefinition sp)')
lines.append('        {')
lines.append('            s_allSpells.Add(sp);')
lines.append('            s_spellsById[sp.Id] = sp;')
lines.append('            if (!string.IsNullOrEmpty(sp.Code))')
lines.append('                s_spellsByCode[sp.Code] = sp;')
lines.append('            if (!string.IsNullOrEmpty(sp.JobOrOrigin))')
lines.append('            {')
lines.append('                if (!s_spellsByJob.ContainsKey(sp.JobOrOrigin))')
lines.append('                    s_spellsByJob[sp.JobOrOrigin] = new List<SpellDefinition>();')
lines.append('                s_spellsByJob[sp.JobOrOrigin].Add(sp);')
lines.append('            }')
lines.append('            if (!string.IsNullOrEmpty(sp.LatinIncantation))')
lines.append('            {')
lines.append('                string norm = sp.LatinIncantation.Trim();')
lines.append('                if (!s_spellsByLatinKey.ContainsKey(norm))')
lines.append('                    s_spellsByLatinKey[norm] = sp;')
lines.append('            }')
lines.append('        }')
lines.append('')
lines.append('        private static void RegisterAllSpells()')
lines.append('        {')

# Register 288 Job Spells
for sp in encantamentos:
    lines.append('            Add(new JobSpell {')
    lines.append(f"                Id = {sp['id']},")
    lines.append(f"                Code = {escape_cs(sp['code'])},")
    lines.append(f"                JobOrOrigin = {escape_cs(sp['oficio'])},")
    lines.append(f"                RankTier = {sp['nivel']},")
    lines.append(f"                Name = {escape_cs(sp['oficio'] + ' Grau ' + str(sp['nivel']))},")
    lines.append(f"                LatinIncantation = {escape_cs(sp['chave_latina'])},")
    lines.append(f"                OriginalDescription = {escape_cs(sp['descricao_original'])},")
    lines.append(f"                OperationalDescription = {escape_cs(sp['funcionamento_claro'])},")
    lines.append(f"                DetailedFormula = {escape_cs(sp['formula_detalhada'])},")
    lines.append(f"                CalculationExample = {escape_cs(sp['exemplo_calculo'])},")
    lines.append(f"                Slot = {get_slot_enum(sp['slot'])},")
    lines.append(f"                SlotRaw = {escape_cs(sp['slot'])},")
    lines.append(f"                OfficialWeight = {sp['peso_oficial']},")
    lines.append(f"                Target = {get_target_enum(sp['alvo'])},")
    lines.append(f"                TargetRaw = {escape_cs(sp['alvo'])},")
    lines.append(f"                MatrixAndElementRaw = {escape_cs(sp['matriz_elemento'])},")
    lines.append(f"                PoCost = {sp['custo_po']},")
    req_item = 'true' if 'SIM' in (sp['item_obrigatorio'] or '').upper() else 'false'
    lines.append(f"                RequiresPhysicalItem = {req_item},")
    lines.append(f"                ItemRequiredDescription = {escape_cs(sp['item_obrigatorio'])},")
    lines.append(f"                UnitCreatedOrControlled = {escape_cs(sp['unidade_criada'])},")
    lines.append(f"                ActivationAndCTRaw = {escape_cs(sp['ativacao_ct'])}")
    lines.append('            });')

# Register 130 Avulsa Spells
for sp in avulsas:
    lines.append('            Add(new AvulsaSpell {')
    lines.append(f"                Id = {sp['id']},")
    lines.append(f"                Code = {escape_cs(sp['code'])},")
    lines.append(f"                Name = {escape_cs(sp['nome'])},")
    lines.append(f"                CreatureOrCharacterOrigin = {escape_cs(sp['origem'])},")
    lines.append(f"                JobOrOrigin = {escape_cs(sp['origem'])},")
    lines.append(f"                LatinIncantation = {escape_cs(sp['chave_latina'])},")
    lines.append(f"                OriginalDescription = {escape_cs(sp['descricao_original'])},")
    lines.append(f"                OperationalDescription = {escape_cs(sp['funcionamento_claro'])},")
    lines.append(f"                DetailedFormula = {escape_cs(sp['formula_detalhada'])},")
    lines.append(f"                CalculationExample = {escape_cs(sp['exemplo_calculo'])},")
    lines.append(f"                Slot = {get_slot_enum(sp['slot'])},")
    lines.append(f"                SlotRaw = {escape_cs(sp['slot'])},")
    lines.append(f"                OfficialWeight = {sp['peso_oficial']},")
    lines.append(f"                Target = {get_target_enum(sp['alvo'])},")
    lines.append(f"                TargetRaw = {escape_cs(sp['alvo'])},")
    lines.append(f"                MatrixAndElementRaw = {escape_cs(sp['matriz_elemento'])},")
    lines.append(f"                PoCost = 0,")
    req_item = 'true' if 'SIM' in (sp['item_obrigatorio'] or '').upper() else 'false'
    lines.append(f"                RequiresPhysicalItem = {req_item},")
    lines.append(f"                ItemRequiredDescription = {escape_cs(sp['item_obrigatorio'])},")
    lines.append(f"                UnitCreatedOrControlled = {escape_cs(sp['unidade_criada'])},")
    lines.append(f"                ActivationAndCTRaw = {escape_cs(sp['ativacao_ct'])}")
    lines.append('            });')

lines.append('        }')
lines.append('    }')
lines.append('}')

with open(out_cs, 'w', encoding='utf-8') as f:
    f.write('\n'.join(lines) + '\n')

print(f"Generated {out_cs} successfully.")
