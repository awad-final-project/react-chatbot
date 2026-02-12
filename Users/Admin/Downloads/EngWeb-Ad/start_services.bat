@echo off
echo Starting EngWeb-Backend...
cd EngWeb-BE
docker compose up -d
if %errorlevel% neq 0 (
    echo Docker Compose failed!
    pause
    exit /b %errorlevel%
)

echo Starting EngWeb-Frontend...
cd ..\EngWeb-FE
echo Starting npm run dev in a new window...
start cmd /k "npm run dev"

echo Done! Backend is up and Frontend is starting.
pause
