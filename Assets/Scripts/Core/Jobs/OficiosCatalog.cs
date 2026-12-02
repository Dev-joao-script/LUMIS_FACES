namespace SfNL.Core.Jobs
{
    using System;
    using System.Collections.Generic;
    using SfNL.Core.Rules;
    using SfNL.Core.Spells;

    /// <summary>
    /// Identificador Canônico dos 56 Ofícios Homologados na V109 (Manual_Magia_Oficios_V109.xlsx).
    /// </summary>
    public enum OficioId
    {
        None = 0,
        Alquimista = 1,
        Escudeiro = 2,
        Soldado = 3,
        Mago = 4,
        Religioso = 5,
        Cavaleiro = 6,
        Clerigo = 7,
        Bruxo = 8,
        Tharnatos = 9,
        Arqueiro = 10,
        Mercenario = 11,
        Ladrao = 12,
        Feiticeiro = 13,
        Profano = 14,
        Corruptora = 15,
        Psionico = 16,
        AstroMaga = 17,
        SacerdotisaDoVeu = 18,
        SacerdotisaDoFogo = 19,
        SacerdotisaDaAgua = 20,
        SacerdotisaDaTerra = 21,
        SacerdotisaDoVento = 22,
        SacerdotisaDasSombras = 23,
        Xama = 24,
        CondeCondessa = 25,
        ReiRainha = 26,
        Hierofante = 27,
        Primaz = 28,
        Arcebispo = 29,
        Bispo = 30,
        CondeBispo = 31,
        ComandanteMilitar = 32,
        Chanceler = 33,
        Vanguarda = 34,
        Samurai = 35,
        SenhorSenhoraDaGuerra = 36,
        Artifice = 37,
        Encantador = 38,
        Druida = 39,
        Umbra = 40,
        Monge = 41,
        Paladino = 42,
        CampeaoArcano = 43,
        PassistaDaMorte = 44,
        CampeaoDaForja = 45,
        CampeaoDaArca = 46,
        AtiradorArcano = 47,
        GraEspada = 48,
        CavaleirosDeSangue = 49,
        AssassinosAssassinas = 50,
        Golemista = 51,
        CampeaoDoTempo = 52,
        // 4 Ofícios Secretos Homologados V106/V109 (Grau 8)
        Litch = 53,
        GraoLorde = 54,
        ArautoDaLuz = 55,
        InfameDoCaos = 56
    }

    /// <summary>
    /// Compatibilidade com referências legadas a BroochRank:
    /// Mapeado rigorosamente aos patamares de Domínio V109 (DominioRank 1 a 9).
    /// </summary>
    public enum BroochRank
    {
        SemOficio = 0,
        Iniciado = 1,     // ▲
        Adepto = 2,       // ▲▲
        Mestre = 3,       // ▲▲▲
        Virtuoso = 4,     // ▲▲▲▲
        Ascendente = 5,   // ★ (Teto convencional)
        Transcendente = 6,// ★★ (Secretos)
        Soberano = 7,     // ★★★
        Primordial = 8,   // ★★★★
        Absoluto = 9      // ★★★★★ (Astro-Maga)
    }

    public class OficioDefinition
    {
        public OficioId Id { get; set; }
        public string Name { get; set; }
        public string GuildName { get; set; }
        public int TierGrade { get; set; } // Grau 1 a 8
        public ElementType PrimaryType { get; set; }
        public List<SpellDefinition> Spells { get; private set; }

        public OficioDefinition()
        {
            Name = "Ofício";
            GuildName = "";
            TierGrade = 1;
            PrimaryType = ElementType.Fisico;
            Spells = new List<SpellDefinition>();
        }
    }

    public static class OficiosCatalog
    {
        public const int TOTAL_OFICIOS = 56;
        private static readonly Dictionary<OficioId, OficioDefinition> s_catalog = new Dictionary<OficioId, OficioDefinition>();

        static OficiosCatalog()
        {
            RegisterAllOficios();
        }

        public static OficioDefinition Get(OficioId id)
        {
            return s_catalog.ContainsKey(id) ? s_catalog[id] : s_catalog[OficioId.Soldado];
        }

        public static IEnumerable<OficioDefinition> All
        {
            get { return s_catalog.Values; }
        }

        private static void RegisterAllOficios()
        {
            // Sincroniza com OficiosCatalogV109 como fonte canônica dos 56 ofícios
            for (int i = 1; i <= TOTAL_OFICIOS; i++)
            {
                OficioId id = (OficioId)i;
                JobDefinition job = OficiosCatalogV109.GetById(i);
                if (job == null) continue;

                OficioDefinition def = new OficioDefinition();
                def.Id = id;
                def.Name = job.Name;
                def.GuildName = string.Format("Guilda de {0}", job.Name);
                def.TierGrade = job.TierGrade;
                def.PrimaryType = ElementType.Fisico;

                s_catalog[id] = def;
            }
        }
    }
}
