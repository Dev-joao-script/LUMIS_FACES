import io
import os

print("Preparando gerador do SfNL_BattleSandbox_Runner.cs...")

runner_path = r'c:\Users\theho\OneDrive\Desktop\fft_unity\Runner\SfNL_BattleSandbox_Runner.cs'

# Vamos ler os métodos auxiliares existentes (decomposição, abas de configuração, etc.) que estão perfeitos
with io.open(runner_path, 'r', encoding='utf-8') as f:
    orig_content = f.read()

# Extrair InitializeTeamsConfigTab até o final de OnBtnRemoveUnitClick
# e métodos de decomposição
teams_tab_start = orig_content.find('private void InitializeTeamsConfigTab(TabPage tab)')
teams_tab_end = orig_content.find('// MÉTODOS DE DECOMPOSIÇÃO DE ATRIBUTOS (BREAKDOWN)')

teams_tab_code = orig_content[teams_tab_start:teams_tab_end]

decomp_start = orig_content.find('// MÉTODOS DE DECOMPOSIÇÃO DE ATRIBUTOS (BREAKDOWN)')
decomp_end = orig_content.find('// ENTRY POINT')

decomp_code = orig_content[decomp_start:decomp_end]

print("Trechos preservados com sucesso: TeamsTab len =", len(teams_tab_code), "Decomp len =", len(decomp_code))
