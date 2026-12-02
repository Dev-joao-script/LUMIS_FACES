// ============================================================================
// SANGUE DE FERA, NOME DE LENDA (SfNL) — MOTOR TÁTICO V109
// IncantationSplitter.cs — Sistema de Recitação Dinâmica de Encantamentos (Eq. 6 / REV3)
// ============================================================================

namespace SfNL.Core.Spells
{
    using System;
    using System.Collections.Generic;
    using System.Globalization;
    using System.Text;
    using System.Text.RegularExpressions;

    /// <summary>
    /// Divide dinamicamente o texto de recitação dos encantamentos do Manual V109 entre os turnos próprios do conjurador.
    /// - Equação 6: T = clamp( arred( (T_base * 100) / (100 + Fé) ) - redutor, 1, 10 ) onde T_base = Peso + 1.
    /// - Se T = 1: Ativação imediata pela chave latina, sem turnos intermediários de recitação.
    /// - Se T > 1: Distribui o texto integral entre os primeiros T - 1 turnos próprios, respeitando pontuações,
    ///   pausas naturais, versos e continuidade de frases.
    /// - Turno T: Reservado exclusivamente para a chave final em latim e a ativação do efeito.
    /// </summary>
    public static class IncantationSplitter
    {
        /// <summary>
        /// Calcula o tempo de conjuração T em turnos próprios pela Equação 6 homologada.
        /// </summary>
        public static int CalculateCastTurns(int officialWeight, double fe, int redutor, out string formulaBreakdown)
        {
            int tBase = Math.Max(1, officialWeight + 1);
            double divisor = 100.0 + fe;
            if (divisor <= 0.0) divisor = 1.0;

            double rawVal = Math.Round((tBase * 100.0) / divisor, MidpointRounding.AwayFromZero);
            int clamped = (int)Math.Max(1, Math.Min(10, rawVal - redutor));

            formulaBreakdown = string.Format(CultureInfo.InvariantCulture,
                "T = clamp( arred( (({0} + 1) * 100) / (100 + {1:F0}) ) - {2}, 1, 10 ) = {3}",
                officialWeight, fe, redutor, clamped);

            return clamped;
        }

        /// <summary>
        /// Separa a chave final em latim do texto completo cadastrado na Coluna D do manual.
        /// </summary>
        public static void ExtractLatinKeyAndChant(string fullText, string knownKey, out string chantText, out string latinKey)
        {
            if (string.IsNullOrEmpty(fullText))
            {
                chantText = "";
                latinKey = !string.IsNullOrEmpty(knownKey) ? CleanFormatting(knownKey) : "Actio!";
                return;
            }

            string cleaned = CleanFormatting(fullText).Trim();

            // 1. Se knownKey for informada e o texto terminar com ela
            if (!string.IsNullOrEmpty(knownKey))
            {
                string cleanKnown = CleanFormatting(knownKey).Trim();
                int idx = cleaned.LastIndexOf(cleanKnown, StringComparison.OrdinalIgnoreCase);
                if (idx >= 0 && idx + cleanKnown.Length >= cleaned.Length - 4)
                {
                    chantText = cleaned.Substring(0, idx).Trim();
                    latinKey = cleaned.Substring(idx).Trim();
                    return;
                }
            }

            // 2. Extração automática da chave latina (última oração ou frase terminada em ! com palavras em latim)
            int lastExcl = cleaned.LastIndexOf('!');
            if (lastExcl > 0)
            {
                // Procurar exclamação anterior para isolar o brado latino final
                int prevPunct = cleaned.LastIndexOfAny(new char[] { '!', '.', '?' }, lastExcl - 1);
                if (prevPunct >= 0 && prevPunct < lastExcl - 1)
                {
                    string candidate = cleaned.Substring(prevPunct + 1).Trim();
                    if (candidate.Length <= 40 && candidate.IndexOf(' ') >= 0)
                    {
                        chantText = cleaned.Substring(0, prevPunct + 1).Trim();
                        latinKey = candidate;
                        return;
                    }
                }
            }

            if (!string.IsNullOrEmpty(knownKey))
            {
                latinKey = CleanFormatting(knownKey).Trim();
                chantText = cleaned;
            }
            else
            {
                latinKey = cleaned;
                chantText = "";
            }
        }

