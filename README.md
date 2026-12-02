# Sangue de Fera, Nome de Lenda (SfNL) — LUMIS_FACES

Motor tático RPG inspirado em Final Fantasy Tactics (norma **SfNL V110**), acompanhado de **Battle Sandbox 3D Isométrico 10×10** com sprites animados em 8 direções, suíte de **295 testes automatizados** e pipeline local de animação 3D em corpo inteiro (**Motor V4.3**).

## Como Executar o Battle Sandbox 10×10

1. Dê duplo clique em **`Abrir_SfNL_Battle_Sandbox.bat`** (ou execute `bin/SfNL_BattleSandbox_Runner.exe`).
2. Controles principais:
   - `Q` / `W`: girar câmera 3D isométrica (0°, 90°, 180°, 270° — sprites acompanham nas 8 direções)
   - **Scroll do mouse** ou `+` / `-` / `0`: zoom (85% a 185%, padrão 124% ajustado à tela) + arrastar com **botão do meio** para mover a câmera (Pan)
   - `S`: alternar entre **Sprites Animados** e **Cubos 3D**
   - `V`: alternar entre vista **3D Isométrica** e **2D**
   - `M`: mover | `1`: ataque físico | `O`: Ofícios | `H`: Passivas | `I`: Itens | `E`: Esperar | `A`: Auto-Play | `Enter`: próximo turno

## Como Recompilar e Rodar os 295 Testes (sem precisar do Unity)

Execute:
```bat
compile_standalone_engine.bat
```
Compila `bin/SfNL_Engine.dll`, executa `bin/EngineVerificationTest.exe` (**295/295 testes V110**) e recompila `bin/SfNL_BattleSandbox_Runner.exe`.

## Estrutura do Repositório

- `Assets/Scripts/` — Núcleo C# do motor tático SfNL V110 (CT/Clockticks, Eq. 6, Eq. 11, Eq. 55/56, Eq. 93, Matriz 18×18, Economia de Aions/INL, 52 Condições, 56 Ofícios, 288 Encantamentos de Ofício, 130 Magias Avulsas, IA tática e telemetria).
- `Runner/SfNL_BattleSandbox_Runner.cs` — Interface standalone Windows Forms 3D Isométrica 10×10 com motor visual de sprites animados em 8 direções, zoom/pan e inspetor tático completo.
- `Tests/EngineVerificationTest.cs` — Suíte integral de verificação normativa (295 testes automatizados).
- `bin/Sprites/` — 480 spritesheets RGBA transparentes (10 personagens × 6 ações × 8 direções @ 256×256) gerados na GPU.
- `Assets/Art/UI/` — Retratos, bustos, ícones e telas do projeto.
- `Assets/Docs/` — Documentação normativa, auditorias e fluxogramas.
- `AnimationEngine_V4/` — Scripts do Motor Universal de Animação 3D Corpo Inteiro V4.3 (Python/Blender GPU + Animation Studio WebGL).
