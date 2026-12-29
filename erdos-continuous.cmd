@echo off
setlocal
pushd "%~dp0" || exit /b 1
".venv\Scripts\melvyna.exe" erdos-five %*
set "rc=%errorlevel%"
popd
exit /b %rc%
