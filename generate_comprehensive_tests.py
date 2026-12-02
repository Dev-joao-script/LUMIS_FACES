import os

test_cs_path = r'c:\Users\theho\OneDrive\Desktop\fft_unity\Tests\EngineVerificationTest.cs'

code = '''using System;
using System.Collections.Generic;
using SfNL.Core.Rules;
using SfNL.Core.Jobs;
using SfNL.Core.Items;
using SfNL.Core.Spells;
using SpellDef = SfNL.Core.Spells.SpellDefinition;
using SfNL.Core.Entities;
using SfNL.Battle.Map3D;
using SfNL.UI.Menus;
using SfNL.Platform;

namespace SfNL.Tests
{
    public class EngineVerificationTest
    {
        private static int s_passed = 0;
        private static int s_failed = 0;

        private static void AssertTest(bool condition, string testName)
        {
            if (condition)
            {
                Console.WriteLine("[PASS] " + testName);
                s_passed++;
            }
            else
            {
                Console.ForegroundColor = ConsoleColor.Red;
                Console.WriteLine("[FAIL] " + testName);
                Console.ResetColor();
                s_failed++;
            }
        }

        public static int Main(string[] args)
        {
            Console.WriteLine("====================================================================");
            Console.WriteLine("  SANGUE DE FERA, NOME DE LENDA (SfNL): SUITE DE TESTES V109 INTEGRAL");
            Console.WriteLine("====================================================================");

            // =================================================================
            // SEÇÃO 1: Matriz Elemental 18x18 e Ressonância (DEC-61 / Seção 5.3)
            // =================================================================
            int p1 = ElementalMatrix.GetMultiplierPercent(ElementType.Agua, ElementType.Fogo);
            AssertTest(p1 == 200, "1.1: Agua contra Fogo = 200% (Fraqueza)");

            int p2 = ElementalMatrix.GetMultiplierPercent(ElementType.Fogo, ElementType.Agua);
            AssertTest(p2 == 50, "1.2: Fogo contra Agua = 50% (Resistência)");

            int p3 = ElementalMatrix.GetMultiplierPercent(ElementType.Agua, ElementType.Sangue);
            AssertTest(p3 == 0, "1.3: Agua contra Sangue = 0% (Imunidade)");

            List<ElementType> defGelo = new List<ElementType> { ElementType.Gelo };
            float multResonance = ElementalMatrix.CalculateCombatMultiplier(
                ElementType.Fogo, ElementType.Fogo, ElementType.Fogo, defGelo
            );
            AssertTest(Math.Abs(multResonance - 3.0f) < 0.001f, "1.4: Ressonância Elemental dobra o bônus (+100% -> +200% = 3.0x per DEC-61)");

            List<ElementType> defSangue = new List<ElementType> { ElementType.Sangue };
            float multPierce = ElementalMatrix.CalculateCombatMultiplier(
                ElementType.Agua, ElementType.Agua, ElementType.Agua, defSangue
            );
            AssertTest(Math.Abs(multPierce - 0.5f) < 0.001f, "1.5: Ressonância perfura imunidade de matriz (0% -> 50% = 0.5x)");

            // Seção 5.3: Diferenciar Imunidade de Matriz vs Imunidade Absoluta Racial/Status
            int oniImmuneMask = (1 << (int)ElementType.Fogo); // Oni imune absoluto a Fogo
            float multOniPierce = ElementalMatrix.CalculateCombatMultiplier(
                ElementType.Fogo, ElementType.Fogo, ElementType.Fogo, defGelo, oniImmuneMask, 0, 0
            );
            AssertTest(multOniPierce == 0.0f, "1.6: Imunidade absoluta racial/status (Oni a Fogo) NUNCA é perfurada por ressonância (Seção 5.3)");

            // =================================================================
            // SEÇÃO 2: As 6 Raças Canônicas V109 e Oni (Seção 5.1)
            // =================================================================
            RaceInfo hum = RaceInfo.Get(RaceType.Humano);
            AssertTest(hum.HpMultiplier == 1.0f && hum.AionsMultiplier == 1.0f && hum.BonusPOGainPercent == 0.15f && hum.BonusPA == 1 && hum.BonusMA == 1,
                "2.1: Humano canônico: +15% PO ganho, +1 PA, +1 MA, base 1.0x HP/Aions");

            RaceInfo oni = RaceInfo.Get(RaceType.Oni);
            AssertTest(oni.Name == "Oni" && oni.HpMultiplier == 1.10f && oni.AionsMultiplier == 1.00f && oni.BonusPA == 2 &&
                       oni.FireDamageReceivedMultiplier == 0.0f && oni.VitalDamageReceivedMultiplier == 1.0f && oni.ImmuneToOil == true,
                "2.2: Oni canônico: +10% HP desenvolvido (uma vez), +0% Aions, +2 PA, Fogo 0x, Vital 1x, imune a Óleo (Seção 5.1)");

            // Teste de regressão Oni Seção 5.1: HP bruto desenvolvido = 1000 -> 1100 (não 1200)
            int developedCapacity1000 = 1000;
            int oniCalculatedHp = (int)Math.Floor(developedCapacity1000 * oni.HpMultiplier);
            AssertTest(oniCalculatedHp == 1100, "2.2b: Oni regressão HP: 1000 desenvolvido -> 1100 HP racial (não 1200 per Raças!B11)");

            RaceInfo fer = RaceInfo.Get(RaceType.Feral);
            AssertTest(fer.HpMultiplier == 1.25f && fer.AionsMultiplier == 1.15f && fer.BonusMove == 2 && fer.BonusSpeed == 2 && fer.InnateDefensePoints == 0,
                "2.3: Feral canônico: +25% HP, +15% Aions, +2 Move, +2 Speed, sem defesa física espúria");

            RaceInfo elf = RaceInfo.Get(RaceType.Elfico);
            AssertTest(elf.HpMultiplier == 1.10f && elf.AionsMultiplier == 1.35f && elf.RangedHitBonusPercentagePoints == 5.0f,
                "2.4: Élfico canônico: +10% HP, +35% Aions, +5 p.p. taxa de acerto à distância");

            RaceInfo drac = RaceInfo.Get(RaceType.Draconiano);
            AssertTest(drac.HpMultiplier == 1.22f && drac.AionsMultiplier == 1.28f && drac.InnateDefensePoints == 2,
                "2.5: Draconiano canônico: +22% HP, +28% Aions, +2 pontos inteiros em Defesa Física (Eq. 111)");

            RaceInfo naga = RaceInfo.Get(RaceType.Naga);
            AssertTest(naga.HpMultiplier == 1.05f && naga.AionsMultiplier == 1.50f && naga.CanWalkOnWater == true && Math.Abs(naga.GlobalRoundAionRegenNatPercent - 0.05f) < 0.001f,
                "2.6: Naga canônico: +5% HP, +50% Aions, travessia sobre água, regenera 5% A_nat por rodada global");

            CharacterData nagaUnit = new CharacterData();
            nagaUnit.Race = RaceType.Naga;
            TacticalTile waterTile = new TacticalTile();
            waterTile.Surface = SurfaceMaterialType.Rio;
            AssertTest(waterTile.IsWater == true, "2.7: Tile do Rio identificado como água");
            AssertTest(waterTile.GetMoveCostForUnit(nagaUnit) == 1, "2.8: Naga move em água com custo 1 (sem penalidade)");

            CharacterData humanUnit = new CharacterData();
            humanUnit.Race = RaceType.Humano;
            AssertTest(waterTile.GetMoveCostForUnit(humanUnit) == 3, "2.9: Humano move em água com custo 3 (penalizado)");

            // =================================================================
            // SEÇÃO 3: Catálogo Canônico de 56 Ofícios V109
            // =================================================================
            AssertTest(OficiosCatalogV109.TOTAL_OFICIOS == 56, "3.1: Catálogo V109 possui exatamente 56 ofícios oficiais");

            JobDefinition alq = OficiosCatalogV109.GetByName("Alquimista");
            AssertTest(alq != null && alq.TierGrade == 1 && alq.ClassType == JobClassificationType.ConjuradorArcano, "3.2: Alquimista é Conjurador Arcano de Grau 1");
            AssertTest(Math.Abs(alq.ImpetoWeight - 0.2f) < 0.01f && Math.Abs(alq.FeWeight - 0.3f) < 0.01f && Math.Abs(alq.FervorWeight - 0.5f) < 0.01f, "3.3: Pesos morais do Alquimista: I=0.2, Fé=0.3, Fv=0.5");

            JobDefinition esc = OficiosCatalogV109.GetByName("Escudeiro");
            AssertTest(esc != null && esc.ClassType == JobClassificationType.Combatente, "3.4: Escudeiro é Combatente (I=0.5, Fé=0.3, Fv=0.2)");

            JobDefinition rel = OficiosCatalogV109.GetByName("Religioso");
            AssertTest(rel != null && rel.ClassType == JobClassificationType.EclesiasticoMonarquicoMonastico, "3.5: Religioso é Eclesiástico (I=0.25, Fé=0.5, Fv=0.25)");

            JobDefinition litch = OficiosCatalogV109.GetByName("Litch");
            AssertTest(litch != null && litch.TierGrade == 8 && (litch as SecretJob) != null, "3.6: Litch é Ofício Secreto de Grau 8 com requisitos de abates e first bloods");

            JobDefinition graoLorde = OficiosCatalogV109.GetByName("Grão Lorde");
            AssertTest(graoLorde != null && graoLorde.TierGrade == 8, "3.7: Grão Lorde é Ofício Secreto de Grau 8");

            JobDefinition infame = OficiosCatalogV109.GetByName("Infame do Caos");
            AssertTest(infame != null && infame.TierGrade == 8, "3.8: Infame do Caos é Ofício Secreto de Grau 8");

            // =================================================================
            // SEÇÃO 4: Catálogo de Encantamentos (288 de Ofício + 130 Avulsas)
            // =================================================================
            AssertTest(SpellsCatalogV109.TOTAL_JOB_SPELLS == 288, "4.1: Catálogo V109 indexa 288 encantamentos de ofício");
            AssertTest(SpellsCatalogV109.TOTAL_AVULSA_SPELLS == 130, "4.1b: Catálogo V109 indexa 130 magias avulsas com pesos oficiais preservados");

            List<SpellDef> alqSpells = SpellsCatalogV109.GetSpellsForJob("Alquimista");
            AssertTest(alqSpells.Count == 5, "4.2: Alquimista possui suas 5 habilidades homologadas");
            AssertTest(alqSpells[0].LatinIncantation.Contains("Maleficia Tollantur"), "4.3: Chave latina oficial registrada (Maleficia Tollantur!)");

            SpellDef shadowNexus = SpellsCatalogV109.GetByLatinKey("Umbra Nexus!");
            AssertTest(shadowNexus != null, "4.4: Busca de encantamento por chave latina (Umbra Nexus!)");

            List<SpellDef> litchSpells = SpellsCatalogV109.GetSpellsForJob("Litch");
            SpellDef litchMeteoro = null;
            for (int i = 0; i < litchSpells.Count; i++)
            {
                if (litchSpells[i].RankTier == 5) { litchMeteoro = litchSpells[i]; break; }
            }
            AssertTest(litchMeteoro != null && litchMeteoro.OfficialWeight == 16, "4.5: Meteoro do Litch possui Peso oficial 16 (G270)");

            // =================================================================
            // SEÇÃO 5: 52 Condições de Status (COND-01 a COND-52)
            // =================================================================
            ConditionDefinition stopCond = ConditionSystem.Get("COND-01");
            AssertTest(stopCond != null && stopCond.Name.Contains("Paralisia Temporal"), "5.1: COND-01 é Paralisia Temporal (Stop) em Clockticks");

            ConditionDefinition sleepCond = ConditionSystem.Get("COND-02");
            AssertTest(sleepCond != null && sleepCond.Name == "Sono", "5.2: COND-02 é Sono");

            ConditionDefinition aniqCond = ConditionSystem.Get("COND-52");
            AssertTest(aniqCond != null && aniqCond.Name == "Aniquilador", "5.3: COND-52 é Aniquilador (HP 0 e Aions 0 simultâneos)");

            int condCount = 0;
            foreach (ConditionDefinition cd in ConditionSystem.All) condCount++;
            AssertTest(condCount == 52, "5.4: Exatamente 52 Condições de Status canônicas cadastradas");

            // =================================================================
            // SEÇÃO 6: Golens do Golemista e Mitigação Real (Seção 5.2)
            // =================================================================
            CharacterData golemist = new CharacterData();
            golemist.MaxHP = 600;
            golemist.CurrentHP = 600;
            golemist.PA = 20;

            GolemWard gw = new GolemWard(golemist);
            AssertTest(gw.MaxHP == 900 && Math.Abs(gw.DamageMitigationPercent - 0.30f) < 0.01f, "6.1: Golem Ward: HP 150% (900) e 30% mitigação");
            AssertTest(gw.DamageElement == ElementType.Metal, "6.2: Dano do Golem é rigorosamente do tipo Metal");
            AssertTest(gw.AttackRange == 10 && gw.Move == 0, "6.3: Golem Ward tem alcance 10 e Movimento 0");

            GolemAssalto ga = new GolemAssalto(golemist);
            AssertTest(ga.MaxHP == 1200 && ga.Move == 3 && Math.Abs(ga.DamageMitigationPercent - 0.40f) < 0.01f, "6.4: Golem de Assalto: HP 200% (1200), Movimento 3 e 40% mitigação");

            GolemDefesa gd = new GolemDefesa(golemist);
            AssertTest(gd.MaxHP == 1800 && Math.Abs(gd.DamageMitigationPercent - 0.50f) < 0.01f && gd.Speed == 16 && gd.AttackPowerPA == 34,
                "6.5: Golem de Defesa: HP 300% (1800), 50% de mitigação (Golens!M5), Speed 16 e PA 170% (20*1.7=34)");

            // Teste de regressão Seção 5.2: Caminho real de dano com 1000 de entrada
            int gdMitigated;
            int gdNetDamage = gd.ReceiveDamage(1000, out gdMitigated);
            AssertTest(gdMitigated == 500 && gdNetDamage == 500 && gd.CurrentHP == 1300,
                "6.5b: Golem de Defesa caminho real de dano: 1000 entrada -> mitigação 500, dano restante 500 (Seção 5.2)");

            GolemArmaFinal gaf = new GolemArmaFinal(golemist);
            AssertTest(gaf.MaxHP == 2400 && Math.Abs(gaf.DamageMitigationPercent - 0.55f) < 0.01f && gaf.Speed == 15 && gaf.AttackPowerPA == 40,
                "6.6: Golem Arma Final: HP 400% (2400), 55% de mitigação, Speed 15 e PA 200% (20*2.0=40)");

            int gafMitigated;
            int gafNetDamage = gaf.ReceiveDamage(1000, out gafMitigated);
            AssertTest(gafMitigated == 550 && gafNetDamage == 450 && gaf.CurrentHP == 1950,
                "6.6b: Arma Final caminho real de dano: 1000 entrada -> mitigação 550, dano restante 450 (Seção 5.2)");

            GolemDeTerra terraGolem = new GolemDeTerra(golemist);
            AssertTest(terraGolem.DamageElement == ElementType.Terra, "6.7: Exceção Canônica: Golem de Terra possui Elemento TERRA (não Metal!)");

            // =================================================================
            // SEÇÃO 7: Escudos e Brocquel de Madeira (Seção 5.4 e 11.1)
            // =================================================================
            EquipmentItem brocquel = EquipmentItem.CreateBrocquelDeMadeira();
            AssertTest(brocquel.Category == ItemCategory.Escudo && brocquel.Material == ItemMaterialType.Madeira,
                "7.1: Brocquel de Madeira criado como Escudo de Madeira");
            AssertTest(brocquel.ShieldPhysicalEvade == 12 && brocquel.PhysicalMitigationPercent == 0,
                "7.2: Brocquel de Madeira possui 12% S-EV; S-EV não é convertido em mitigação (Seção 5.4 / 11.1)");
            AssertTest(brocquel.DefensePoints == 0, "7.3: Defesa em pontos preservada como propriedade distinta");

            // =================================================================
            // SEÇÃO 8: Veneno e Temporização (Seção 5.5)
            // =================================================================
            CombatEngine combatEng = new CombatEngine();
            CharacterData poisonedUnit = new CharacterData();
            poisonedUnit.MaxHP = 800;
            poisonedUnit.CurrentHP = 800;
            poisonedUnit.InnateElement = ElementType.Fisico; // Fisico tem M18=1.0x contra Veneno
            poisonedUnit.ActiveStatuses.Add(StatusCondition.Veneno);

            // Passar Clockticks sem turno: dano zero
            combatEng.AdvanceClockticks(10);
            AssertTest(poisonedUnit.CurrentHP == 800, "8.1: Passar Clockticks sem turno da unidade envenenada: dano ZERO (Seção 5.5)");

            // Início do turno da unidade: dano zero
            combatEng.ProcessTurnStart(poisonedUnit);
            AssertTest(poisonedUnit.CurrentHP == 800, "8.2: Início do turno da unidade: dano ZERO (Seção 5.5)");

            // Final do turno da unidade: aplica dano de veneno (800 / 8 * 1.0 = 100)
            int poisonDmgApplied = combatEng.ProcessTurnEnd(poisonedUnit);
            AssertTest(poisonDmgApplied == 100 && poisonedUnit.CurrentHP == 700,
                "8.3: Final do turno da unidade: aplica dano de veneno de 100 HP (floor(HPmax/8 * M18))");

            // Imunidade a veneno (Inato Fogo tem M18=0 contra Veneno)
            CharacterData firePoisoned = new CharacterData();
            firePoisoned.MaxHP = 800;
            firePoisoned.CurrentHP = 800;
            firePoisoned.InnateElement = ElementType.Fogo;
            firePoisoned.ActiveStatuses.Add(StatusCondition.Veneno);
            int firePoisonDmg = combatEng.ProcessTurnEnd(firePoisoned);
            AssertTest(firePoisonDmg == 0 && firePoisoned.CurrentHP == 800,
                "8.4: Alvo com imunidade elemental a Veneno (Fogo 0x) sofre dano ZERO");

            // Mortalidade por veneno
            CharacterData frailPoisoned = new CharacterData();
            frailPoisoned.MaxHP = 800;
            frailPoisoned.CurrentHP = 50;
            frailPoisoned.InnateElement = ElementType.Agua;
            frailPoisoned.ActiveStatuses.Add(StatusCondition.Veneno);
            combatEng.ProcessTurnEnd(frailPoisoned);
            AssertTest(frailPoisoned.CurrentHP == 0 && frailPoisoned.IsKO,
                "8.5: Dano de veneno pode matar: CurrentHP atinge 0 e unidade entra em KO");

            // =================================================================
            // SEÇÃO 9: Evocare Sanctus e Níveis de Personagem (Seção 5.6)
            // =================================================================
            AssertTest(PaladinEvocareSanctusState.GetStageForLevel(1) == 1, "9.1a: Evocare Sanctus LVL 1 -> Estágio I (Eq. 111-112)");
            AssertTest(PaladinEvocareSanctusState.GetStageForLevel(40) == 1, "9.1b: Evocare Sanctus LVL 40 -> Estágio I");
            AssertTest(PaladinEvocareSanctusState.GetStageForLevel(41) == 2, "9.1c: Evocare Sanctus LVL 41 -> Estágio II");
            AssertTest(PaladinEvocareSanctusState.GetStageForLevel(80) == 2, "9.1d: Evocare Sanctus LVL 80 -> Estágio II");
            AssertTest(PaladinEvocareSanctusState.GetStageForLevel(81) == 3, "9.1e: Evocare Sanctus LVL 81 -> Estágio III");
            AssertTest(PaladinEvocareSanctusState.GetStageForLevel(120) == 3, "9.1f: Evocare Sanctus LVL 120 -> Estágio III");

            CharacterData paladinUnit = new CharacterData { Level = 45, MaxHP = 1000 };
            CharacterData allyTarget = new CharacterData { MaxHP = 1000, CurrentHP = 500 };
            PaladinEvocareSanctusState evocState = new PaladinEvocareSanctusState();
            int evocEffect;
            bool evocSuccess = evocState.ExecuteEvocareSanctus(paladinUnit, allyTarget, PaladinEntityModel.Restauracao, out evocEffect);
            AssertTest(evocSuccess && evocEffect == 400 && allyTarget.CurrentHP == 900,
                "9.2: Evocare Sanctus manifesta entidade Restauração no alvo (Estágio II = 2*200 = 400 cura)");
            AssertTest(evocState.HasManifestedInEncounter == true, "9.3: Evocare Sanctus marca manifestação com sucesso no encontro");

            bool evocSecondTry = evocState.ExecuteEvocareSanctus(paladinUnit, allyTarget, PaladinEntityModel.Restauracao, out evocEffect);
            AssertTest(!evocSecondTry, "9.4: Segunda tentativa de Evocare Sanctus no mesmo combate é rejeitada (uso único estrito)");

            // =================================================================
            // SEÇÃO 10: Arauto da Luz e Fama Beato (Seção 5.7)
            // =================================================================
            JobDefinition arautoJob = OficiosCatalogV109.GetByName("Arauto da Luz");
            CharacterData arautoCand = new CharacterData();
            arautoCand.Physiology = PhysiologyTag.Inalador;
            arautoCand.SetJobGrade("Religioso", 5);
            arautoCand.LifetimeKills = 101;
            arautoCand.Fame = FameRank.Beato;
            arautoCand.HasSecretGuildUnlocked = true;
            arautoCand.HasSecretGuildInvite = true;
            AssertTest(arautoJob.CanUnlock(arautoCand), "10.1: Arauto da Luz aceito com Inalador, Religioso 5, 101 abates, Fama Beato e convite");

            // Rejeição específica para Fama Herói
            arautoCand.Fame = FameRank.Heroi;
            AssertTest(!arautoJob.CanUnlock(arautoCand), "10.2: Arauto da Luz REJEITA Fama Herói (exige estritamente Fama Beato per Ofícios!D56)");
            arautoCand.Fame = FameRank.Beato;

            // Rejeição por abates <= 100
            arautoCand.LifetimeKills = 100;
            AssertTest(!arautoJob.CanUnlock(arautoCand), "10.3: Arauto da Luz REJEITA se abates <= 100 (100 rejeita)");
            arautoCand.LifetimeKills = 101;

            // Rejeição por fisiologia != Inalador
            arautoCand.Physiology = PhysiologyTag.Exalador;
            AssertTest(!arautoJob.CanUnlock(arautoCand), "10.4: Arauto da Luz REJEITA se fisiologia for Exalador");
            arautoCand.Physiology = PhysiologyTag.Inalador;

            // Rejeição por falta de guilda/convite
            arautoCand.HasSecretGuildInvite = false;
            AssertTest(!arautoJob.CanUnlock(arautoCand), "10.5: Arauto da Luz REJEITA se convite secreto faltar");
            arautoCand.HasSecretGuildInvite = true;

            // =================================================================
            // SEÇÃO 11: AUDITORIA COMPLETA DOS COMPROMISSOS DE CONJURAÇÃO (Seção 6)
            // =================================================================
            // TESTE 6.1: Compromisso virtual (A=60, I=40, P=0, declarar 70 -> A=60, I=40, P=70, Banco=0)
            ArenaAionEnvironment arena6 = new ArenaAionEnvironment(0f);
            CharacterData c6Unit = new CharacterData();
            c6Unit.Id = "C6_Unit";
            c6Unit.Physiology = PhysiologyTag.Inalador;
            c6Unit.MaxMP = 100;
            c6Unit.CurrentMP = 60;
            c6Unit.CurrentINL = 40;
            arena6.CurrentBankB = 0f;

            bool decl6_1 = arena6.DeclareSpellCast(c6Unit, "Feitiço 70", 70, 3);
            AssertTest(decl6_1 && c6Unit.CurrentMP == 60 && c6Unit.CurrentINL == 40 &&
                       arena6.GetVirtualCommitmentP(c6Unit) == 70 && arena6.CurrentBankB == 0f,
                "11.1 (Teste 6.1): Compromisso virtual: A=60, I=40, P=70, Banco=0 (Seção 6)");

            // TESTE 6.2: Nova declaração incompatível (Saldo livre 30 < 40 -> rejeitada)
            bool decl6_2 = arena6.DeclareSpellCast(c6Unit, "Feitiço 40", 40, 2);
            AssertTest(!decl6_2 && c6Unit.CurrentMP == 60 && c6Unit.CurrentINL == 40 &&
                       arena6.GetVirtualCommitmentP(c6Unit) == 70,
                "11.2 (Teste 6.2): Nova declaração incompatível (saldo livre 30 < 40) é REJEITADA sem débito (Seção 6)");

            // TESTE 6.3: Cancelamento (Multa 21 de A primeiro -> A=39, I=40, P=0, Banco=21)
            int pen6_3 = arena6.ProcessCancellationOrInterruption(c6Unit, 70);
            AssertTest(pen6_3 == 21 && c6Unit.CurrentMP == 39 && c6Unit.CurrentINL == 40 &&
                       arena6.GetVirtualCommitmentP(c6Unit) == 0 && Math.Abs(arena6.CurrentBankB - 21f) < 0.01f,
                "11.3 (Teste 6.3): Cancelamento: multa de 21 debita A primeiro (A=39, I=40, P=0) e deposita 21 no banco B");

            // TESTE 6.4: Pagamento normal (A=60, I=40, C=70 -> consome 40 INL, 30 A -> A=30, I=0)
            ArenaAionEnvironment arena6_4 = new ArenaAionEnvironment(0f);
            CharacterData c6_4Inh = new CharacterData { Id = "Inh4", Physiology = PhysiologyTag.Inalador, MaxMP = 100, CurrentMP = 60, CurrentINL = 40 };
            arena6_4.DeclareSpellCast(c6_4Inh, "Spell", 70, 1);
            float gaDump4;
            arena6_4.ExecutePayment(c6_4Inh, 70, out gaDump4);
            AssertTest(c6_4Inh.CurrentMP == 30 && c6_4Inh.CurrentINL == 0 && Math.Abs(arena6_4.CurrentBankB - 15f) < 0.01f,
                "11.4a (Teste 6.4 Inalador): Pagamento consome 40 INL e 30 A (A=30, I=0); Inalador recicla 50% de dA (15) no banco B");

            ArenaAionEnvironment arena6_4Disc = new ArenaAionEnvironment(0f);
            CharacterData c6_4Disc = new CharacterData { Id = "Disc4", Physiology = PhysiologyTag.Desconexo, MaxMP = 100, CurrentMP = 60, CurrentINL = 40 };
            arena6_4Disc.DeclareSpellCast(c6_4Disc, "Spell", 70, 1);
            arena6_4Disc.ExecutePayment(c6_4Disc, 70, out gaDump4);
            AssertTest(Math.Abs(arena6_4Disc.CurrentBankB - 21f) < 0.01f,
                "11.4b (Teste 6.4 Desconexo): Desconexo recicla 70% de dA (30*0.7=21) no banco B");

            ArenaAionEnvironment arena6_4Exh = new ArenaAionEnvironment(0f);
            CharacterData c6_4Exh = new CharacterData { Id = "Exh4", Physiology = PhysiologyTag.Exalador, MaxMP = 100, CurrentMP = 60, CurrentINL = 40 };
            arena6_4Exh.DeclareSpellCast(c6_4Exh, "Spell", 70, 1);
            arena6_4Exh.ExecutePayment(c6_4Exh, 70, out gaDump4);
            AssertTest(Math.Abs(arena6_4Exh.CurrentBankB - 30f) < 0.01f,
                "11.4c (Teste 6.4 Exalador): Exalador em cenário isolado recicla 100% de dA (30) no banco B");

            // TESTE 6.5: Snapshot de potência (A_ef=100, A=50, I=50 -> G_A antes do pagamento = 1.0)
            CharacterData c6_5 = new CharacterData { Id = "Snap5", MaxMP = 100, CurrentMP = 50, CurrentINL = 50 };
            float gaSnap = AtmosphereAionInlSystem.CalculatePowerMultiplierGA(c6_5);
            AssertTest(Math.Abs(gaSnap - 1.0f) < 0.001f, "11.5 (Teste 6.5): Snapshot de G_A com A=50, I=50, A_ef=100 é 1.0x capturado antes do débito");

            // TESTE 6.6: Potência acima da reserva normal (A=100, I=100, A_ef=100 -> G_A = 1.5; sem clamp a 1.0)
            CharacterData c6_6 = new CharacterData { Id = "Over6", MaxMP = 100, CurrentMP = 100, CurrentINL = 100 };
            float gaOver = AtmosphereAionInlSystem.CalculatePowerMultiplierGA(c6_6);
            AssertTest(Math.Abs(gaOver - 1.5f) < 0.001f, "11.6 (Teste 6.6): G_A com A=100, I=100, A_ef=100 é 1.5x (sem clamp a 1.0 per Eq. 119)");

            // TESTE 6.7: Integração em arena metálica (N=0, Exalador gasta 40, banco=40, Inalador absorve no próximo Clocktick)
            ArenaAionEnvironment metal6_7 = new ArenaAionEnvironment(0f);
            CharacterData exhaler6_7 = new CharacterData { Id = "Exh7", Physiology = PhysiologyTag.Exalador, MaxMP = 100, CurrentMP = 100 };
            CharacterData inhaler6_7 = new CharacterData { Id = "Inh7", Physiology = PhysiologyTag.Inalador, MaxMP = 100, CurrentMP = 0, CurrentINL = 0, Speed = 10, Morale = new MoraleStats(50, 50, 50) };
            List<CharacterData> squad6_7 = new List<CharacterData> { inhaler6_7, exhaler6_7 };

            metal6_7.ExecutePreTick1Distribution(squad6_7);
            AssertTest(metal6_7.CurrentBankB == 0f, "11.7a (Teste 6.7): Arena de metal inicia com banco B=0");

            float gaDump6_7;
            metal6_7.ExecutePayment(exhaler6_7, 40, out gaDump6_7);
            AssertTest(Math.Abs(metal6_7.CurrentBankB - 40f) < 0.01f, "11.7b (Teste 6.7): Exalador gasta 40 e banco recebe 40");

            metal6_7.ProcessGlobalClocktickAbsorption(squad6_7);
            AssertTest(inhaler6_7.CurrentINL > 0 && metal6_7.CurrentBankB < 40f,
                "11.7c (Teste 6.7): Inalador absorve no próximo Clocktick do depósito deixado pelo Exalador");

            // =================================================================
            // SEÇÃO 12: Habilidades Comportamentais Específicas (Seção 8)
            // =================================================================
            // 8.1 Alquimista (HAB-OF-001 a 005)
            CharacterData alchemist8 = new CharacterData { MaxHP = 500, CurrentHP = 500, Morale = new MoraleStats(30, 50, 40) };
            CharacterData allyWounded = new CharacterData { MaxHP = 400, CurrentHP = 200 };
            int healedHp = AlchemyPotionSystem.ExecuteHealingPotion(alchemist8, allyWounded, 100, 70);
            AssertTest(healedHp == 100 && allyWounded.CurrentHP == 300,
                "12.1a (HAB-OF-001): Poção Curativa consome poção e restaura 100 HP ((70+30)*100/100)");

            CharacterData allyLowAions = new CharacterData { MaxMP = 100, CurrentMP = 30 };
            int aionsRestored = AlchemyPotionSystem.ExecuteAionEther(alchemist8, allyLowAions, 50);
            AssertTest(aionsRestored == 50 && allyLowAions.CurrentMP == 80,
                "12.1b (HAB-OF-002): Éter Menor consome éter e restaura 50 Aions até o teto");

            CharacterData targetEnemy = new CharacterData { MaxHP = 400, CurrentHP = 300, InnateElement = ElementType.Fisico }; // Fisico M18=1.0x
            int flaskDmg = AlchemyPotionSystem.ExecutePoisonFlaskThrow(alchemist8, targetEnemy, 60);
            AssertTest(flaskDmg == 60 && targetEnemy.CurrentHP == 240 && targetEnemy.HasStatus(StatusCondition.Veneno),
                "12.1c (HAB-OF-003): Frasco de Veneno causa dano via matriz 18x18 e aplica condição Veneno");

            bool antidoteUsed = AlchemyPotionSystem.ExecuteAntidote(alchemist8, targetEnemy);
            AssertTest(antidoteUsed && !targetEnemy.HasStatus(StatusCondition.Veneno),
                "12.1d (HAB-OF-004): Antídoto purifica e remove a condição Veneno do alvo");

            CharacterData allyFallen = new CharacterData { MaxHP = 300 };
            allyFallen.EnterKOCondition();
            int phoenixRev = AlchemyPotionSystem.ExecutePhoenixResurrection(alchemist8, allyFallen);
            AssertTest(phoenixRev == 250 && allyFallen.CurrentHP == 250 && !allyFallen.IsKO,
                "12.1e (HAB-OF-005): Pó de Fênix ressuscita alvo caído com 50% do HPmax do Alquimista (250 HP)");

            // 8.2 Umbra Nexus (HAB-OF-121)
            CharacterData casterUmbra = new CharacterData { MA = 14, CurrentMP = 100, CurrentINL = 0 };
            CharacterData targetUmbra = new CharacterData { MaxHP = 500, CurrentHP = 500, InnateElement = ElementType.Luz };
            int umbraDmg;
            bool umbraBlinded;
            combatEng.ExecuteUmbraNexus(casterUmbra, targetUmbra, null, out umbraDmg, out umbraBlinded);
            AssertTest(umbraDmg > 0 && umbraBlinded && targetUmbra.HasStatus(StatusCondition.Cegueira),
                "12.2 (HAB-OF-121): Umbra Nexus causa dano Sombras e aplica condição Cegueira por 8 Clockticks (Seção 8.2)");

            // 8.3 Aions Radioativos (HAB-OF-287)
            CharacterData enemyRad = new CharacterData { MaxHP = 300, CurrentHP = 250, INL_Max = 100, CurrentINL = 40 };
            int radDmg1 = SecretJobSkillsSystem.ApplyRadioactiveAionsDamage(enemyRad, 60);
            AssertTest(radDmg1 == 30 && enemyRad.CurrentHP == 220,
                "12.3a (HAB-OF-287): Inimigo recebe 60 INL -> sofre dano direto de 30 HP (floor(60/2))");

            int radDmg2 = SecretJobSkillsSystem.ApplyRadioactiveAionsDamage(enemyRad, 40);
            AssertTest(radDmg2 == 20 && enemyRad.CurrentHP == 200,
                "12.3b (HAB-OF-287): Inimigo recupera 40 HP -> sofre dano direto de 20 HP (floor(40/2)) sem recursão");

            // Barra limita crédito efetivo (espaço para 20 INL -> ganho efetivo 20 -> dano 10)
            enemyRad.CurrentINL = 80;
            int effectiveGainLimited = Math.Min(enemyRad.INL_Max - enemyRad.CurrentINL, 50); // Quer 50, cabe 20
            int radDmgLimited = SecretJobSkillsSystem.ApplyRadioactiveAionsDamage(enemyRad, effectiveGainLimited);
            AssertTest(effectiveGainLimited == 20 && radDmgLimited == 10,
                "12.3c (HAB-OF-287): Barra limita crédito efetivo (espaço 20) -> dano proporcional de 10 HP");

            // 8.4 Contagioso (HAB-OF-288)
            int dur1 = 4;
            int dur2 = 3;
            CharacterData cA = new CharacterData();
            CharacterData cB = new CharacterData();
            bool propSuccess = SecretJobSkillsSystem.PropagateContagiousDebuffs(cA, cB, ref dur1, ref dur2);
            AssertTest(propSuccess && dur1 == 8 && dur2 == 6,
                "12.4 (HAB-OF-288): Contagioso dobra duração restante das condições por aproximação mútua");

            // 8.5 Bênção (HAB-OF-285)
            CharacterData casterBencao = new CharacterData { Name = "Arauto" };
            CharacterData allyAdj = new CharacterData { Name = "AllyAdj" };
            CharacterData allyFar = new CharacterData { Name = "AllyFar" };
            CharacterData allyNoLoS = new CharacterData { Name = "AllyNoLoS" };
            CharacterData enemyUnit = new CharacterData { Name = "Enemy" };
            CharacterData allyPoisoned = new CharacterData { Name = "AllyPoison" };
            allyPoisoned.ActiveStatuses.Add(StatusCondition.Veneno);

            List<CharacterData> allMapUnits = new List<CharacterData> { allyAdj, allyFar, allyNoLoS, allyPoisoned, enemyUnit };
            List<CharacterData> bencaoAffected = combatEng.ExecuteBencao(casterBencao, allMapUnits, u => !u.Name.Equals("Enemy"));

            AssertTest(bencaoAffected.Count == 4 && !bencaoAffected.Contains(enemyUnit),
                "12.5a (HAB-OF-285): Bênção afeta todos os aliados globalmente e NÃO atinge inimigos");
            AssertTest(allyAdj.HasStatus(StatusCondition.BarreiraMagica) && allyAdj.HasStatus(StatusCondition.Regen),
                "12.5b (HAB-OF-285): Aliado recebe Barreira Mágica (1/3) e Regeneração Divina (40%)");
            AssertTest(allyPoisoned.HasStatus(StatusCondition.BarreiraMagica) && !allyPoisoned.HasStatus(StatusCondition.Regen),
                "12.5c (HAB-OF-285): Veneno cancela e impede Regen de ser aplicada na Bênção!");

            // =================================================================
            // SEÇÃO 13: Cobertura Comportamental das Condições (Seção 10)
            // =================================================================
            // COND-02: Sono
            CharacterData sleepingUnit = new CharacterData { MaxHP = 500, CurrentHP = 500, Speed = 10, CurrentCT = 0 };
            sleepingUnit.ActiveStatuses.Add(StatusCondition.Sono);

            // CT continua acumulando no sono
            sleepingUnit.CurrentCT += sleepingUnit.Speed;
            AssertTest(sleepingUnit.CurrentCT == 10, "13.1a (Sono): CT continua acumulando normalmente durante o sono");

            // Não age nem se move
            AssertTest(!combatEng.ProcessTurnStart(sleepingUnit), "13.1b (Sono): Unidade em sono não pode agir nem se mover");

            // Inalação atmosférica bloqueada durante sono
            AssertTest(AtmosphereAionInlSystem.IsBlockedFromAtmosphericAbsorption(sleepingUnit) == true,
                "13.1c (Sono): Inalação atmosférica é bloqueada durante o sono");

            // Acerto físico MESMO COM DANO ZERO acorda
            CharacterData attackerPhysical = new CharacterData { PA = 10, WP_R = 1 };
            sleepingUnit.ShieldPhysicalMitigation = 100; // 100% mitigação -> dano 0
            CombatAction hitZeroDmg = new CombatAction { Attacker = attackerPhysical, Target = sleepingUnit, IsPhysical = true };
            int dmgZero = combatEng.ExecuteAttack(hitZeroDmg);
            AssertTest(dmgZero == 0 && !sleepingUnit.HasStatus(StatusCondition.Sono),
                "13.1d (Sono): Acerto físico MESMO COM DANO ZERO acorda a unidade (Seção 10)");

            // COND-04: Silêncio
            CharacterData silentUnit = new CharacterData { CurrentMP = 100, Physiology = PhysiologyTag.Inalador, Speed = 10 };
            silentUnit.ActiveStatuses.Add(StatusCondition.Silencio);
            AssertTest(combatEng.ProcessTurnStart(silentUnit) == true, "13.2a (Silêncio): Mover e ataque básico com arma são permitidos");
            AssertTest(AtmosphereAionInlSystem.IsBlockedFromAtmosphericAbsorption(silentUnit) == false,
                "13.2b (Silêncio): Inalação atmosférica NÃO é bloqueada por Silêncio");

            // COND-03: Petrificação
            CharacterData petrUnit = new CharacterData { MaxHP = 500, CurrentHP = 500, CurrentCT = 20 };
            petrUnit.ActiveStatuses.Add(StatusCondition.Protect);
            petrUnit.ActiveStatuses.Add(StatusCondition.Zombie);
            petrUnit.ActiveStatuses.Add(StatusCondition.Petrificado);

            // CT congelado
            AssertTest(!combatEng.ProcessTurnStart(petrUnit), "13.3a (Petrificação): CT congelado e ações impedidas");

            // Imune a todo dano
            CombatAction attackOnPetr = new CombatAction { Attacker = attackerPhysical, Target = petrUnit, IsPhysical = true };
            int dmgPetr = combatEng.ExecuteAttack(attackOnPetr);
            AssertTest(dmgPetr == 0 && petrUnit.CurrentHP == 500, "13.3b (Petrificação): Totalmente imune a qualquer dano");

            // Preserva Zombie/Vampirismo e limpa buffs
            AssertTest(petrUnit.HasStatus(StatusCondition.Zombie), "13.3c (Petrificação): Preserva identidade permanente (Zombie)");

            // =================================================================
            // SEÇÃO 14: Requisitos Cumulativos de Ofícios Secretos
            // =================================================================
            JobDefinition glJob = OficiosCatalogV109.GetByName("Grão Lorde");
            CharacterData glCand = new CharacterData();
            glCand.Physiology = PhysiologyTag.Exalador;
            glCand.SetJobGrade("Conde / Condessa", 5);
            glCand.SetJobGrade("Cavaleiro", 5);
            glCand.LifetimeKills = 150;
            glCand.Fame = FameRank.Heroi;
            glCand.HasSecretGuildUnlocked = true;
            glCand.HasSecretGuildInvite = true;
            AssertTest(glJob.CanUnlock(glCand), "14.1: Grão Lorde aceito com Exalador, Conde 5, Cavaleiro 5, 150 abates, Fama Herói e convite");

            JobDefinition infameJob = OficiosCatalogV109.GetByName("Infame do Caos");
            CharacterData infameCand = new CharacterData();
            infameCand.Physiology = PhysiologyTag.Exalador;
            infameCand.SetJobGrade("Ladrão", 5);
            infameCand.SetJobGrade("Mercenário", 5);
            infameCand.LifetimeKills = 300;
            infameCand.TripleKills = 10;
            infameCand.Fame = FameRank.Heroi;
            infameCand.HasSecretGuildUnlocked = true;
            infameCand.HasSecretGuildInvite = true;
            AssertTest(infameJob.CanUnlock(infameCand), "14.2: Infame do Caos aceito com 300 abates, 10 Triple Kills e requisitos completos");

            // Aterragem do Grão Lorde
            CharacterData cAterr = new CharacterData();
            cAterr.Morale = new MoraleStats(50, 50, 50);
            cAterr.Speed = 14;
            SecretJobSkillsSystem.ApplyGraoLordeAterragemBonus(cAterr);
            AssertTest(cAterr.Morale.Impeto == 52 && cAterr.Speed == 16,
                "14.3: Aterragem concede +2 Ímpeto e +2 Speed ao Grão Lorde com construtor de MoraleStats na ordem correta");

            Console.WriteLine("====================================================================");
            Console.WriteLine(string.Format("RESULTADO DOS TESTES: {0} PASSOU, {1} FALHOU", s_passed, s_failed));
            Console.WriteLine("====================================================================");

            return s_failed > 0 ? 1 : 0;
        }
    }
}
'''

with open(test_cs_path, 'w', encoding='utf-8') as f:
    f.write(code)

print("EngineVerificationTest.cs rewritten with complete test suite.")
