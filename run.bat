@echo off
title Vocal Isolator (uv powered)
echo Starting Vocal Isolator...

cd /d "%~dp0"

echo Ensuring Python 3.10 environment with uv...
:: Create virtual environment with Python 3.10 if it doesn't exist
if not exist .venv (
    call uv venv .venv --python 3.10
)

echo Installing PyTorch with CUDA support...
:: Install PyTorch with CUDA 12.4 support
call uv pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu124

echo Installing other dependencies...
:: Install other dependencies
call uv pip install -r requirements.txt

echo.
echo Launching Tool...
:: Run the script using the virtual environment
call uv run python isolation_tool.py

pause
