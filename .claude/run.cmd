@echo off
rem Start the API server. Turn on Docker and the DB first.
cd /d "%~dp0.."
call conda run --no-capture-output -n f_backapp uvicorn main:app --reload --app-dir src --port 10000
