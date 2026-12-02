@echo off
echo ====================================================================
echo  SANGUE DE FERA, NOME DE LENDA (SfNL): COMPILACAO AUTOMATICA ANDROID APK (MOBILE)
echo ====================================================================
python "%~dp0build_pipeline.py" --target android %*
pause
