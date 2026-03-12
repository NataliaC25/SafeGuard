from models import User
from flask_mysqldb import MySQL as db
from datetime import datetime

class Database:
    def __init__(self, connection):
        self.connection = connection

    def execute_query(self, query, params=None):
        cursor = self.connection.cursor()
        cursor.execute(query, params)
        result = cursor.fetchall()
        cursor.close()
        return result

class ModelUser():

    @classmethod
    def login(self, db, user):
        try:
            cursor = db.connection.cursor()
            sql = """SELECT id, username, password, fullname FROM user 
                    WHERE username = '{}'""".format(user.username)
            cursor.execute(sql)
            row = cursor.fetchone()
            if row != None:
                user = User(row[0], row[1], User.check_password(row[2], user.password), row[3])
                return user
            else:
                return None
        except Exception as ex:
            raise Exception(ex)

    @classmethod
    def get_by_idCitizen(cls, db, id):
        try:
            cursor = db.connection.cursor()
            sql = "SELECT idCiudadano, nombre, apellido, telefono, direccion, clave, correo FROM ciudadanos WHERE idCiudadano = %s"
            cursor.execute(sql, (id,))
            row = cursor.fetchone()
            if row is not None:
                return User(id=row[0], name=row[1], lastName=row[2], phoneNumber=row[3], address=row[4], password=row[5], email=row[6], role='citizen')
            else:
                return None
        except Exception as ex:
            # Capturar otros tipos de errores
            print("Error general:", ex)
            # Manejar el error
        finally:
            if cursor is not None:
                cursor.close()  # Cerrar el cursor en el bloque finally para asegurar su ejecución incluso si ocurre una excepción

    @classmethod
    def get_by_idAuthority(cls, db, id):
        try:
            cursor = db.connection.cursor()
            sql = "SELECT idAutoridad, nombre, apellido, telefono, direccionSede, claveLogin, correo FROM autoridades WHERE idAutoridad = %s"
            cursor.execute(sql, (id,))
            row = cursor.fetchone()
            if row is not None:
                return User(id=row[0], name=row[1], lastName=row[2], phoneNumber=row[3], address=row[4], password=row[5], email=row[6], role='authority')
            else:
                return None
        except Exception as ex:
            # Capturar otros tipos de errores
            print("Error general:", ex)
            # Manejar el error
        finally:
            if cursor is not None:
                cursor.close()  # Cerrar el cursor en el bloque finally para asegurar su ejecución incluso si ocurre una excepción
    
    @classmethod
    def update_user(cls, db, user_data, dataDicc):
        try:
            cursor = db.connection.cursor()
            if user_data['role'] == 'citizen':
                sql = "UPDATE Ciudadanos SET nombre = %s, apellido = %s, telefono = %s, direccion = %s, clave = %s, correo = %s WHERE idCiudadano = %s"
                
            elif user_data['role'] == 'authority':
                print("si entra")
                print(dataDicc)
                sql = "UPDATE Autoridades SET nombre = %s, apellido = %s, telefono = %s, direccionSede = %s, claveLogin = %s, correo =%s WHERE idAutoridad = %s" 
            
            cursor.execute(sql, (dataDicc['name'], dataDicc['lastName'], dataDicc['phoneNumber'], dataDicc['address'], dataDicc['password'], dataDicc['email'], dataDicc['user_id']))
            db.connection.commit()
        except Exception as ex:
            print("Error al actualizar el usuario:", ex)
            db.connection.rollback()
        finally:
            if cursor is not None:
                cursor.close()
            
