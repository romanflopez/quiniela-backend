@echo off
chcp 65001 >nul
cls

echo.
echo ============================================================
echo 🔍 VERIFICAR SI GIT ESTÁ INSTALADO
echo ============================================================
echo.

where git >nul 2>nul

if %errorlevel% equ 0 (
    echo ✅ ¡Git está instalado!
    echo.
    git --version
    echo.
    echo ============================================================
    echo 📝 Próximo paso:
    echo    Ejecuta: subir_a_github.bat
    echo ============================================================
) else (
    echo ❌ Git NO está instalado
    echo.
    echo ============================================================
    echo 📥 CÓMO INSTALAR GIT (2 minutos)
    echo ============================================================
    echo.
    echo Opción 1 - INSTALADOR OFICIAL (Recomendado):
    echo    1. Abre este link: https://git-scm.com/download/win
    echo    2. Descarga "64-bit Git for Windows Setup"
    echo    3. Ejecuta el instalador
    echo    4. Click "Next" en todo (configuración por defecto)
    echo    5. ¡Listo!
    echo.
    echo Opción 2 - WINGET (Si tienes Windows 11):
    echo    Ejecuta: winget install Git.Git
    echo.
    echo ============================================================
    echo 🌐 ¿Quieres abrir la página de descarga ahora?
    echo ============================================================
    echo.
    set /p ABRIR="Presiona ENTER para abrir la página de descarga (o N para cancelar): "
    
    if /i "%ABRIR%"=="N" (
        echo.
        echo Página NO abierta. Cuando quieras instalar Git:
        echo https://git-scm.com/download/win
    ) else (
        echo.
        echo 🌐 Abriendo página de descarga...
        start https://git-scm.com/download/win
        echo.
        echo ============================================================
        echo 📝 DESPUÉS DE INSTALAR GIT:
        echo ============================================================
        echo    1. Cierra TODAS las ventanas de PowerShell/CMD
        echo    2. Abre una nueva PowerShell
        echo    3. Ejecuta nuevamente: verificar_git.bat
        echo    4. Luego ejecuta: subir_a_github.bat
        echo ============================================================
    )
)

echo.
pause

