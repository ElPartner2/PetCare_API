# PetCare API

PetCare API es el backend de la aplicación móvil PetCare. Se encarga de administrar las cuentas de usuario, la información de las mascotas, las fotografías y los carnets digitales.

La API permite que cada propietario administre sus mascotas y configure la información que desea compartir mediante el código QR del carnet digital.

También cuenta con funciones para el manejo de registros médicos, como vacunas, consultas, cirugías y desparasitaciones.

## Repositorios

- Backend: https://github.com/ElPartner2/PetCare_API
- Aplicación móvil: https://github.com/Mictte/PetCare

## Tecnologías utilizadas

- Python
- Django 6.0.5
- Django REST Framework
- SimpleJWT
- SQLite
- Pillow
- PostgreSQL (soporte opcional)
- Docker (pendiente de actualización y validación)

## Funcionalidades

- Registro de usuarios.
- Inicio de sesión mediante JWT.
- Registro, consulta, edición y eliminación de mascotas.
- Almacenamiento de fotografías.
- Administración de registros médicos.
- Generación de carnets digitales.
- Configuración de privacidad del carnet.
- Renovación del identificador del código QR.
- Consulta de información mediante el acceso veterinario.

## Modelos principales

### User

Almacena la información de los usuarios, incluyendo nombre de usuario, correo electrónico y teléfono.

El inicio de sesión se realiza mediante el nombre de usuario. Cada cuenta debe tener un correo electrónico único.

### Pet

Almacena la información de las mascotas, como nombre, especie, raza, fecha de nacimiento, estado y propietario.

Cada mascota está relacionada con su propietario. No se permite eliminar mascotas activas o que tengan registros médicos asociados.

### MedicalRecord

Permite registrar vacunas, consultas, cirugías y desparasitaciones.

Los registros médicos se archivan en lugar de eliminarse definitivamente, permitiendo conservar su información en la base de datos.

## Requisitos

Para ejecutar el proyecto de manera local se necesita:

- Ubuntu o WSL.
- Python 3.12 o superior.
- Git.
- pip.
- Visual Studio Code (recomendado).

## Instalación y ejecución

### 1. Descargar el repositorio

Desde la terminal de Ubuntu:

```bash
git clone https://github.com/ElPartner2/PetCare_API.git
cd PetCare_API
```

### 2. Crear el entorno virtual

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Instalar las dependencias

```bash
python -m pip install -r requirements.txt
```

Las dependencias del proyecto se encuentran en el archivo `requirements.txt`.

### 4. Configurar las variables de entorno

Durante el desarrollo se utiliza SQLite, por lo que no es necesario instalar PostgreSQL.

Desde la terminal de Ubuntu, configurar las siguientes variables:

```bash
export DATABASE_ENGINE=django.db.backends.sqlite3
export DATABASE_NAME=db.sqlite3
export DEBUG=1
export DJANGO_SECRET_KEY="TU_CLAVE_LOCAL"
export DJANGO_ALLOWED_HOSTS="localhost,127.0.0.1,IP_WINDOWS"
```

Reemplazar `TU_CLAVE_LOCAL` por una clave privada de desarrollo e `IP_WINDOWS` por la dirección IPv4 de Windows si se necesita acceder desde otro dispositivo.

Estas variables deben configurarse en la misma terminal donde se ejecutará Django. Actualmente, `manage.py` no carga automáticamente un archivo `.env`.

El proyecto también permite utilizar PostgreSQL mediante las siguientes variables:

- `DATABASE_ENGINE`
- `DATABASE_NAME`
- `DATABASE_USERNAME`
- `DATABASE_PASSWORD`
- `DATABASE_HOST`
- `DATABASE_PORT`

### 5. Preparar la base de datos

```bash
python manage.py migrate
```

Este comando crea o actualiza las tablas necesarias para el funcionamiento de la API.

### 6. Iniciar el servidor

```bash
python manage.py runserver 0.0.0.0:8000
```

La API estará disponible localmente en:

http://localhost:8000

Para comprobar que el servidor responde, se puede consultar:

http://localhost:8000/api/pets/

Si la respuesta es `401 Unauthorized`, significa que la API está respondiendo, pero requiere autenticación.

## Endpoints

## Endpoints

### Usuarios y autenticación

- `POST /api/users/register/` - Registrar usuario.
- `POST /api/token/` - Iniciar sesión.
- `POST /api/token/refresh/` - Renovar token.
- `POST /api/token/verify/` - Validar token.

### Mascotas

- `GET /api/pets/` - Listar mascotas.
- `POST /api/pets/` - Registrar mascota.
- `GET /api/pets/{id}/` - Consultar mascota.
- `PUT /api/pets/{id}/` - Actualizar mascota.
- `PATCH /api/pets/{id}/` - Actualizar datos específicos.
- `DELETE /api/pets/{id}/` - Eliminar mascota.

### Carnet digital

- `GET /api/pets/{id}/carnet/` - Consultar carnet.
- `PATCH /api/pets/{id}/carnet/` - Modificar privacidad.
- `POST /api/pets/{id}/renovar-carnet/` - Renovar código QR.
- `GET /api/carnets/{token}/` - Consultar información mediante QR.

