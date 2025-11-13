@echo off
pip install -r requirements.txt
pyinstaller --onefile --windowed --icon=app_icon.ico --name "Hi Jamme 2.0 Pro" app.py
echo Done! Check dist\
pause