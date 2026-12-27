@echo off
setlocal
echo ============================================================
echo   CampusAI Setup (Windows) - 100%% Local On-Device RAG
echo ============================================================
echo.

cd /d "%~dp0"

where python >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python is not installed or not in PATH.
    echo Install Python 3.11-3.13 from https://www.python.org/downloads/
    pause
    exit /b 1
)

if not exist ".venv\Scripts\python.exe" (
    echo [1/5] Creating virtual environment (.venv)...
    python -m venv .venv
) else (
    echo [1/5] Virtual environment (.venv) already exists.
)

echo [2/5] Upgrading pip and installing CPU-only PyTorch...
".venv\Scripts\python.exe" -m pip install --upgrade pip
".venv\Scripts\python.exe" -m pip install torch --index-url https://download.pytorch.org/whl/cpu

echo [3/5] Installing pinned Python dependencies...
".venv\Scripts\python.exe" -m pip install -r requirements.txt

echo [4/5] Pre-downloading local embedding model (all-MiniLM-L6-v2)...
".venv\Scripts\python.exe" -c "from sentence_transformers import SentenceTransformer; m = SentenceTransformer('sentence-transformers/all-MiniLM-L6-v2', device='cpu'); print('Embedding model cached. Max seq length:', m.max_seq_length)"

echo [5/5] Checking Ollama and pulling qwen2.5:1.5b...
set "OLLAMA_CMD="
where ollama >nul 2>&1
if not errorlevel 1 (
    set "OLLAMA_CMD=ollama"
) else if exist "%LOCALAPPDATA%\Programs\Ollama\ollama.exe" (
    set "OLLAMA_CMD=%LOCALAPPDATA%\Programs\Ollama\ollama.exe"
)
if "%OLLAMA_CMD%"=="" (
    echo [WARNING] Ollama is not installed or not in PATH.
    echo Please install Ollama from https://ollama.com/download and then run:
    echo     ollama pull qwen2.5:1.5b
) else (
    "%OLLAMA_CMD%" pull qwen2.5:1.5b
)

echo.
if exist "data\AICTE_CS_AIDS_Model_Curriculum.pdf" (
    echo Building baseline FAISS index (chunk=500, overlap=100)...
    ".venv\Scripts\python.exe" scripts\build_index.py --chunk-size 500 --chunk-overlap 100
) else (
    echo [NOTE] PDF missing in data\. Place AICTE_CS_AIDS_Model_Curriculum.pdf in data\ before running.
)

echo.
echo ============================================================
echo   Setup complete! Run run.bat to start CampusAI.
echo ============================================================
pause
