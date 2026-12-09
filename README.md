# AutoCentro – Concesionario de autos

Proyecto final de **Bases de Datos II (NoSQL)**. Aplicación web para administrar un concesionario de autos:
catálogo con CRUD completo, imágenes, filtros combinados, ingreso de lotes, clientes, ventas (al contado y a
plazos), ofertas y un dashboard con datos para tomar decisiones.

Parte del tutorial *CRUD con Python, Flask y MongoDB* de Codenautas (réplica en la rama `rama_mateo`) y lo amplía
con una estructura en módulos (Blueprints) y un modelo de datos documental.

## Integrantes

| Integrante | Responsabilidad |
|---|---|
| Daniel | Aplicación web (Flask, rutas, plantillas y lógica) |
| Mateo | Base de datos (modelo de datos, `seed.py`, `consultas.py`) |
| Fernando | Diseño y documentación (plantillas base, estilos, manual y guion del video) |

## Tecnologías

- Python 3 y Flask (Blueprints)
- MongoDB Atlas con PyMongo
- Jinja2
- Bootstrap 5.3.3 por CDN y fuentes Barlow de Google Fonts

## Requisitos

- Python 3.10 o posterior (probado con 3.13 en Windows)
- Acceso al cluster de MongoDB Atlas: tu IP debe estar autorizada en *Atlas → Network Access*
- Navegador con conexión a internet (Bootstrap y las fuentes se cargan por CDN)

## Instalación y ejecución

1. Abre una terminal (PowerShell) en la carpeta del proyecto.
2. Crea el entorno virtual: `python -m venv venv`
3. Actívalo: `.\venv\Scripts\Activate.ps1`
   (si PowerShell lo bloquea: `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`)
4. Instala las dependencias: `pip install -r requirements.txt`
5. Copia `.env.example` a `.env` y completa los valores. No subas `.env` al repositorio.

   ```
   MONGO_URI=mongodb+srv://usuario:password@cluster0.xxxxx.mongodb.net/
   MONGO_DB=proyecto_concecionaria
   SECRET_KEY=una-clave-propia
   ```
6. Inicia la aplicación: `python app.py`
7. Abre http://localhost:4000

La página de inicio muestra **"Conectado a MongoDB Atlas"** si la conexión funciona. Si no, la app arranca igual
y muestra **"Sin conexión a la base de datos"**.

## Cargar datos de prueba (seed.py)

`seed.py` (de Mateo) **borra** las colecciones `usuarios`, `modelos_autos`, `ventas`, `consultas` y `reportes` de la base
`proyecto_concecionaria` y las vuelve a llenar con datos de demostración: 14 usuarios, 10 modelos con sus
unidades y ofertas, 15 ventas, 8 consultas y 3 snapshots agregados de reportes. Para que tome la `MONGO_URI` del `.env`, ejecútalo así (con el venv activo):

```powershell
python seed.py
```

## Modelo de datos

Base `proyecto_concecionaria`. Se combinan dos patrones:

- **Embebido:** cada documento de `modelos_autos` contiene sus `unidades` (cada auto físico con VIN, color, placa,
  equipamiento y estado) y sus `descuentos` (las ofertas).
- **Referencia extendida:** cada venta guarda el `_id` del cliente, del vendedor y de la unidad, y además una copia
  de sus datos (nombre, VIN, precio, descuento aplicado). Así la factura no cambia si después cambian los datos.

| Colección | Contenido |
|---|---|
| `modelos_autos` | Modelos de autos con ficha técnica, imágenes, unidades y descuentos embebidos |
| `usuarios` | Clientes (rol `comprador`) y vendedores (rol `vendedor`). No hay login |
| `ventas` | Ventas con referencia extendida y datos de pago (y plan de cuotas si es a plazos) |
| `consultas` | Consultas y reclamos de clientes (se usan en el dashboard) |
| `reportes` | Snapshots pre-agregados de KPIs y gráficos, con posiciones comparadas contra el snapshot anterior |

Al registrar una venta se usa una **transacción**: se inserta el cliente nuevo (si corresponde), se marca la unidad
como vendida con el operador posicional `$` y se inserta la venta. O se guarda todo o no se guarda nada.

## Estructura

