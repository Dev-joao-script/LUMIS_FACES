namespace SfNL.Core.Jobs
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
            Add(new ArcaneCasterJob(1, @"Alquimista", @"Bases", 1, 0.08f, @"Ser inalador ou desconexo", @"Manipulação de substâncias mágicas; formação de Inalador/Desconexo.", @"Equipamentos V8 • Matriz equipáveis, linha 2; EQP-01–15."));
            Add(new CombatantJob(2, @"Escudeiro", @"Bases", 1, 0.05f, @"ser exalador ou desconexo", @"Equipamentos e suporte militar; formação de Exalador/Desconexo.", @"Equipamentos V8 • Matriz equipáveis, linha 3; EQP-01–15."));
            Add(new CombatantJob(3, @"Soldado", @"Bases", 1, 0.05f, @"ser exalador ou desconexo", @"Ataque e defesa física; formação marcial.", @"Equipamentos V8 • Matriz equipáveis, linha 4; EQP-01–15."));
            Add(new ArcaneCasterJob(4, @"Mago", @"Bases", 1, 0.08f, @"Ser Inalador ou Desconexo; Exalador somente com Convite da Guilda dos Magos (sem alterar sua fisiologia nem reserva de Aions)", @"Conjuração elemental; convite não altera fisiologia.", @"Equipamentos V8 • Matriz equipáveis, linha 5; EQP-01–15."));
            Add(new EcclesiasticJob(5, @"Religioso", @"Bases", 1, 0.05f, @"Ser inalador ou desconexo", @"Devoção e formação religiosa.", @"Equipamentos V8 • Matriz equipáveis, linha 6; EQP-01–15."));
            Add(new CombatantJob(6, @"Cavaleiro", @"Bases", 2, 0.05f, @"Soldado 3", @"Formação de Soldado; combate armado.", @"Equipamentos V8 • Matriz equipáveis, linha 7; EQP-01–15."));
            Add(new EcclesiasticJob(7, @"Clérigo", @"Bases", 2, 0.05f, @"Religioso 3", @"Formação de Religioso; cura, proteção e exorcismo.", @"Equipamentos V8 • Matriz equipáveis, linha 8; EQP-01–15."));
            Add(new ArcaneCasterJob(8, @"Bruxo", @"Bases", 2, 0.08f, @"Mago 3 + ser Inalador ou Desconexo", @"Formação de Mago; maldições e transformações.", @"Equipamentos V8 • Matriz equipáveis, linha 9; EQP-01–15."));
            Add(new CombatantJob(9, @"Tharnatos", @"Bases", 2, 0.05f, @"Escudeiro 3", @"Formação de Escudeiro; amplificação física.", @"Equipamentos V8 • Matriz equipáveis, linha 10; EQP-01–15."));
            Add(new CombatantJob(10, @"Arqueiro", @"Bases", 2, 0.12f, @"Soldado 2 + Escudeiro 2", @"Formação Soldado/Escudeiro; precisão à distância.", @"Equipamentos V8 • Matriz equipáveis, linha 11; EQP-01–15."));
            Add(new CombatantJob(11, @"Mercenário", @"Bases", 2, 0.12f, @"Soldado 2", @"Formação de Soldado; sobrevivência marcial.", @"Equipamentos V8 • Matriz equipáveis, linha 12; EQP-01–15."));
            Add(new CombatantJob(12, @"Ladrão", @"Bases", 2, 0.16f, @"Arqueiro 1 + Mercenário 2", @"Formação Arqueiro/Mercenário; furtividade e oportunismo.", @"Equipamentos V8 • Matriz equipáveis, linha 13; EQP-01–15."));
            Add(new ArcaneCasterJob(13, @"Feiticeiro", @"Arcanos e Divinos", 3, 0.08f, @"Convite de guilda (item) + ser Inalador", @"Convite e fisiologia Inalador; eficiência arcana.", @"Equipamentos V8 • Matriz equipáveis, linha 14; EQP-01–15."));
            Add(new ArcaneCasterJob(14, @"Profano", @"Arcanos e Divinos", 3, 0.05f, @"Mago 3 + Clérigo 3 + ser Inalador ou Desconexo", @"Formação Mago/Clérigo; controle de condições.", @"Equipamentos V8 • Matriz equipáveis, linha 15; EQP-01–15."));
            Add(new ArcaneCasterJob(15, @"Corruptora", @"Arcanos e Divinos", 3, 0.05f, @"Profano 3 + ser Inalador ou Desconexo", @"Formação de Profano; corrupção e controle territorial.", @"Equipamentos V8 • Matriz equipáveis, linha 16; EQP-01–15."));
            Add(new ArcaneCasterJob(16, @"Psíonico", @"Arcanos e Divinos", 3, 0.08f, @"Convite de guilda (item) + ser exalador", @"Exalador por requisito, mas treinamento mental e manipulação de objetos.", @"Equipamentos V8 • Matriz equipáveis, linha 17; EQP-01–15."));
            Add(new ArcaneCasterJob(17, @"Astro-Maga", @"Arcanos e Divinos", 3, 0.08f, @"Mago 3 + Convite de Guilda (item) + ser Inalador ou Desconexo", @"Formação de Mago e convite; manipulação astral.", @"Equipamentos V8 • Matriz equipáveis, linha 18; EQP-01–15."));
            Add(new ArcaneCasterJob(18, @"Sacerdotiza do Véu", @"Arcanos e Divinos", 3, 0.12f, @"Mago 3 + Clérigo 2 + ser do tipo Ilusão + ser Inalador ou Desconexo", @"Mago 3 + Clérigo 2; domínio de Ilusão.", @"Equipamentos V8 • Matriz equipáveis, linha 19; EQP-01–15."));
            Add(new ArcaneCasterJob(19, @"Sacerdotiza do Fogo", @"Arcanos e Divinos", 3, 0.08f, @"Mago 3 + Clérigo 2 + ser do tipo Fogo + ser Inalador ou Desconexo", @"Mago 3 + Clérigo 2; domínio de Fogo.", @"Equipamentos V8 • Matriz equipáveis, linha 20; EQP-01–15."));
            Add(new ArcaneCasterJob(20, @"Sacerdotiza da Água", @"Arcanos e Divinos", 3, 0.08f, @"Mago 3 + Clérigo 2 + ser do tipo Água + ser Inalador ou Desconexo", @"Mago 3 + Clérigo 2; domínio de Água.", @"Equipamentos V8 • Matriz equipáveis, linha 21; EQP-01–15."));
            Add(new ArcaneCasterJob(21, @"Sacerdotiza da Terra", @"Arcanos e Divinos", 3, 0.05f, @"Mago 3 + Clérigo 2 + ser do tipo Terra + ser Inalador ou Desconexo", @"Mago 3 + Clérigo 2; domínio de Terra.", @"Equipamentos V8 • Matriz equipáveis, linha 22; EQP-01–15."));
            Add(new ArcaneCasterJob(22, @"Sacerdotiza do Vento", @"Arcanos e Divinos", 3, 0.12f, @"Mago 3 + Clérigo 2 + ser do tipo Vento + ser Inalador ou Desconexo", @"Mago 3 + Clérigo 2; domínio de Vento.", @"Equipamentos V8 • Matriz equipáveis, linha 23; EQP-01–15."));
            Add(new ArcaneCasterJob(23, @"Sacerdotiza das Sombras", @"Arcanos e Divinos", 3, 0.12f, @"Mago 3 + Clérigo 2 + ser do tipo Sombras + ser Inalador ou Desconexo", @"Mago 3 + Clérigo 2; domínio de Sombras.", @"Equipamentos V8 • Matriz equipáveis, linha 24; EQP-01–15."));
            Add(new EcclesiasticJob(24, @"Xamã", @"Arcanos e Divinos", 3, 0.05f, @"Mago 3 + Clérigo 2 + ser do tipo Cósmico + ser Inalador ou Desconexo", @"Mago/Clérigo; almas, espiritualidade e ressurreição.", @"Equipamentos V8 • Matriz equipáveis, linha 25; EQP-01–15."));
            Add(new EcclesiasticJob(25, @"Conde / Condessa", @"Cargos e Títulos", 4, 0.05f, @"Cavaleiro 4", @"Cavaleiro 4; formação de autoridade nobre.", @"Equipamentos V8 • Matriz equipáveis, linha 26; EQP-01–15."));
            Add(new EcclesiasticJob(26, @"Rei / Rainha", @"Cargos e Títulos", 4, 0.03f, @"Chanceler 5", @"Chanceler 5; autoridade monárquica.", @"Equipamentos V8 • Matriz equipáveis, linha 27; EQP-01–15."));
            Add(new EcclesiasticJob(27, @"Hierofante", @"Cargos e Títulos", 4, 0.05f, @"Clerigo 4 + Religioso 3", @"Clérigo/Religioso; autoridade ritual.", @"Equipamentos V8 • Matriz equipáveis, linha 28; EQP-01–15."));
            Add(new EcclesiasticJob(28, @"Primaz", @"Cargos e Títulos", 4, 0.05f, @"Clerigo 4 + Hierofante 2", @"Clérigo/Hierofante; pactos e autoridade religiosa.", @"Equipamentos V8 • Matriz equipáveis, linha 29; EQP-01–15."));
            Add(new EcclesiasticJob(29, @"Arcebispo", @"Cargos e Títulos", 4, 0.05f, @"Bispo  3", @"Bispo 3; sacrifício e amplificação coletiva.", @"Equipamentos V8 • Matriz equipáveis, linha 30; EQP-01–15."));
            Add(new EcclesiasticJob(30, @"Bispo", @"Cargos e Títulos", 4, 0.05f, @"Clerigo 5", @"Clérigo 5; proteção e regeneração.", @"Equipamentos V8 • Matriz equipáveis, linha 31; EQP-01–15."));
            Add(new EcclesiasticJob(31, @"Conde-Bispo", @"Cargos e Títulos", 5, 0.03f, @"Bispo 5 + Conde  5", @"Bispo 5 + Conde 5; autoridade religiosa e nobre.", @"Equipamentos V8 • Matriz equipáveis, linha 32; EQP-01–15."));
            Add(new CombatantJob(32, @"Comandante-Militar", @"Cargos e Títulos", 5, 0.08f, @"Soldado 5", @"Soldado 5; liderança militar.", @"Equipamentos V8 • Matriz equipáveis, linha 33; EQP-01–15."));
            Add(new EcclesiasticJob(33, @"Chanceler", @"Cargos e Títulos", 5, 0.03f, @"Conde / Condessa 5", @"Conde/Condessa 5; autoridade nobre.", @"Equipamentos V8 • Matriz equipáveis, linha 34; EQP-01–15."));
            Add(new CombatantJob(34, @"Vanguarda", @"Cargos e Títulos", 4, 0.03f, @"Tharnatos 3 + Mercenário 2", @"Tharnatos/Mercenário; proteção marcial.", @"Equipamentos V8 • Matriz equipáveis, linha 35; EQP-01–15."));
            Add(new CombatantJob(35, @"Samurai", @"Cargos e Títulos", 4, 0.16f, @"Umbra 2 + Monge 2", @"Umbra/Monge; domínio da espada.", @"Equipamentos V8 • Matriz equipáveis, linha 36; EQP-01–15."));
            Add(new CombatantJob(36, @"Senhor da Guerra", @"Cargos e Títulos", 4, 0.05f, @"Tharnatos 3 + Cavaleiro 3 + arqueiro 2", @"Tharnatos/Cavaleiro/Arqueiro; supremacia física.", @"Equipamentos V8 • Matriz equipáveis, linha 37; EQP-01–15."));
            Add(new ArcaneCasterJob(37, @"Artífice", @"Cargos e Títulos", 4, 0.03f, @"Alquimista 3 + Escudeiro 3 + ser Desconexo", @"Alquimista/Escudeiro; engenharia arcana.", @"Equipamentos V8 • Matriz equipáveis, linha 38; EQP-01–15."));
            Add(new ArcaneCasterJob(38, @"Encantador", @"Outros Especialistas", 4, 0.08f, @"Feiticeiro 2 + Bruxo 2 + ser Inalador", @"Feiticeiro/Bruxo; controle mental e mágico.", @"Equipamentos V8 • Matriz equipáveis, linha 39; EQP-01–15."));
            Add(new EcclesiasticJob(39, @"Druida", @"Outros Especialistas", 4, 0.05f, @"Clérigo 3 + Mago 3 + ser Inalador ou Desconexo", @"Clérigo/Mago; comunhão com a natureza, cura e Fé.", @"Equipamentos V8 • Matriz equipáveis, linha 40; EQP-01–15."));
            Add(new CombatantJob(40, @"Umbra", @"Outros Especialistas", 4, 0.2f, @"Ladrão 3 + Mercenario 3", @"Ladrão/Mercenário; agilidade e combate ninja.", @"Equipamentos V8 • Matriz equipáveis, linha 41; EQP-01–15."));
            Add(new EcclesiasticJob(41, @"Monge", @"Outros Especialistas", 4, 0.12f, @"Soldado 3 + Tharnatos 2", @"Soldado/Tharnatos; disciplina espiritual e meditação.", @"Equipamentos V8 • Matriz equipáveis, linha 42; EQP-01–15."));
            Add(new EcclesiasticJob(42, @"Paladino", @"Outros Especialistas", 5, 0.03f, @"Clérigo 5 + Monge 3 + ser Desconexo", @"Clérigo/Monge; combate sagrado.", @"Equipamentos V8 • Matriz equipáveis, linha 43; EQP-01–15."));
            Add(new CombatantJob(43, @"Campeão Arcano (Adepto da Dama)", @"Outros Especialistas", 5, 0.08f, @"Cavaleiro 3 + Mago 3 + ser Exalador ou Desconexo (Exalador: Convite da Guilda dos Magos obrigatório)", @"Cavaleiro/Mago; técnicas elementais de espada.", @"Equipamentos V8 • Matriz equipáveis, linha 44; EQP-01–15."));
            Add(new CombatantJob(44, @"Passista da Morte", @"Outros Especialistas", 5, 0.2f, @"Campeão Arcano 3 + Vanguarda 3 + ser exclusivamente Desconexo + Alquimista 5 + Escudeiro 5 + Soldado 5 + Mago 5 + Religioso 5 + Cavaleiro 5 + Clérigo 5 + Bruxo 5 + Tharnatos 5 + Arqueiro 5 + Mercenário 5 + Ladrão 5", @"Campeão Arcano/Vanguarda e 12 bases; velocidade e combate marcial.", @"Equipamentos V8 • Matriz equipáveis, linha 45; EQP-01–15."));
            Add(new CombatantJob(45, @"Campeão da Forja", @"Outros Especialistas", 5, 0.03f, @"Vanguarda 3 + Mago 3 + ser Exalador ou Desconexo (Exalador: Convite da Guilda dos Magos obrigatório)", @"Vanguarda/Mago; domínio de equipamentos.", @"Equipamentos V8 • Matriz equipáveis, linha 46; EQP-01–15."));
            Add(new ArcaneCasterJob(46, @"Campeão da Arca", @"Outros Especialistas", 5, 0.05f, @"Clérigo 4 + Artífice 2 + ser Desconexo", @"Clérigo/Artífice; manipulação de Aions e defesa arcana.", @"Equipamentos V8 • Matriz equipáveis, linha 47; EQP-01–15."));
            Add(new CombatantJob(47, @"Atirador Arcano", @"Outros Especialistas", 5, 0.12f, @"Arqueiro 4▲ + opção do Ofício Mago desbloqueada (SEM triângulo mínimo de Mago) + Exalador ou Desconexo; Exalador necessita Convite da Guilda dos Magos, sem mudar sua fisiologia.", @"Arqueiro 4 e acesso a Mago; disparos físicos aprimorados.", @"Equipamentos V8 • Matriz equipáveis, linha 48; EQP-01–15."));
            Add(new CombatantJob(48, @"Grã-Espada", @"Outros Especialistas", 6, 0.05f, @"Campeão da Forja 5 + ser Exalador ou Desconexo", @"Campeão da Forja 5; domínio de armas.", @"Equipamentos V8 • Matriz equipáveis, linha 49; EQP-01–15."));
            Add(new CombatantJob(49, @"Cavaleiros de Sangue", @"Outros Especialistas", 6, 0.08f, @"Campeão Arcano 3 + Monge 2 + ser do tipo Sangue + ser Exalador ou Desconexo", @"Campeão Arcano/Monge; combate físico, sacrifício e absorção vital.", @"Equipamentos V8 • Matriz equipáveis, linha 50; EQP-01–15."));
            Add(new CombatantJob(50, @"Assassinos/Assassinas", @"Outros Especialistas", 6, 0.2f, @"Umbra 5 + ser do tipo Morte + ser Exalador ou Desconexo", @"Umbra 5; execução e armadilhas.", @"Equipamentos V8 • Matriz equipáveis, linha 51; EQP-01–15."));
            Add(new ArcaneCasterJob(51, @"Golemista", @"Outros Especialistas", 6, 0.03f, @"Artífice 4 + Mago 4 + ser Desconexo", @"Artífice/Mago; engenharia e invocações.", @"Equipamentos V8 • Matriz equipáveis, linha 52; EQP-01–15."));
            Add(new ArcaneCasterJob(52, @"Campeão do Tempo", @"Outros Especialistas", 7, 0.08f, @"Campeão da Forja 5▲ + Passista da Morte 5▲ + Campeão Arcano 5▲ + Campeão da Arca 5▲ + elemento Tempo + Desconexo.", @"Quatro campeões em 5▲; manipulação temporal e conjuração.", @"Equipamentos V8 • Matriz equipáveis, linha 53; EQP-01–15."));
            Add(new SecretJob(53, @"Litch", @"Ofícios Secretos", 8, JobClassificationType.ConjuradorArcano, 0.2f, 0.3f, 0.5f, 0.08f, @"Inalador; Mago 5; Bruxo 5; 200 abates; 20 First Bloods; convite secreto após desbloquear a guilda secreta.", @"Destruição elemental e espelhamento INL", @"Equipamentos V8 • Matriz equipáveis, linha 54; EQP-01–15.", 200, 20, 0, @"Heroi"));
            Add(new SecretJob(54, @"Grão Lorde", @"Ofícios Secretos", 8, JobClassificationType.Combatente, 0.5f, 0.3f, 0.2f, 0.05f, @"Exalador; Conde / Condessa 5; Cavaleiro 5; 150 abates; Fama Herói; convite secreto após desbloquear a guilda secreta.", @"Assalto físico e oportunidades", @"Equipamentos V8 • Matriz equipáveis, linha 55; EQP-01–15.", 150, 0, 0, @"Heroi"));
            Add(new SecretJob(55, @"Arauto da Luz", @"Ofícios Secretos", 8, JobClassificationType.EclesiasticoMonarquicoMonastico, 0.25f, 0.5f, 0.25f, 0.08f, @"Inalador; Religioso 5; mais de 100 abates; Fama Beato; convite secreto após desbloquear a guilda secreta.", @"Cura, purificação e prioridade atmosférica", @"Equipamentos V8 • Matriz equipáveis, linha 56; EQP-01–15.", 100, 0, 0, @"Beato"));
            Add(new SecretJob(56, @"Infame do Caos", @"Ofícios Secretos", 8, JobClassificationType.Combatente, 0.5f, 0.3f, 0.2f, 0.12f, @"Exalador; Ladrão 5; Mercenário 5; 300 abates; 10 Triple Kills; Fama Herói; convite secreto após desbloquear a guilda secreta.", @"Controle de campo e punição de recuperação", @"Equipamentos V8 • Matriz equipáveis, linha 57; EQP-01–15.", 300, 0, 10, @"Heroi"));
        }
    }
}
