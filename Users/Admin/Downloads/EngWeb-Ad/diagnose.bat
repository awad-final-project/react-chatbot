@echo off
cd /d "%~dp0"
echo Checking Docker...
docker ps -a > docker_status.txt 2>&1
echo Checking Ports...
netstat -ano | findstr "3000 8000" > port_status.txt 2>&1
echo Checking Logs...
docker logs english_app_api > api_logs.txt 2>&1
docker logs english_app_db > db_logs.txt 2>&1
echo Diagnosis Complete.
