@echo off
chcp 65001 >nul
cls

echo.
echo ============================================================
echo 🚀 SUBIR BACKEND A GITHUB - Automático
echo ============================================================
echo.

REM Verificar si git está instalado
where git >nul 2>nul
if %errorlevel% neq 0 (
    echo ❌ Git no está instalado
    echo    Descargalo de: https://git-scm.com/download/win
    pause
    exit /b 1
)

echo ✅ Git encontrado
echo.

REM Pedir datos al usuario
set /p GITHUB_USER="Ingresa tu usuario de GitHub: "
echo.
echo 📝 Para la contraseña necesitas un Personal Access Token
echo    Si no tienes uno:
echo    1. Ve a GitHub.com
echo    2. Settings ^> Developer settings ^> Personal access tokens ^> Tokens (classic)
echo    3. Generate new token ^> Marca 'repo' ^> Generate token
echo    4. Copia el token y úsalo como contraseña
echo.
pause
echo.

echo ============================================================
echo 📦 Paso 1: Inicializando Git...
echo ============================================================
echo.

REM Inicializar git si no está inicializado
if not exist .git (
    git init
    echo ✅ Git inicializado
) else (
    echo ℹ️ Git ya estaba inicializado
)

echo.
echo ============================================================
echo 📝 Paso 2: Agregando archivos...
echo ============================================================
echo.

REM Agregar todos los archivos excepto los del .gitignore
git add .

echo ✅ Archivos agregados
echo.

REM Mostrar qué archivos se van a subir
echo 📋 Archivos a subir:
git status --short

echo.
echo ============================================================
echo 💾 Paso 3: Haciendo commit...
echo ============================================================
echo.

git commit -m "Backend optimizado v2.0 para quinielas - Deploy inicial"

if %errorlevel% equ 0 (
    echo ✅ Commit realizado
) else (
    echo ⚠️ No hay cambios nuevos para commitear (o ya está commiteado)
)

echo.
echo ============================================================
echo 🔗 Paso 4: Conectando con GitHub...
echo ============================================================
echo.

REM Verificar si ya existe el remote
git remote get-url origin >nul 2>nul
if %errorlevel% equ 0 (
    echo ℹ️ Remote 'origin' ya existe, actualizando URL...
    git remote set-url origin https://github.com/%GITHUB_USER%/quiniela-backend.git
) else (
    echo Agregando remote...
    git remote add origin https://github.com/%GITHUB_USER%/quiniela-backend.git
)

echo ✅ Conectado a: https://github.com/%GITHUB_USER%/quiniela-backend
echo.

echo ⚠️ IMPORTANTE: Antes de continuar, debes crear el repositorio en GitHub:
echo    1. Ve a https://github.com/new
echo    2. Repository name: quiniela-backend
echo    3. Public (para usar Render gratis)
echo    4. NO marques "Add README"
echo    5. Create repository
echo.
echo ¿Ya creaste el repositorio? (Presiona Enter para continuar)
pause >nul

echo.
echo ============================================================
echo 🚀 Paso 5: Subiendo a GitHub...
echo ============================================================
echo.

REM Renombrar branch a main
git branch -M main

echo Subiendo código a GitHub...
echo (Te pedirá tu usuario y token)
echo.

git push -u origin main

if %errorlevel% equ 0 (
    echo.
    echo ============================================================
    echo ✅ ¡ÉXITO! Código subido a GitHub
    echo ============================================================
    echo.
    echo 🌐 Tu repositorio está en:
    echo    https://github.com/%GITHUB_USER%/quiniela-backend
    echo.
    echo 📝 Próximos pasos:
    echo    1. Ve a render.com y crea una cuenta
    echo    2. New ^> Web Service
    echo    3. Conecta tu repositorio quiniela-backend
    echo    4. ¡Deploy automático!
    echo.
) else (
    echo.
    echo ============================================================
    echo ❌ Error al subir a GitHub
    echo ============================================================
    echo.
    echo Posibles causas:
    echo    1. El repositorio no existe en GitHub (créalo primero)
    echo    2. Usuario o token incorrecto
    echo    3. No tienes permisos en el repositorio
    echo.
    echo Revisa el error arriba y vuelve a intentar
    echo.
)

pause

