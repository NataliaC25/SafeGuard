import io
import os
import googlemaps
import requests
from werkzeug.utils import secure_filename
from flask import Flask, flash, redirect, render_template, request, jsonify, send_file, session, url_for
from flask_mysqldb import MySQL, cursors
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from models import User
from data_access import ModelUser, ModelIncident
from datetime import datetime


app = Flask(__name__)

# Configura la clave de API de Google Maps
API_KEY = ''
gmaps = googlemaps.Client(key=API_KEY)

# Configuración de la conexión a MySQL
app.config['MYSQL_HOST'] = 'localhost'  # Dirección del servidor MySQL
app.config['MYSQL_USER'] = 'root'  # Usuario de MySQL
app.config['MYSQL_PASSWORD'] = ''  # Contraseña de MySQL
app.config['MYSQL_DB'] = 'securityApp'  # Nombre de la base de datos MySQL
app.config['SECRET_KEY'] = ''
# Ruta del directorio 'uploads' dentro de 'static'
UPLOAD_FOLDER = os.path.join('static', 'uploads')

# Si el directorio 'uploads' no existe, créalo
if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

# Asigna la ruta del directorio 'uploads' a la configuración de la aplicación
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER


mysql = MySQL(app) # Inicializar la extensión MySQL
login_manager = LoginManager() # Inicializar Flask-login
login_manager.init_app(app)  # Inicializar Flask-login con la app

# Retorna el usuario
@login_manager.user_loader
def load_user(user_id):
    # Verificar si es un ciudadano
    if session.get('user_role') == 'citizen':
        user = ModelUser.get_by_idCitizen(mysql, user_id)
        return user
    elif session.get('user_role') == 'authority':
        return ModelUser.get_by_idAuthority(mysql, user_id)

# Verifica que el usuario este autenticado y retorna los datos 
def get_user_data():
    if current_user.is_authenticated:
        # Datos usuario actual
        user_id = current_user.id
        name = current_user.name
        convertedName = name.title()
        lastName = current_user.lastName
        convertedLastName = lastName.title()
        phoneNumber = current_user.phoneNumber
        address = current_user.address
        password = current_user.password
        email = current_user.email
        role = current_user.role
        return {'user_id': user_id, 'name': convertedName, 'lastName': convertedLastName, 'phoneNumber':phoneNumber, 'address':address,'password':password,'email':email, 'role':role}
    else:
        return None

def get_current_time():
    return datetime.now()

#Rutas principales de la aplicación
@login_required
@app.route('/')
def home():
    user_data = get_user_data()
    if user_data:
        recentIncidents = ModelIncident.getRecentIncidentsAlert(mysql)
        incidents = ModelIncident.get_inicio(mysql)
        return render_template('index.html', **user_data, incidents = incidents, recentIncidents=recentIncidents)
    else:
        # Manejar el caso en el que el usuario no está autenticado
        return redirect(url_for('welcome'))
    
@app.route('/logout')
def logout():
    logout_user()
    return redirect(url_for('welcome'))

@app.route('/welcome')
def welcome():
    return render_template('bienvenido.html')

@app.route('/selectRole', methods=['POST'])
def selectRole():
    role = request.form['role']
    return redirect(url_for('login', role=role))

@app.route('/login', methods=['GET', 'POST'])
def login():
    role = request.args.get('role')  # Aquí obtenemos el parámetro 'role' de la URL
    if request.method == 'POST':
        print(role)
        print("el rol de aqui")
        if role == 'citizen':
            session['user_role'] = 'citizen'
            idNumber = request.form['idNumber']
            password = request.form['password']
            
            # Realiza la autenticación en tu base de datos
            cursor = mysql.connection.cursor()
            consulta = "SELECT idCiudadano FROM ciudadanos WHERE idCiudadano = %s AND clave = %s"
            cursor.execute(consulta, (idNumber, password))
            user_id = cursor.fetchone()
            cursor.close()
            
            if user_id:
                user = load_user(user_id)
                user.role = 'citizen'
                login_user(user)
                return redirect(url_for('home'))  # Redirect to the home page after successful login
            else:
                flash('No pudimos encontrar tu cuenta SafeGuard', 'denied')
                
            return redirect(url_for('login', role=role))  # Redirect to the login page to display flashed messages
        
        elif role == 'authority':
            session['user_role'] = 'authority'
            idNumber = request.form['idNumber']
            password = request.form['password']
            
            # Realiza la autenticación en tu base de datos
            cursor = mysql.connection.cursor()
            consulta = "SELECT idAutoridad FROM autoridades WHERE idAutoridad = %s AND claveLogin = %s"
            cursor.execute(consulta, (idNumber, password))
            user_id = cursor.fetchone()
            cursor.close()
            
            if user_id:
                user = load_user(user_id)
                user.role = 'authority'
                login_user(user)
                return redirect(url_for('home'))  # Redirect to the home page after successful login
            else:
                print('No pudimos encontrar tu cuenta SafeGuard', 'denied')
                
            return redirect(url_for('login', role=role))  # Redirect to the login page to display flashed messages
            
    
    return render_template('login.html', role=role)  # Pasamos 'role' al template