        /// <summary>
        /// Divide o encantamento dinamicamente em exatamente T fragmentos.
        /// Retorna um array de tamanho T onde:
        /// - fragmentos[0] até fragmentos[T - 2]: versos recitados nos primeiros T - 1 turnos próprios.
        /// - fragmentos[T - 1]: chave final latina exclusiva para o turno T.
        /// Se T = 1, retorna array de 1 elemento contendo apenas a chave latina.
        /// </summary>
        public static string[] Split(string fullText, string knownKey, int totalTurns)
        {
            int t = Math.Max(1, Math.Min(10, totalTurns));

            string chantText, latinKey;
            ExtractLatinKeyAndChant(fullText, knownKey, out chantText, out latinKey);

            if (t <= 1)
            {
                return new string[] { latinKey };
            }

            int n = t - 1; // Número de fragmentos poéticos intermediários
            string[] result = new string[t];

            // 1. Verificação de canônicos pré-definidos nos manuais e prints oficiais
            if (TryGetCanonicalSplit(fullText, latinKey, t, result))
            {
                return result;
            }

            // 2. Se o texto do cântico estiver vazio, gerar recitações arcanas progressivas
            if (string.IsNullOrEmpty(chantText))
            {
                for (int i = 0; i < n; i++)
                {
                    result[i] = string.Format("Pelos arcanos da criação, concentro o fluxo místico e teço a matriz etérea (Etapa {0}/{1})...", i + 1, t);
                }
                result[t - 1] = latinKey;
                return result;
            }

            // 3. Divisão dinâmica de texto baseada em pontuação e pausas naturais
            List<string> chantFragments = PartitionText(chantText, n);
            for (int i = 0; i < n; i++)
            {
                result[i] = (i < chantFragments.Count) ? chantFragments[i] : "...";
            }
            result[t - 1] = latinKey;

            return result;
        }

        private static bool TryGetCanonicalSplit(string fullText, string latinKey, int t, string[] output)
        {
            string norm = fullText.ToLowerInvariant();

            // Ignis Orbis! (T = 3: Turno 1/3, Turno 2/3, Turno 3/3)
            if (norm.IndexOf("ignis orbis") >= 0 && t == 3)
            {
                output[0] = "Chamas ancestrais que dormem nas profundezas do mundo, despertem ao meu chamado! Concentrem sua fúria em um núcleo ardente, devastando tudo";
                output[1] = "em seu caminho! Pelo poder da conflagração, que a terra seja testemunha de sua dança incandescente. Incendeie e reduza ao nada!";
                output[2] = "Ignis Orbis!";
                return true;
            }

            // Umbra Orbis! (T = 4: Turno 1/4, Turno 2/4, Turno 3/4, Turno 4/4)
            if (norm.IndexOf("umbra orbis") >= 0 && t == 4)
            {
                output[0] = "Sombras esquecidas que habitam o coração da escuridão, despertem do abismo e atendam à minha invocação! Devorai a luz";
                output[1] = "e tragam o manto da noite eterna sobre meus inimigos! Pelo poder oculto que rege o cosmos, rasgai o véu da realidade e consumi toda a esperança!";
                output[2] = "Que a escuridão se torne vossa sepultura e que o nada reine soberano sobre os fracos e tolos que ousam desafiar o abismo sem fim!";
                output[3] = "Umbra Orbis!";
                return true;
            }

            // Glacie Orbis! (T = 3)
            if (norm.IndexOf("glacie orbis") >= 0 && t == 3)
            {
                output[0] = "Frio eterno que repousa no coração do vazio, atenda ao meu chamado!";
                output[1] = "Converta o calor em cristal e teça sua geada ao meu comando. Forme uma esfera de gelo implacável, que congele o tempo e os espíritos ao seu toque. Pela fúria do inverno eterno!";
                output[2] = "Glacie Orbis!";
                return true;
            }

            // Ventus Orbis! (T = 3)
            if (norm.IndexOf("ventus orbis") >= 0 && t == 3)
            {
                output[0] = "Ventos errantes que percorrem os confins da criação, abandonem os horizontes e atendam à minha invocação!";
                output[1] = "Reúnam suas correntes em uma esfera de agitação, que mil vendavais despertem em seu coração! Que o ar se torne lâmina e a brisa, devastação, rasgando os céus e a terra em sua violenta rotação! Que a tempestade avance sem conhecer contenção!";
                output[2] = "Ventus Orbis!";
                return true;
            }

            return false;
        }

