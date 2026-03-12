@echo off

rem Descargar el instalador de Python desde la web oficial
echo Descargando el instalador de Python...
bitsadmin /transfer "Downloading Python" https://www.python.org/ftp/python/3.10.0/python-3.10.0-amd64.exe %cd%\python_installer.exe

rem Instalar Python
echo Instalando Python...
python_installer.exe /quiet InstallAllUsers=1 PrependPath=1 Include_test=0

rem Eliminar el instalador de Python después de la instalación
echo Eliminando el instalador de Python...
del python_installer.exe

echo Instalación completa. Python ha sido instalado correctamente.

pause
