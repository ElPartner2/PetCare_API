# PetCare API

PetCare API es el backend de la aplicación móvil PetCare. Se encarga de administrar las cuentas de usuario, la información de las mascotas, las fotografías y los carnets digitales.

La API permite que cada propietario administre sus mascotas y configure la información que desea compartir mediante el código QR del carnet digital.

También cuenta con funciones para el manejo de registros médicos, como vacunas, consultas, cirugías y desparasitaciones.

## Repositorios

- Backend: https://github.com/ElPartner2/PetCare_API
- Aplicación móvil: https://github.com/Mictte/PetCare

## Tecnologías utilizadas

- Python 3.13
- Django 6.0.5
- Django REST Framework
- SimpleJWT
- SQLite
- Pillow
- Docker y Docker Compose
- Gunicorn
- NGINX

## Funcionalidades

- Registro de usuarios.
- Inicio de sesión mediante JWT.
- Registro, consulta, edición y eliminación de mascotas.
- Almacenamiento de fotografías.
- Administración de registros médicos desde la API.
- Generación de identificadores para carnets digitales.
- Configuración de privacidad del carnet.
- Renovación del identificador del código QR.
- Consulta de información mediante el acceso veterinario.

## Modelos principales

### User

Almacena la información de los usuarios, incluyendo nombre de usuario, correo electrónico y teléfono.

El inicio de sesión se realiza mediante el nombre de usuario. Cada cuenta debe tener un correo electrónico único.

### Pet

Almacena la información de las mascotas, como nombre, especie, raza, fecha de nacimiento, peso, color, fotografía, estado y propietario.

Cada mascota está relacionada con su propietario. No se permite eliminar mascotas activas o que tengan registros médicos asociados.

### PetCardAccess

Almacena el identificador único utilizado para generar el código QR de cada mascota.

También permite controlar si el propietario desea compartir su nombre y teléfono.

El identificador puede renovarse para que un código QR anterior deje de funcionar.

### MedicalRecord

Permite registrar vacunas, consultas, cirugías y desparasitaciones.

La fecha de aplicación puede registrarse y modificarse,
permitiendo guardar vacunas aplicadas anteriormente.

Si no se proporciona una fecha de aplicación, se utiliza
automáticamente la fecha actual.

Los registros médicos se archivan en lugar de eliminarse
definitivamente, permitiendo conservar su información
en la base de datos.

La aplicación móvil utiliza este modelo para el historial
de vacunas de cada mascota.

## Requisitos

Para ejecutar el proyecto con Docker se necesita:

- Ubuntu o WSL.
- Docker.
- Docker Compose.
- Git.
- Visual Studio Code (recomendado).

También es posible ejecutar Django directamente desde un entorno virtual de Python, sin utilizar Docker.

## Instalación y ejecución con Docker

### 1. Descargar el repositorio

Desde la terminal de Ubuntu:

```bash
git clone https://github.com/ElPartner2/PetCare_API.git
cd PetCare_API
```

### 2. Configurar las variables de entorno

El proyecto utiliza un archivo `.env` para configurar Django y Docker Compose.

Este archivo no está incluido en el repositorio porque contiene información privada. Su configuración se proporciona de manera separada.

Las principales variables utilizadas son:

- `API_PORT`: Puerto por el que se accede a la API.
- `DEBUG`: Activa o desactiva el modo de desarrollo de Django.
- `DJANGO_SECRET_KEY`: Clave privada utilizada por Django.
- `DJANGO_ALLOWED_HOSTS`: Direcciones permitidas para acceder al servidor.
- `CORS_ALLOWED_ORIGINS`: Orígenes permitidos para las peticiones desde navegadores.

La configuración actual de Docker utiliza SQLite automáticamente, por lo que no es necesario instalar PostgreSQL.

Antes de iniciar los contenedores, el archivo `.env` debe estar ubicado en la carpeta principal de PetCare_API, junto a `docker-compose.yml`.

### 3. Construir e iniciar los contenedores

Desde la carpeta PetCare_API:

```bash
docker compose up -d --build
```

Este comando construye la imagen de Django e inicia los servicios configurados.

Durante el arranque se ejecutan las migraciones de la base de datos y se preparan los archivos estáticos.

La configuración incluye dos contenedores:

- `petcare-django`: Ejecuta Django REST Framework mediante Gunicorn.
- `petcare-nginx`: Recibe las peticiones y permite consultar los archivos estáticos y las fotografías.

### 4. Comprobar los contenedores

```bash
docker compose ps
```

El contenedor `petcare-django` debe aparecer como `healthy` y `petcare-nginx` debe estar ejecutándose.

Para consultar los registros:

