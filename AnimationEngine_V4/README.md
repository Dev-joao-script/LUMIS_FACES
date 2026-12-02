# SFNL — Motor de Corpo Inteiro V4 (protótipo)

Este pacote reúne dois GLBs com 13 clips incorporados, uma única biblioteca compartilhada, código de preparação/expansão, perfis individuais, referências e prompt de integração. A V4 regrava as curvas dos 12 clips anteriores e inclui Dodge. Não é necessário recriar o rig dos dois modelos. Os originais não foram alterados.

## O que mudou
- Run: inclinação de tronco (pelve 3°, coluna 18°, peito 5° como referências locais), braços alternados e flexionados, contrarrotação de quadril e tórax, passada e elevação de pé mais acentuadas.
- Attack: antecipação, passo dianteiro, transferência de peso, inclinação do corpo, braço oposto acompanhando a guarda, recuperação ao ponto inicial. O passo é local ao sprite; o mapa não muda de célula.
- Walk: oscilação alternada de braços e pernas, quadril e contrarrotação discreta.
- CombatIdle e Idle: respiração, equilíbrio, movimentos mínimos de ombros/cabeça/braços e piscada.
- Casting: círculos dos braços acompanhados por quadril, tórax e cabeça.
- Block, HitLight, CriticalIdle, Jump, Death e Dodge: ações acompanhadas por centro de massa, tronco e membros, com passo de recuperação onde previsto. Dead é estático e termina na mesma pose de Death.

| Clip | ID de referência | Duração (s) | Loop |
|---|---|---:|---|
| CombatIdle | 002 | 5 | sim |
| Attack | genérico descendente | 0,85 | não |
| Run | 020 | 0,8 | sim |
| Casting | 137 aproximado | 3 | sim |
| Idle | 001 | 5 | sim |
| Walk | 019 | 1,15 | sim |
| Block | 166 | 0,65 | não |
| HitLight | 179 | 0,55 | não |
| CriticalIdle | 003 | 3 | sim |
| Jump | 026 | 0,9 | não |
| Death | 221 | 1,35 | não |
| Dead | 010 | 1 (estático) | sim |
| Dodge | 032 | 0,65 | não |

## Uso
- `characters/*/personagem.glb`: arquivo pronto para reprodução de clips em um leitor glTF com skinning e morph targets. No Blender: File > Import > glTF 2.0; use Action Editor/NLA. Unity precisa de importador glTF adequado ou conversão para FBX. Não foram testados nesses programas.
- `perfil.json`: landmarks individuais, altura normalizada em 1. Eixos +X esquerda anatômica, +Y cima, +Z frente.
- `engine/motions.py`: fonte de verdade compartilhada. `motion(name,u)` retorna rotações Euler locais, deslocamento da pelve e quatro morphs. `foot_target()` define trajetória dos pés. `evaluate(profile,name,u)` retorna matrizes locais/globais e morphs, com IK de duas ligações.
- `biblioteca_movimentos.json`: amostras pré-IK de referência, incluindo deslocamentos dos pés. Não copiar as rotações diretamente para outro rig sem adaptar bind e eixos.
- `engine/expand_glb.py`: bake em GLB V1 compatível, a aproximadamente 30 Hz. Sem `--replace` acrescenta clips ausentes; com `--replace` recria a lista ativa de clips sem modificar a geometria, pesos e materiais. Não sobrescreve origem. Os antigos buffers de animação podem permanecer não referenciados, sem influir na reprodução.
- `engine/exportar_biblioteca.py`, `engine/verificar_pacote.py`: exportação e regressão numérica.
- `engine/build.py` e `engine/import_obj.py`: preparação original, específica aos dois perfis; não é auto-rig universal. `engine/preview_v4.py` usa os NPZ intermediários do build e renderer EGL/Mesa Linux para prévias. No Windows usar Blender/Unity ou adaptar backend.
- `PROMPT_ANTIGRAVITY.md`: instruções de integração e criação de novos movimentos. `catalogo_original_SFNL.txt`: documento fornecido pelo usuário.

## Atualizar localmente
Python 3.10+, `python -m pip install -r requirements.txt`. Dentro de engine:
```
python expand_glb.py "CAMINHO/characters/Alquimista_Humano_Feminino" "output/Alquimista" --replace
python exportar_biblioteca.py ../biblioteca_movimentos.json
python verificar_pacote.py ..
```
`ORIGEM` deve conter personagem.glb e perfil.json. Para testar comparação com a V3, use `--previous CAMINHO_DA_V3` em verificar_pacote.py; verifica que o BIN preexistente e as estruturas de malha/skin/material permanecem iguais. A lista ativa de clips foi intencionalmente substituída. Para inserir clips depois, use o padrão do prompt, e não altere os existentes sem versionar e validar novamente.

## Limites
Validação numérica executada nos dois GLBs: integridade, pesos, amostras, quaternions, curvas gravadas versus avaliador, continuidade dos loops e Death -> Dead. Não substitui análise visual/artística ou conformance completa glTF. As prévias são amostras do modelo 3D real, em um ângulo diagonal, renderizadas em CPU/OpenGL software, não spritesheets finais. Os clips novos são procedurais; não são captura de movimento. Não há garantia de contato perfeito de pés, mão no peito, colisão da queda ou naturalidade das roupas. O rig tem 17 ossos e não possui dedos, caudas ou pálpebras independentes; blink, respiração, cabelo e tecido são morphs aproximados. A malha ainda tem ~2 milhões de faces por personagem. As cópias articuladas já tinham pequenas faces removidas na V1 para liberar contato entre roupa/mão (0,121% na Alquimista e 0,044% no Escudeiro); a V4 não removeu outras. As poses ampliadas podem evidenciar deformações existentes. Não houve novos créditos pagos nem teste de aceleração GPU real. O uso em outro personagem exige preparar seu perfil e skinning; não foi validado como rig universal automático.
