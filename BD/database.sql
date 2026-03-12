CREATE DATABASE securityapp;
USE SECURITYAPP;

CREATE TABLE Ciudadanos(
	idCiudadano INT NOT NULL PRIMARY KEY,
    nombre VARCHAR(30) NOT NULL,
    apellido VARCHAR(30) NOT NULL,
    telefono BIGINT NOT NULL,
    direccion VARCHAR(100) NOT NULL,
    clave VARCHAR(16) NOT NULL,
    correo VARCHAR(80) NOT NULL
);

CREATE TABLE Autoridades(
	idAutoridad INT NOT NULL PRIMARY KEY,
    nombre VARCHAR(30) NOT NULL, 
    apellido VARCHAR(30) NOT NULL,
    correo VARCHAR(80) NOT NULL,
    telefono BIGINT NOT NULL,
    direccionSede VARCHAR(100) NOT NULL,
    claveLogin VARCHAR(16) NOT NULL
);

CREATE TABLE NivelesDeRiesgo(
	idNivelRiesgo INT NOT NULL AUTO_INCREMENT PRIMARY KEY,
    tipoRiesgo VARCHAR(45) NOT NULL
);


CREATE TABLE subincidentes (
    idSubincidente INT NOT NULL AUTO_INCREMENT PRIMARY KEY,
    subtipoIncidente VARCHAR(45)
);

CREATE TABLE TiposDeIncidentes(
	idTipoIncidente INT NOT NULL AUTO_INCREMENT PRIMARY KEY,
    tipoIncidente VARCHAR(45)
);

CREATE TABLE Incidentes(
    idIncidente BIGINT NOT NULL AUTO_INCREMENT,
    ciudadano INT NOT NULL,
    autoridad INT NULL, -- Permitir valores nulos al principio
    tipoIncidente INT NOT NULL,
    subIncidente INT NOT NULL,
    NivelRiesgo INT NOT NULL,
    descripcionBreve VARCHAR(30) NULL,
    ubicacion VARCHAR(100) NULL,
    cuadranteCercano VARCHAR(100) NULL,
    fechaIncidente DATE NULL,
    horaIncidente TIME NULL,
    fechaRegistro DATE NOT NULL,
    fechaRevision DATE NULL,
    descripcionLarga VARCHAR(300) NOT NULL,
    estado INT NOT NULL,
    imagen BLOB,
    PRIMARY KEY(idIncidente),
    FOREIGN KEY (ciudadano) REFERENCES Ciudadanos(idCiudadano),
    FOREIGN KEY (autoridad) REFERENCES Autoridades(idAutoridad)
);


-- Luego ejecutamos la consulta de inserción
INSERT INTO tiposdeincidentes (tipoIncidente) VALUES
('Robo y hurto'), 
('Violencia y agresión'),
('Accidente de tránsito'),
('Víctimas de extorsión'),
('Alteración al orden público'),
('Homicidios y secuestros'),
('Otro');

INSERT INTO subincidentes (subtipoIncidente) VALUES
('Hurto simple'),
('Robo de vehículos'),
('Robo con arma de fuego'),
('Robo a mano armada'),
('Robo a domicilio'),
('Otro'),
('Agresión física'),
('Amenaza de violencia'),
('Violencia verbal'),
('Violencia psicológica'),
('Violencia intrafamiliar'),
('Violencia sexual'),
('Choque de vehículos'),
('Atropello a peatones'),
('Atropello a ciclistas'),
('Vuelco de vehículo'),
('Extorsión a civil'),
('Extorsión a comercio'),
('Disturbios'),
('Riñas'),
('Bloqueo de calles'),
('Pelea de pandillas'),
('Habitante de calle'),
('Homicidio'),
('Secuestro'),
('Otro');

INSERT INTO nivelesderiesgo (tipoRiesgo) VALUES
('Mínimo'), 
('Bajo'),
('Moderado'),
('Alto'),
('Máximo');


