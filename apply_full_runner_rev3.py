# Script to apply all REV3 upgrades to SfNL_BattleSandbox_Runner.cs
import os, re

path = r'C:\Users\theho\OneDrive\Desktop\fft_unity\Runner\SfNL_BattleSandbox_Runner.cs'
with open(path, 'r', encoding='utf-8') as f:
    text = f.read()

# 1. Update OnBtnExportFullLogClick
old_export_pattern = re.compile(r'private void OnBtnExportFullLogClick\(object sender, EventArgs e\)\s*\{.*?System\.Diagnostics\.Process\.Start\("notepad\.exe", fullPath\);\s*\}\s*catch \(Exception ex\)\s*\{.*?\}\s*\}', re.DOTALL)

new_export = '''private void OnBtnExportFullLogClick(object sender, EventArgs e)
        {
            try
            {
                if (m_logWriter == null)
                {
                    MessageBox.Show("Nenhum gravador de telemetria ativo.", "Aviso", MessageBoxButtons.OK, MessageBoxIcon.Warning);
                    return;
                }

                // Finalizar todos os 27 arquivos e gerar ZIP completo sem qualquer truncamento
                m_logWriter.Close();

                string zipPath = m_logWriter.CreateCompleteZipPackage();
                string encounterDir = m_logWriter.OutputDirectory;
                string battleLogPath = Path.Combine(encounterDir, "battle.log.txt");

                // Copiar ZIP para o Desktop para acesso imediato do usuário e da auditoria
                string desktopPath = Environment.GetFolderPath(Environment.SpecialFolder.Desktop);
                string desktopZip = Path.Combine(desktopPath, m_logWriter.EncounterId + "_AUDITORIA_INTEGRAL.zip");
                if (File.Exists(zipPath))
                {
                    File.Copy(zipPath, desktopZip, true);
                }

                string msg = string.Format(
                    "Auditoria Integral SfNL V109 exportada com sucesso (SEM TRUNCAMENTO)!\n\n" +
                    "Total de Eventos Gravados: {0} eventos contínuos\n" +
                    "Arquivos Normativos Gerados: 27 arquivos derivados (JSONL, CSV, TXT, MD)\n\n" +
                    "Pacote ZIP Oficial na Área de Trabalho:\n{1}\n\n" +
                    "Diretório Completo de Auditoria:\n{2}\n\n" +
                    "Deseja abrir o relatório oficial 'battle.log.txt' agora?",
                    m_logWriter.EventsInMemory.Count, desktopZip, encounterDir);

                DialogResult res = MessageBox.Show(msg, "Exportação Concluída — REV3 Integral", MessageBoxButtons.YesNo, MessageBoxIcon.Information);
                if (res == DialogResult.Yes && File.Exists(battleLogPath))
                {
                    System.Diagnostics.Process.Start("notepad.exe", battleLogPath);
                }
            }
            catch (Exception ex)
            {
                MessageBox.Show("Erro ao exportar telemetria integral: " + ex.Message, "Erro na Exportação", MessageBoxButtons.OK, MessageBoxIcon.Error);
            }
        }'''

text = old_export_pattern.sub(new_export, text)

# 2. Update UpdateInspectorView with BD-001 to BD-073 mapping
old_inspector_pattern = re.compile(r'private void UpdateInspectorView\(\)\s*\{.*?m_txtInspector\.Text = sb\.ToString\(\);\s*\}\s*else if \(m_selectedCellX >= 0 && m_selectedCellY >= 0\)', re.DOTALL)

