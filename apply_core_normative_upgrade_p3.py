import io

path = r'c:\Users\theho\OneDrive\Desktop\fft_unity\Assets\Scripts\Core\Application\BattleApplication.cs'
with io.open(path, 'r', encoding='utf-8') as f:
    code = f.read()

# Vamos adicionar o catálogo de skills no corpo de BattleApplication
methods_to_add = """
        // ================================================================
        // CATÁLOGO DE HABILIDADES, ALCANCE E GEOMETRIAS DE AoE (CORE)
        // ================================================================
        private readonly Dictionary<string, SkillDefinition> m_skillsCatalog = new Dictionary<string, SkillDefinition>(StringComparer.OrdinalIgnoreCase);

        private void InitializeSkillsCatalog()
        {
            m_skillsCatalog["Ataque Físico"] = new SkillDefinition
            {
                Name = "Ataque Físico",
                LatinName = "Ictus",
                MinRange = 1,
                MaxRange = 1,
                VerticalTolerance = 1,
                AoERadius = 0,
                AoEVerticalTolerance = 1,
                Geometry = SkillAoEGeometry.SingleTarget,
                CanTargetGround = false,
                CanTargetAllies = false,
                CanTargetEnemies = true,
                RequiresLineOfSight = true,
                CostAions = 0,
                ChargeTicks = 0,
                Element = ElementType.Fisico,
                Power = 15
            };

            m_skillsCatalog["Ignis Orbis!"] = new SkillDefinition
            {
                Name = "Ignis Orbis!",
                LatinName = "Ignis Orbis!",
                MinRange = 1,
                MaxRange = 4,
                VerticalTolerance = 3,
                AoERadius = 1,
                AoEVerticalTolerance = 2,
                Geometry = SkillAoEGeometry.Diamond,
                CanTargetGround = true,
                CanTargetAllies = true,
                CanTargetEnemies = true,
                CostAions = 24,
                ChargeTicks = 2,
                Element = ElementType.Fogo,
                ConditionApplied = StatusCondition.Queimadura,
                ConditionDuration = 8,
                Power = 18
            };

            m_skillsCatalog["Ventus Orbis!"] = new SkillDefinition
            {
                Name = "Ventus Orbis!",
                LatinName = "Ventus Orbis!",
                MinRange = 1,
                MaxRange = 4,
                VerticalTolerance = 3,
                AoERadius = 1,
                AoEVerticalTolerance = 2,
                Geometry = SkillAoEGeometry.Diamond,
                CanTargetGround = true,
                CanTargetAllies = true,
                CanTargetEnemies = true,
                CostAions = 22,
                ChargeTicks = 2,
                Element = ElementType.Vento,
                ConditionApplied = StatusCondition.Silencio,
                ConditionDuration = 8,
                Power = 15
            };

            m_skillsCatalog["Glacie Orbis!"] = new SkillDefinition
            {
                Name = "Glacie Orbis!",
                LatinName = "Glacie Orbis!",
                MinRange = 1,
                MaxRange = 4,
                VerticalTolerance = 3,
                AoERadius = 1,
                AoEVerticalTolerance = 2,
                Geometry = SkillAoEGeometry.Diamond,
                CanTargetGround = true,
                CanTargetAllies = true,
                CanTargetEnemies = true,
                CostAions = 26,
                ChargeTicks = 2,
                Element = ElementType.Gelo,
                ConditionApplied = StatusCondition.FrioPeriodico,
                ConditionDuration = 3,
                Power = 15
            };

            m_skillsCatalog["Tria Dono"] = new SkillDefinition
            {
                Name = "Tria Dono",
                LatinName = "Tria Dono",
                MinRange = 0,
                MaxRange = 3,
                VerticalTolerance = 3,
                AoERadius = 1,
                AoEVerticalTolerance = 2,
                Geometry = SkillAoEGeometry.Cross,
                CanTargetGround = true,
                CanTargetAllies = true,
                CanTargetEnemies = false,
                CostAions = 15,
                ChargeTicks = 1,
                Element = ElementType.Agua,
                IsHeal = true,
                Power = 20
            };

            m_skillsCatalog["Passus Celerior"] = new SkillDefinition
            {
                Name = "Passus Celerior",
                LatinName = "Passus Celerior",
                MinRange = 0,
                MaxRange = 0,
                VerticalTolerance = 0,
                AoERadius = 0,
                Geometry = SkillAoEGeometry.SelfCentered,
                CanTargetGround = false,
                CanTargetAllies = true,
                CanTargetEnemies = false,
                CostAions = 10,
                ChargeTicks = 0,
                ConditionApplied = StatusCondition.Aceleracao,
                ConditionDuration = 12,
                Power = 0
            };

            m_skillsCatalog["Linha de Fogo"] = new SkillDefinition
            {
                Name = "Linha de Fogo",
                LatinName = "Linea Ignis",
                MinRange = 1,
                MaxRange = 5,
                VerticalTolerance = 2,
                AoERadius = 0,
                Geometry = SkillAoEGeometry.Line,
                CanTargetGround = true,
                CanTargetAllies = true,
                CanTargetEnemies = true,
                CostAions = 30,
                ChargeTicks = 2,
                Element = ElementType.Fogo,
                Power = 20
            };

            m_skillsCatalog["Baforada Draconiana"] = new SkillDefinition
            {
                Name = "Baforada Draconiana",
                LatinName = "Halitus Draconis",
                MinRange = 1,
                MaxRange = 3,
                VerticalTolerance = 2,
                AoERadius = 2,
                Geometry = SkillAoEGeometry.Cone,
                CanTargetGround = true,
                CanTargetAllies = true,
                CanTargetEnemies = true,
                CostAions = 35,
                ChargeTicks = 1,
                Element = ElementType.Fogo,
                Power = 25
            };

            m_skillsCatalog["Bênção dos Santos"] = new SkillDefinition
            {
                Name = "Bênção dos Santos",
                LatinName = "Benedictio Sanctorum",
                MinRange = 0,
                MaxRange = 0,
                VerticalTolerance = 99,
                AoERadius = 99,
                Geometry = SkillAoEGeometry.AllField,
                CanTargetGround = false,
                CanTargetAllies = true,
                CanTargetEnemies = false,
                CostAions = 50,
                ChargeTicks = 3,
                ConditionApplied = StatusCondition.BarreiraMagica,
                ConditionDuration = 8,
                Power = 0
            };

            m_skillsCatalog["Poção de Cura"] = new SkillDefinition
            {
                Name = "Poção de Cura",
                LatinName = "Potio Sanationis",
                MinRange = 0,
                MaxRange = 1,
                VerticalTolerance = 1,
                AoERadius = 0,
                Geometry = SkillAoEGeometry.SingleTarget,
                CanTargetGround = false,
                CanTargetAllies = true,
                CanTargetEnemies = false,
                CostAions = 0,
                ChargeTicks = 0,
                IsHeal = true,
                Power = 30
            };

            m_skillsCatalog["Pó de Fênix"] = new SkillDefinition
            {
                Name = "Pó de Fênix",
                LatinName = "Pulvis Phoenicis",
                MinRange = 1,
                MaxRange = 1,
                VerticalTolerance = 1,
                AoERadius = 0,
                Geometry = SkillAoEGeometry.SingleTarget,
                CanTargetGround = false,
                CanTargetAllies = true,
                CanTargetEnemies = false,
                CostAions = 0,
                ChargeTicks = 0,
                IsHeal = true,
                Power = 20
            };
        }

        public SkillDefinition GetSkillDefinition(string skillName)
        {
            if (string.IsNullOrEmpty(skillName)) return null;
            SkillDefinition def;
            if (m_skillsCatalog.TryGetValue(skillName, out def)) return def;

            // Fallback genérico para habilidades não explicitadas
            return new SkillDefinition
            {
                Name = skillName,
                MinRange = 1,
                MaxRange = 4,
                VerticalTolerance = 2,
                AoERadius = 1,
                Geometry = SkillAoEGeometry.Diamond,
                CanTargetGround = true,
                CostAions = 20,
                ChargeTicks = 1,
                Power = 15
            };
        }

        /// <summary>
        /// Determina todos os quadrados legais que podem ser selecionados como alvo da habilidade (Seção 3).
        /// Calculado estritamente no Core do motor.
        /// </summary>
        public List<TacticalGridCell> CalculateSkillRange(string casterUnitId, string skillName)
        {
            var validCells = new List<TacticalGridCell>();
            if (State != BattleState.InProgress) return validCells;

            BattleUnitState caster;
            if (!Units.TryGetValue(casterUnitId, out caster) || !caster.IsAlive) return validCells;

            SkillDefinition def = GetSkillDefinition(skillName);
            if (def == null) return validCells;

            // Silêncio impede magias que custam Aions
            if (def.CostAions > 0 && caster.HasCondition(StatusCondition.Silencio))
            {
                return validCells;
            }

            TacticalGridCell casterCell = Board.GetCell(caster.GridX, caster.GridY);
            int cz = casterCell != null ? casterCell.ElevationZ : 0;

            for (int x = 0; x < Board.Width; x++)
            {
                for (int y = 0; y < Board.Height; y++)
                {
                    int dist = Math.Abs(x - caster.GridX) + Math.Abs(y - caster.GridY);
                    if (dist >= def.MinRange && dist <= def.MaxRange)
                    {
                        TacticalGridCell cell = Board.GetCell(x, y);
                        if (cell == null) continue;

                        // Tolerância de elevação vertical
                        if (Math.Abs(cell.ElevationZ - cz) > def.VerticalTolerance) continue;

                        // Restrição de obstáculo
                        if (!def.CanTargetGround && cell.Surface == SurfaceType.Obstaculo) continue;

                        // Checagem de ocupante quando necessário
                        if (!def.CanTargetGround)
                        {
                            string occ = cell.OccupantUnitId;
                            if (occ == null) continue;
                            BattleUnitState occUnit = GetUnit(occ);
                            if (occUnit == null) continue;

                            if (def.Name == "Pó de Fênix")
                            {
                                if (!occUnit.IsKO) continue;
                            }
                            else
                            {
                                if (!occUnit.IsAlive) continue;
                                if (!def.CanTargetEnemies && occUnit.TeamId != caster.TeamId) continue;
                                if (!def.CanTargetAllies && occUnit.TeamId == caster.TeamId) continue;
                            }
                        }

                        validCells.Add(cell);
                    }
                }
            }

            if (TraceSink != null)
            {
                var ev = new BattleTraceEvent
                {
                    Category = TraceCategory.ACTION,
                    EventType = "SKILL_RANGE_CALCULATED",
                    Clocktick = Clocktick,
                    ActorUnitId = casterUnitId,
                    Outcome = TraceOutcome.SUCCESS,
                    Reason = string.Format(CultureInfo.InvariantCulture, "Habilidade {0}: {1} quadrados no alcance.", skillName, validCells.Count)
                };
                TraceSink.Emit(ev);
            }

            return validCells;
        }

        /// <summary>
        /// Calcula em tempo real no Core a área de efeito (AoE) e a previsão de impacto da habilidade (Seções 4 e 5).
        /// Não consome recursos, permissões ou RNG.
        /// </summary>
        public SkillPreviewResult CalculateSkillAoEPreview(string casterUnitId, string skillName, int targetX, int targetY, bool targetUnit = false)
        {
            SkillDefinition def = GetSkillDefinition(skillName);
            SkillPreviewResult res = new SkillPreviewResult
            {
                SkillName = skillName,
                TargetX = targetX,
                TargetY = targetY,
                TargetUnit = targetUnit,
                CostAions = def != null ? def.CostAions : 0,
                ChargeTicks = def != null ? def.ChargeTicks : 0,
                Geometry = def != null ? def.Geometry : SkillAoEGeometry.SingleTarget
            };

            BattleUnitState caster = GetUnit(casterUnitId);
            if (caster == null || def == null) return res;

            TacticalGridCell centerCell = Board.GetCell(targetX, targetY);
            int centerZ = centerCell != null ? centerCell.ElevationZ : 0;
            string centerOccupant = centerCell != null ? centerCell.OccupantUnitId : null;
            if (targetUnit && centerOccupant != null)
            {
                res.TargetUnitId = centerOccupant;
            }

            // 1. Resolução Geométrica dos Quadrados Afetados (Seção 4)
            HashSet<string> affectedCoords = new HashSet<string>();

            switch (def.Geometry)
            {
                case SkillAoEGeometry.SingleTarget:
                    if (centerCell != null) affectedCoords.Add(targetX + "," + targetY);
                    break;

                case SkillAoEGeometry.Diamond:
                    for (int dx = -def.AoERadius; dx <= def.AoERadius; dx++)
                    {
                        for (int dy = -def.AoERadius; dy <= def.AoERadius; dy++)
                        {
                            if (Math.Abs(dx) + Math.Abs(dy) <= def.AoERadius)
                            {
                                int tx = targetX + dx;
                                int ty = targetY + dy;
                                TacticalGridCell tc = Board.GetCell(tx, ty);
                                if (tc != null && Math.Abs(tc.ElevationZ - centerZ) <= def.AoEVerticalTolerance)
                                {
                                    affectedCoords.Add(tx + "," + ty);
                                }
                            }
                        }
                    }
                    break;

                case SkillAoEGeometry.Cross:
                    if (centerCell != null) affectedCoords.Add(targetX + "," + targetY);
                    int[] cdx = { 0, 1, 0, -1 };
                    int[] cdy = { 1, 0, -1, 0 };
                    for (int step = 1; step <= def.AoERadius; step++)
                    {
                        for (int i = 0; i < 4; i++)
                        {
                            int tx = targetX + (cdx[i] * step);
                            int ty = targetY + (cdy[i] * step);
                            TacticalGridCell tc = Board.GetCell(tx, ty);
                            if (tc != null && Math.Abs(tc.ElevationZ - centerZ) <= def.AoEVerticalTolerance)
                            {
                                affectedCoords.Add(tx + "," + ty);
                            }
                        }
                    }
                    break;

                case SkillAoEGeometry.Line:
                    int ldx = Math.Sign(targetX - caster.GridX);
                    int ldy = Math.Sign(targetY - caster.GridY);
                    int curX = caster.GridX + ldx;
                    int curY = caster.GridY + ldy;
                    for (int step = 0; step < def.MaxRange; step++)
                    {
                        TacticalGridCell tc = Board.GetCell(curX, curY);
                        if (tc == null) break;
                        affectedCoords.Add(curX + "," + curY);
                        curX += ldx;
                        curY += ldy;
                    }
                    break;

                case SkillAoEGeometry.Cone:
                    int cDirX = Math.Sign(targetX - caster.GridX);
                    int cDirY = Math.Sign(targetY - caster.GridY);
                    for (int dist = 1; dist <= def.MaxRange; dist++)
                    {
                        int span = dist - 1;
                        for (int side = -span; side <= span; side++)
                        {
                            int cx = cDirX != 0 ? caster.GridX + (cDirX * dist) : caster.GridX + side;
                            int cy = cDirY != 0 ? caster.GridY + (cDirY * dist) : caster.GridY + side;
                            TacticalGridCell tc = Board.GetCell(cx, cy);
                            if (tc != null) affectedCoords.Add(cx + "," + cy);
                        }
                    }
                    break;

                case SkillAoEGeometry.SelfCentered:
                    for (int dx = -def.AoERadius; dx <= def.AoERadius; dx++)
                    {
                        for (int dy = -def.AoERadius; dy <= def.AoERadius; dy++)
                        {
                            if (Math.Abs(dx) + Math.Abs(dy) <= def.AoERadius)
                            {
                                int tx = caster.GridX + dx;
                                int ty = caster.GridY + dy;
                                TacticalGridCell tc = Board.GetCell(tx, ty);
                                if (tc != null) affectedCoords.Add(tx + "," + ty);
                            }
                        }
                    }
                    break;

                case SkillAoEGeometry.AllField:
                    for (int x = 0; x < Board.Width; x++)
                    {
                        for (int y = 0; y < Board.Height; y++)
                        {
                            affectedCoords.Add(x + "," + y);
                        }
                    }
                    break;
            }

            foreach (var coord in affectedCoords)
            {
                string[] parts = coord.Split(',');
                int px = int.Parse(parts[0]);
                int py = int.Parse(parts[1]);
                TacticalGridCell cell = Board.GetCell(px, py);
                if (cell != null) res.AffectedCells.Add(cell);
            }

            // 2. Avaliação de Unidades no Alcance da AoE (Seção 5)
            for (int i = 0; i < res.AffectedCells.Count; i++)
            {
                TacticalGridCell cell = res.AffectedCells[i];
                string occ = cell.OccupantUnitId;
                if (occ == null) continue;

                BattleUnitState target = GetUnit(occ);
                if (target == null) continue;

                string tId = target.Character.Id;
                bool isAlly = (target.TeamId == caster.TeamId);

                // Verificação de elegibilidade
                if (def.Name == "Pó de Fênix")
                {
                    if (!target.IsKO)
                    {
                        res.ExcludedUnits.Add(target);
                        res.ExclusionReasons[tId] = "Alvo já está vivo (não é KO).";
                        continue;
                    }
                }
                else
                {
                    if (!target.IsAlive)
                    {
                        res.ExcludedUnits.Add(target);
                        res.ExclusionReasons[tId] = "Alvo incapacitado / KO.";
                        continue;
                    }
                }

                // Imunidade absoluta racial (ex: Oni a Fogo)
                if (def.Element == ElementType.Fogo && target.Character.OriginalRace == RaceType.Oni)
                {
                    res.ExcludedUnits.Add(target);
                    res.ExclusionReasons[tId] = "Imunidade racial absoluta a Fogo (Oni).";
                    continue;
                }

                if (isAlly) res.AffectedAlliesCount++;
                else res.AffectedEnemiesCount++;

                res.AffectedUnits.Add(target);
                res.HitChancePerUnit[tId] = 100; // Magias canônicas possuem acerto base 100%

                if (def.IsHeal)
                {
                    int healVal = (int)Math.Max(10, Math.Round(caster.Character.MA * 3.5));
                    if (def.Name == "Pó de Fênix") healVal = (int)Math.Floor(target.Character.MaxHP * 0.20);
                    res.EstimatedHealingPerUnit[tId] = healVal;
                }
                else
                {
                    // Multiplicador elemental
                    double elemMult = 1.0;
                    if (def.Element != ElementType.None)
                    {
                        elemMult = ElementalMatrix.CalculateElementalMultiplier(def.Element, target.Character.InnateElement);
                    }
                    res.ElementalMultiplierPerUnit[tId] = elemMult;

                    int gross = (int)Math.Round(caster.Character.MA * def.Power * elemMult);
                    int netDmg = Math.Max(1, gross - target.Character.PhysicalDefense);
                    res.EstimatedDamagePerUnit[tId] = netDmg;
                }

                if (def.ConditionApplied.HasValue)
                {
                    res.PredictedConditionsPerUnit[tId] = def.ConditionApplied.Value.ToString();
                }
            }

            return res;
        }

        /// <summary>
        /// Executa ou declara uma habilidade no Core, consumindo permissão ACT e Aions (Seção 6 e 7).
        /// </summary>
        public bool CommandExecuteSkill(string casterId, string skillName, int targetX, int targetY, bool targetUnit, out string reason)
        {
            if (State != BattleState.InProgress)
            {
                reason = "Batalha não está em progresso.";
                return false;
            }

            if (ActiveTurnUnitId != casterId)
            {
                reason = "Não é o turno próprio desta unidade.";
                return false;
            }

            BattleUnitState caster = GetUnit(casterId);
            if (caster == null || !caster.IsAlive)
            {
                reason = "Conjurador inexistente ou incapacitado.";
                return false;
            }

            if (!caster.CanAct)
            {
                reason = "A unidade já utilizou sua permissão de Combate (ACT) neste turno.";
                return false;
            }

            SkillDefinition def = GetSkillDefinition(skillName);
            if (def == null)
            {
                reason = "Habilidade desconhecida.";
                return false;
            }

            // Validar saldo livre de Aions
            if (def.CostAions > 0)
            {
                if (caster.Character.CurrentMP < def.CostAions)
                {
                    reason = string.Format("Aions insuficientes ({0} necessários, {1} disponíveis).", def.CostAions, caster.Character.CurrentMP);
                    return false;
                }
            }

            // Validar alcance
            var validCells = CalculateSkillRange(casterId, skillName);
            bool inRange = false;
            for (int i = 0; i < validCells.Count; i++)
            {
                if (validCells[i].X == targetX && validCells[i].Y == targetY)
                {
                    inRange = true;
                    break;
                }
            }

            if (!inRange)
            {
                reason = "Quadrado de destino fora do alcance legal da habilidade.";
                return false;
            }

            // Habilidade com Tempo de Carga (Charge Ticks)
            if (def.ChargeTicks > 0)
            {
                caster.ActiveCastingSkill = skillName;
                caster.CastingTicksRemaining = def.ChargeTicks;
                caster.CastTargetsUnit = targetUnit;
                caster.CastTargetX = targetX;
                caster.CastTargetY = targetY;
                caster.CastAoERadius = def.AoERadius;
                TacticalGridCell tc = Board.GetCell(targetX, targetY);
                caster.CastTargetUnitId = (targetUnit && tc != null) ? tc.OccupantUnitId : null;

                caster.CombatActionsUsed++;
                caster.HasActedThisTurn = true;

                if (TraceSink != null)
                {
                    var ev = new BattleTraceEvent
                    {
                        Category = TraceCategory.CASTING,
                        EventType = "SKILL_CHARGE_STARTED",
                        Clocktick = Clocktick,
                        ActorUnitId = casterId,
                        Outcome = TraceOutcome.SUCCESS,
                        Reason = string.Format(CultureInfo.InvariantCulture, "Declaração de {0}: {1} Ticks de carga requeridos.", skillName, def.ChargeTicks)
                    };
                    TraceSink.Emit(ev);
                }

                reason = string.Format("Conjuração de {0} declarada com sucesso (Carga: {1} Ticks).", skillName, def.ChargeTicks);
                return true;
            }

            // Habilidade Instantânea (Charge == 0)
            SkillPreviewResult preview = CalculateSkillAoEPreview(casterId, skillName, targetX, targetY, targetUnit);

            if (def.CostAions > 0)
            {
                caster.Character.CurrentMP = Math.Max(0, caster.Character.CurrentMP - def.CostAions);
            }

            // Aplicar efeitos nas unidades afetadas
            for (int i = 0; i < preview.AffectedUnits.Count; i++)
            {
                BattleUnitState target = preview.AffectedUnits[i];
                string tId = target.Character.Id;

                if (def.IsHeal)
                {
                    int heal = preview.EstimatedHealingPerUnit.ContainsKey(tId) ? preview.EstimatedHealingPerUnit[tId] : 20;
                    if (def.Name == "Pó de Fênix" && target.IsKO)
                    {
                        target.Character.ReviveFromKO(heal);
                    }
                    else
                    {
                        target.Character.CurrentHP = Math.Min(target.Character.MaxHP, target.Character.CurrentHP + heal);
                    }
                }
                else
                {
                    int dmg = preview.EstimatedDamagePerUnit.ContainsKey(tId) ? preview.EstimatedDamagePerUnit[tId] : 10;
                    target.Character.CurrentHP = Math.Max(0, target.Character.CurrentHP - dmg);
                    if (target.Character.CurrentHP <= 0)
                    {
                        target.Character.EnterKOCondition();
                    }
                }

                if (def.ConditionApplied.HasValue)
                {
                    target.AddCondition(def.ConditionApplied.Value, def.ConditionDuration, caster.Character);
                }
            }

            caster.CombatActionsUsed++;
            caster.HasActedThisTurn = true;
            CheckVictoryConditions();

            if (TraceSink != null)
            {
                var ev = new BattleTraceEvent
                {
                    Category = TraceCategory.ACTION,
                    EventType = "SKILL_EXECUTED",
                    Clocktick = Clocktick,
                    ActorUnitId = casterId,
                    Outcome = TraceOutcome.SUCCESS,
                    Reason = string.Format(CultureInfo.InvariantCulture, "Habilidade {0} executada atingindo {1} unidades.", skillName, preview.AffectedUnits.Count)
                };
                TraceSink.Emit(ev);
            }

            reason = string.Format("{0} executado com sucesso.", skillName);
            return true;
        }
"""

# Inserir InitializeSkillsCatalog() no construtor de BattleApplication
init_anchor = "            Rng = new BattleDeterministicRng(seed);"
init_call = "            Rng = new BattleDeterministicRng(seed);\n            InitializeSkillsCatalog();"

if init_anchor in code:
    code = code.replace(init_anchor, init_call, 1)
    print("1. InitializeSkillsCatalog() chamado no construtor!")

# Inserir os métodos antes do fechamento da classe BattleApplication
end_class_idx = code.rfind("    }\n}")
if end_class_idx != -1:
    code = code[:end_class_idx] + methods_to_add + code[end_class_idx:]
    print("2. Métodos de Skills e AoE inseridos em BattleApplication!")
else:
    print("ERRO ao localizar fim da classe BattleApplication!")
    sys.exit(1)

with io.open(path, 'w', encoding='utf-8') as f:
    f.write(code)

print("BattleApplication.cs salvo com sucesso!")