INSERT INTO Ciudadanos (idCiudadano, nombre, apellido, telefono, direccion, clave, correo)
VALUES 
(1, 'Juan', 'Pérez', 123456789, 'Calle Principal 123', 'clave123', 'juan@example.com'),
(2, 'María', 'González', 987654321, 'Avenida Central 456', 'clave456', 'maria@example.com'),
(3, 'Carlos', 'López', 555444333, 'Plaza Mayor 789', 'clave789', 'carlos@example.com'),
(4, 'Laura', 'Martínez', 111222333, 'Calle Secundaria 567', 'clave567', 'laura@example.com'),
(5, 'Pedro', 'Sánchez', 444555666, 'Avenida Principal 890', 'clave890', 'pedro@example.com');

INSERT INTO Autoridades (idAutoridad, nombre, apellido, correo, telefono, direccionSede, claveLogin) VALUES
(6, 'Carlos', 'Sánchez', 'carlos.sanchez@example.com', 6789012345, 'Calle del Sol 303', 'claveCarlos'),
(7, 'Lucía', 'Ramírez', 'lucia.ramirez@example.com', 7890123456, 'Avenida de la Luna 404', 'claveLucia'),
(8, 'Miguel', 'Torres', 'miguel.torres@example.com', 8901234567, 'Paseo del Río 505', 'claveMiguel'),
(9, 'Sofía', 'Mendoza', 'sofia.mendoza@example.com', 9012345678, 'Calle del Bosque 606', 'claveSofia'),
(10, 'Javier', 'Fernández', 'javier.fernandez@example.com', 1230987654, 'Avenida de las Flores 707', 'claveJavier');

INSERT INTO incidentes (ciudadano, tipoIncidente, subIncidente, NivelRiesgo, descripcionBreve, ubicacion, cuadranteCercano, fechaIncidente, horaIncidente, fechaRegistro, descripcionLarga, estado, imagen)
VALUES
(1, 2, 2, 2, "Me atracaron bajando la calle", "Socorro", "Cuadrante 1", '2024-05-10', '08:30:00', '2024-05-10', "Fui abordado por dos individuos armados mientras bajaba la calle principal del Socorro.", 1, NULL),
(2, 1, 1, 3, "Robo de cartera en el centro", "Centro", "Cuadrante 2", '2024-05-11', '12:45:00', '2024-05-11', "Me sustrajeron la cartera mientras caminaba por el centro de la ciudad.", 0, NULL),
(3, 3, 13, 4, "Choque múltiple en la autopista", "Autopista Norte", "Cuadrante 3", '2024-05-12', '15:20:00', '2024-05-12', "Hubo un choque de varios vehículos en la autopista, causando un gran tráfico.", 1, NULL),
(4, 4, 17, 5, "Extorsión telefónica recibida", "Barrio San Pedro", "Cuadrante 4", '2024-05-13', '09:15:00', '2024-05-13', "Recibí una llamada de extorsión exigiendo dinero para no hacerle daño a mi familia.", 0, NULL),
(5, 5, 19, 1, "Disturbios en el parque", "Parque Central", "Cuadrante 5", '2024-05-14', '18:00:00', '2024-05-14', "Un grupo de jóvenes causó disturbios en el parque central, dañando propiedades.", 1, NULL),
(1, 6, 21, 2, "Robo en la tienda del barrio", "Tienda La Esperanza", "Cuadrante 6", '2024-05-15', '20:30:00', '2024-05-15', "Entraron a la tienda del barrio y se llevaron dinero y mercancía.", 0, NULL),
(2, 2, 7, 3, "Agresión en la plaza", "Plaza Bolívar", "Cuadrante 7", '2024-05-16', '17:45:00', '2024-05-16', "Fui agredido físicamente por un desconocido en la plaza Bolívar.", 1, NULL),
(3, 3, 14, 4, "Accidente de moto", "Calle 10", "Cuadrante 8", '2024-05-17', '14:10:00', '2024-05-17', "Un motociclista se accidentó y resultó gravemente herido.", 0, NULL),
(4, 1, 3, 5, "Robo en la casa", "Residencial Las Flores", "Cuadrante 9", '2024-05-18', '02:30:00', '2024-05-18', "Entraron a robar en mi casa mientras dormíamos y se llevaron varios objetos de valor.", 1, NULL),
(5, 4, 18, 1, "Amenaza de extorsión", "Barrio La Paz", "Cuadrante 10", '2024-05-19', '11:00:00', '2024-05-19', "Recibí una amenaza de extorsión a través de una carta anónima.", 0, NULL);

