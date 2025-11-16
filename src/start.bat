@echo off
title Bwx - Vyper
color 0A

python --version >nul 2>&1
if errorlevel 1 (
    echo Error: Python no está instalado o no está en el PATH
    pause
    exit /b 1
)

echo Verificando dependencias...

set NEED_INSTALL=0

pip show discord.py >nul 2>&1
if errorlevel 1 (
    echo [X] discord.py no esta instalado
    set NEED_INSTALL=1
) else (
    echo [OK] discord.py esta instalado
)

pip show colorama >nul 2>&1
if errorlevel 1 (
    echo [X] colorama no esta instalado
    set NEED_INSTALL=1
) else (
    echo [OK] colorama esta instalado
)

pip show requests >nul 2>&1
if errorlevel 1 (
    echo [X] requests no esta instalado
    set NEED_INSTALL=1
) else (
    echo [OK] requests esta instalado
)

if %NEED_INSTALL%==1 (
    echo.
    echo Instalando dependencias faltantes...
    pip install -r requirements.txt
) else (
    echo.
    echo Todas las dependencias estan instaladas.
)

echo Iniciando el bot...
cls
python VyperVcJoin.py

pause