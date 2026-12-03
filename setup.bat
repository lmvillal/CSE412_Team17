@echo off
mode con:cols=81 lines=11

echo This program requires python 3.11, psycopg2, dotenv, and google-genai
echo Close this script or do not continue if the above are not installed
echo Install using:
echo    pip install psycopg2
echo    pip install dotenv
echo    python -m pip install --upgrade google-genai
echo.
pause

cd /d "%~dp0"

set "PGCLIENTENCODING=UTF8"

pg_isready -h localhost -p 5432 >nul 2>&1
if %errorlevel%==1 (

    echo ERROR: PostgreSQL is not accepting connections on localhost:5432.
    pause >nul
    exit

)

psql -X -v ON_ERROR_STOP=1 -U postgres -d postgres -f "setup.sql"

echo.
echo Database and User Setup Complete

pause >nul

exit
