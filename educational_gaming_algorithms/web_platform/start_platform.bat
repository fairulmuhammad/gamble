@echo off
echo Starting Educational Gaming Platform...
echo.
echo ======================================
echo  Educational Gaming Platform Startup
echo ======================================
echo.
echo WARNING: This is for educational purposes only!
echo.

cd /d "%~dp0"

echo Installing/upgrading Python dependencies...
pip install -r backend\requirements.txt

echo.
echo Starting FastAPI server...
echo.
echo Player Interface: http://localhost:8000/player.html
echo Admin Interface:  http://localhost:8000/admin.html
echo Admin Login:      http://localhost:8000/admin-login.html
echo.
echo Default Admin Credentials:
echo Username: admin
echo Password: admin123
echo.

cd backend
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
