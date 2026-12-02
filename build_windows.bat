@echo off
echo ====================================================================
echo  SANGUE DE FERA, NOME DE LENDA (SfNL): COMPILACAO AUTOMATICA WINDOWS 64-BIT EXE
echo ====================================================================
python "%~dp0build_pipeline.py" --target windows %*
pause
