@echo off
rem Installed by `dev bootstrap` from workspace/root.
setlocal
if not defined DEV_PYTHON set "DEV_PYTHON=python"
"%DEV_PYTHON%" "%~dp0workspace\tool\dev.py" %*
exit /b %ERRORLEVEL%
