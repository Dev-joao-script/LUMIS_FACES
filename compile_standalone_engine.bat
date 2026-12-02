@echo off
echo ====================================================================
echo  SANGUE DE FERA, NOME DE LENDA (SfNL): COMPILACAO STANDALONE MOTOR C# E TESTES (SEM UNITY)
echo ====================================================================
if not exist "%~dp0bin" mkdir "%~dp0bin"

echo [1/3] Compilando SfNL_Engine.dll...
C:\Windows\Microsoft.NET\Framework64\v4.0.30319\csc.exe /target:library /out:"%~dp0bin\SfNL_Engine.dll" /r:System.IO.Compression.FileSystem.dll /recurse:"%~dp0Assets\Scripts\*.cs"
if %ERRORLEVEL% NEQ 0 (
    echo ERRO na compilacao da DLL!
    exit /b %ERRORLEVEL%
)

echo [2/3] Compilando e Executando EngineVerificationTest.exe...
C:\Windows\Microsoft.NET\Framework64\v4.0.30319\csc.exe /target:exe /out:"%~dp0bin\EngineVerificationTest.exe" /reference:"%~dp0bin\SfNL_Engine.dll" "%~dp0Tests\EngineVerificationTest.cs"
if %ERRORLEVEL% NEQ 0 (
    echo ERRO na compilacao dos testes!
    exit /b %ERRORLEVEL%
)

"%~dp0bin\EngineVerificationTest.exe"
if %ERRORLEVEL% NEQ 0 (
    echo ERRO na execucao dos testes!
    exit /b %ERRORLEVEL%
)

echo [3/3] Compilando SfNL_BattleSandbox_Runner.exe (Standalone GUI)...
C:\Windows\Microsoft.NET\Framework64\v4.0.30319\csc.exe /target:winexe /out:"%~dp0bin\SfNL_BattleSandbox_Runner.exe" /reference:"%~dp0bin\SfNL_Engine.dll",System.Windows.Forms.dll,System.Drawing.dll,System.IO.Compression.FileSystem.dll "%~dp0Runner\SfNL_BattleSandbox_Runner.cs"
if %ERRORLEVEL% NEQ 0 (
    echo ERRO na compilacao do executavel da GUI!
    exit /b %ERRORLEVEL%
)
echo Standalone GUI compilado com sucesso em: %~dp0bin\SfNL_BattleSandbox_Runner.exe

