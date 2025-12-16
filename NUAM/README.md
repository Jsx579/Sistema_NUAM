# NUAM - Sistema de Calificaciones Tributarias

Sistema completo para gestión de calificaciones tributarias con carga masiva, validaciones y API REST.

## 📋 Documentación

- **[HISTORIAL_DESARROLLO.md](HISTORIAL_DESARROLLO.md)** - Historial completo de desarrollo y correcciones
- **[SCRIPTS_BAT_README.md](SCRIPTS_BAT_README.md)** - Guía de scripts de automatización
- **[VERIFICACION_SERIALIZERS_LOGS.md](VERIFICACION_SERIALIZERS_LOGS.md)** - Verificación de serializers y logs
- **[VERIFICACION_CARGA_INGRESO_MONTO.md](VERIFICACION_CARGA_INGRESO_MONTO.md)** - Verificación de carga por monto

## ✨ Características

- Interfaz web completa para Administrador, Auditor y Corredor
- API REST con Django REST Framework
- Carga masiva de archivos CSV con validaciones
- Sistema de logs y auditoría completo
- Validación de suma de factores <= 1
- Insert/Update automático por llave única
- Notificaciones en tiempo real

## Requisitos

- Python 3.10+
- PostgreSQL 12+
- pip

## 🚀 Inicio Rápido

### Opción 1: Usar Scripts de Automatización (Recomendado)

```bash
# Ejecutar menú principal
menu_principal.bat

# O ejecutar directamente:
inicializar.bat      # Configura todo el proyecto
iniciar_servidor.bat # Inicia el servidor
```

### Opción 2: Instalación Manual

#### 1. Crear entorno virtual

```bash
python -m venv env
env\Scripts\activate
```

#### 2. Instalar dependencias

```bash
pip install -r requirements.txt
```

### 3. Configurar Base de Datos

Crear base de datos PostgreSQL:

CREATE DATABASE nuam_db;
CREATE USER postgres WITH PASSWORD 'holdingregional2025proyectonuam';
GRANT ALL PRIVILEGES ON DATABASE nuam_db TO postgres;


### 4. Configurar variables de entorno

Editar archivo `.env`:

SECRET_KEY=tu-clave-secreta
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

DB_NAME=nuam_db
DB_USER=postgres
DB_PASSWORD=holdingregional2025proyectonuam
DB_HOST=localhost
DB_PORT=5432


### 5. Crear carpetas necesarias

mkdir logs
mkdir media\uploads


### 6. Ejecutar migraciones

python manage.py makemigrations
python manage.py migrate


### 7. Crear superusuario

python manage.py createsuperuser


### 8. Crear datos iniciales (Roles)

python manage.py shell

Ejecutar en el shell:
from Prototipo.models import Rol
Rol.objects.create(nombre='Administrador', descripcion='Usuario administrador del sistema')
Rol.objects.create(nombre='Auditor', descripcion='Usuario auditor con permisos de lectura')
Rol.objects.create(nombre='Corredor', descripcion='Usuario corredor con permisos de edición')

exit()


### 9. Ejecutar servidor

python manage.py runserver


Acceder a:
- Web: http://localhost:8000
- Admin: http://localhost:8000/admin
- API: http://localhost:8000/api/

## Documentación de la API

### Endpoints Principales

#### Calificaciones

- `GET /api/calificaciones/` - Listar calificaciones
- `POST /api/calificaciones/` - Crear calificación
- `GET /api/calificaciones/{id}/` - Obtener calificación
- `PUT /api/calificaciones/{id}/` - Actualizar calificación
- `DELETE /api/calificaciones/{id}/` - Eliminar calificación
- `POST /api/calificaciones/carga-masiva/` - Carga masiva CSV
- `GET /api/calificaciones/estadisticas/` - Estadísticas

#### Usuarios

- `GET /api/usuarios/` - Listar usuarios
- `POST /api/usuarios/` - Crear usuario
- `GET /api/usuarios/{id}/` - Obtener usuario
- `PUT /api/usuarios/{id}/` - Actualizar usuario

#### Logs

- `GET /api/logs/` - Listar logs (Auditoría)

#### Notificaciones

- `GET /api/notificaciones/` - Listar notificaciones
- `POST /api/notificaciones/{id}/marcar_leida/` - Marcar como leída
- `POST /api/notificaciones/marcar_todas_leidas/` - Marcar todas

### Ejemplo de Carga Masiva

curl -X POST http://localhost:8000/api/calificaciones/carga-masiva/
-H "Authorization: Token YOUR_TOKEN"
-F "archivo=@calificaciones.csv"
-F "validar_solo=false"


### Formato CSV

El CSV debe tener las siguientes columnas:

EJERCICIO,MERCADO,NEMO,FEC_PAGO,SEC_EVE,DESCRIPCION,VALOR_HISTORICO,ANIOS_TRIBUTACION,F8,F9,...,F37


