# -*- coding: utf-8 -*-
path_app = r'C:\Users\theho\OneDrive\Desktop\fft_unity\Assets\Scripts\Core\Application\BattleApplication.cs'
with open(path_app, 'r', encoding='utf-8') as f:
    code = f.read()

old_check = '''        private void CheckVictoryConditions()
        {
            int team1Alive = 0;
            int team2Alive = 0;

            foreach (var u in Units.Values)
            {
                if (u.IsAlive && !u.HasCondition(StatusCondition.Petrificacao))
                {
                    if (u.TeamId == 1) team1Alive++;
                    else if (u.TeamId == 2) team2Alive++;
                }
            }

            BattleState previousState = State;
            if (team1Alive == 0 && team2Alive == 0)
            {
                State = BattleState.Draw;
            }
            else if (team1Alive > 0 && team2Alive == 0)
            {
                State = BattleState.FinishedVictoryTeam1;
            }
            else if (team2Alive > 0 && team1Alive == 0)
            {
                State = BattleState.FinishedVictoryTeam2;
            }'''

new_check = '''        private void CheckVictoryConditions()
        {
            int team1Alive = 0;
            int team2Alive = 0;
            int team1Total = 0;
            int team2Total = 0;

            foreach (var u in Units.Values)
            {
                if (u.TeamId == 1)
                {
                    team1Total++;
                    if (u.IsAlive && !u.HasCondition(StatusCondition.Petrificacao)) team1Alive++;
                }
                else if (u.TeamId == 2)
                {
                    team2Total++;
                    if (u.IsAlive && !u.HasCondition(StatusCondition.Petrificacao)) team2Alive++;
                }
            }

            BattleState previousState = State;
            if (team1Total > 0 && team2Total > 0)
            {
                if (team1Alive == 0 && team2Alive == 0)
                {
                    State = BattleState.Draw;
                }
                else if (team1Alive > 0 && team2Alive == 0)
                {
                    State = BattleState.FinishedVictoryTeam1;
                }
                else if (team2Alive > 0 && team1Alive == 0)
                {
                    State = BattleState.FinishedVictoryTeam2;
                }
            }'''

if old_check in code:
    code = code.replace(old_check, new_check)
    print("CheckVictoryConditions updated to require both teams.")
else:
    print("CheckVictoryConditions pattern not matched.")

with open(path_app, 'w', encoding='utf-8') as f:
    f.write(code)
