@echo off
setlocal
pushd "%~dp0" || exit /b 1
".venv\Scripts\melvyna.exe" autonomous --erdos-200 --continuous --professor-first --until-stopped --request-seconds 2400 --postdocs 20 --parallel 10 --blocker "examples\erdos200\weighted.json" --allow-openai --usd 100 --sol-price-ceiling 4 15 --price-ceiling 16 60 --professor-waves 7 %*
set "rc=%errorlevel%"
popd
exit /b %rc%
