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

## API REST — Documentación de Endpoints

La aplicación, aparte de la interfaz gráfica, expone una API REST que permite gestionar **categorías**, **herramientas** y **unidades** de forma programática.
Todas las respuestas se devuelven en formato **JSON**, y los endpoints utilizan los métodos HTTP adecuados (`GET`, `POST`, `PUT`, `DELETE`).

La URL base de la API es:

```
http://localhost:5000/api
```

### **Categorías**

**URL base:** `/api/categories`

| Método | Endpoint               | Descripción                            | Cuerpo esperado                                   |
| ------ | ---------------------- | -------------------------------------- | ------------------------------------------------- |
| GET    | `/api/categories`      | Lista todas las categorías             | —                                                 |
| GET    | `/api/categories/<id>` | Obtiene una categoría por ID           | —                                                 |
| POST   | `/api/categories`      | Crea una nueva categoría               | `{ "name": "Nombre", "description": "Opcional" }` |
| PUT    | `/api/categories/<id>` | Actualiza nombre o descripción         | `{ "name": "...", "description": "..." }`         |
| DELETE | `/api/categories/<id>` | Elimina una categoría sin herramientas | —                                                 |

> Si se intenta eliminar una categoría con herramientas asociadas, la API devolverá un error `400`.

### **Herramientas**

**URL base:** `/api/tools`

| Método | Endpoint          | Descripción                                                              | Cuerpo esperado                                                                                       |
| ------ | ----------------- | ------------------------------------------------------------------------ | ----------------------------------------------------------------------------------------------------- |
| GET    | `/api/tools`      | Lista todas las herramientas, incluyendo stock disponible                | —                                                                                                     |
| GET    | `/api/tools/<id>` | Devuelve detalles de una herramienta (incluye sus unidades)              | —                                                                                                     |
| POST   | `/api/tools`      | Crea una nueva herramienta y sus unidades iniciales automáticamente      | `{ "code": "T001", "name": "Martillo", "description": "Opcional", "category_id": 1, "stock_max": 5 }` |
| PUT    | `/api/tools/<id>` | Actualiza datos básicos de la herramienta                                | `{ "name": "...", "description": "..." }`                                                             |
| DELETE | `/api/tools/<id>` | Elimina una herramienta y sus unidades (solo si todas están disponibles) | —                                                                                                     |

> Al crear una herramienta, se generan automáticamente tantas unidades en estado `"disponible"` como se indique en `stock_max`.
>
> Si hay unidades en uso o no disponibles, la eliminación devolverá un error `400`.

### **Unidades**

**URL base:** `/api/units`

| Método | Endpoint                    | Descripción                                          | Cuerpo esperado                    |
| ------ | --------------------------- | ---------------------------------------------------- | ---------------------------------- |
| GET    | `/api/units/tool/<tool_id>` | Lista todas las unidades asociadas a una herramienta | —                                  |
| GET    | `/api/units/<unit_id>`      | Obtiene información de una unidad específica         | —                                  |
| PUT    | `/api/units/<unit_id>`      | Actualiza el estado de una unidad                    | `{ "status": "en mantenimiento" }` |
| DELETE | `/api/units/<unit_id>`      | Elimina una unidad si está en estado `"disponible"`  | —                                  |

> Estados válidos para las unidades:
> * `disponible`
> * `en uso`
> * `dañada`
> * `en mantenimiento`
> * `perdida`
>
> Si intentas eliminar una unidad en otro estado, la API responderá con un error `400`.