new_inspector = '''private void UpdateInspectorView()
        {
            if (m_selectedUnitId != null && m_app.Units.ContainsKey(m_selectedUnitId))
            {
                BattleUnitState unit = m_app.Units[m_selectedUnitId];
                CharacterData c = unit.Character;

                StringBuilder sb = new StringBuilder();
                sb.AppendLine("====================================================================");
                sb.AppendLine("FICHA DE COMBATE DA UNIDADE (CONTRATO MENU - SD BATALHA BD-001 A BD-073)");
                sb.AppendLine("====================================================================");
                sb.AppendLine();
                sb.AppendLine("--- BLOCO 1: IDENTIDADE E CLASSE (BD-001 A BD-008) ---");
                sb.AppendLine("BD-001 [Token / Identificador]: " + unit.TokenCode + " (" + c.Id + ")");
                sb.AppendLine("BD-002 [Nome da Unidade]: " + c.Name);
                sb.AppendLine("BD-003 [Raça Original / Exibida]: " + c.OriginalRace + " / " + c.DisplayedRace);
                sb.AppendLine("BD-004 [Fisiologia]: " + c.Physiology);
                sb.AppendLine("BD-005 [Elemento Inato]: " + c.InnateElement);
                sb.AppendLine("BD-006 [Ofício Ativo / Skin]: " + c.CurrentOficio + " / " + c.CurrentSkin);
                sb.AppendLine("BD-007 [Grau / Domínio]: " + c.CurrentDominio);
                sb.AppendLine("BD-008 [Nível / Experiência]: " + c.Level + " (EXP: " + c.Exp + ") | Fama: " + c.Fame);
                sb.AppendLine();
                sb.AppendLine("--- BLOCO 2: RECURSOS E VITALIDADE (BD-009 A BD-016) ---");
                sb.AppendLine(string.Format("BD-009 [HP Atual / Máximo]: {0} / {1} ({2:F1}%)", c.CurrentHP, c.MaxHP, (c.CurrentHP * 100.0 / Math.Max(1, c.MaxHP))));
                sb.AppendLine(string.Format("BD-010 [Aions Efetivos (Normal)]: {0} / {1} (A_ef)", c.CurrentMP, c.MaxMP));
                sb.AppendLine(string.Format("BD-011 [Aions Naturais (A_nat)]: {0}", c.A_nat > 0 ? c.A_nat : c.MaxMP));
                sb.AppendLine(string.Format("BD-012 [Aions Atmosféricos (INL)]: {0} / {1} (Teto INL)", c.CurrentINL, c.INL_Max));
                sb.AppendLine(string.Format("BD-013 [Saldo Livre de Aions]: {0:F1} Aions", Math.Max(0, c.CurrentMP + c.CurrentINL)));
                sb.AppendLine(string.Format("BD-014 [Compromissos Virtuais (P)]: {0}", 0));
                sb.AppendLine(string.Format("BD-015 [Estado de Vida]: {0}", unit.IsAlive ? "VIVO" : (unit.IsKO ? "MORIBUNDO (KO)" : "MORTO DEFINITIVO")));
                sb.AppendLine(string.Format("BD-016 [Fator de Sobrevivência Especial]: {0}", unit.IsKO ? "KO Countdown: " + c.KOCountdown + " turnos" : "Normal"));
                sb.AppendLine();
                sb.AppendLine("--- BLOCO 3: TEMPORALIDADE E AÇÕES (BD-017 A BD-024) ---");
                sb.AppendLine(string.Format("BD-017 [CT Atual]: {0} / 100", unit.CT));
                sb.AppendLine(string.Format("BD-018 [Speed Base / Efetivo]: {0} / {1}", c.Speed, c.Speed));
                sb.AppendLine(string.Format("BD-019 [Atributo Move]: {0} tiles", c.Move));
                sb.AppendLine(string.Format("BD-020 [Atributo Jump]: {0} h", c.Jump));
                sb.AppendLine(string.Format("BD-021 [Permissão MOVE do Turno]: {0}", unit.CanMove ? "DISPONÍVEL" : (unit.MoveActionsUsed > 0 ? "UTILIZADO" : "BLOQUEADO")));
                sb.AppendLine(string.Format("BD-022 [Permissão ACT do Turno]: {0}", unit.CanAct ? "DISPONÍVEL" : (unit.CombatActionsUsed > 0 ? "UTILIZADO" : "BLOQUEADO")));
                sb.AppendLine(string.Format("BD-023 [Orientação Atual (Facing)]: {0}", unit.Facing));
                sb.AppendLine(string.Format("BD-024 [Conjuração Ativa]: {0}", string.IsNullOrEmpty(unit.ActiveCastingSkill) ? "Nenhuma" : unit.ActiveCastingSkill + " (" + unit.CastingTicksRemaining + " turnos próprios restantes)"));
                sb.AppendLine();
                sb.AppendLine("--- BLOCO 4: ATRIBUTOS DE COMBATE (BD-025 A BD-034) ---");
                sb.AppendLine(string.Format("BD-025 [Poder de Ataque (PA)]: {0}", c.PA));
                sb.AppendLine(string.Format("BD-026 [Poder Mágico (MA)]: {0}", c.MA));
                sb.AppendLine(string.Format("BD-027 [Defesa Física (DEF)]: {0} pts (Eq. 111)", c.PhysicalDefensePoints));
                sb.AppendLine(string.Format("BD-028 [Evasão de Escudo (S-EV)]: {0}%", c.ShieldPhysicalEvade));
                sb.AppendLine(string.Format("BD-029 [Evasão de Classe (C-EV)]: {0}%", c.ClassEvade));
                sb.AppendLine(string.Format("BD-030 [Evasão de Armadura (A-EV)]: {0}%", c.ArmorEvade));
                sb.AppendLine(string.Format("BD-031 [Evasão de Arma (W-EV)]: {0}%", c.WeaponEvade));
                sb.AppendLine(string.Format("BD-032 [Ímpeto Efetivo (I_ef)]: {0}", c.Morale.Impeto));
                sb.AppendLine(string.Format("BD-033 [Fé Efetiva (Fé_ef)]: {0}", c.Morale.Fe));
                sb.AppendLine(string.Format("BD-034 [Fervor Efetivo (Fv_ef)]: {0}", c.Morale.Fervor));
                sb.AppendLine();
                sb.AppendLine("--- BLOCO 5: EQUIPAMENTOS E SLOTS EQUIPADOS (BD-035 A BD-044) ---");
                sb.AppendLine(string.Format("BD-035 [Mão Direita]: {0}", c.EquippedRightHand != null ? c.EquippedRightHand.Name : "Desarmado"));
                sb.AppendLine(string.Format("BD-036 [Mão Esquerda]: {0}", c.EquippedLeftHand != null ? c.EquippedLeftHand.Name : "Livre"));
                sb.AppendLine(string.Format("BD-037 [Armadura de Cabeça]: {0}", c.EquippedHead != null ? c.EquippedHead.Name : "Nenhuma"));
                sb.AppendLine(string.Format("BD-038 [Armadura de Corpo]: {0}", c.EquippedBody != null ? c.EquippedBody.Name : "Traje Comum"));
                sb.AppendLine(string.Format("BD-039 [Acessório 1]: {0}", c.EquippedAccessory1 != null ? c.EquippedAccessory1.Name : "Nenhum"));
                sb.AppendLine(string.Format("BD-040 [Slot Movimento (Passiva)]: {0} [BLOQUEADO EM COMBATE]", string.IsNullOrEmpty(c.EquippedMovementSkillId) ? "Nenhum" : c.EquippedMovementSkillId));
                sb.AppendLine(string.Format("BD-041 [Slot Aura (Passiva)]: {0}", string.IsNullOrEmpty(c.EquippedAuraSkillId) ? "Nenhum" : c.EquippedAuraSkillId));
                sb.AppendLine(string.Format("BD-042 [Slot Reação (Passiva)]: {0}", string.IsNullOrEmpty(c.EquippedReactionSkillId) ? "Nenhum" : c.EquippedReactionSkillId));
                sb.AppendLine(string.Format("BD-043 [Slot Suporte (Passiva)]: {0}", string.IsNullOrEmpty(c.EquippedSupportSkillId) ? "Nenhum" : c.EquippedSupportSkillId));
                sb.AppendLine(string.Format("BD-044 [Favoritos Selecionados]: {0} / 8", c.FavoriteSkillIds.Count));
                sb.AppendLine();
                sb.AppendLine("--- BLOCO 6: CONDIÇÕES DE STATUS ATIVAS (BD-045 A BD-058) ---");
                if (unit.Conditions.Count == 0)
                {
                    sb.AppendLine("BD-045 [Condições Ativas]: Nenhuma condição impeditiva ativa.");
                }
                else
                {
                    for (int i = 0; i < unit.Conditions.Count; i++)
                    {
                        var cond = unit.Conditions[i];
                        sb.AppendLine(string.Format("BD-{0:D3} [Condição]: {1} (Duração restante: {2} ticks | Origem: {3})", 45 + i, cond.Status, cond.RemainingDurationTicks, cond.Source));
                    }
                }
                sb.AppendLine();
                sb.AppendLine("--- BLOCO 7: POSIÇÃO E TELEMETRIA DE CAMPO (BD-059 A BD-073) ---");
                sb.AppendLine(string.Format("BD-059 [Coordenada X, Y]: ({0}, {1})", unit.GridX, unit.GridY));
                sb.AppendLine(string.Format("BD-060 [Elevação Vertical Z]: {0} h", m_app.Board.GetCell(unit.GridX, unit.GridY).ElevationZ));
                sb.AppendLine(string.Format("BD-061 [Superfície do Quadrado]: {0}", m_app.Board.GetCell(unit.GridX, unit.GridY).Surface));
                sb.AppendLine(string.Format("BD-062 [Fator G Atmosférico]: {0:F1}", m_app.Board.GetCell(unit.GridX, unit.GridY).FactorG));
                sb.AppendLine(string.Format("BD-063 [Imunidade a Terreno / Água]: {0}", c.CanWalkOnWater ? "SIM" : "NÃO"));
                sb.AppendLine(string.Format("BD-064 [Elemento da Arma]: {0}", c.WeaponElement));
                sb.AppendLine(string.Format("BD-065 [Mitigação Natural]: {0:F1}%", c.NaturalDamageMitigation * 100.0));
                sb.AppendLine(string.Format("BD-066 [Status Golem]: {0}", c.IsGolem ? "SIM" : "NÃO"));
                sb.AppendLine(string.Format("BD-067 [Status Híbrido]: {0}", c.Hybrid));
                sb.AppendLine(string.Format("BD-068 [Habilidades Conhecidas no Repertório Universal]: {0} habilidades", c.LearnedSkillIds.Count));
                sb.AppendLine(string.Format("BD-069 [Ofícios Desbloqueados]: {0}", string.Join(", ", new List<string>(c.UnlockedJobs.Keys.ConvertAll(delegate(OficioId k) { return k.ToString(); })).ToArray())));
                sb.AppendLine(string.Format("BD-070 [Primeira Ação Realizada]: Move={0}, Act={1}", unit.MoveActionsUsed > 0, unit.CombatActionsUsed > 0));
                sb.AppendLine(string.Format("BD-071 [Alvo Atual / Em Mira]: {0}", m_pendingTargetUnitId ?? "Nenhum"));
                sb.AppendLine(string.Format("BD-072 [Habilidade em Cotação / Mira]: {0}", m_pendingSkillName ?? "Nenhuma"));
                sb.AppendLine(string.Format("BD-073 [Estado do Tabuleiro]: Sincronizado com o Core em T+{0}", m_app.Clocktick));

                m_txtInspector.Text = sb.ToString();
            }
            else if (m_selectedCellX >= 0 && m_selectedCellY >= 0)'''

text = old_inspector_pattern.sub(new_inspector, text)

with open(path, 'w', encoding='utf-8') as f:
    f.write(text)

print("Applied full export and BD-001..073 inspector updates to Runner.cs")
