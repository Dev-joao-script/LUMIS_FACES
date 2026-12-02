// ----------------------------------------------------------------------------
// SANGUE DE FERA, NOME DE LENDA (SfNL) - V109
// ConditionSystem.cs: Catálogo Canônico e Instâncias Operacionais das 52 Condições (COND-01 a COND-52)
// Fonte Normativa: Manual_Magia_Oficios_V109.xlsx (aba 'Condições', Linhas 2-53)
// ----------------------------------------------------------------------------
namespace SfNL.Core.Rules
{
    using System;
    using System.Collections.Generic;

    public enum StatusCondition
    {
        None = 0,
        ParalisiaTemporal = 1, // COND-01 (Stop)
        Paralisia = 1,          // Alias
        Sono = 2,              // COND-02
        Petrificacao = 3,      // COND-03
        Petrificado = 3,       // Alias
        Seducao = 4,           // COND-04 (Charme)
        Confusao = 5,          // COND-05
        Sapo = 6,              // COND-06
        Furia = 7,             // COND-07 (Berserker)
        Imobilizar = 8,        // COND-08
        Desabilitar = 9,       // COND-09
        Silencio = 10,         // COND-10
        Cegueira = 11,         // COND-11
        Veneno = 12,           // COND-12
        SentencaDeMorte = 13,  // COND-13
        Zombie = 14,           // COND-14
        Oleo = 15,             // COND-15
        Aceleracao = 16,       // COND-16
        Lentidao = 17,         // COND-17
        BarreiraMagica = 18,   // COND-18
        Protect = 18,          // Alias
        Shell = 18,            // Alias
        Regen = 19,            // COND-19
        AutoRessurreicao = 20, // COND-20
        FeAmplificada = 21,    // COND-21
        ImpetoAmplificado = 22,// COND-22
        FervorAmplificado = 23,// COND-23
        Reflexao = 24,         // COND-24
        Levitacao = 25,        // COND-25
        Float = 25,            // Alias
        Vampirismo = 26,       // COND-26
        Hemorragia = 27,       // COND-27
        Etereo = 28,           // COND-28
        Atordoamento = 29,     // COND-29
        ParalisiaSustentada = 30, // COND-30
        PerseguicaoCompulsoria = 31, // COND-31
        Invisibilidade = 32,   // COND-32
        Excomunhao = 33,       // COND-33
        BloqueioDeCura = 34,   // COND-34
        BloqueioDeReacao = 35, // COND-35
        IraDoCavaleiroDeSangue = 36, // COND-36
        Degeneracao = 37,      // COND-37
        InfligirDor = 38,      // COND-38
        FrioPeriodico = 39,    // COND-39
        MarcaDeSentenca = 40,  // COND-40
        Letal = 41,            // COND-41
        Moribundo = 42,        // COND-42
        ImunidadeDebuffs = 43, // COND-43
        ImunidadeTransformacoes = 44, // COND-44
        RegeneracaoFisiologica = 45, // COND-45
        Torpor = 46,           // COND-46
        ConversaoPermanente = 47, // COND-47
        ControlePorAgua = 48,  // COND-48
        AgregadorImpeto = 49,  // COND-49
        MaldicaoDeCaminho = 50,// COND-50
        Tontura = 51,          // COND-51
        Aniquilador = 52,      // COND-52
        VinculumTardum = 53,   // Efeito específico de Lentidão de 40% (Seção 10 SfNL V110)
        MortoDefinitivo = 99   // Vital permanent state
    }

    public class ConditionDefinition
    {
        public string Id { get; set; }
        public StatusCondition Status { get; set; }
        public string Name { get; set; }
        public string Category { get; set; }
        public string OperationalRule { get; set; }
        public string ParametersFormula { get; set; }
        public string DurationTrigger { get; set; }

        public ConditionDefinition(string id, StatusCondition status, string name, string cat, string rule, string formula, string duration)
        {
            Id = id;
            Status = status;
            Name = name;
            Category = cat;
            OperationalRule = rule;
            ParametersFormula = formula;
            DurationTrigger = duration;
        }
    }

    /// <summary>
    /// Instância Operacional de Condição ativa em uma unidade de combate.
    /// Armazena duração restante, intensidade, fonte, snapshot e relógio de pulso.
    /// </summary>
    public class ConditionInstance
    {
        public string Id { get; set; }
        public StatusCondition Status { get; set; }
        public CharacterData TargetUnit { get; set; }
        public CharacterData CasterUnit { get; set; }
        public string Source { get; set; }
        public float Intensity { get; set; }
        public int AppliedClocktick { get; set; }
        public int ExpirationClocktick { get; set; }
        public int RemainingDurationTicks { get; set; }
        public int NextPulseClocktick { get; set; }
        public float SnapshotPower { get; set; }
        public bool IsPermanent { get; set; }
        public bool IsSuspended { get; set; }
        public Action<CharacterData> OnExpiringAction { get; set; }

