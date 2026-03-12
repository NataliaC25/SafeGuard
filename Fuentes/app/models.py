#models.py
#clases, parte logica de la aplicación

from werkzeug.security import check_password_hash
from flask_login import UserMixin


class User(UserMixin):

    def __init__(self, id, name=None, lastName=None, phoneNumber=None, address=None, password=None, email=None, role=None):
        self.id = id
        self.name = name
        self.lastName = lastName
        self.phoneNumber = phoneNumber
        self.address = address
        self.password = password
        self.email = email
        self.role = role

    @classmethod
    def check_password(self, hashed_password, password):
        return check_password_hash(hashed_password, password)

class Citizen:
    def __init__(self, id, name, last_name, email , phone_number, address, password):
        self.id = id
        self.nombre = name
        self.apellido = last_name
        self.email = email
        self.phone_number = phone_number
        self.address = address
        self.password = password

class Authority:
    def __init__(self, id, name, last_name, email , phone_number, address, password):
        self.id = id
        self.nombre = name
        self.apellido = last_name
        self.email = email
        self.phone_number = phone_number
        self.address = address
        self.password = password