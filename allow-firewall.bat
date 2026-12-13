@echo off
net session >nul 2>&1 || (echo Right-click this file and choose "Run as administrator". & pause & exit /b)
netsh advfirewall firewall add rule name="CINEVERSE demo" dir=in action=allow protocol=TCP localport=8000 profile=private
pause
