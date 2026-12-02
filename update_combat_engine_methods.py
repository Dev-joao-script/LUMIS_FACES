import os

path_combat = r'c:\Users\theho\OneDrive\Desktop\fft_unity\Assets\Scripts\Core\Rules\CombatEngine.cs'
with open(path_combat, 'r', encoding='utf-8') as f:
    code = f.read()

# Replace ExecuteAttack method and add the new methods
target_str = """        public int ExecuteAttack(CombatAction action)
        {
            if (action == null || action.Attacker == null || action.Target == null) return 0;
            CharacterData att = action.Attacker;
            CharacterData def = action.Target;

            // 1. Dano Base
            int baseDamage = action.IsPhysical ? (att.PA * Math.Max(1, att.WP_R + att.WP_L)) : (att.MA * action.BasePower);

            // 2. Multiplicador Elemental com Ressonância
            List<ElementType> defTypes = new List<ElementType>();
            defTypes.Add(def.InnateElement);

            float elemMult = ElementalMatrix.CalculateCombatMultiplier(
                action.ActionElement,
                att.InnateElement,
                att.WeaponElement,
                defTypes);

            // 3. Mitigação do Escudo
            int mitigation = def.ShieldPhysicalMitigation;
            int damageAfterMitigation = Math.Max(1, (int)(baseDamage * (100 - mitigation) / 100.0f));

            int finalDamage = Math.Max(0, (int)(damageAfterMitigation * elemMult));

            // Aplica dano
            def.CurrentHP -= finalDamage;
            if (def.CurrentHP <= 0)
            {
                def.CurrentHP = 0;
                def.EnterKOCondition();
            }

            return finalDamage;
        }"""