        public ConditionInstance(string id, StatusCondition status, CharacterData target, CharacterData caster = null,
            int durationTicks = -1, float intensity = 0f, string source = "", int appliedTick = 0)
        {
            Id = id;
            Status = status;
            TargetUnit = target;
            CasterUnit = caster;
            Source = source;
            Intensity = intensity;
            AppliedClocktick = appliedTick;
            RemainingDurationTicks = durationTicks;
            ExpirationClocktick = (durationTicks > 0) ? (appliedTick + durationTicks) : -1;
            NextPulseClocktick = appliedTick + 1;
            SnapshotPower = 0f;
            IsPermanent = (durationTicks < 0);
            IsSuspended = false;
        }

        public bool TickClock()
        {
            if (IsPermanent || IsSuspended || RemainingDurationTicks <= 0) return false;
            RemainingDurationTicks--;
            return RemainingDurationTicks <= 0;
        }
    }

    public static class ConditionSystem
    {
        private static readonly Dictionary<string, ConditionDefinition> s_conditions = new Dictionary<string, ConditionDefinition>();
        private static readonly Dictionary<StatusCondition, ConditionDefinition> s_conditionsByStatus = new Dictionary<StatusCondition, ConditionDefinition>();

        static ConditionSystem()
        {
            RegisterAllConditions();
        }

        public static ConditionDefinition Get(string id)
        {
            return s_conditions.ContainsKey(id) ? s_conditions[id] : null;
        }

        public static ConditionDefinition GetByStatus(StatusCondition status)
        {
            return s_conditionsByStatus.ContainsKey(status) ? s_conditionsByStatus[status] : null;
        }

        public static IEnumerable<ConditionDefinition> All { get { return s_conditions.Values; } }

        public static ConditionInstance CreateInstance(StatusCondition status, CharacterData target, CharacterData caster = null, int durationTicks = -1, float intensity = 0f, string source = "", int currentTick = 0)
        {
            ConditionDefinition def = GetByStatus(status);
            string id = (def != null) ? def.Id : string.Format("COND-{0:D2}", (int)status);
            return new ConditionInstance(id, status, target, caster, durationTicks, intensity, source, currentTick);
        }

        public static bool IsDebuff(StatusCondition s)
        {
            switch (s)
            {
                case StatusCondition.ParalisiaTemporal:
                case StatusCondition.Sono:
                case StatusCondition.Petrificacao:
                case StatusCondition.Seducao:
                case StatusCondition.Confusao:
                case StatusCondition.Sapo:
                case StatusCondition.Furia:
                case StatusCondition.Imobilizar:
                case StatusCondition.Desabilitar:
                case StatusCondition.Silencio:
                case StatusCondition.Cegueira:
                case StatusCondition.Veneno:
                case StatusCondition.SentencaDeMorte:
                case StatusCondition.Oleo:
                case StatusCondition.Lentidao:
                case StatusCondition.Hemorragia:
                case StatusCondition.Atordoamento:
                case StatusCondition.ParalisiaSustentada:
                case StatusCondition.PerseguicaoCompulsoria:
                case StatusCondition.Excomunhao:
                case StatusCondition.BloqueioDeCura:
                case StatusCondition.BloqueioDeReacao:
                case StatusCondition.Degeneracao:
                case StatusCondition.InfligirDor:
                case StatusCondition.FrioPeriodico:
                case StatusCondition.MarcaDeSentenca:
                case StatusCondition.Torpor:
                case StatusCondition.ControlePorAgua:
                case StatusCondition.MaldicaoDeCaminho:
                case StatusCondition.Tontura:
                    return true;
                default:
                    return false;
            }
        }

        public static bool IsBuff(StatusCondition s)
        {
            switch (s)
            {
                case StatusCondition.Aceleracao:
                case StatusCondition.BarreiraMagica:
                case StatusCondition.Regen:
                case StatusCondition.AutoRessurreicao:
                case StatusCondition.FeAmplificada:
                case StatusCondition.ImpetoAmplificado:
                case StatusCondition.FervorAmplificado:
                case StatusCondition.Reflexao:
                case StatusCondition.Levitacao:
                case StatusCondition.Invisibilidade:
                case StatusCondition.ImunidadeDebuffs:
                case StatusCondition.ImunidadeTransformacoes:
                case StatusCondition.RegeneracaoFisiologica:
                case StatusCondition.AgregadorImpeto:
                    return true;
                default:
                    return false;
            }
        }

        private static void Add(ConditionDefinition cd)
        {
            s_conditions[cd.Id] = cd;
            s_conditionsByStatus[cd.Status] = cd;
        }

