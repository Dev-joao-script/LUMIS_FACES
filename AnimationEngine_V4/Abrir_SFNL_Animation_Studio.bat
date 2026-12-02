@echo off
title SFNL Animation Studio V4 (Local GPU)
echo ====================================================================
echo  SFNL UNIVERSAL ANIMATION STUDIO V4 — MOTOR DE CORPO INTEIRO
echo  Iniciando servidor local em http://127.0.0.1:8765 ...
echo ====================================================================
start "" "http://127.0.0.1:8765"
"C:\Users\theho\AppData\Local\Programs\Python\Python310\python.EXE" "%~dp0studio_ui\server.py" 8765
pause
