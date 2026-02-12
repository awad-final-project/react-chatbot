@echo off
cd EngWeb-BE
echo Getting API logs...
docker logs english_app_api > ..\api_logs.txt 2>&1
echo Getting DB logs...
docker logs english_app_db > ..\db_logs.txt 2>&1
echo Done.
