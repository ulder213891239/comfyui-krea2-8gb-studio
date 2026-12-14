@echo off
chcp 65001 >nul
setlocal EnableExtensions

REM ============================================================================
REM ComfyUI 8GB VRAM + 16GB RAM Safe Launch Template (ComfyUI >= 0.42.3 / 0.46+)
REM Place this file in your ComfyUI root directory, or set COMFYUI_DIR below.
REM ============================================================================

set "COMFYUI_DIR=%~dp0"
if not exist "%COMFYUI_DIR%main.py" (
    set /p COMFYUI_DIR=Enter your ComfyUI root directory (containing main.py): 
)
set "COMFYUI_DIR=%COMFYUI_DIR:"=%"

if not exist "%COMFYUI_DIR%\main.py" (
    echo [ERROR] main.py not found in "%COMFYUI_DIR%".
    pause
    exit /b 1
)

set "PY_EXE="
if exist "%COMFYUI_DIR%\.venv\Scripts\python.exe" set "PY_EXE=%COMFYUI_DIR%\.venv\Scripts\python.exe"
if not defined PY_EXE if exist "%COMFYUI_DIR%\..\python_embeded\python.exe" set "PY_EXE=%COMFYUI_DIR%\..\python_embeded\python.exe"
if not defined PY_EXE set "PY_EXE=python"

cd /d "%COMFYUI_DIR%"
"%PY_EXE%" main.py --port 8188 --use-ck-attention --vram-headroom 0.6 --disable-pinned-memory --fast-disk --cache-none %*
pause
