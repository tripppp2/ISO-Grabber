@echo off
REM Builds ISOGrabber.exe (single file, no console window).
cd /d "%~dp0"

REM Find a working Python: tries "py", then "python", then "python3".
set PY=
py --version >nul 2>nul && set PY=py
if not defined PY python --version >nul 2>nul && set PY=python
if not defined PY python3 --version >nul 2>nul && set PY=python3
if not defined PY goto nopython

echo Using: %PY%
%PY% -m pip install --upgrade pyinstaller || goto fail
set DATA=
if exist music.mp3 set DATA=--add-data "music.mp3;."
%PY% -m PyInstaller --onefile --noconsole --icon icon.ico %DATA% --name ISOGrabber iso_grabber.py || goto fail
if not exist dist\ISOGrabber.exe goto fail

echo.
echo Done. Your app is at %cd%\dist\ISOGrabber.exe
pause
exit /b 0

:nopython
echo.
echo Could not find Python from the command line.
echo Fix: run the Python installer again, choose Modify / Repair, and tick
echo "Add python.exe to PATH" (and "py launcher"). Then run this file again.
pause
exit /b 1

:fail
echo.
echo Build failed - see the messages above.
pause
exit /b 1