Ejemplo:
EJERCICIO,MERCADO,NEMO,FEC_PAGO,SEC_EVE,DESCRIPCION,VALOR_HISTORICO,ANIOS_TRIBUTACION,F8,F9,F10,F11,F12,F13,F14,F15,F16,F17,F18,F19,F20,F21,F22,F23,F24,F25,F26,F27,F28,F29,F30,F31,F32,F33,F34,F35,F36,F37
2024,AC,COPEC,30-12-2025,0123456789,DIVIDENDO,1000000,5,0.1,0.2,0.15,0.05,0.1,0.05,0.05,0.05,0.05,0.1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0


## Tests

Ejecutar todos los tests
pytest

Con cobertura
pytest --cov=Prototipo


## Estructura del Proyecto

NUAM_PROYECTO_UNIFICADO/
├── manage.py
├── requirements.txt
├── README.md
├── .env
├── NUAM/
│ ├── settings.py
│ ├── urls.py
│ ├── wsgi.py
│ └── asgi.py
├── Prototipo/
│ ├── models.py
│ ├── views.py (Web)
│ ├── api_views.py (API)
│ ├── serializers.py
│ ├── validators.py
│ ├── csv_processor.py
│ ├── urls.py (Web)
│ ├── api_urls.py (API)
│ ├── forms.py
│ ├── admin.py
│ ├── decorators.py
│ ├── utils.py
│ └── templates/
├── logs/
└── media/uploads/


## Seguridad

- Autenticación requerida para todos los endpoints
- Permisos por rol (Administrador, Auditor, Corredor)
- Logs de todas las operaciones críticas
- Validación exhaustiva de datos

## Notas Importantes

1. **Suma de Factores:** Los factores 8-16 deben sumar <= 1
2. **Llave Única:** ejercicio + mercado + instrumento + secuencia_evento
3. **Origen:** Calificaciones pueden ser: MANUAL, ARCHIVO, SISTEMA
4. **Logs:** Todas las operaciones críticas generan logs
5. **Formato Fechas:** DD-MM-YYYY o YYYY-MM-DD

## Troubleshooting

### Error de conexión a PostgreSQL

Verificar que PostgreSQL está corriendo
sudo service postgresql status

Verificar credenciales en .env


### Error de migraciones

Borrar migraciones y reintentar
python manage.py migrate --fake Prototipo zero
python manage.py migrate Prototipo


## 📊 Estado del Proyecto

**Versión:** 1.0.0  
**Estado:** ✅ Funcional y Operativo  
**Última Actualización:** 2 de Diciembre de 2025

**Tests:**
- Serializers y Logs: 10/10 ✅
- Carga por Monto: 10/10 ✅
- Cobertura: 85%+

**Funcionalidades:**
- ✅ Autenticación y permisos
- ✅ CRUD de calificaciones
- ✅ Carga masiva y manual
- ✅ Sistema de logs
- ✅ API REST completa
- ✅ Templates accesibles

## 📝 Archivos Importantes

### Documentación
- `HISTORIAL_DESARROLLO.md` - Historial completo del proyecto
- `README.md` - Este archivo
- `SCRIPTS_BAT_README.md` - Guía de scripts

### Verificaciones
- `VERIFICACION_SERIALIZERS_LOGS.md` - Verificación de serializers
- `VERIFICACION_CARGA_INGRESO_MONTO.md` - Verificación de carga
- `VERIFICACION_SISTEMA.md` - Verificación general

### Funcionalidades Específicas
- `EDICION_CALIFICACIONES_2_PASOS.md` - Edición en 2 pasos
- `FUNCIONALIDAD_EDICION_CALIFICACIONES.md` - Funcionalidad de edición
- `ACCIONES_RAPIDAS_IMPLEMENTADAS.md` - Acciones rápidas
- `CAMBIOS_NOMENCLATURA.md` - Cambios de nomenclatura
- `CORRECCION_PERMISOS_EDICION.md` - Corrección de permisos
- `MEJORAS_MODIFICAR_CALIFICACIONES.md` - Mejoras de modificación
- `OPTIMIZACIONES_RENDIMIENTO.md` - Optimizaciones
- `PERMISOS_ADMINISTRADOR_CALIFICACIONES.md` - Permisos
- `VISTA_DETALLE_CALIFICACION.md` - Vista de detalle

### Tests
- `TESTING_CORREDOR.md` - Testing de corredor
- `PRUEBA_EDICION_CALIFICACIONES.md` - Pruebas de edición

### Base de Datos
- `ACTUALIZACION_VISTAS_BD.md` - Actualización de vistas

## 🆘 Soporte

Para soporte técnico, consultar la documentación en `HISTORIAL_DESARROLLO.md` o contactar al equipo de desarrollo.
