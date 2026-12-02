// ============================================================================
// SANGUE DE FERA, NOME DE LENDA (SfNL) — BATTLE SANDBOX V109
// Executor Autônomo para Geração de Logs Canônicos de Homologação
// ============================================================================

namespace SfNL.Tests
{
    using System;
    using System.IO;
    using SfNL.Core.AI;
    using SfNL.Core.Application;
    using SfNL.Core.Board;
    using SfNL.Core.Data;
    using SfNL.Core.Jobs;
    using SfNL.Core.Rules;
    using SfNL.Core.Skills;
    using SfNL.Core.Telemetry;

    public static class RunSampleBattle
    {
        public static void Main(string[] args)
        {
            Console.WriteLine("====================================================================");
            Console.WriteLine(" SFNL V109: GERANDO PACOTE COMPLETO DE TELEMETRIA E LOGS DA BATALHA");
            Console.WriteLine("====================================================================");

            string encId = "ENC_HOMOLOGACAO_V109_CANONICO";
            string baseDir = AppDomain.CurrentDomain.BaseDirectory;
            // Go up from bin to root if running in bin
            if (baseDir.TrimEnd('\\', '/').EndsWith("bin"))
            {
                baseDir = Directory.GetParent(baseDir).FullName;
            }

            BattleLogWriter logWriter = new BattleLogWriter(baseDir, encId);
            BattleApplication app = new BattleApplication(encId, 12, 12, 98765, logWriter);

            // Setup board surfaces
            TacticalBoard2D board = app.Board;
            for (int x = 4; x <= 6; x++)
            {
                for (int y = 0; y < 12; y++)
                {
                    board.GetCell(x, y).Surface = SurfaceType.Agua;
                }
            }
            board.GetCell(2, 2).Surface = SurfaceType.Pedra;
            board.GetCell(2, 3).Surface = SurfaceType.Pedra;
            board.GetCell(9, 8).Surface = SurfaceType.Pedra;
            board.GetCell(9, 9).Surface = SurfaceType.Pedra;
            board.GetCell(5, 5).Surface = SurfaceType.Obstaculo;
            board.GetCell(5, 5).IsWalkable = false;

            double rawSumG;
            int n = board.CalculateTotalNaturalConcentrationN(out rawSumG);
            app.AionsEconomy.SetNaturalConcentrationN(n);

            // Equipe 1
            CharacterData u1 = CharacterFactory.CreateCanonicalCharacter("U1_HUMAN", "Darin", RaceType.Humano, OficioId.Soldado, 5, PhysiologyTag.Inalador, logWriter);
            CharacterData u2 = CharacterFactory.CreateCanonicalCharacter("U2_MAGE", "Melissa", RaceType.Elfico, OficioId.Mago, 5, PhysiologyTag.Desconexo, logWriter);
            CharacterData u3 = CharacterFactory.CreateCanonicalCharacter("U3_FERAL", "Kael", RaceType.Feral, OficioId.Soldado, 5, PhysiologyTag.Inalador, logWriter);

            app.AddUnit(u1, 1, 1, 2, UnitFacing8.East, "C01");
            app.AddUnit(u2, 1, 1, 4, UnitFacing8.East, "M01");
            app.AddUnit(u3, 1, 1, 6, UnitFacing8.East, "G01");

            // Equipe 2
            CharacterData e1 = CharacterFactory.CreateCanonicalCharacter("E1_ONI", "Gorgoroth", RaceType.Oni, OficioId.Soldado, 5, PhysiologyTag.Exalador, logWriter);
            CharacterData e2 = CharacterFactory.CreateCanonicalCharacter("E2_ARCHER", "Sylvana", RaceType.Elfico, OficioId.Arqueiro, 5, PhysiologyTag.Desconexo, logWriter);
            CharacterData e3 = CharacterFactory.CreateCanonicalCharacter("E3_NAGA", "Sariha", RaceType.Naga, OficioId.Mago, 5, PhysiologyTag.Inalador, logWriter);

            app.AddUnit(e1, 2, 10, 2, UnitFacing8.West, "K01");
            app.AddUnit(e2, 2, 10, 4, UnitFacing8.West, "A01");
            app.AddUnit(e3, 2, 10, 6, UnitFacing8.West, "N01");

            // Start battle (triggers rateio)
            app.StartBattle();

            // Run 40 turns with AI
            int turnsCompleted = 0;
            int maxTurns = 40;
            while (turnsCompleted < maxTurns && (app.State == BattleState.InProgress || app.State == BattleState.NotStarted))
            {
                bool turnReady = app.AdvanceToNextTurn(200);
                if (!turnReady) break;

                string activeId = app.ActiveTurnUnitId;
                if (activeId != null)
                {
                    SimpleTestAi.ExecuteTurn(app, activeId);
                    turnsCompleted++;
                }
            }

            // Close log writer (generates all summaries and hashes)
            logWriter.Close();

            Console.WriteLine(string.Format("Batalha de Amostra concluída: {0} turnos executados.", turnsCompleted));
            Console.WriteLine(string.Format("Logs gravados com sucesso em: {0}", logWriter.OutputDirectory));
        }
    }
}
