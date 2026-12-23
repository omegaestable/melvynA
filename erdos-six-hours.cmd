@echo off
setlocal
pushd "%~dp0" || exit /b 1
".venv\Scripts\melvyna.exe" autonomous --erdos-200 --continuous --hours 6 --students 500 --postdocs 20 --parallel 24 --blocker ".melvyn\e200-absolute-endpoint-blocker.json" --allow-openai --usd 30 --sol-price-ceiling 4 15 --price-ceiling 16 60 --professor-waves 3 %*
set "rc=%errorlevel%"
popd
exit /b %rc%
