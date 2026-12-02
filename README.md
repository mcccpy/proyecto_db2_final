# AutoCentro

Aplicación web para administrar autos disponibles en stock. Permite buscar, filtrar, crear, editar y eliminar registros, además de publicar ofertas e imágenes.

## Tecnologías

- Python y Flask
- MongoDB con PyMongo
- Jinja2
- Bootstrap 5.3.3 por CDN

## Integrantes

| Integrante | Responsabilidad |
|---|---|
| Fernando González | Diseño y documentación |
| Completar | Completar |
| Completar | Completar |

## Requisitos

- Python 3.10 o posterior
- MongoDB accesible desde la aplicación
- Navegador web con conexión para cargar Bootstrap y las fuentes de Google

## Instalación y ejecución

1. Abre una terminal en la carpeta del proyecto.
2. Crea un entorno virtual: `python -m venv venv`.
3. Actívalo en Windows: `venv\Scripts\activate`.
4. Instala las dependencias: `pip install -r requirements.txt`.
5. Copia `.env.example` a `.env` y configura allí tu conexión de MongoDB y una clave secreta propia. No compartas ese archivo.
6. Inicia la aplicación: `python app.py`.
7. Abre `http://127.0.0.1:4000`.

La app usa la base `dbb_products_app` por defecto. Cambia `DB_NAME` en tu archivo local `.env` si necesitas otro nombre.

## Estructura

```text
app.py
database.py
product.py
requirements.txt
.env.example
.gitignore
README.md
MANUAL_USUARIO.md
GUION_VIDEO.md
templates/
  base.html
  _product_card.html
  index.html
  product_list.html
  product_detail.html
  product_form.html
  product_delete.html
  error.html
static/
  css/style.css
  img/default-car.svg
  uploads/.gitkeep
```

## Rutas

| Método | Ruta | Función |
|---|---|---|
| GET | `/` | Inicio, ofertas y últimos autos |
| GET | `/products` | Lista y filtros |
| GET, POST | `/products/new` | Crear un auto |
| GET | `/products/<id>` | Ver detalle |
| GET, POST | `/products/<id>/edit` | Editar un auto |
| GET, POST | `/products/<id>/delete` | Confirmar y eliminar |

## Funcionalidades

- Filtros combinables por nombre, categoría, precio y ofertas.
- Validación de nombre, categoría, precio, stock y descuento.
- Carga de imágenes o uso de una URL.
- Mensajes de confirmación y errores en español.
- Respuesta 404 para autos inexistentes o identificadores inválidos.

## Capturas

Pendientes de agregar.

## Video

Enlace: pendiente.