```text
app.py                 # create_app(): registra los Blueprints y las páginas de error
database.py            # dbConnection(): conexión a MongoDB Atlas
consultas.py           # agregaciones para el dashboard (Mateo)
seed.py                # datos de demostración (Mateo)
models/
  auto.py              # Auto: validación, stock, imagen y descuento vigente
  usuario.py           # Usuario: clientes y vendedores
  venta.py             # Venta: documento con referencia extendida
  oferta.py            # Oferta: elemento del array descuentos
routes/
  __init__.py          # ayudas comunes (conexión, buscar por _id)
  main.py              # /
  autos.py             # /autos (CRUD, filtros, lotes)
  clientes.py          # /clientes
  ventas.py            # /ventas (ventas y pago de cuotas)
  ofertas.py           # /ofertas
  dashboard.py         # /dashboard
  reportes.py          # /reportes y acciones para actualizar/guardar snapshots
templates/
  base.html, index.html, error.html, dashboard.html, reportes.html
  autos/  clientes/  ventas/  ofertas/
static/
  css/style.css
  img/default-car.svg
  uploads/.gitkeep     # imágenes subidas
docs/
  manual_usuario.md
  guion_video.md
requirements.txt, .env.example, .gitignore
```

## Rutas principales

| Método | Ruta | Función |
|---|---|---|
| GET | `/` | Inicio: ofertas vigentes y últimos autos |
| GET | `/autos` | Catálogo con filtros `categoria`, `q`, `precio_min`, `precio_max` (combinables) |
| GET, POST | `/autos/new` | Registrar un auto (imagen por URL o archivo) |
| GET | `/autos/<id>` | Detalle: ficha técnica, stock con/sin placa, tabla de unidades |
| GET, POST | `/autos/<id>/edit` | Editar todos los campos |
| GET, POST | `/autos/<id>/delete` | Confirmar (GET) y eliminar (POST) |
| GET, POST | `/autos/<id>/lote` | Ingreso de un lote de unidades |
| GET | `/clientes` · GET, POST `/clientes/new` · GET `/clientes/<id>` | Clientes y vendedores |
| GET | `/ventas` | Lista de ventas (filtro de ventas a plazos pendientes) |
| GET, POST | `/ventas/new` | Registrar venta (descuenta stock y aplica la oferta vigente) |
| GET | `/ventas/<id>` | Detalle de la venta y plan de cuotas |
| POST | `/ventas/<id>/pagar-cuota` | Registrar el pago de una cuota |
| GET | `/ofertas` · GET, POST `/ofertas/new` | Lista y creación de ofertas |
| GET, POST | `/ofertas/<modelo_id>/<codigo>/edit` · `/delete` | Editar y eliminar ofertas |
| GET | `/dashboard` | Más vendidos, ventas por vendedor y por mes, stock, consultas y plazos |
| GET | `/reportes` | KPIs y gráficos actuales comparados con el último snapshot guardado |
| POST | `/reportes/actualizar` | Recalcular y mostrar los datos actuales sin guardar un snapshot |
| POST | `/reportes/guardar` | Guardar un snapshot de KPIs y gráficos en `reportes` |

## Funcionalidades

- CRUD completo de autos, cada acción en su propia página, con confirmación antes de eliminar.
- Imagen por URL o archivo (jpg, jpeg, png, webp; máximo 5 MB). Si no hay imagen se muestra una por defecto.
- Filtros combinables por categoría, texto (marca o modelo, sin distinguir mayúsculas) y rango de precio.
- Ingreso de lotes de N unidades iguales y tabla de unidades con equipamiento y placa.
- Ventas al contado o a plazos, con cliente existente o nuevo; seguimiento y pago de cuotas.
- Ofertas por porcentaje o monto fijo con fechas de vigencia; precio con descuento en catálogo, detalle e inicio.
- Dashboard con las agregaciones de `consultas.py`.
- Reportes de ventas por categoría, ranking completo de modelos y comparativas con snapshots guardados.
- Validaciones con mensajes en español y página 404 para rutas o identificadores inválidos.

## Documentación

- [Manual de usuario](docs/manual_usuario.md)
- [Guion del video](docs/guion_video.md)

## Enlaces

- Requerimientos: https://docs.google.com/document/d/1hUNNyi5lOuBbCSaRmX4N72xKKVGY3BAF3rYxZyQyr38/edit?usp=sharing
- Trello: https://trello.com/invite/b/6b003e8048153e8141370b70/ATTI5b45ba53d81a337e1d058cddee9917beA9973BFE/proyectodb
- Video: pendiente.
