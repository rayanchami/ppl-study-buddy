@echo off
REM One-click setup + run for Windows. Needs Python 3.10+ and Ollama (https://ollama.com/download).
cd /d "%~dp0"
echo === Installing Python packages ===
python -m pip install -r requirements.txt || goto :error
echo === Downloading models (about 3.5 GB the first time) ===
ollama pull qwen2.5:3b || goto :error
ollama pull qwen2.5:1.5b || goto :error
ollama pull qwen2.5:0.5b || goto :error
ollama pull nomic-embed-text || goto :error
echo === Running all five demos (10-20 minutes on a laptop CPU) ===
python run_all.py || goto :error
echo.
echo DONE. Results are in the "outputs" folder.
pause
exit /b 0
:error
echo Something failed - see the message above.
pause
exit /b 1
