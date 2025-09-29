@echo off
echo Starting OpenAI MCP Chatbot...
echo.

REM Check if .env exists
if not exist .env (
    echo Error: .env file not found!
    echo Please copy .env.example to .env and configure your settings.
    pause
    exit /b 1
)

REM Check if virtual environment exists
if not exist .venv (
    echo Creating virtual environment...
    python -m venv .venv
)

REM Activate virtual environment
call .venv\Scripts\activate

REM Install/update dependencies
echo Installing dependencies...
pip install -q -r requirements.txt

REM Start backend in new window
echo Starting backend...
start "Chatbot Backend" cmd /k "call .venv\Scripts\activate && uvicorn backend.main:app --reload"

REM Wait a bit for backend to start
timeout /t 3 /nobreak > nul

REM Check if frontend dependencies are installed
if not exist frontend\node_modules (
    echo Installing frontend dependencies...
    cd frontend
    call npm install
    cd ..
)

REM Start frontend in new window
echo Starting frontend...
start "Chatbot Frontend" cmd /k "cd frontend && npm start"

echo.
echo ========================================
echo Chatbot is starting...
echo Backend: http://localhost:8000
echo Frontend: http://localhost:4200
echo API Docs: http://localhost:8000/docs
echo ========================================
echo.
pause