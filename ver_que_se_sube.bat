@echo off
chcp 65001 >nul
cls

echo.
echo ============================================================
echo 📋 ARCHIVOS QUE SE VAN A SUBIR A GITHUB
echo ============================================================
echo.

REM Verificar que Git esté instalado
where git >nul 2>nul
if %errorlevel% neq 0 (
    echo ❌ Git no está instalado
    pause
    exit /b 1
)

REM Inicializar git si no está
if not exist .git (
    echo Inicializando git...
    git init
    echo.
)

REM Agregar archivos
git add .

echo ✅ ARCHIVOS IMPORTANTES (Se van a subir):
echo.
echo 📦 Backend:
if exist app_optimized.py echo    ✅ app_optimized.py          [Backend optimizado]
if exist database_optimized.py echo    ✅ database_optimized.py    [Base de datos optimizada]
if exist app.py echo    ✅ app.py                   [Backend original]
if exist database.py echo    ✅ database.py              [DB original]

echo.
echo 📄 Configuración:
if exist requirements.txt echo    ✅ requirements.txt         [Dependencias Python]
if exist Procfile echo    ✅ Procfile                  [Config Render]
if exist runtime.txt echo    ✅ runtime.txt              [Python 3.11]
if exist env.example echo    ✅ env.example              [Variables de entorno]
if exist .gitignore echo    ✅ .gitignore               [Archivos a ignorar]

echo.
echo 💾 Base de Datos:
if exist quinielas.db (
    echo    ✅ quinielas.db              [BASE DE DATOS CON DATOS]
    for %%I in (quinielas.db) do echo       Tamaño: %%~zI bytes
) else (
    echo    ⚠️ quinielas.db NO ENCONTRADA
    echo       La necesitas para que funcione!
)

echo.
echo 📚 Documentación:
if exist README_BACKEND.md echo    ✅ README_BACKEND.md        [Documentación completa]
if exist test_performance.py echo    ✅ test_performance.py      [Script de testing]

echo.
echo ============================================================
echo.

REM Mostrar todos los archivos que se van a subir
echo 📝 LISTA COMPLETA (según Git):
echo.
git status --short

echo.
echo ============================================================
echo ❌ ARCHIVOS QUE NO SE SUBIRÁN (ignorados):
echo ============================================================
echo.

if exist __pycache__ echo    ❌ __pycache__/    [Cache de Python]
if exist venv echo    ❌ venv/           [Entorno virtual]
if exist .env echo    ❌ .env            [Variables secretas]
echo    ❌ *.pyc            [Archivos compilados]
echo    ❌ *.log            [Logs]

echo.
echo ============================================================
echo 📊 RESUMEN:
echo ============================================================
echo.

REM Contar archivos
for /f %%i in ('git status --short ^| find /c /v ""') do set ARCHIVOS=%%i
echo    Total de archivos a subir: %ARCHIVOS%
echo.

REM Verificar archivos críticos
set CRITICOS_OK=0
if exist app_optimized.py set /a CRITICOS_OK+=1
if exist database_optimized.py set /a CRITICOS_OK+=1
if exist requirements.txt set /a CRITICOS_OK+=1
if exist Procfile set /a CRITICOS_OK+=1
if exist quinielas.db set /a CRITICOS_OK+=1

echo    Archivos críticos encontrados: %CRITICOS_OK%/5
echo.

if %CRITICOS_OK% geq 5 (
    echo ✅ ¡TODO LISTO PARA SUBIR!
    echo.
    echo Archivos importantes detectados:
    echo    ✅ Backend optimizado
    echo    ✅ Base de datos con queries optimizadas
    echo    ✅ Dependencias Python
    echo    ✅ Config de Render
    echo    ✅ Base de datos con datos
) else (
    echo ⚠️ FALTAN ARCHIVOS IMPORTANTES
    echo    Verifica que todos los archivos estén en la carpeta
)

echo.
echo ============================================================
echo 📝 PRÓXIMO PASO:
echo ============================================================
echo    Ejecuta: subir_a_github.bat
echo ============================================================
echo.

pause

