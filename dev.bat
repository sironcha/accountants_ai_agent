@echo off
setlocal enabledelayedexpansion

REM Development script for Accountants AI Agent with auto-reload (Batch)

if "%1"=="" set COMMAND=start
if "%1"=="start" set COMMAND=start
if "%1"=="stop" set COMMAND=stop
if "%1"=="restart" set COMMAND=restart
if "%1"=="logs" set COMMAND=logs
if "%1"=="rebuild" set COMMAND=rebuild
if "%1"=="clean" set COMMAND=clean
if "%1"=="status" set COMMAND=status
if "%1"=="help" set COMMAND=help

if "%COMMAND%"=="help" goto :help
if "%COMMAND%"=="start" goto :start
if "%COMMAND%"=="stop" goto :stop
if "%COMMAND%"=="restart" goto :restart
if "%COMMAND%"=="logs" goto :logs
if "%COMMAND%"=="rebuild" goto :rebuild
if "%COMMAND%"=="clean" goto :clean
if "%COMMAND%"=="status" goto :status
goto :help

:start
echo [INFO] Starting development environment with auto-reload...
docker-compose -f docker-compose.dev.yml up --build -d
if %ERRORLEVEL% EQU 0 (
    echo [SUCCESS] Development environment started!
    echo [INFO] Services available at:
    echo [INFO]   Frontend: http://localhost:8501
    echo [INFO]   Backend:  http://localhost:8000
    echo [INFO]   PgAdmin:  http://localhost:5051
    echo.
    echo [INFO] Auto-reload is enabled! Changes to your code will automatically restart the services.
    echo [INFO] Use 'dev.bat logs' to view logs or 'dev.bat stop' to stop the environment.
) else (
    echo [ERROR] Failed to start development environment.
)
goto :end

:stop
echo [INFO] Stopping development environment...
docker-compose -f docker-compose.dev.yml down
if %ERRORLEVEL% EQU 0 (
    echo [SUCCESS] Development environment stopped!
) else (
    echo [ERROR] Failed to stop development environment.
)
goto :end

:restart
echo [INFO] Restarting development environment...
call :stop
call :start
goto :end

:logs
echo [INFO] Showing logs (Ctrl+C to exit)...
docker-compose -f docker-compose.dev.yml logs -f
goto :end

:rebuild
echo [INFO] Rebuilding containers...
docker-compose -f docker-compose.dev.yml down
docker-compose -f docker-compose.dev.yml build --no-cache
docker-compose -f docker-compose.dev.yml up -d
if %ERRORLEVEL% EQU 0 (
    echo [SUCCESS] Containers rebuilt and started!
) else (
    echo [ERROR] Failed to rebuild containers.
)
goto :end

:clean
echo [WARNING] This will remove all containers, volumes, and images. Are you sure? (y/N)
set /p response=
if /i "!response!"=="y" (
    echo [INFO] Cleaning up development environment...
    docker-compose -f docker-compose.dev.yml down -v --rmi all
    docker system prune -f
    echo [SUCCESS] Cleanup completed!
) else (
    echo [INFO] Cleanup cancelled.
)
goto :end

:status
echo [INFO] Development environment status:
docker-compose -f docker-compose.dev.yml ps
goto :end

:help
echo Accountants AI Agent - Development Script
echo.
echo Usage: dev.bat [COMMAND]
echo.
echo Commands:
echo   start     Start development environment with auto-reload
echo   stop      Stop development environment
echo   restart   Restart development environment
echo   logs      View logs from all services
echo   rebuild   Rebuild containers from scratch
echo   clean     Remove all containers, volumes, and images
echo   status    Show status of all services
echo   help      Show this help message
echo.
echo Auto-reload features:
echo   • Backend: Uses uvicorn --reload for automatic restart on code changes
echo   • Frontend: Uses streamlit --server.runOnSave for automatic restart on code changes
echo   • Volume mounts: Local code is mounted into containers for instant updates
echo.
echo Services:
echo   • Frontend: http://localhost:8501
echo   • Backend:  http://localhost:8000
echo   • PgAdmin:  http://localhost:5051
goto :end

:end
endlocal 