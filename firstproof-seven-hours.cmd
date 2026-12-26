@echo off
setlocal
pushd "%~dp0" || exit /b 1
".venv\Scripts\python.exe" -m melvyna.firstproof %*
set "rc=%errorlevel%"
popd
exit /b %rc%