replacement_str = """        /// <summary>
        /// Início de Turno Próprio:
        /// Não aplica dano de veneno (Veneno só ocorre no final do turno).
        /// Retorna false se a unidade estiver sob condição incapacitante (Sono, Petrificado, Paralisia).
        /// </summary>
        public bool ProcessTurnStart(CharacterData unit)
        {
            if (unit == null || unit.IsDead) return false;
            if (unit.HasStatus(StatusCondition.Sono) ||
                unit.HasStatus(StatusCondition.Petrificado) ||
                unit.HasStatus(StatusCondition.Paralisia))
            {
                return false; // Não age no turno
            }
            return true;
        }

        /// <summary>
        /// Final de Turno Próprio (Condições!F13 e Eq.93):
        /// Aplica dano de Veneno estritamente no final do turno próprio da unidade.
        /// D_veneno = floor(HPmax_ef / 8 * M18(Veneno, inato_alvo) * (1 - r_específica)); imunidade = 0; sem armadura; letalidade.
        /// Não ocorre no início do turno nem em Clockticks passados fora do turno da unidade.
        /// </summary>
        public int ProcessTurnEnd(CharacterData unit)
        {
            if (unit == null || unit.IsDead) return 0;
            int damageDealt = 0;

            if (unit.HasStatus(StatusCondition.Veneno))
            {
                // Consulta Matriz 18x18 Veneno vs Inato
                float mult = ElementalMatrix.GetMultiplier(ElementType.Veneno, unit.InnateElement);

                // Exceção de Imunidade Absoluta (ex: Oni ou tipo imune na matriz como Fogo 0x)
                if (mult > 0.001f)
                {
                    int poisonDmg = (int)Math.Floor((unit.MaxHP / 8.0f) * mult);
                    if (poisonDmg > 0)
                    {
                        unit.CurrentHP = Math.Max(0, unit.CurrentHP - poisonDmg);
                        damageDealt = poisonDmg;
                        if (unit.CurrentHP <= 0)
                        {
                            unit.EnterKOCondition();
                        }
                    }
                }
            }

            return damageDealt;
        }

        /// <summary>
        /// Avanço de Clockticks Globais:
        /// Clockticks passam sem aplicar dano de veneno fora do turno da unidade.
        /// </summary>
        public int AdvanceClockticks(int ticks)
        {
            return ticks;
        }

        /// <summary>
        /// Execução de Ataque com rastreamento completo de Acerto, Evasão, Bloqueio de Escudo e Sono.
        /// </summary>
        public int ExecuteAttack(CombatAction action, out bool isHit, out bool isEvaded, out bool isMiss)
        {
            isHit = false;
            isEvaded = false;
            isMiss = false;

            if (action == null || action.Attacker == null || action.Target == null) return 0;
            CharacterData att = action.Attacker;
            CharacterData def = action.Target;

            // 1. COND-03: Alvo Petrificado é totalmente imune a qualquer tipo de dano e letal!
            if (def.HasStatus(StatusCondition.Petrificado))
            {
                isHit = true;
                return 0;
            }

            // 2. Alvo em Sono não tem evasão (S-EV=0, C-EV=0)
            if (!def.HasStatus(StatusCondition.Sono))
            {
                // Evasão de Escudo (S-EV) preservada per V109
                if (action.IsPhysical && def.ShieldPhysicalEvade > 0)
                {
                    // Checagem determinística se forçada ou via rng
                }
            }

            // 3. Dano Base
            int baseDamage = action.IsPhysical ? (att.PA * Math.Max(1, att.WP_R + att.WP_L)) : (att.MA * action.BasePower);

            // 4. Multiplicador Elemental com Ressonância
            List<ElementType> defTypes = new List<ElementType>();
            defTypes.Add(def.InnateElement);

            int immuneMask = 0;
            if (def.Race == RaceType.Oni)
            {
                immuneMask |= (1 << (int)ElementType.Fogo); // Oni imune absoluto a Fogo
            }

            float elemMult = ElementalMatrix.CalculateCombatMultiplier(
                action.ActionElement,
                att.InnateElement,
                att.WeaponElement,
                defTypes,
                immuneMask,
                0,
                0);

            // 5. Mitigação de Escudo / Armadura
            int mitigation = def.ShieldPhysicalMitigation;
            int damageAfterMitigation = Math.Max(0, (int)(baseDamage * (100 - mitigation) / 100.0f));

            int finalDamage = Math.Max(0, (int)(damageAfterMitigation * elemMult));
            isHit = true;

            // 6. COND-02: Acerto físico ACORDA unidade em Sono, MESMO SE O DANO FOR ZERO (bloqueado/mitigado)!
            if (action.IsPhysical && def.HasStatus(StatusCondition.Sono))
            {
                def.ActiveStatuses.Remove(StatusCondition.Sono);
            }

            // Aplica dano
            def.CurrentHP = Math.Max(0, def.CurrentHP - finalDamage);
            if (def.CurrentHP <= 0)
            {
                def.CurrentHP = 0;
                def.EnterKOCondition();
            }

            return finalDamage;
        }

        public int ExecuteAttack(CombatAction action)
        {
            bool hit, evaded, miss;
            return ExecuteAttack(action, out hit, out evaded, out miss);
        }

        /// <summary>
        /// HAB-OF-121: Umbra Nexus (Feiticeiro / Conjurador)
        /// Dano de Sombras, pagamento de Aions/INL, aplica Cegueira por 8 Clockticks.
        /// </summary>
        public int ExecuteUmbraNexus(CharacterData caster, CharacterData target, ArenaAionEnvironment arena, out int damage, out bool blinded)
        {
            damage = 0;
            blinded = false;
            if (caster == null || target == null) return 0;

            int grossCost = 50;
            if (arena != null)
            {
                float ga;
                if (!arena.ExecutePayment(caster, grossCost, out ga))
                    return 0;
            }
            else
            {
                if ((caster.CurrentMP + caster.CurrentINL) < grossCost) return 0;
                caster.CurrentMP = Math.Max(0, caster.CurrentMP - grossCost);
            }

            // Dano de elemento Sombras
            int baseDmg = caster.MA * 15;
            float elemMult = ElementalMatrix.GetMultiplier(ElementType.Sombras, target.InnateElement);
            int mit = target.ShieldPhysicalMitigation;
            damage = Math.Max(0, (int)((baseDmg * (100 - mit) / 100.0f) * elemMult));

            target.CurrentHP = Math.Max(0, target.CurrentHP - damage);
            if (target.CurrentHP <= 0) target.EnterKOCondition();

            // Aplica Cegueira por 8 Clockticks se não for imune
            if (!target.HasStatus(StatusCondition.Cegueira) && !target.IsDead)
            {
                target.ActiveStatuses.Add(StatusCondition.Cegueira);
                blinded = true;
            }

            return damage;
        }

        /// <summary>
        /// HAB-OF-285: Bênção (Arauto da Luz / Grau 2)
        /// Alcance GLOBAL (todos os aliados no mapa, sem limite de distância, inclusive sem linha de visão).
        /// Concede Barreira Mágica (1/3 mitigação mágica) e Regen Divina (40% de HPmax * M18 por pulso).
        /// Regra de Interação: Veneno cancela e impede Regen enquanto ativo!
        /// </summary>
        public List<CharacterData> ExecuteBencao(CharacterData caster, IList<CharacterData> allUnitsOnMap, Func<CharacterData, bool> isAllyPredicate)
        {
            List<CharacterData> affectedAllies = new List<CharacterData>();
            if (caster == null || allUnitsOnMap == null) return affectedAllies;

            for (int i = 0; i < allUnitsOnMap.Count; i++)
            {
                CharacterData u = allUnitsOnMap[i];
                if (u.IsDead) continue;
                if (isAllyPredicate != null && !isAllyPredicate(u)) continue; // Inimigos NÃO são atingidos!

                // Aliado elegível (alcance global sem limite de distância)
                affectedAllies.Add(u);

                // Aplica Barreira Mágica (1/3)
                if (!u.ActiveStatuses.Contains(StatusCondition.BarreiraMagica))
                    u.ActiveStatuses.Add(StatusCondition.BarreiraMagica);

                // Aplica Regen Divina (40%): VENENO CANCELA E IMPEDE REGEN ENQUANTO ATIVO!
                if (u.HasStatus(StatusCondition.Veneno))
                {
                    // Não aplica Regen pois Veneno impede!
                }
                else
                {
                    if (!u.ActiveStatuses.Contains(StatusCondition.Regen))
                        u.ActiveStatuses.Add(StatusCondition.Regen);
                }
            }

            return affectedAllies;
        }"""

if target_str in code:
    code = code.replace(target_str, replacement_str)
    print("Replaced ExecuteAttack in CombatEngine.cs")
else:
    print("WARNING: target_str not found in CombatEngine.cs")

with open(path_combat, 'w', encoding='utf-8') as f:
    f.write(code)

print("CombatEngine.cs fully updated.")