@app.route('/register', methods=['GET', 'POST'])
def register():
    role = request.args.get('role')
    if request.method == "POST":
        if role == 'citizen':
            idNumber = request.form['idNumber']
            password = request.form['password']
            
            # Realiza la autenticación en tu base de datos
            cursor = mysql.connection.cursor()
            consulta = "SELECT idCiudadano FROM ciudadanos WHERE idCiudadano = %s AND clave = %s"
            cursor.execute(consulta, (idNumber, password))
            user_id = cursor.fetchone()
            cursor.close()
            
            if user_id:
                flash('Esta cuenta ya existe', 'denied')
                return redirect(url_for('register'))
            else:
                name = request.form['name']
                lastName = request.form['lastName']
                email = request.form['email']
                phoneNumber = request.form['phoneNumber']
                address = request.form['address']
                
                try:
                    cursor2 = mysql.connection.cursor()
                    consulta = "INSERT INTO ciudadanos (idCiudadano, nombre, apellido, telefono, direccion, clave, correo) VALUES (%s, %s, %s, %s, %s, %s, %s)"
                    cursor2.execute(consulta, (idNumber, name, lastName, phoneNumber, address, password, email))
                    mysql.connection.commit()  # Commit the transaction
                    cursor2.close()
                    flash('Se ha creado la cuenta', 'granted')
                except Exception as e:
                    print("Error al insertar en la base de datos:", e)
                    
        elif role == 'authority':
            idNumber = request.form['idNumber']
            password = request.form['password']
            
            # Realiza la autenticación en tu base de datos
            cursor = mysql.connection.cursor()
            consulta = "SELECT idAutoridad FROM autoridades WHERE idAutoridad = %s AND claveLogin = %s"
            cursor.execute(consulta, (idNumber, password))
            user_id = cursor.fetchone()
            cursor.close()
            
            if user_id:
                flash('Esta cuenta ya existe', 'denied')
                return redirect(url_for('register'))
            else:
                name = request.form['name']
                lastName = request.form['lastName']
                email = request.form['email']
                phoneNumber = request.form['phoneNumber']
                address = request.form['address']
                
                try:
                    cursor2 = mysql.connection.cursor()
                    consulta = "INSERT INTO autoridades (idAutoridad, nombre, apellido, correo, telefono, direccionSede, claveLogin) VALUES (%s, %s, %s, %s, %s, %s, %s)"
                    cursor2.execute(consulta, (idNumber, name, lastName, email, phoneNumber, address, password))
                    mysql.connection.commit()  # Commit the transaction
                    cursor2.close()
                    flash('Se ha creado la cuenta', 'granted')
                except Exception as e:
                    print("Error al insertar en la base de datos:", e)
    
    return render_template('register.html', role = role)

@login_required
@app.route('/incidents')
def incidents():
    user_data = get_user_data()
    if user_data:
        recentIncidents = ModelIncident.getRecentIncidentsAlert(mysql)
        incidents = ModelIncident.get_all_incidents(mysql)
        return render_template('incidents.html', incidents=incidents, **user_data, recentIncidents=recentIncidents)
    else:
        # Manejar el caso en el que el usuario no está autenticado
        return redirect(url_for('welcome'))
    
