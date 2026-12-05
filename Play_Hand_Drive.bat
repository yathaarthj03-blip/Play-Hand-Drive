@echo off
title Hand Drive - Game Server
echo ===================================================
echo Starting Local Server for Hand Drive Game...
echo ===================================================
echo.
echo Your browser should open automatically. 
echo If it doesn't, go to: http://localhost:8000
echo.
echo (Keep this black window open while playing! Close it when you are done.)
echo.
start "" http://localhost:8000
python server.py
