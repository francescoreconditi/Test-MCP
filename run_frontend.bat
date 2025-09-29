@echo off
echo Starting Frontend...
echo.

REM Navigate to frontend directory
cd frontend

REM Check if node_modules exists
if not exist node_modules (
    echo Installing dependencies...
    call npm install
)

REM Start Angular dev server
echo.
echo Starting Angular frontend on http://localhost:4200
echo.
call npm start