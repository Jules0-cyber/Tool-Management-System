# Tool Management System (`TMS`)

Este proyecto es una aplicación web desarrollada con **Python Flask**, **SQLite3** y **Bootstrap 5**, que permite gestionar un inventario de herramientas.  
Incluye manejo de categorías, tipos de herramientas, unidades físicas individuales y control de stock mediante creación y asignación de unidades.

## Requisitos

- [Python 3.9+](https://www.python.org/downloads/)
- [pip](https://pip.pypa.io/en/stable/installation/)
- Opcional: entorno virtual (`.venv`)

## Instalación

1. **Clonar el repositorio** o descargar el archivo `.zip` del proyecto y descomprimirlo.

   ```bash
   git clone https://github.com/Jules0-cyber/Tool-Management-System.git
   cd '.\Tool Management System\'
    ```

2. **(Opcional) Crear y activar un entorno virtual**:

   **Windows (PowerShell)**:

   ```bash
   python -m venv .venv
   .venv\Scripts\activate
   ```

   **Linux / macOS**:

   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```

3. **Instalar dependencias**:

   ```bash
   pip install -r requirements.txt
   ```

## Configuración inicial

No se requiere configuración adicional compleja.

La base de datos SQLite3 se generará automáticamente la primera vez que ejecutes la aplicación.

Si deseas reiniciar la base de datos desde cero, simplemente elimina el archivo `tool_management.db` ubicado en la carpeta `instance` del proyecto y vuelve a ejecutar la app.

## Ejecución del proyecto

Para iniciar el servidor, puedes ejecutar directamente el archivo `main.py`:

```bash
py main.py
```

o

```bash
python main.py
```

Esto levantará el servidor en `http://localhost:5000`.
