@echo off
echo ====================================================================
echo  SANGUE DE FERA, NOME DE LENDA (SfNL): COMPILACAO AUTOMATICA MULTIPLATAFORMA (EXE + APK)
echo ====================================================================
python "%~dp0build_pipeline.py" --target all %*
pause