        /// <summary>
        /// Divide um texto em N partes balanceadas respeitando pontuação, frases e pausas naturais.
        /// </summary>
        private static List<string> PartitionText(string text, int n)
        {
            List<string> parts = new List<string>();
            if (n <= 1 || string.IsNullOrEmpty(text))
            {
                parts.Add(text);
                return parts;
            }

            int len = text.Length;
            int idealLen = len / n;
            int currentStart = 0;

            for (int p = 1; p < n; p++)
            {
                int targetCut = currentStart + idealLen;
                if (targetCut >= len)
                {
                    break;
                }

                // Procura melhor ponto de corte próximo ao ideal
                int bestCut = FindBestBreakPoint(text, currentStart, targetCut, len);
                if (bestCut <= currentStart || bestCut >= len)
                {
                    bestCut = targetCut;
                }

                string piece = text.Substring(currentStart, bestCut - currentStart).Trim();
                parts.Add(piece);
                currentStart = bestCut;
            }

            if (currentStart < len)
            {
                string remaining = text.Substring(currentStart).Trim();
                if (!string.IsNullOrEmpty(remaining))
                {
                    parts.Add(remaining);
                }
            }

            // Se resultou em menos partes do que n, redistribui
            while (parts.Count < n)
            {
                parts.Add("...");
            }

            return parts;
        }

        private static int FindBestBreakPoint(string text, int start, int target, int end)
        {
            int searchWindow = Math.Max(20, (end - start) / 4);
            int minIdx = Math.Max(start + 10, target - searchWindow);
            int maxIdx = Math.Min(end - 10, target + searchWindow);

            int bestIdx = -1;
            int bestScore = int.MinValue;

            for (int i = minIdx; i <= maxIdx; i++)
            {
                char c = text[i];
                int weight = 0;

                // Pontuação forte (fim de frase)
                if (c == '!' || c == '.' || c == '?')
                {
                    weight = 1000;
                    // Se houver espaço após pontuação, o corte é após o espaço
                    if (i + 1 < text.Length && text[i + 1] == ' ') i++;
                }
                // Pontuação média (pausa de oração)
                else if (c == ',' || c == ';' || c == ':')
                {
                    weight = 500;
                    if (i + 1 < text.Length && text[i + 1] == ' ') i++;
                }
                // Quebra de palavra
                else if (c == ' ')
                {
                    weight = 100;
                }

                if (weight > 0)
                {
                    int dist = Math.Abs(i - target);
                    int score = weight - (dist * 10);
                    if (score > bestScore)
                    {
                        bestScore = score;
                        bestIdx = i + 1; // Corta logo após o separador
                    }
                }
            }

            return bestIdx > 0 ? bestIdx : target;
        }

        private static string CleanFormatting(string s)
        {
            if (string.IsNullOrEmpty(s)) return "";
            return s.Replace("**", "")
                    .Replace("*", "")
                    .Replace("\"", "")
                    .Replace("“", "")
                    .Replace("”", "")
                    .Trim();
        }
    }
}