### Registros médicos

- `GET /api/medical-records/` - Listar registros médicos.
- `POST /api/medical-records/` - Crear registro médico.
- `GET /api/medical-records/{id}/` - Consultar registro.
- `PUT /api/medical-records/{id}/` - Actualizar registro.
- `PATCH /api/medical-records/{id}/` - Actualizar datos específicos.
- `DELETE /api/medical-records/{id}/` - Archivar registro.

Para consultar los registros de una mascota en particular:

`GET /api/medical-records/?pet={uuid}`

## Autenticación

La API utiliza JWT para controlar el acceso a la información de los usuarios.

Al iniciar sesión se obtiene un token de acceso y un token de renovación. Para realizar peticiones que requieren autenticación, se debe incluir el token de acceso en el encabezado de la petición:

```http
Authorization: Bearer TOKEN_DE_ACCESO
```

El registro de usuarios es público y no inicia sesión automáticamente.

Cada propietario únicamente puede consultar y administrar sus propias mascotas y registros médicos.

El acceso veterinario mediante código QR permite consultar solamente la información autorizada por el propietario, sin posibilidad de modificarla.

## Códigos de respuesta

- `200 OK`: Petición realizada correctamente.
- `201 Created`: Registro creado.
- `204 No Content`: Eliminación o archivado correcto.
- `400 Bad Request`: Datos incorrectos o no válidos.
- `401 Unauthorized`: Autenticación requerida o token inválido.
- `403 Forbidden`: Acceso no permitido.
- `404 Not Found`: Registro no encontrado.
- `409 Conflict`: No se puede eliminar el registro.

## Manejo de fotografías

Las fotografías de las mascotas se almacenan en la carpeta:

```text
media/pets/
```

Sus rutas se guardan en la base de datos. Para el manejo de imágenes se utiliza `ImageField` de Django junto con la biblioteca Pillow.

## Reglas de funcionamiento

- Cada propietario tiene acceso únicamente a sus propias mascotas.
- No se permite eliminar mascotas activas.
- No se permite eliminar mascotas con registros médicos asociados, aunque estos se encuentren archivados.
- Los registros médicos archivados no aparecen en las consultas ni en las respuestas de las mascotas.
- La fecha de refuerzo de una vacuna no puede ser anterior a su fecha de aplicación.
- El acceso veterinario mediante QR es de solo lectura.
- El propietario puede configurar la información que comparte mediante el carnet digital.
- El propietario puede renovar el identificador de su carnet.

## Integración con PetCare Mobile

Esta API funciona como backend de la aplicación móvil PetCare, desarrollada con React Native y Expo.

Para establecer la conexión, se debe crear el archivo `.env.local` en la carpeta principal del proyecto móvil y configurar la dirección del servidor.

```env
EXPO_PUBLIC_API_URL=http://IP_WINDOWS:8001
```

Esta dirección corresponde al entorno de desarrollo con Windows y Ubuntu WSL, utilizando una redirección del puerto 8001 de Windows al puerto 8000 de Django.

Los pasos para configurar la conexión y ejecutar la aplicación móvil se encuentran en su repositorio:

https://github.com/Mictte/PetCare

## Docker

El proyecto contempla el uso de Docker para facilitar la ejecución de la API y su publicación en un servidor.

Actualmente, la API se ejecuta de manera local mediante un entorno virtual de Python y SQLite.

Queda pendiente actualizar la configuración de Docker, generar la imagen con los últimos cambios y comprobar su funcionamiento.

También se deberá verificar que la base de datos y las fotografías se conserven al reiniciar o recrear el contenedor.

## Pruebas

Para ejecutar las pruebas automáticas de la API:

```bash
python manage.py test api
```

También se pueden realizar peticiones mediante Postman para comprobar el funcionamiento de los endpoints.

Las pruebas de integración con la aplicación móvil se realizan desde Expo Go.

## Notas

- No subir archivos `.env`, contraseñas, claves privadas ni tokens a GitHub.
- Mantener la misma clave secreta durante el desarrollo.
- La dirección IP local puede cambiar al reiniciar el equipo o cambiar de red.
- Para conservar la información se debe respaldar el archivo `db.sqlite3`.
- Para conservar las fotografías se debe respaldar la carpeta `media/`.
- La conexión HTTP local y el modo DEBUG se utilizan únicamente durante el desarrollo.
- Para publicar la API en un servidor se requiere configurar HTTPS y almacenamiento persistente.

## Estado del proyecto

PetCare API se encuentra en desarrollo como parte del proyecto final de la materia Desarrollo de Apps Móviles.

Actualmente cuenta con las funciones necesarias para el registro de usuarios, la administración de mascotas, el almacenamiento de fotografías y la consulta de carnets digitales.

### Pendientes

- Actualizar la configuración de Docker.
- Generar y validar la imagen de Docker.
- Verificar la persistencia de la base de datos y las fotografías dentro del entorno de Docker.
- Realizar las pruebas finales de integración.
- Revisar la seguridad de la API.
- Publicar el backend en un servidor.

## Integrantes

- Castro Romero Roberto Daniel
- Mondragon Nieto Yolanda Karina

**Materia:** Desarrollo de Apps Móviles.
