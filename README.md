# Encuentro 7 · API de reservas de espacios

Practica contratos REST, fechas, CRUD HTTP y validación con FastAPI, Pydantic y MongoDB. Después adapta una operación a tu proyecto personal.

## 1. Abre el proyecto

Descomprime el ZIP. En VS Code usa **Archivo → Abrir carpeta**; en PyCharm, **Open**. Selecciona la carpeta que contiene `requirements.txt` y `app/`, no el ZIP ni solo `app/`.

## 2. Prepara Python

Python 3.10 o posterior. En la terminal integrada, desde la raíz:

Windows PowerShell:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Si PowerShell bloquea la activación, puedes permitir scripts locales para tu usuario y volver a activar:

```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

macOS / Ubuntu / Debian:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

En VS Code: **Python: Select Interpreter** → el Python de `.venv`. En PyCharm: **Settings → Project → Python Interpreter** → selecciona el entorno existente `.venv`. No copies un entorno virtual de otra máquina.

## 3. Conserva tu archivo de Atlas

Coloca tu `.env` junto a `requirements.txt`. Si ya tienes el archivo del encuentro anterior, conserva sus nombres: `MONGODB_USERNAME`, `MONGODB_PASSWORD` y `MONGODB_URI`. La aplicación usa **MONGODB_URI** completa para conectarse; no sustituye automáticamente marcadores de usuario o contraseña dentro de ella.

Si necesitas comenzar un archivo nuevo, copia `.env.example` como `.env` y completa su URI localmente. No reemplaces un `.env` que ya esté configurado. No incluyas el archivo en entregas ni capturas.

Este proyecto usa por defecto la base `estudia_e7` y la colección `reservas_e7`. Si tu archivo anterior contiene las opciones adicionales `MONGODB_DB` o `MONGODB_COLLECTION`, ajústalas a esos valores para mantener separado este ejemplo. No son necesarias cuando no están definidas.

## 4. Inicia y prueba

```bash
python -m uvicorn app.main:app --reload
```

Espera `Application startup complete`. Abre `http://127.0.0.1:8000/docs` en el mismo equipo. Expande **GET /espacios → Try it out → Execute**: debes obtener 200 y las salas `sala-a` y `sala-b`.

Sigue **TALLER.md**. Los cuerpos están en `ejemplos/`; copia el contenido JSON. **Ctrl+C** detiene el servidor. Mantén esa terminal abierta mientras haces peticiones.

## 5. Si el inicio informa un problema

Revisa sin compartir la URI:

- `.env` debe estar en la raíz del proyecto; la variable se llama `MONGODB_URI`.
- La URI debe estar completa y no contener marcadores como `<password>` pendientes. Los caracteres especiales en credenciales deben estar codificados en la URI.
- En Atlas, revisa el **usuario de base de datos**, su contraseña y permisos sobre la base de práctica. No es la contraseña para entrar al sitio web de Atlas.
- En **Network Access**, autoriza tu IP actual. Cambiar de red puede cambiarla. Comprueba que el clúster esté disponible.
- Si falla la resolución DNS o la conexión, revisa red/VPN. Reinicia el servidor después de cambiar la configuración.
- Si el puerto 8000 está ocupado, detén el servidor anterior o ejecuta `python -m uvicorn app.main:app --reload --port 8001` y abre `/docs` en ese puerto.

## 6. Archivos para seguir el recorrido

| Archivo | Responsabilidad |
| --- | --- |
| app/main.py | Recibir HTTP y producir respuestas/códigos |
| app/schemas.py | Validar campos, offset y orden de fechas |
| app/service.py | Comprobar reglas y coordinar operaciones |
| app/repository.py | Consultar y escribir documentos MongoDB |
| app/config.py | Leer configuración y catálogo de salas |
| TALLER.md | Seis retos con pasos y resultados |
| ACTIVIDAD.md | Registro de evidencias y contrato del proyecto personal |

## 7. Pruebas locales

```bash
python -m pip install -r requirements-dev.txt
python -m pytest -q
```

Las pruebas usan TestClient y MongoDB simulado en memoria. No se conectan a Atlas ni demuestran persistencia real. La conexión real se comprueba con POST y una nueva petición GET desde la API iniciada con tu `.env`.

## Alcance del ejemplo

Los intervalos son semiabiertos `[inicio, fin)`: una reserva puede comenzar cuando termina otra. La consulta de disponibilidad y la escritura son pasos separados; no impiden carreras entre solicitudes simultáneas. La muestra no incluye autenticación ni despliegue. Esos temas continúan en el encuentro 8.
