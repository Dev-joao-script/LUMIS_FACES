@echo off
title Sangue de Fera, Nome de Lenda (SfNL) — Battle Sandbox V109
echo ====================================================================
echo  SANGUE DE FERA, NOME DE LENDA (SfNL) — BATTLE SANDBOX V109
echo  Iniciando Laboratorio de Batalhas Taticas e Telemetria (Estilo FFT 3D)...
echo ====================================================================

if not exist "%~dp0bin\SfNL_BattleSandbox_Runner.exe" (
    echo Executavel nao encontrado. Compilando o motor e a GUI...
    call "%~dp0compile_standalone_engine.bat"
)

echo Executando SfNL_BattleSandbox_Runner.exe...
start "" "%~dp0bin\SfNL_BattleSandbox_Runner.exe"
exit
