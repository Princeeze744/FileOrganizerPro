@echo off
echo Building File Organizer Pro...
echo.

echo Installing required packages...
pip install pyinstaller psutil

echo.
echo Creating executable...
pyinstaller --onefile --windowed --name FileOrganizerPro --icon=icon.ico main.py

echo.
echo Copying required files...
copy config_pro.json dist\
copy README.txt dist\

echo.
echo Build complete! The executable is in the 'dist' folder.
echo.
pause