class ModelIncident():
    
    @classmethod
    def areaChart(cls, db):
        query = """SELECT Meses.Mes AS Mes,
                    COALESCE(COUNT(I.idIncidente), 0) AS TotalIncidentes
                    FROM (SELECT 1 AS MesNum, 'Enero' AS Mes UNION ALL
                    SELECT 2, 'Febrero' UNION ALL
                    SELECT 3, 'Marzo' UNION ALL
                    SELECT 4, 'Abril' UNION ALL
                    SELECT 5, 'Mayo' UNION ALL
                    SELECT 6, 'Junio' UNION ALL
                    SELECT 7, 'Julio' UNION ALL
                    SELECT 8, 'Agosto' UNION ALL
                    SELECT 9, 'Septiembre' UNION ALL
                    SELECT 10, 'Octubre' UNION ALL
                    SELECT 11, 'Noviembre' UNION ALL
                    SELECT 12, 'Diciembre') AS Meses
                LEFT JOIN 
                    Incidentes I ON Meses.MesNum = MONTH(I.fechaIncidente)
                GROUP BY 
                    Meses.Mes, Meses.MesNum
                ORDER BY 
                    Meses.MesNum"""
        try:
            cursor = db.connection.cursor()
            cursor.execute(query)
            results = cursor.fetchall()
            data = [{'month': row[0], 'quantity': row[1]} for row in results]
        except Exception as e:
            print(f"Error al ejecutar la consulta: {e}")
            data = []
        
        return data

    @classmethod
    def areaPie(cls, db):
        query = """SELECT s.subtipoIncidente AS tipo, COALESCE(COUNT(i.idIncidente), 0) AS cantidad
                FROM subincidentes s LEFT JOIN Incidentes i ON s.idSubincidente = i.subIncidente
                GROUP BY s.subtipoIncidente
                ORDER BY cantidad DESC LIMIT 5 """
        try:
            cursor = db.connection.cursor()
            cursor.execute(query)
            results = cursor.fetchall()
            data = [{'subIncident': row[0], 'totalSubIncident': row[1]} for row in results]
            print(data)
            print("aqui esta")
        except Exception as e:
            print(f"Error al ejecutar la consulta: {e}")
            data = []
        return data  
            
    @classmethod
    def hacer_grafica_barra(cls, mysql) -> list:
        query = """
        SELECT ti.tipoIncidente, COUNT(i.idIncidente) as cantidad
        FROM Incidentes i
        JOIN TiposDeIncidentes ti ON i.tipoIncidente = ti.idTipoIncidente
        GROUP BY ti.tipoIncidente
        ORDER BY cantidad DESC
        """
        try:
            cursor = mysql.connection.cursor()
            cursor.execute(query)
            results = cursor.fetchall()
            data = [{'tipoIncidente': row[0], 'cantidad': row[1]} for row in results]
        except Exception as e:
            print(f"Error al ejecutar la consulta: {e}")
            data = []
        return data
    
    @classmethod
    def createIncident(cls, mysql, **incidentData):
        try:
            cursor2 = mysql.connection.cursor()
            consulta = "INSERT INTO incidentes(ciudadano, tipoIncidente, subIncidente, NivelRiesgo, descripcionBreve, ubicacion, cuadranteCercano, fechaIncidente, horaIncidente, fechaRegistro, descripcionLarga, estado, imagen) VALUES ( %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)"
            cursor2.execute(consulta, (incidentData['citizenId'], incidentData['type'], incidentData['subType'], incidentData['riskLevel'], incidentData['summary'], incidentData['address'], "cerca de aquí", incidentData['incidentDate'], incidentData['incidentTime'] , incidentData['registerDate'], incidentData['description'], 0, incidentData['image']))
            mysql.connection.commit()  # Commit the transaction
            cursor2.close()
            return True
        except Exception as e:
            print("Error al insertar en la base de datos:", e)
        return False
    
    
    @staticmethod
    def get_all_incidents(mysql):
        db = Database(mysql.connection)
        query ="""
        SELECT I.idIncidente, C.nombre AS ciudadano, 
            COALESCE(A.nombre, 'N/A') AS autoridad, 
            TI.tipoIncidente AS tipoIncidente, 
            SI.subtipoIncidente AS subtipoIncidente, 
            NR.tipoRiesgo, I.descripcionBreve, I.ubicacion, 
            I.fechaRegistro, I.descripcionLarga, 
            I.estado, I.imagen
        FROM Incidentes I
        JOIN Ciudadanos C ON I.ciudadano = C.idCiudadano
        LEFT JOIN Autoridades A ON I.autoridad = A.idAutoridad
        JOIN TiposDeIncidentes TI ON I.tipoIncidente = TI.idTipoIncidente
        JOIN NivelesDeRiesgo NR ON I.NivelRiesgo = NR.idNivelRiesgo
        JOIN subincidentes SI ON I.subIncidente = SI.idSubincidente
        """
        return db.execute_query(query)

    @classmethod
    def get_inicio(cls, db):
        try:
            cursor = db.connection.cursor()
            query = """
                SELECT fechaRegistro, horaIncidente, descripcionLarga
                FROM Incidentes 
                ORDER BY fechaRegistro DESC, horaIncidente DESC
            """
            cursor.execute(query)
            incidents = cursor.fetchall()
            cursor.close()
            return incidents
        except Exception as e:
            print("Error al obtener los incidentes:", e)
            return None
    
    @staticmethod
    def get_incidents_by_user(mysql, user_id):
        db = Database(mysql.connection)
        query = """
        SELECT I.idIncidente, C.nombre AS ciudadano, 
            COALESCE(A.nombre, 'N/A') AS autoridad, 
            TI.tipoIncidente AS tipoIncidente, 
            SI.subtipoIncidente AS subtipoIncidente, 
            NR.tipoRiesgo, I.descripcionBreve, I.ubicacion, 
            I.fechaRegistro, I.descripcionLarga, 
            I.estado, I.imagen
        FROM Incidentes I
        JOIN Ciudadanos C ON I.ciudadano = C.idCiudadano
        LEFT JOIN Autoridades A ON I.autoridad = A.idAutoridad
        JOIN TiposDeIncidentes TI ON I.tipoIncidente = TI.idTipoIncidente
        JOIN NivelesDeRiesgo NR ON I.NivelRiesgo = NR.idNivelRiesgo
        JOIN subincidentes SI ON I.subIncidente = SI.idSubincidente
        WHERE I.ciudadano = %s
        """
        return db.execute_query(query, (user_id,))

    @classmethod
    def getRecentIncidentsAlert(cls, db):
        try:
            cursor = db.connection.cursor()
            query = "SELECT fechaIncidente, horaIncidente, descripcionBreve, ubicacion FROM incidentes WHERE estado = 1 ORDER BY fechaIncidente DESC, horaIncidente DESC LIMIT 3 "
            cursor.execute(query)
            incidentes = cursor.fetchall()
            cursor.close()
            return incidentes
        except Exception as e:
            print("Error al insertar en la base de datos:", e)
        return None
    
    @staticmethod
    def getIncidentById(mysql, id):
        cursor = mysql.connection.cursor()
        query = """
            SELECT i.*, c.token
            FROM incidentes i
            JOIN ciudadanos c ON i.ciudadano = c.idCiudadano
            WHERE i.idIncidente = %s
        """
        cursor.execute(query, (id,))
        result = cursor.fetchone()
        cursor.close()
        if result:
            incident = {
                'id': result[0],
                'summary': result[1],
                'incidentDate': result[2],
                'incidentTime': result[3],
                'registerDate': result[4],
                'address': result[5],
                'closestSpot': result[6],
                'type': result[7],
                'subType': result[8],
                'riskLevel': result[9],
                'description': result[10],
                'image': result[11],
                'token': result[12]  # Asegúrate de que esta sea la posición del token en la tabla
            }
            return incident
        else:
            return None
    
    @classmethod
    def getIncidentTypeID(cls,mysql, incidentType):
        try:
            cursor = mysql.connection.cursor()
            query = "SELECT idTipoIncidente FROM tiposDeIncidentes WHERE tipoIncidente = %s"
            cursor.execute(query, (incidentType,))
            incidentId = cursor.fetchall()
            cursor.close()
            
            if incidentId is not None:
                return incidentId[0]  # Devuelve el ID del incidente si se encontró uno
            else:
                return None  # Devuelve None si no se encontró ningún incidente
        except Exception as e:
            print("Error al insertar en la base de datos:", e)
        return None

    @classmethod
    def getSubIncidentID(cls, mysql, subIncidentType):
        try:
            cursor = mysql.connection.cursor()
            query = "SELECT idSubincidente FROM subincidentes WHERE subtipoIncidente = %s"
            cursor.execute(query, (subIncidentType,))
            subIncidentId = cursor.fetchall()
            cursor.close()
            return subIncidentId
        except Exception as e:
            print("Error al insertar en la base de datos:", e)
        return None

    @classmethod
    def getRiskID(cls,mysql, riskLevel):
        try:
            cursor = mysql.connection.cursor()
            query = "SELECT idNivelRiesgo FROM NivelesDeRiesgo WHERE tipoRiesgo = %s"
            cursor.execute(query, (riskLevel,))
            riskLevelID = cursor.fetchall()
            cursor.close()
            return riskLevelID
        except Exception as e:
            print("Error al insertar en la base de datos:", e)
        return None
    
    @staticmethod
    def ongoing_incidents(mysql):
        db = Database(mysql.connection)
        query = """
            SELECT I.idIncidente, C.nombre AS ciudadano, 
                COALESCE(A.nombre, 'N/A') AS autoridad, 
                TI.tipoIncidente AS tipoIncidente, 
                SI.subtipoIncidente AS subtipoIncidente, 
                NR.tipoRiesgo, I.descripcionBreve, I.ubicacion, 
                I.fechaRegistro, I.descripcionLarga, 
                I.estado, I.imagen
            FROM Incidentes I
            JOIN Ciudadanos C ON I.ciudadano = C.idCiudadano
            LEFT JOIN Autoridades A ON I.autoridad = A.idAutoridad
            JOIN TiposDeIncidentes TI ON I.tipoIncidente = TI.idTipoIncidente
            JOIN NivelesDeRiesgo NR ON I.NivelRiesgo = NR.idNivelRiesgo
            JOIN subincidentes SI ON I.subIncidente = SI.idSubincidente
            WHERE I.estado = 0
        """
        return db.execute_query(query)

    @classmethod
    def approveIncident(cls, db, id, authority):
        try:
            cursor = db.connection.cursor()
            revisionDate = datetime.now().strftime('%Y-%m-%d')
            sql = "UPDATE Incidentes SET estado = %s, fechaRevision = %s, autoridad = %s WHERE idIncidente = %s"
            cursor.execute(sql, (1, revisionDate, authority, id))
            db.connection.commit()
        except Exception as ex:
            print("Error al actualizar el idIncidente:", ex)
            db.connection.rollback()
        finally:
            if cursor is not None:
                cursor.close()

    @classmethod
    def rejectIncident(cls, db, id, authority):
        try:
            cursor = db.connection.cursor()
            revisionDate = datetime.now().strftime('%Y-%m-%d')
            sql = "UPDATE Incidentes SET estado = %s, fechaRevision = %s, autoridad = %s WHERE idIncidente = %s"
            cursor.execute(sql, (2, revisionDate, authority, id))
            db.connection.commit()
        except Exception as ex:
            print("Error al actualizar el idIncidente:", ex)
            db.connection.rollback()
        finally:
            if cursor is not None:
                cursor.close()
