@echo off
setlocal
pushd "%~dp0" || exit /b 1
".venv\Scripts\melvyna.exe" autonomous --erdos-200 --continuous --professor-first --expert-led --until-stopped --postdocs 20 --parallel 4 --blocker "examples\erdos200\weighted.json" --allow-openai --usd 100 --sol-price-ceiling 4 15 --price-ceiling 16 60 --professor-waves 8 %*
set "rc=%errorlevel%"
popd
exit /b %rc%
