@echo off
setlocal
pushd "%~dp0" || exit /b 1
".venv\Scripts\melvyna.exe" autonomous --erdos-200 --continuous --hours 6 --students 1500 --postdocs 60 --parallel 48 --blocker "examples\erdos200\weighted.json" --allow-openai --usd 50 --sol-usd 12 --professor-usd 38 --sol-price-ceiling 4 15 --price-ceiling 16 60 --professor-waves 4 %*
set "rc=%errorlevel%"
popd
exit /b %rc%