@login_required
@app.route('/ongoingIncidents')
def ongoingIncidents():
    user_data = get_user_data()
    if user_data:
        recentIncidents = ModelIncident.getRecentIncidentsAlert(mysql)
        incidents = ModelIncident.ongoing_incidents(mysql)
        return render_template('ongoingIncidents.html', incidents=incidents, **user_data, recentIncidents=recentIncidents)
    else:
        # Manejar el caso en el que el usuario no está autenticado
        return redirect(url_for('welcome'))

@login_required
@app.route('/myIncidents')
def myIncidents():
    user_data = get_user_data()
    if user_data:
        recentIncidents = ModelIncident.getRecentIncidentsAlert(mysql)
        user_id = user_data['user_id']  # Asegúrate de obtener el ID del ciudadano del user_data
        incidents = ModelIncident.get_incidents_by_user(mysql, user_id)
        return render_template('myIncidents.html', incidents=incidents, **user_data, recentIncidents=recentIncidents)
    else:
        # Manejar el caso en el que el usuario no está autenticado
        return redirect(url_for('welcome'))

ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}
def allowed_file(filename):
    if filename is None:
        # Permitir el archivo si el filename es None
        return True
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@login_required
@app.route('/createIncidents', methods=['GET','POST'])
def createIncidents():
    user_data = get_user_data()
    if request.method =='GET':
        if user_data:
            recentIncidents = ModelIncident.getRecentIncidentsAlert(mysql)
            with mysql.connection.cursor() as cursor:
                cursor.execute("SELECT tipoRiesgo FROM nivelesderiesgo")
                niveles_riesgo = [row[0] for row in cursor.fetchall()]
            return render_template('createIncidents.html', niveles_riesgo=niveles_riesgo, **user_data, recentIncidents=recentIncidents) 
        else:
            # Manejar el caso en el que el usuario no está autenticado
            return redirect(url_for('welcome'))
        
    elif request.method =='POST':
        summary = request.form['summary']
        incidentDate = request.form['incidentDate']
        incidentTime = request.form['incidentTime']
        registerDate =  get_current_time()
        address = request.form['address']
        incidentTypeName = request.form['incidentType']
        incidentType = ModelIncident.getIncidentTypeID(mysql, incidentTypeName)
        subTypeName = request.form['subIncidentType']
        subType = ModelIncident.getSubIncidentID(mysql, subTypeName)
        address = request.form['address']
        closestSpot = "example"
        description = request.form['description']
        riskLevel = ModelIncident.getRiskID(mysql,request.form['riskLevel'])
        
        # Procesar el archivo de imagen
        file = request.files['file']
        image_blob = None
        if file:
            if allowed_file(file.filename):
                image_blob = file.read()
                print("Nombre del archivo:", file.filename)
                print("Tamaño de la imagen:", len(image_blob))
            else:
        # Si el archivo no es permitido, devolver None en lugar de un mensaje de error
                return None 
    
        incidentData = {
            'citizenId': user_data['user_id'],
            'summary':summary,
            'incidentDate': incidentDate,
            'incidentTime': incidentTime,
            'registerDate': registerDate,
            'address': address,
            'closestSpot': closestSpot,
            'type': incidentType,
            'subType': subType,
            'riskLevel': riskLevel,
            'description': description,
            'image': image_blob
        }
                
        if ModelIncident.createIncident(mysql, **incidentData) == True:
            flash('Se ha creado correctamente', 'granted')
        else:
            flash('No se ha creado el incidente, revise', 'denied' )
        return redirect(url_for('createIncidents'))

@app.route('/image/<int:incident_id>')
def get_image(incident_id):
    try:
        cursor = mysql.connection.cursor()
        cursor.execute("SELECT imagen FROM incidentes WHERE idIncidente = %s", (incident_id,))
        row = cursor.fetchone()
        cursor.close()
        if row and row[0]:
            print("Imagen recuperada para el ID:", incident_id)
            return send_file(io.BytesIO(row[0]), mimetype='image/jpeg')
        else:
            print("Imagen no encontrada para el ID:", incident_id)
            return "No se archivó ninguna imagen", 404
    except Exception as e:
        print("Error al recuperar la imagen:", e)
        return "Error al recuperar la imagen", 500

@login_required
@app.route('/reviseIncident')
def reviseIncident():
    user_data = get_user_data()
    if user_data:
        recentIncidents = ModelIncident.getRecentIncidentsAlert(mysql)
        incidents = ModelIncident.get_all_incidents(mysql)
        return render_template('reviseIncident.html', incidents = incidents, **user_data, recentIncidents=recentIncidents)
    else:
        # Manejar el caso en el que el usuario no está autenticado
        return redirect(url_for('welcome'))

