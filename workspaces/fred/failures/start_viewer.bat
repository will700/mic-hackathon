@echo off
rem Opens the lamella failure viewer. Keep this window open while you use it.
cd /d "%~dp0"
call "%USERPROFILE%\anaconda3\Scripts\activate.bat"
jupyter notebook viewer.ipynb
pause
