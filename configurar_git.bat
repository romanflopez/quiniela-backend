@echo off
chcp 65001 >nul
cls

echo.
echo ============================================================
echo ⚙️ CONFIGURAR GIT - Primera Vez
echo ============================================================
echo.

REM Verificar que Git esté instalado
where git >nul 2>nul
if %errorlevel% neq 0 (
    echo ❌ Git no está instalado o no se reconoce
    echo    Cierra esta ventana, abre una nueva PowerShell y vuelve a intentar
    pause
    exit /b 1
)

echo ✅ Git detectado
git --version
echo.

echo Esta configuración se hace UNA SOLA VEZ
echo y aplica para todos tus proyectos Git en esta PC.
echo.

REM Pedir datos al usuario
set /p GIT_NAME="Ingresa tu nombre (ej: Juan Perez): "
set /p GIT_EMAIL="Ingresa tu email de GitHub (ej: juan@email.com): "

echo.
echo ============================================================
echo 💾 Configurando Git...
echo ============================================================
echo.

REM Configurar nombre
git config --global user.name "%GIT_NAME%"
echo ✅ Nombre configurado: %GIT_NAME%

REM Configurar email
git config --global user.email "%GIT_EMAIL%"
echo ✅ Email configurado: %GIT_EMAIL%

REM Configurar rama por defecto como 'main'
git config --global init.defaultBranch main
echo ✅ Rama por defecto: main

REM Configurar para evitar warnings en Windows
git config --global core.autocrlf true
echo ✅ Formato de líneas configurado

echo.
echo ============================================================
echo ✅ ¡GIT CONFIGURADO CORRECTAMENTE!
echo ============================================================
echo.
echo 📋 Tu configuración:
echo    Nombre: %GIT_NAME%
echo    Email:  %GIT_EMAIL%
echo    Rama:   main
echo.
echo Esta configuración se guardó y se usará en todos tus proyectos.
echo.
echo ============================================================
echo 📝 PRÓXIMO PASO:
echo ============================================================
echo.
echo 1. Crea el repositorio en GitHub:
echo    👉 https://github.com/new
echo    - Repository name: quiniela-backend
echo    - Public
echo    - NO marques "Add README"
echo    - Create repository
echo.
echo 2. Necesitas un Personal Access Token para subir código:
echo    👉 https://github.com/settings/tokens
echo    - Generate new token (classic)
echo    - Note: "Quiniela Backend"
echo    - Expiration: No expiration (o elige 90 días)
echo    - Selecciona: ☑️ repo (marca solo esta opción)
echo    - Generate token
echo    - ⚠️ COPIA EL TOKEN (solo se muestra una vez)
echo.
echo 3. Ejecuta: subir_a_github.bat
echo    Te pedirá:
echo    - Usuario de GitHub
echo    - Token (úsalo como contraseña)
echo.
echo ============================================================

echo.
echo ¿Quieres abrir GitHub para crear el repo y token? (S/N)
set /p ABRIR="Presiona ENTER para abrir (o N para después): "

if /i not "%ABRIR%"=="N" (
    echo.
    echo 🌐 Abriendo GitHub...
    start https://github.com/new
    timeout /t 2 /nobreak >nul
    start https://github.com/settings/tokens
    echo.
    echo ✅ Páginas abiertas:
    echo    - Crear repositorio
    echo    - Crear token
    echo.
    echo Cuando termines, ejecuta: subir_a_github.bat
)

echo.
pause

