# 🦅 GRUPO FÉNIX — Sistema de Cotizaciones
## Guía de Instalación y Uso (macOS + Terminal)

---

## 📋 REQUISITOS PREVIOS

### 1. Instalar Homebrew (si no lo tienes)
```bash
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
```

### 2. Instalar MySQL
```bash
brew install mysql
brew services start mysql

# Configurar contraseña root
mysql_secure_installation
```

### 3. Instalar Python 3 (si no lo tienes)
```bash
brew install python3
```

---

## 🗄️ CONFIGURAR BASE DE DATOS

```bash
# Abrir MySQL
mysql -u root -p

# Crear la base de datos
CREATE DATABASE fenix_cotizaciones CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
EXIT;
```

---

## 🚀 INSTALACIÓN DEL PROYECTO

### 1. Ir a la carpeta del proyecto
```bash
cd fenix_app
```

### 2. Crear entorno virtual
```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Instalar dependencias
```bash
pip install -r requirements.txt
```

### 4. Configurar variables de entorno
Edita el archivo `.env` con tus datos:
```bash
nano .env
```

Modifica estas líneas:
```
DB_USER=root
DB_PASSWORD=TU_PASSWORD_MYSQL
DB_NAME=fenix_cotizaciones
SECRET_KEY=alguna_clave_secreta_muy_larga_2024

# Para envío de correos (Gmail):
MAIL_USERNAME=tucorreo@gmail.com
MAIL_PASSWORD=tu_app_password_de_gmail
```

> **Nota Gmail:** Para generar App Password ve a:  
> Google Account → Security → 2-Step Verification → App passwords

### 5. Agregar el logo
Copia tu logo a:
```bash
cp /ruta/a/tu/logo.png app/static/img/logo.png
```

### 6. Iniciar la aplicación
```bash
python run.py
```

### 7. Abrir en el navegador
```
http://localhost:5000
```

---

## 🔐 CREDENCIALES POR DEFECTO

| Campo      | Valor           |
|------------|-----------------|
| **Email**  | admin@fenix.com |
| **Contraseña** | Fenix2024!  |

> ⚠️ **Cambia la contraseña inmediatamente** desde el panel admin.

---

## 📁 ESTRUCTURA DEL PROYECTO

```
fenix_app/
├── run.py                  ← Punto de entrada
├── .env                    ← Variables de entorno (NO subir a git)
├── requirements.txt
├── config/
│   └── config.py          ← Configuración de la app
└── app/
    ├── __init__.py        ← Factory de Flask
    ├── models/            ← Modelos SQLAlchemy
    │   ├── usuario.py
    │   ├── producto.py
    │   ├── cliente.py
    │   ├── cotizacion.py
    │   └── parametro.py
    ├── routes/            ← Blueprints (controladores)
    │   ├── auth.py
    │   ├── dashboard.py
    │   ├── productos.py
    │   ├── cotizaciones.py
    │   ├── admin.py
    │   └── api.py
    ├── services/          ← Lógica de negocio
    │   ├── pdf_service.py
    │   └── email_service.py
    ├── templates/         ← HTML (Jinja2)
    │   ├── base.html
    │   ├── dashboard.html
    │   ├── auth/
    │   ├── productos/
    │   ├── cotizaciones/
    │   └── admin/
    └── static/
        ├── css/main.css
        ├── js/main.js
        └── img/logo.png
```

---

## 📊 IMPORTAR PRODUCTOS DESDE EXCEL

El archivo Excel/CSV debe tener estas columnas:

| nombre | categoria | unidad | precio_base | descripcion |
|--------|-----------|--------|-------------|-------------|
| Cemento Portland 50kg | Materiales | KG | 185.00 | (opcional) |

---

## 🔧 COMANDOS ÚTILES

```bash
# Iniciar servidor
source venv/bin/activate && python run.py

# Ver logs de MySQL
brew services list

# Reiniciar MySQL
brew services restart mysql

# Acceder a la DB manualmente
mysql -u root -p fenix_cotizaciones
```

---

## 📧 PARÁMETROS DEL SISTEMA

Desde el Panel Admin puedes ajustar:
- **IVA**: 0.16 = 16%
- **Indirectos**: 0.10 = 10%
- **Utilidad**: 0.20 = 20%

Los cambios aplican automáticamente a todas las cotizaciones futuras.

---

## 🛡️ SEGURIDAD

- Contraseñas encriptadas con **bcrypt**
- Sesiones seguras con **Flask-Login**
- Confirmación con contraseña para **editar/eliminar** cualquier dato sensible
- Rutas protegidas con decoradores `@login_required`

---

¿Problemas? Revisa que MySQL esté corriendo:
```bash
brew services list | grep mysql
```