# Ruta para aprobar incidentes
@app.route('/approveIncident/<int:id>', methods=['POST'])
@login_required
def approveIncident(id):
    user_data = get_user_data()
    if user_data:
        authority = user_data['user_id']
        # Aprueba el incidente en la base de datos
        ModelIncident.approveIncident(mysql, id, authority)
        return redirect(url_for('reviseIncident'))

# Ruta para rechazar incidentes
@app.route('/rechazar_incidente/<int:id>', methods=['POST'])
@login_required
def rejectIncident(id):
    user_data = get_user_data()
    if user_data:
        authority = user_data['user_id']
        ModelIncident.rejectIncident(mysql, id, authority)
        return redirect(url_for('reviseIncident'))
    

@login_required
@app.route('/securityMap')
def securityMap():
    user_data = get_user_data()
    if user_data:
        recentIncidents = ModelIncident.getRecentIncidentsAlert(mysql)
        return render_template('mapaCuadrante.html', **user_data, key=API_KEY, recentIncidents=recentIncidents)
    else:
        # Manejar el caso en el que el usuario no está autenticado
        return redirect(url_for('welcome'))

@login_required
@app.route('/personalInformation', methods=['GET','POST'])
def personalInformation():
    #Obtener información de usuario actual
    user_data = get_user_data()
    if request.method == 'GET': 
        if user_data:
            recentIncidents = ModelIncident.getRecentIncidentsAlert(mysql)
            return render_template('personalInformation.html', **user_data, recentIncidents=recentIncidents)
        else:
            # Manejar el caso en el que el usuario no está autenticado
            return redirect(url_for('welcome'))
    elif request.method == 'POST':
        #Pedir datos del formulario
        userId = user_data['user_id']
        name = request.form['name']
        lastName = request.form['lastName']
        email = request.form['email']
        phoneNumber = request.form['phoneNumber']
        address = request.form['address']
        actualPassword = user_data['password']
        passwordChanged = request.form['password']
        if actualPassword != passwordChanged and passwordChanged != "":
            password = passwordChanged
        else:
            password = actualPassword
        #Verificar los campos editados 
        dataDicc = {
            'user_id': userId,
            'name': name,
            'lastName': lastName,
            'email': email,
            'phoneNumber': phoneNumber,
            'address':address,
            'password':password
        }

        ModelUser.update_user(mysql, user_data, dataDicc)
        return redirect('personalInformation')          

@login_required
@app.route('/verIncidentes')
def verIncidentes():
    user_data = get_user_data()
    if user_data:
        recentIncidents = ModelIncident.getRecentIncidentsAlert(mysql)
        return render_template('verIncidentes.html', **user_data, recentIncidents=recentIncidents)
    else:
        # Manejar el caso en el que el usuario no está autenticado
        return redirect(url_for('welcome'))

@login_required
@app.route('/statistics', methods=['GET'])
def statistics():
    user_data = get_user_data()
    if user_data:
        recentIncidents = ModelIncident.getRecentIncidentsAlert(mysql)
        dataBar = ModelIncident.hacer_grafica_barra(mysql)
        types = [item['tipoIncidente'] for item in dataBar]
        quantity = [item['cantidad'] for item in dataBar]
        
        dataArea = ModelIncident.areaChart(mysql)
        month = [item['month'] for item in dataArea]
        totalIncidents = [item['quantity'] for item in dataArea]
        
        dataPie = ModelIncident.areaPie(mysql)
        subType = [item['subIncident'] for item in dataPie]
        totalSubIncidents = [item['totalSubIncident'] for item in dataPie]
        
        return render_template('statistics.html', types = types, quantity = quantity, month=month, totalIncidents=totalIncidents, recentIncidents=recentIncidents, subType=subType, totalSubIncidents=totalSubIncidents, **user_data)
    else:
        # Manejar el caso en el que el usuario no está autenticado
        return redirect(url_for('welcome'))

def page_not_found(error):
    return render_template('404.html'), 404

if __name__ == '__main__':
    app.register_error_handler(404, page_not_found)
    app.run(host='0.0.0.0',debug=True, port=5001)
    
