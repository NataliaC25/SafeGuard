@echo off

echo Instalando la aplicación web Flask...

rem Actualiza pip
echo Actualizando pip...
python -m pip install --upgrade pip

rem Instala las dependencias requeridas
echo Instalando las dependencias...
python -m pip install -r requirements.txt

rem Activa el entorno virtual si existe
if exist venv\Scripts\activate.bat (
    echo Activando el entorno virtual...
    call venv\Scripts\activate.bat
) else (
    echo No se encontró un entorno virtual. Continuando sin activarlo.
)

rem Ejecuta el archivo run.py para iniciar la aplicación
echo Iniciando la aplicación Flask...
python ../fuentes/app/app.py

pause
