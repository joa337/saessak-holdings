@echo off
REM Saessak 9-hub simulator: baseline, 90 days. Edit the line below to change scenario or days.
cd /d "%~dp0"
python -m pip install -q -r requirements.txt
python run_sim.py --scenario SCN-000 --days 90
echo.
echo Results are in the results folder.
pause