        private static void RegisterAllConditions()
        {
            Add(new ConditionDefinition(@"COND-01", (StatusCondition)1, @"Paralisia Temporal (Stop)", @"Incapacitação", @"CT congelado; não age, não reage; todas as evasões=0; cancela conjuração. Inalação bloqueada enquanto condição ativa (CN21/Eq.121).", @"ΔCT=0; EV=0", @"Duração da fonte em Clockticks globais; relógio continua avançando."));
            Add(new ConditionDefinition(@"COND-02", (StatusCondition)2, @"Sono", @"Incapacitação", @"CT acumula normalmente; não age, move, reage nem desvia. Um acerto físico válido acorda imediatamente, inclusive se D_HP=0; erro ou bloqueio integral não acorda. Inalação bloqueada enquanto condição ativa (CN21/Eq.121).", @"CT normal; EV=0; acerto físico válido ⇒ remover Sono, independentemente de D_HP.", @"Duração da fonte; quebra por acerto físico; expiração temporária pelo Relógio Global (Clockticks), se aplicável."));
            Add(new ConditionDefinition(@"COND-03", (StatusCondition)3, @"Petrificação", @"Transformação", @"Imune a todo dano físico, mágico, elemental e de terreno, inclusive queda; não é alvo direto de ataques; cura e itens HP/Aions não funcionam. Ao petrificar, limpar buffs/debuffs e interromper Sentença de Morte; imune a novos estados comuns e Letal. CT congelado; sem ações/reação; conta como incapacitado para derrota. Inato Terra imune à Petrificação. Ocupa quadrado como obstáculo sólido. Exceções: remoção específica da pedra, manipulação de atributos (ataque, evasão, defesa etc.), empurrão por área ou colisão com outra unidade; deslocamento/queda sem dano. Zombie e Vampiro são identidades raciais permanentes: Raça exibida na Ficha muda para Zombie ou Vampiro; raça original é preservada para TODOS bônus, penalidades, progressão e regras raciais originais, acrescidas das regras próprias da transformação. Petrificação impede novas transformações (Zombie, Vampiro, Sapo, Etéreo etc.). Sapo, Etéreo, Zombie e Vampiro podem ser petrificados, respeitando imunidades; remover temporárias ao petrificar; identidade Zombie/Vampiro permanece, efeitos suspensos durante Petrificação; ao despetrificar retoma identidade. Zombie e Vampiro podem ficar Etéreos. Coleira do Vampiro preservada. Inalação bloqueada enquanto condição ativa (CN21/Eq.121).", @"P_acerto=dano=0 para ataques contra estátua; ΔCT=0; Letal inaplicável.", @"Saxum Vinculum: indefinida até remoção específica."));
            Add(new ConditionDefinition(@"COND-04", (StatusCondition)4, @"Sedução (Charme)", @"Controle mental", @"IA inimiga controla; ataca aliados originais e cura oponentes. Remover somente ao sofrer dano físico positivo efetivamente retirado do HP.", @"D_HP físico>0 ⇒ remover Sedução.", @"Duração da fonte em Clockticks; quebra por dano físico positivo ao HP."));
            Add(new ConditionDefinition(@"COND-05", (StatusCondition)5, @"Confusão", @"Controle mental", @"IA age aleatoriamente; pode atacar qualquer lado ou usar habilidades. Remover somente ao sofrer dano físico positivo efetivamente retirado do HP. Inalação bloqueada enquanto condição ativa (CN21/Eq.121).", @"D_HP físico>0 ⇒ remover Confusão.", @"Duração da fonte em Clockticks; quebra por dano físico positivo ao HP."));
            Add(new ConditionDefinition(@"COND-06", (StatusCondition)6, @"Sapo", @"Transformação", @"Apenas ataque básico e encantamentos de Druida; todas as Reações bloqueadas. Mantém S-EV/A-EV conforme regras usuais. Ataque básico do sapo causa 2 HP fixos ao acertar. Reduz tolerância vertical de ataques contra o sapo em 1 unidade, com mínimo zero. Pode ser petrificado; condição temporária Sapo removida ao petrificar. Sapo não reduz inalação.", @"C-EV=W-EV=0; S-EV/A-EV normais; D_físico_recebido=floor(1,5×D_final); D_ataque_sapo=2 HP fixos; tolerância vertical=max(0,tolerância original−1); Eq.66 K=1.", @"Forma Bufonis: 2 Clockticks globais."));
            Add(new ConditionDefinition(@"COND-07", (StatusCondition)7, @"Fúria (Berserker)", @"Controle mental", @"Sem controle manual; ataques físicos básicos contra alvo mais próximo. Não substitui Ira do Cavaleiro de Sangue nem Berserker próprio do Zumbi. Entre alvos igualmente próximos e acessíveis, sortear; sem alvo acessível, encerrar o turno.", @"PA×1,5; sorteio entre alvos igualmente próximos e acessíveis.", @"Duração da fonte em Clockticks globais."));
            Add(new ConditionDefinition(@"COND-08", (StatusCondition)8, @"Imobilizar", @"Restrição", @"Não anda; ataque, magia, item e Reação permitidos.", @"Movimento voluntário=0", @"Duração da fonte; expiração temporária pelo Relógio Global (Clockticks), se aplicável."));
            Add(new ConditionDefinition(@"COND-09", (StatusCondition)9, @"Desabilitar", @"Restrição", @"Movimento e Suporte passivo permitidos; ataque básico, Ofício, itens, novas ativações de Aura e Reação bloqueados. Efeitos de ativações anteriores permanecem. Interrompe imediatamente conjuração em andamento. Inalação bloqueada enquanto condição ativa (CN21/Eq.121).", @"Ação=0; Reação=0; nova Aura=0; Movimento/Suporte=normal; cancelar conjuração em andamento.", @"Duração da fonte; expiração temporária pelo Relógio Global (Clockticks), se aplicável."));
            Add(new ConditionDefinition(@"COND-10", (StatusCondition)10, @"Silêncio", @"Restrição", @"Movimento, ataque básico, itens, Suporte passivo e Reação permitidos. Novas ativações de Ofício e Aura bloqueadas; efeitos de ativações anteriores permanecem. Cancela recitação imediatamente. Silêncio não bloqueia inalação, embora interrompa conjuração conforme regras próprias.", @"Ofício/Aura: novas ativações=0; demais categorias permitidas.", @"Duração/gatilho da fonte; Clockticks para duração."));
            Add(new ConditionDefinition(@"COND-11", (StatusCondition)11, @"Cegueira", @"Debuff", @"Reduz pela metade a chance final de acerto de ataques físicos comuns; zera evasão de classe e escudo.", @"P_final_físico×0,50 (após cálculo de chance final); C-EV=S-EV=0", @"Duração da fonte em Clockticks globais. Umbra Nexus! (Ofícios e Avulsas): 8 Clockticks após aplicação bem-sucedida; reaplicação válida substitui duração, sem acumular (Eq.107)."));
            Add(new ConditionDefinition(@"COND-12", (StatusCondition)12, @"Veneno", @"Dano periódico", @"Veneno cancela Regen mágico, impede reaplicação enquanto ativo e suspende a regeneração fisiológica FE03. Pode matar. Não aplica armadura nem resistência genérica; aplicar Matriz 18×18 Veneno vs inato da vítima uma vez, imunidades e reduções específicas de Veneno. Ex.: Sangue 2×; Fogo 0×. Preservar exceções raciais da Matriz (Oni).", @"D_veneno=floor(HPmax_ef/8 × M18(Veneno,inato_alvo) × Π(1−r_específica)); imunidade=0; sem armadura; letalidade conforme Eq.55.", @"Final de cada turno próprio; duração em Clockticks globais."));
            Add(new ConditionDefinition(@"COND-13", (StatusCondition)13, @"Sentença de Morte", @"Condição de morte", @"Contagem padrão 3; ao zerar aplica Letal, respeitando imunidades e Eq.55. Petrificação interrompe e limpa Sentença; Letal inaplicável à estátua.", @"T=3 padrão; T=5 Laqueus Mortis; Eq.55", @"Contagem pelo Relógio Global (Clockticks), não turno próprio."));
            Add(new ConditionDefinition(@"COND-14", (StatusCondition)14, @"Zombie (Zumbi)", @"Transformação permanente", @"Transformação permanente aplicada por encantamento/item a alvo Moribundo elegível. Sucesso reanima como Zombie com HP máximo. Zombie não recebe ressurreição comum. Cura por magia/item causa dano. Regras particulares de criaturas mortas-vivas no catálogo de criaturas. Zombie e Vampiro são identidades raciais permanentes: Raça exibida na Ficha muda para Zombie ou Vampiro; raça original é preservada para TODOS bônus, penalidades, progressão e regras raciais originais, acrescidas das regras próprias da transformação. Petrificação impede novas transformações (Zombie, Vampiro, Sapo, Etéreo etc.). Sapo, Etéreo, Zombie e Vampiro podem ser petrificados, respeitando imunidades; remover temporárias ao petrificar; identidade Zombie/Vampiro permanece, efeitos suspensos durante Petrificação; ao despetrificar retoma identidade. Zombie e Vampiro podem ficar Etéreos. Coleira do Vampiro preservada. Zombie já transformado: na primeira morte do ciclo, retorno garantido após 3 Clockticks globais com HP máximo; na segunda, retorno garantido após 10 Clockticks globais com HP máximo e renovação da capacidade de retorno de 3 Clockticks. Repetir alternância 3/10 sem limite enquanto encontro ativo. Moribundo não conta como unidade viva; se grupo derrotado, finalizar encontro e cancelar retorno. Sem sorteio de retorno espontâneo; chance da transformação inicial continua definida pela fonte. Não é ressurreição comum.", @"T=3 se capacidade de retorno rápido disponível; senão T=10. HP_retorno=HPmax_A; após retorno de 3 ticks consumir capacidade; após retorno de 10 ticks renovar. Retorno somente se encontro ativo.", @"Identidade permanente; retorno alternado 3/10 Clockticks, enquanto encontro ativo."));
            Add(new ConditionDefinition(@"COND-15", (StatusCondition)15, @"Óleo (Oil)", @"Debuff elemental", @"Óleo dobra o dano elemental de Fogo uma vez. Consome após dano efetivo de ataque de Fogo (inclusive misto com Fogo) ou cura que recupere HP positivamente; erro, bloqueio integral, dano zero ou cura sem recuperação não consomem. Oni imune ao Óleo.", @"D_Fogo×2 uma vez; consumo se dano efetivo positivo ou cura positiva; Oni imune.", @"Até gatilho de consumo ou cura; expiração temporária pelo Relógio Global (Clockticks), se aplicável."));
            Add(new ConditionDefinition(@"COND-16", (StatusCondition)16, @"Aceleração", @"Buff de CT", @"Aumenta velocidade de preenchimento da barra CT. Aceleração e Lentidão são mutuamente exclusivas: a última aplicação bem-sucedida substitui a outra. Mesma condição segue reaplicação da Mecânicas 63. Preservar limite Speed 60 e exceção Passista da Morte; Vinculum Tardum mantém Lentidão específica de 40%.", @"ΔCT=Speed×1,5", @"Duração da fonte; expiração temporária pelo Relógio Global (Clockticks), se aplicável."));
            Add(new ConditionDefinition(@"COND-17", (StatusCondition)17, @"Lentidão", @"Debuff de CT", @"Reduz pela metade preenchimento CT como condição padrão; Vinculum Tardum possui versão específica. Aceleração e Lentidão são mutuamente exclusivas: a última aplicação bem-sucedida substitui a outra. Mesma condição segue reaplicação da Mecânicas 63. Preservar limite Speed 60 e exceção Passista da Morte; Vinculum Tardum mantém Lentidão específica de 40%.", @"ΔCT=Speed×0,5 (padrão); Vinculum: Speed'=round(0,60×Speed); T=round(5×(1−r))", @"Duração da fonte; expiração temporária pelo Relógio Global (Clockticks), se aplicável."));
            Add(new ConditionDefinition(@"COND-18", (StatusCondition)18, @"Barreira Mágica", @"Buff defensivo", @"Barreira ativa reduz todo dano mágico recebido em 1/3, sem rolagem de ativação.", @"m_hab=1/3 na Eq.53; redução de dano sempre ativa.", @"T=1+floor(Fé_ef do conjurador/50), Clockticks globais, salvo duração específica."));
            Add(new ConditionDefinition(@"COND-19", (StatusCondition)19, @"Regeneração mágica (Regen)", @"Buff periódico", @"Regeneração mágica vigente: leve 10%, média 20%, forte 30%, divina 40%; Matriz uma vez. Prioridade sobre FE03 e regras do Bispo preservadas. Veneno cancela e impede Regen enquanto ativo.", @"R=min(HP_faltante,floor(HPmax×q×M18))", @"Um pulso por rodada global salvo gatilho específico; duração de condição em Clockticks."));
            Add(new ConditionDefinition(@"COND-20", (StatusCondition)20, @"Auto-Ressurreição", @"Buff / retorno", @"Se Auto-Ressurreição estiver ativa na confirmação de Moribundo, reservar retorno após T=4−ceil(LVL_fonte/30) Clockticks globais (LVL 1–120; T=0 significa retorno imediato após confirmação da morte). HP bruto = 12,5% do HP máximo do conjurador aplicador, sem MA, Fé, Matriz ou cálculo de Cura Leve. Consumir buff ao retornar; limpar demais estados ao confirmar Moribundo. Zombie não recebe ressurreição comum. Encantamentos de Ofício específicos prevalecem; Anima Mea Redeat! conserva regra própria. Itens: LVL do item para T e regras específicas de HP no catálogo de itens.", @"y=ceil(LVL_fonte/30); T=4−y; t_retorno=t_morte+T; HP_retorno=min(HPmax_A,floor(0,125×HPmax_C)); sem Matriz. Convenção de implementação: registrar LVL e HPmax_C efetivo na aplicação; limitar ao HP máximo do receptor ao retornar.", @"3/2/1/0 Clockticks globais após Moribundo; consome buff ao retornar."));
            Add(new ConditionDefinition(@"COND-21", (StatusCondition)21, @"Fé Amplificada", @"Buff de atributo", @"Eleva temporariamente Fé a pelo menos 100; outros atributos não são alterados. Conjuração, custo, cura, efeitos e concentração; não aumenta dano mágico direto.", @"Fé_amplificado=max(Fé_ef_sem_estado,100)", @"T=1+floor(Fé_ef do conjurador/50), Clockticks, salvo duração específica."));
            Add(new ConditionDefinition(@"COND-22", (StatusCondition)22, @"Ímpeto Amplificado", @"Buff de atributo", @"Eleva temporariamente Ímpeto a pelo menos 100; outros atributos não são alterados. Dano físico, crítico, resistência física, Reação, concentração e Parry.", @"Ímpeto_amplificado=max(Ímpeto_ef_sem_estado,100)", @"T=1+floor(Fé_ef do conjurador/50), Clockticks, salvo duração específica."));
            Add(new ConditionDefinition(@"COND-23", (StatusCondition)23, @"Fervor Amplificado", @"Buff de atributo", @"Eleva temporariamente Fervor a pelo menos 100; outros atributos não são alterados. Dano mágico, resistência mágica, custo de Aions e aplicação de efeitos.", @"Fervor_amplificado=max(Fervor_ef_sem_estado,100)", @"T=1+floor(Fé_ef do conjurador/50), Clockticks, salvo duração específica."));
            Add(new ConditionDefinition(@"COND-24", (StatusCondition)24, @"Reflexão", @"Buff defensivo", @"Reflexão pode ricochetear sem limite de contagem; a cada receptor elegível, novo teste com a chance própria da fonte e ajustes aplicáveis. Se refletir, sortear outro receptor elegível aleatoriamente, sem retorno à origem do ataque/trecho refletido (origem original e emissor do trecho recebido excluídos; interpretação de origem registrada). Preservar autoria, snapshot e elementos originais; recalcular evasões, defesas, imunidades, reações e Matriz em cada receptor. Não acumular multiplicadores por ricochete. Exceções de cada encantamento prevalecem. Se a reflexão for bem-sucedida e não houver receptor alternativo válido, dissipar o ataque.", @"P_refletir=chance da fonte, a cada ricochete; Ventus=clamp(25+0,25×(Fervor−50),5,75)%, Eq.47 quando elegível. Sem limite de cadeia. Sem receptor alternativo válido após sucesso: dissipar.", @"Duração da fonte em Clockticks; padrão Eq.7 na ausência de duração própria."));
            Add(new ConditionDefinition(@"COND-25", (StatusCondition)25, @"Levitação", @"Buff de terreno", @"Flutua 1 unidade acima do solo. Imune a ataques e efeitos que exigem contato com o solo (terremoto, espinhos do chão, lava, água profunda, armadilhas de pisar). Não concede imunidade geral ao elemento Terra: rochas arremessadas, projéteis e armas encantadas com Terra continuam elegíveis. Classificar fonte pela propriedade RequerContatoSolo.", @"altura relativa +1; RequerContatoSolo=true ⇒ efeito terrestre não se aplica; Terra sem contato obrigatório segue resolução normal.", @"Duração da fonte; expiração pelo Relógio Global."));
            Add(new ConditionDefinition(@"COND-26", (StatusCondition)26, @"Vampirismo", @"Transformação permanente", @"À noite +2 Speed. De dia recebe 50% dano Luz por turno; inato Sombras/Morte morre imediatamente. Não usa Luz/Cósmico; se inato Sombras +10% em todos os danos. Coleira de Vampiro (acessório Artífice) mantém condição, impede penalidades 1 e 2, não removível após equipar. Exposição diurna no início do turno próprio: 50% do HP máximo efetivo × M18(Luz,inato), com exceções raciais e imunidades; sem armadura. Inatos Sombras ou Morte morrem instantaneamente de dia conforme regra original. Coleira mantém Vampirismo, anula penalidades 1 e 2, não pode ser removida. Zombie e Vampiro são identidades raciais permanentes: Raça exibida na Ficha muda para Zombie ou Vampiro; raça original é preservada para TODOS bônus, penalidades, progressão e regras raciais originais, acrescidas das regras próprias da transformação. Petrificação impede novas transformações (Zombie, Vampiro, Sapo, Etéreo etc.). Sapo, Etéreo, Zombie e Vampiro podem ser petrificados, respeitando imunidades; remover temporárias ao petrificar; identidade Zombie/Vampiro permanece, efeitos suspensos durante Petrificação; ao despetrificar retoma identidade. Zombie e Vampiro podem ficar Etéreos. Coleira do Vampiro preservada.", @"Osculum: P=clamp(15+0,25×(Ímpeto_ef−50),5,75)%; exige golpe válido e alvo previamente ferido. D_solar=floor(0,5×HPmax_ef×M18(Luz,inato)); exceção Sombras/Morte: morte instantânea; Coleira: penalidades 1 e 2 anuladas.", @"Permanente; pulso solar no início do turno próprio."));
            Add(new ConditionDefinition(@"COND-27", (StatusCondition)27, @"Hemorragia", @"Dano periódico especial", @"Não é debuff comum; começa em 1% do HP máximo e sobe 1 ponto percentual por pulso; cura que completa HP remove.", @"D_n=0,01×n×HPmax; P=clamp(25+0,25×(Ímpeto_ef−50),5,75)%", @"Início de cada turno próprio da vítima"));
            Add(new ConditionDefinition(@"COND-28", (StatusCondition)28, @"Etéreo", @"Transformação", @"Dano físico causado e recebido zero; pode atacar/ser alvo; dano mágico recebido ×1,5. Zombie e Vampiro podem ficar Etéreos; Petrificação impede aplicação. Corpus Fiat Spiritus! dura conforme Eq.7, salvo duração específica. Etéreo: capacidade de absorção ×1,5; S da fila inalterado na interpretação V4.", @"Eq.66: K aliado 1,25; inimigo 0,75 em Corpus Fiat Spiritus; T=1+floor(Fé_C_ef/50) Clockticks para Corpus.", @"T=1+floor(Fé_C_ef/50) Clockticks para Corpus Fiat Spiritus!, salvo duração específica."));
            Add(new ConditionDefinition(@"COND-29", (StatusCondition)29, @"Atordoamento", @"Incapacitação", @"CT continua enchendo; movimento, ações e Reações bloqueados; evasões preservadas. Duração e chance da fonte (Mars: 1 Clocktick, K=0,75).", @"CT normal; ação/movimento/reação=0; EV normal; Eq.66 K=0,75 Mars", @"1 turno em Mars; expiração temporária pelo Relógio Global (Clockticks), se aplicável."));
            Add(new ConditionDefinition(@"COND-30", (StatusCondition)30, @"Paralisia sustentada", @"Incapacitação", @"Motus Sistatur mantém paralisia enquanto Profano não mover nem agir. CT congelado, movimento, ações e Reações bloqueados; todas as evasões zeradas.", @"Eq.66 K=0,80; Circulus mantém garantia própria; ΔCT=0; ação/movimento/reação=0; EV=0.", @"Enquanto sustentada"));
            Add(new ConditionDefinition(@"COND-31", (StatusCondition)31, @"Perseguição compulsória", @"Controle mental", @"Persegue alvo único escolhido pela Sacerdotisa do Véu.", @"Eq.66 K=0,85", @"2 turnos; expiração temporária pelo Relógio Global (Clockticks), se aplicável."));
            Add(new ConditionDefinition(@"COND-32", (StatusCondition)32, @"Invisibilidade", @"Buff", @"Umbra não é selecionável por alvo direto; área atinge; encerra ao sofrer dano ou revelação, não por atacar. Astro-Maga: oculto até 3 turnos enquanto não se move.", @"Umbra T=1+floor(Fé/50); Astro T=3", @"Clockticks globais; expiração temporária pelo Relógio Global (Clockticks), se aplicável."));
            Add(new ConditionDefinition(@"COND-33", (StatusCondition)33, @"Excomunhão", @"Restrição de buff", @"Bloqueia novos buffs, não remove anteriores automaticamente.", @"Novos buffs bloqueados", @"3 turnos; expiração temporária pelo Relógio Global (Clockticks), se aplicável."));
            Add(new ConditionDefinition(@"COND-34", (StatusCondition)34, @"Bloqueio de cura e Regen", @"Restrição", @"Acerto do Samurai impede cura e Regeneração, inclusive fisiológica FE03.", @"R=0 durante bloqueio", @"2 turnos; expiração temporária pelo Relógio Global (Clockticks), se aplicável."));
            Add(new ConditionDefinition(@"COND-35", (StatusCondition)35, @"Bloqueio de Reação", @"Restrição", @"Desativa habilidades do slot Reação, respeita imunidades.", @"T=1+floor(Fé/50) se não indicado", @"Duração da fonte; expiração temporária pelo Relógio Global (Clockticks), se aplicável."));
            Add(new ConditionDefinition(@"COND-36", (StatusCondition)36, @"Ira do Cavaleiro de Sangue", @"Controle especial", @"Berserker; foca alvo próximo; sem adjacente paralisa e perde 10% HP máximo; termina por remoção válida ou cura total.", @"P=50%; perda sem adjacente=0,10×HPmax", @"Turno próprio; sem expiração automática"));
            Add(new ConditionDefinition(@"COND-37", (StatusCondition)37, @"Degeneração", @"Dano periódico não letal", @"Bruxo causa dano baseado em HP atual, nunca mata.", @"p=min(15,Fervor/20)%; D=min(max(0,HP_atual−1),HP_atual×p/100×M)", @"Pulso da fonte"));
            Add(new ConditionDefinition(@"COND-38", (StatusCondition)38, @"Infligir Dor", @"Dano periódico não letal", @"Bruxo causa dano baseado em HP máximo, nunca mata.", @"p=min(10,Fervor/20)%; D=min(max(0,HP_atual−1),HPmax×p/100×M)", @"Pulso da fonte"));
            Add(new ConditionDefinition(@"COND-39", (StatusCondition)39, @"Frio periódico", @"Dano periódico", @"Impacto Q=1 (fraco). Frio Periódico: potência total Q=1 repartida em 3 pulsos iguais, um em cada Clocktick global subsequente ao impacto (t+1, t+2, t+3); D_bruto_pulso=(MA_ef×1×6×G_A×G_F)/3. Usar snapshot ofensivo da execução pré-pagamento e defesas vigentes em cada pulso, Eq.53 e Matriz uma vez por evento; último pulso antes da expiração. Preservar regra de aplicação do estado mesmo se dano elemental inicial for zero.", @"Q=1 inicial; Q total=1 periódico; D_bruto_pulso=MA_ef×6×G_A×G_F/3; Eq.24/53.", @"3 pulsos em t+1, t+2, t+3; Clockticks globais."));
            Add(new ConditionDefinition(@"COND-40", (StatusCondition)40, @"Marca de sentença", @"Marcador", @"Hierofante acrescenta uma marca por ataque físico com dano efetivo; terceira aplica Sentença de Morte.", @"n= n+1; n=3 → Sentença", @"Gatilho por ataque"));
            Add(new ConditionDefinition(@"COND-41", (StatusCondition)41, @"Letal", @"Condição de HP zero / resolução imediata", @"Letal é uma condição de resolução imediata que iguala diretamente o HP atual da unidade a zero, independentemente do HP anterior. Não é ataque nem dano físico, mágico ou elemental; não gera número de dano. Após o sucesso da aplicação conforme o gatilho/chance da fonte, verificar imunidades a Letal (inclusive Petrificação) e restrições próprias do encantamento/item. Se elegível, atribuir HP_atual=0, sem consultar Matriz 18×18, armadura, resistência, mitigação, redirecionamento de dano ou teste de concentração por dano. Não dispara gatilhos que exigem dano efetivo; gatilhos de morte elegíveis seguem suas regras. Antes de confirmar Moribundo, verificar habilidades de Ofício de sobrevivência elegíveis: Mors Negata! mantém vivo com HP=0 se Aions>0 e existir aliado vivo (incluindo clones/invocações); Misericordia Mortem Veto! não impede Letal direto. Se não houver sobrevivência aplicável, confirmar Moribundo, limpar condições temporárias conforme Eq.55/85 e resolver retornos elegíveis. Letal resolve primeiro entre eventos concorrentes elegíveis; não antecipa eventos futuros nem ignora exceções de Ofício. Chefes: imunidade somente quando prevista pela fonte ou regra específica; Mors Communis! mantém 10% e não afeta chefes.", @"Aplicação elegível ⇒ HP_atual=0; sem cálculo de dano. Prioridade 0; Eq.55,92–93.", @"Imediato quando aplicado; primeiro entre eventos concorrentes elegíveis."));
            Add(new ConditionDefinition(@"COND-42", (StatusCondition)42, @"Moribundo", @"Estado vital", @"Confirmar após dano/redirecionamento e prevenção de morte; cancelar ativações consequentes dos dois lados salvo Ultio Postuma. Ao confirmar Moribundo, remover todos os buffs e debuffs temporários, exceto Auto-Ressurreição ativa, reservada para seu retorno. Preservar identidades raciais permanentes, equipamentos e regras próprias de Ofício; não limpar antes de verificar prevenção de morte. Em concorrência entre uma condição e um encantamento de Ofício, prevalece o encantamento, respeitando seus próprios requisitos, imunidades e gatilhos expressos. Mors Negata! e demais prevenções elegíveis resolvem antes de confirmar Moribundo; não agendar retorno se a morte não ocorreu. Moribundo não participa da fila.", @"Eq.55–56", @"Após avaliação de letalidade"));
            Add(new ConditionDefinition(@"COND-43", (StatusCondition)43, @"Imunidade a debuffs", @"Proteção", @"Monge imune a debuffs inclusive Charme/Confusão, exceto transformações; Petrificação é transformação.", @"Filtro de elegibilidade; não rolar resistência extra", @"Enquanto habilidade aplicável"));
            Add(new ConditionDefinition(@"COND-44", (StatusCondition)44, @"Imunidade a transformações", @"Proteção", @"Campeão do Tempo torna-se imune a transformações até fim do encontro.", @"Filtro de elegibilidade", @"Até fim do encontro"));
            Add(new ConditionDefinition(@"COND-45", (StatusCondition)45, @"Regeneração fisiológica", @"Passiva fisiológica", @"Inalador vivo Fé efetiva≥100; Regeneração mágica ativa suspende; bloqueios de cura respeitados; prioridade Bispo. Veneno suspende a passiva enquanto ativo.", @"q=min(4;3+(Fé−100)/20)%; R=min(HP_faltante,floor(HPmax×q/100))", @"Fim da rodada global"));
            Add(new ConditionDefinition(@"COND-46", (StatusCondition)46, @"Torpor", @"Debuff de reação", @"CT, movimento, ações e evasões normais; chance de Reação elegível ×0,5; acerto físico normal.", @"P_reação_final×0,5", @"Duração da fonte em Clockticks globais."));
            Add(new ConditionDefinition(@"COND-47", (StatusCondition)47, @"Conversão permanente", @"Controle / aliança", @"Fides muda permanentemente aliança de inimigo comum/criatura elegível se sobreviver ao dano; chefes e campanha excluídos.", @"Eq.36–37; gatilho por declaração", @"Após dano original"));
            Add(new ConditionDefinition(@"COND-48", (StatusCondition)48, @"Controle direto por Água", @"Controle mental", @"Esfera de Água causa Confusão; se Matriz=2×, controlador passa ao conjurador por 1 turno.", @"M=2 → controle por 1 turno", @"1 turno de controle; expiração temporária pelo Relógio Global (Clockticks), se aplicável."));
            Add(new ConditionDefinition(@"COND-49", (StatusCondition)49, @"Agregador de Ímpeto", @"Buff acumulativo", @"Bruxo concede +1 Ímpeto por turno até fim do encontro.", @"I+=1; custo fixo 30% Aions máximos", @"Por turno"));
            Add(new ConditionDefinition(@"COND-50", (StatusCondition)50, @"Maldição de caminho", @"Debuff de atributo", @"Armadilha do Corruptor reduz Fé, Ímpeto e Fervor em 2 ao longo do encontro; caminho marcado por 2 turnos.", @"ΔFé=ΔÍmpeto=ΔFervor=−2", @"Gatilho da fonte; expiração temporária pelo Relógio Global (Clockticks), se aplicável."));
            Add(new ConditionDefinition(@"COND-51", (StatusCondition)51, @"Tontura", @"Debuff físico", @"CT, movimento, ações e Reações normais; C-EV ×0,5; chance final de acerto físico comum ×0,75; demais evasões normais.", @"C-EV×0,5; P_final_físico×0,75", @"Duração da fonte em Clockticks globais"));
            Add(new ConditionDefinition(@"COND-52", (StatusCondition)52, @"Aniquilador", @"Condição HP e Aions zero", @"Aniquilador é uma condição de resolução imediata que iguala simultaneamente HP atual e Aions (MP) atuais a zero, independentemente dos valores anteriores. Não é dano nem drenagem: não utiliza MA, Q, Fervor, resistência, armadura, mitigação, redirecionamento ou Matriz 18×18 para a atribuição. Verificar elegibilidade e imunidades específicas da fonte antes de aplicar; preservar a imunidade a Letal já prevista para o Portal e a imunidade da Petrificação. Após atribuir ambos os valores, verificar habilidades de sobrevivência de Ofício e confirmar Moribundo se nenhuma for aplicável; Mors Negata! não satisfaz seu requisito de Aions positivos após a atribuição. Não dispara gatilhos que exijam dano; preservar gatilhos de morte elegíveis.", @"HP_atual=0; Aions_atual=0 simultaneamente; sem Q/dano/M18.", @"Imediato na conclusão elegível da fonte."));
        }
    }
}
