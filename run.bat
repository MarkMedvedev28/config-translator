@echo off
rem Translate config from stdin to XML: run.bat < examples\web_server.conf
python "%~dp0src\main.py" %*