```bash
docker compose logs --tail=80 django-web
docker compose logs --tail=80 nginx
```

### 5. Comprobar las migraciones

```bash
docker compose exec django-web python manage.py showmigrations api
```

Las migraciones aplicadas aparecen marcadas con `[X]`.

Para comprobar que Django no presenta errores de configuración:

```bash
docker compose exec django-web python manage.py check
```

### 6. Acceder a la API

De manera predeterminada, la API está disponible en:

http://localhost:8000

Para comprobar que el servidor responde, se puede consultar:

http://localhost:8000/api/pets/

Si aparece una respuesta `401 Unauthorized`, significa que la API está funcionando, pero requiere autenticación.

### 7. Detener y reiniciar los contenedores

Para detener los servicios:

```bash
docker compose down
```

Para iniciarlos nuevamente:

```bash
docker compose up -d
```

No es necesario reconstruir la imagen cada vez que se inicia el proyecto.

No se debe utilizar `docker compose down -v` sin realizar un respaldo, porque ese comando elimina los volúmenes utilizados para almacenar los datos.

## Actualización de la API

Si el repositorio ya se encuentra instalado en el servidor,
se puede actualizar mediante los siguientes comandos:

```bash
git pull origin main
docker compose up -d --build
docker compose ps
```

Los datos existentes se conservan mientras se mantengan
los volúmenes de Docker.

Se recomienda realizar un respaldo de la base de datos
y las fotografías antes de actualizar el servidor.

## Ejecución sin Docker

También se puede ejecutar la API directamente desde Ubuntu.

### 1. Crear el entorno virtual

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 2. Instalar las dependencias

```bash
python -m pip install -r requirements.txt
```

### 3. Configurar Django

Para utilizar SQLite de manera local:

```bash
export DATABASE_ENGINE=django.db.backends.sqlite3
export DATABASE_NAME=db.sqlite3
export DEBUG=1
export DJANGO_SECRET_KEY="TU_CLAVE_LOCAL"
export DJANGO_ALLOWED_HOSTS="localhost,127.0.0.1,IP_WINDOWS"
```

Reemplazar `TU_CLAVE_LOCAL` por una clave privada de desarrollo e `IP_WINDOWS` por la dirección IPv4 de Windows cuando se necesite acceder desde otro dispositivo.

Estas variables deben configurarse en la misma terminal donde se ejecutará Django. El comando `manage.py` no carga automáticamente el archivo `.env`.

### 4. Preparar la base de datos

```bash
python manage.py migrate
```

### 5. Iniciar el servidor

```bash
python manage.py runserver 0.0.0.0:8000
```

No se debe iniciar este servidor en el puerto 8000 si Docker ya está utilizando ese mismo puerto.

Para trabajar sin Docker es recomendable detener primero los contenedores.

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
- `PATCH /api/pets/{id}/` - Actualizar datos específicos o fotografía.
- `DELETE /api/pets/{id}/` - Eliminar mascota cuando esté permitido.

### Carnet digital

- `GET /api/pets/{id}/carnet/` - Consultar el identificador del carnet.
- `PATCH /api/pets/{id}/carnet/` - Modificar la privacidad del contacto.
- `POST /api/pets/{id}/renovar-carnet/` - Renovar código QR.
- `GET /api/carnets/{token}/` - Consultar información mediante un QR válido.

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

Al iniciar sesión se obtiene un token de acceso y un token de renovación.

Para realizar peticiones que requieren autenticación, se debe incluir el token de acceso en el encabezado:

```http
Authorization: Bearer TOKEN_DE_ACCESO
```

El registro de usuarios es público y no inicia sesión automáticamente.

Cada propietario únicamente puede consultar y administrar sus propias mascotas y registros médicos.

El acceso veterinario mediante código QR permite consultar información de la mascota sin modificarla.

Este acceso funciona mediante el identificador del carnet y no representa una autenticación profesional del veterinario.

## Códigos de respuesta

- `200 OK`: Petición realizada correctamente.
- `201 Created`: Registro creado.
- `204 No Content`: Eliminación o archivado correcto.
- `400 Bad Request`: Datos incorrectos o no válidos.
- `401 Unauthorized`: Autenticación requerida o token inválido.
- `403 Forbidden`: Acceso no permitido.
- `404 Not Found`: Registro no encontrado o carnet inválido.
- `409 Conflict`: No se puede eliminar el registro.
- `429 Too Many Requests`: Se superó el límite de consultas permitido.

## Manejo de fotografías

Las fotografías de las mascotas se almacenan en la carpeta:

```text
media/pets/
```

Sus rutas se guardan en SQLite.

Para el manejo de imágenes se utiliza `ImageField` de Django junto con la biblioteca Pillow.

Las fotografías se reciben desde la aplicación móvil mediante peticiones `PATCH` con `FormData`.

En Docker, NGINX se encarga de servir los archivos multimedia y los archivos estáticos de Django.

## Reglas de funcionamiento

- Cada propietario tiene acceso únicamente a sus propias mascotas.
- No se permite eliminar mascotas activas.
- No se permite eliminar mascotas con registros médicos asociados, aunque se encuentren archivados.
- Los registros médicos archivados no aparecen en las consultas.
- La fecha de refuerzo de una vacuna no puede ser anterior a su fecha de aplicación.
- Cada mascota tiene un identificador único para su carnet digital.
- El acceso mediante QR es de solo lectura.
- El propietario puede autorizar o desactivar la visualización de su nombre y teléfono.
- El propietario puede renovar el identificador del carnet para invalidar el QR anterior.
- La fecha de aplicación puede registrarse y modificarse.
- No se permiten fechas de aplicación futuras.

## Integración con PetCare Mobile

Esta API funciona como backend de la aplicación móvil PetCare, desarrollada con React Native y Expo.

Durante el desarrollo, la API se ejecuta desde Ubuntu WSL y la aplicación móvil desde Windows mediante Expo Go.

Para establecer la conexión, se debe crear el archivo `.env.local` en la carpeta principal del proyecto móvil:

```env
EXPO_PUBLIC_API_URL=http://IP_WINDOWS:8001
```

La dirección corresponde a la IP de Windows y al puerto utilizado para acceder al servidor de Ubuntu.

Cuando Django se ejecuta en Docker, NGINX recibe las peticiones en el puerto 8000 de Ubuntu.

En el entorno utilizado para el desarrollo, Windows redirige su puerto 8001 hacia el puerto 8000 de Ubuntu WSL.

La dirección IP puede cambiar dependiendo de la red utilizada.

Las instrucciones para configurar la conexión y ejecutar la aplicación móvil se encuentran en:

https://github.com/Mictte/PetCare

## Pruebas

Para ejecutar las pruebas automáticas de Django dentro de Docker:

```bash
docker compose exec django-web python manage.py test -v 2
```

En la última comprobación se ejecutaron 30 pruebas
automáticas y todas finalizaron correctamente.

Las pruebas incluyen:

- Registro de usuarios.
- Autenticación JWT.
- Gestión de mascotas.
- Restricciones de acceso y eliminación.
- Carnet digital y privacidad.
- Renovación del código QR.
- Gestión y archivado de registros médicos.
- Registro y modificación de fechas de aplicación.
- Validación de fechas de vacunación.

También se realizaron pruebas mediante Postman para
comprobar el funcionamiento de los endpoints.

Los últimos cambios se comprobaron en la API local,
validando el registro de vacunas con fechas anteriores,
la modificación de la fecha de aplicación y el rechazo
de fechas futuras.

Las pruebas de integración de las pantallas, cámara
y códigos QR se realizan desde Expo Go.

## Notas

- No subir archivos `.env`, contraseñas ni claves privadas a GitHub.
- El archivo `.env` se proporciona de manera privada a quien configure el servidor.
- No compartir tokens JWT ni identificadores QR de mascotas reales.
- Conservar respaldos de SQLite y las fotografías.
- No eliminar los volúmenes de Docker sin realizar un respaldo.
- La dirección IP local puede cambiar al reiniciar Windows o cambiar de red.
- El uso de HTTP sin cifrado se limita al entorno de desarrollo.
- Para publicar la API se requiere configurar HTTPS y proteger adecuadamente el acceso a las fotografías.

## Estado del proyecto

PetCare API cuenta con las funciones necesarias para
el registro de usuarios, la administración de mascotas,
las fotografías, los carnets digitales y el historial
de vacunas.

Se implementó la consulta veterinaria mediante código QR
y la configuración de privacidad del carnet.

La API permite registrar y modificar las fechas de
aplicación de las vacunas, incluyendo fechas anteriores.

El proyecto se ejecutó correctamente utilizando Docker,
Gunicorn, NGINX y SQLite.

Se comprobó el funcionamiento de los contenedores,
las migraciones y las 30 pruebas automatizadas de Django,
además de las pruebas de endpoints mediante Postman.

La API se encuentra publicada en:

https://petcare.vkinf-software.com

### Pendientes

- Actualizar el despliegue con los últimos cambios.
- Completar las pruebas de integración del historial
  de vacunas en la aplicación móvil.
- Revisar la protección de los archivos multimedia.

## Integrantes

- Castro Romero Roberto Daniel
- Mondragon Nieto Yolanda Karina

**Materia:** Desarrollo de Apps Móviles.
