# Proyecto Final BD2 – Concesionario de autos (Flask + MongoDB)

## Contexto
Proyecto universitario de Bases de Datos II. Parte del tutorial "CRUD con Python, Flask y MongoDB" de Codenautas
(réplica en la rama `rama_mateo`: database.py + product.py + app.py + index.html) y lo amplía a un sistema
de concesionario de autos. Equipo de 3. Daniel escribe la app con Claude Code; Mateo y Fernando suben sus
archivos por la web de GitHub:

- Mateo (base de datos): `seed.py`, `consultas.py`, `docs/modelo_datos.md`, `docs/consultas_mongo.md`
- Fernando (diseño y documentación): `templates/base.html`, `templates/index.html`, `templates/404.html`,
  `static/css/styles.css`, `static/img/default-car.jpg`, `README.md`, `docs/manual_usuario.md`, `docs/guion_video.md`

NO reescribas los archivos de los compañeros. Intégralos tal cual; si algo no encaja (un nombre de variable,
un enlace), haz el cambio mínimo y avísame qué cambiaste para que se lo diga a ellos. Hasta que lleguen,
usa versiones provisionales mínimas de base.html e index.html.

## Requisitos obligatorios del docente
- CRUD de autos, cada acción en su página: `/autos`, `/autos/new`, `/autos/<id>`, `/autos/<id>/edit`,
  `/autos/<id>/delete` (GET muestra confirmación, POST borra).
- Imagen: URL o subida de archivo a `static/uploads/` (secure_filename, solo jpg/jpeg/png/webp).
  Si falta, usar `static/img/default-car.jpg`.
- Filtros combinables en `/autos` (por querystring GET): `categoria`, `q` (texto en marca o modelo,
  sin distinguir mayúsculas), `precio_min`, `precio_max`. El formulario conserva los valores elegidos.
- Flask + pymongo + Jinja2 + Bootstrap 5.3 (CDN). Código organizado en módulos con Blueprints.
- README con instrucciones; video de máximo 3 minutos.

## Requisitos del grupo (R01–R13)
- R01 lista de autos en stock (marca, modelo, año, colores, foto, km, tipo, descripción corta)
- R2 detalle: ficha técnica, cuántas unidades con placa / sin placa, stock disponible
- R3 en el detalle, tabla de unidades con su nivel de equipamiento
- R4 registrar ingreso de autos nuevos o de un lote (N unidades iguales de un modelo existente)
- R5 registrar venta: marca la unidad como vendida (descuenta stock)
- R6 registrar cliente nuevo al vender (o elegir uno existente), con tipo de pago
- R7 búsqueda con filtros
- R8 auto más vendido · R9 datos para decisiones (ventas, reclamos, consultas) · R12 ventas por vendedor
  → página `/dashboard` usando las funciones de `consultas.py`
- R10 mostrar ofertas (precio con descuento en lista, detalle e inicio) · R11 CRUD de ofertas
- R13 seguimiento de ventas a plazos: ver cuotas pagadas/pendientes y botón "registrar pago de cuota"
No hay login: el menú separa secciones (Catálogo, Ventas, Clientes, Ofertas, Dashboard).

## Stack y reglas
- Python 3.13 (Windows, PowerShell), Flask, pymongo, python-dotenv, certifi. Mantener `requirements.txt`.
- `MONGO_URI`, `MONGO_DB` y `SECRET_KEY` en `.env` (en .gitignore). Subir `.env.example` sin valores reales.
  Base de datos: `proyecto_concecionaria` (MongoDB Atlas compartido). Conectar con `tlsCAFile=certifi.where()`.
- La conexión está en `database.py` de Mateo con su función `dbConnection()` (devuelve la db o `None` si falla);
  `app.py` la llama una vez y la guarda en `app.config['DB']`.
- Identificar documentos siempre por `_id` (ObjectId), nunca por nombre. ObjectId inválido → 404.
- Convertir tipos del formulario: precio float; anio, kilometraje, cilindrada, potencia, puertas, pasajeros int.
  Validar campos obligatorios y mostrar errores con flash.
- Templates heredan de `base.html` con `{% block title %}` y `{% block content %}`.
  Mensajes: `flash(msg, categoria)` con categorías de Bootstrap (success, danger, warning, info).
- Enlaces del menú con rutas fijas: `/`, `/autos`, `/autos/new`, `/ventas`, `/ventas/new`, `/clientes`,
  `/ofertas`, `/dashboard`.
- La ruta `/` renderiza `index.html` pasando `autos` (últimos 6) y `ofertas` (activas, cada una con
  `titulo`, `auto_nombre`, `descuento_pct`, `auto_id`).
- Código y comentarios en español, simple y legible: son estudiantes y deben poder explicarlo.
- Correr en el puerto 4000 con debug.

## Estructura
```
app.py              # create_app(), registra blueprints, errorhandler 404 → 404.html
database.py         # de Mateo: dbConnection() lee MONGO_URI y MONGO_DB del .env
models/             # auto.py, cliente.py, venta.py, oferta.py (clase con to_db() como product.py del video)
routes/             # autos.py, ventas.py, clientes.py, ofertas.py, dashboard.py, main.py (Blueprints)
templates/          # base.html, index.html, 404.html, autos/, ventas/, clientes/, ofertas/, dashboard.html
static/             # css/styles.css, img/default-car.jpg, uploads/ (con .gitkeep)
seed.py, consultas.py, docs/, README.md, requirements.txt, .env.example, .gitignore
```

## Contrato de datos (no cambiar nombres sin avisar al grupo)
```js
// autos
{ marca, modelo, anio:int, categoria: "Sedán|SUV|Camioneta|Hatchback|Deportivo", precio:float (USD),
  kilometraje:int, descripcion, imagen: "URL | /static/uploads/x.jpg | ''", colores:[str],
  ficha:{ combustible, transmision, cilindrada:int, potencia:int, puertas:int, pasajeros:int },
  unidades:[{ vin, color, placa: str|null, equipamiento: "Base|Intermedio|Full", vendido: bool }] }
// clientes
{ nombre, ci, telefono, email, direccion, fecha_registro: datetime }
// ventas
{ auto_id:ObjectId, auto_nombre, vin, cliente_id:ObjectId, cliente_nombre,
  vendedor: "Carlos Rojas|Ana Méndez|Luis Vargas", fecha: datetime, precio_final: float,
  tipo_pago: "Contado|Plazos", plazos: { cuotas:int, monto_cuota:float, cuotas_pagadas:int } | null }
// ofertas
{ auto_id:ObjectId, auto_nombre, titulo, descuento_pct:int, fecha_inicio, fecha_fin, activa: bool }
// consultas
{ tipo: "consulta|reclamo", cliente_nombre, auto_id:ObjectId|null, mensaje, fecha, estado: "Abierto|Cerrado" }
```
Stock disponible = unidades con `vendido: false`. Al vender, actualizar la unidad con el operador posicional
(`{"_id": auto_id, "unidades.vin": vin}` + `$set: {"unidades.$.vendido": true}`).

## consultas.py (lo escribe Mateo; cada función recibe `db` y devuelve una lista de dicts)
- `auto_mas_vendido(db)` → [{auto_nombre, total_vendidos}] top 5
- `ventas_por_vendedor(db)` → [{vendedor, cantidad, total_usd}]
- `ventas_por_mes(db)` → [{mes: "2026-11", cantidad, total_usd}]
- `resumen_stock(db)` → [{auto_nombre, categoria, disponibles, con_placa, sin_placa}]
- `resumen_consultas(db)` → [{tipo, estado, cantidad}]
- `ventas_a_plazos_pendientes(db)` → [{_id, cliente_nombre, auto_nombre, cuotas, cuotas_pagadas, saldo_usd}]

## Cómo trabajamos (MUY IMPORTANTE)
El docente revisa el Trello y el historial de commits, así que el avance tiene que ir por fases pequeñas:
1. Trabaja SOLO en la fase que te pida. No adelantes trabajo de fases siguientes.
2. Al terminar una fase: comprueba que la app arranca sin errores y explícame en pocas líneas qué hiciste,
   qué archivos tocaste y cómo lo pruebo en el navegador (qué URL abrir y qué hacer).
3. Espera a que yo lo pruebe y te diga "ok". Recién ahí haz el commit con el mensaje propuesto
   (formato: `VC-15 VC-16: descripción corta en español`) y el push a `rama_daniel`.
4. Después del push dame un texto corto para el Trello: qué tarjetas muevo a terminado y un comentario
   de 1–2 líneas por tarjeta de lo que se hizo.
5. Nunca hagas push a `main`, nunca subas `.env` y no modifiques archivos de Mateo o Fernando.
6. Si una fase es grande, puedes proponer dividirla en 2 commits, cada uno funcionando.

## Plan de fases de Daniel (con tarjetas del Trello)
Cada fase = 1 commit. Las fases 1–3 cubren todo lo obligatorio de la docente (prioridad: presentamos pronto).

| Fase | Qué se hace | Tarjetas |
|---|---|---|
| 1 | Esqueleto y conexión: estructura, venv, requirements, .env, arreglo de database.py, Blueprints vacíos, base.html e index.html provisionales, inicio con estado de conexión | VC-4, VC-13, VC-14 |
| 2 | CRUD completo de autos con imágenes: lista, nuevo, detalle con ficha técnica y stock, editar, eliminar con confirmación | VC-15, VC-16, VC-17, VC-18, VC-22, VC-24, "Página de detalle" |
| 3 | Filtros combinados en /autos: categoría, texto, rango de precio | "Filtros combinados" |
| 4 | Unidades y lotes, clientes, ventas que descuentan stock, ventas a plazos con pago de cuotas (R2–R6, R13) | VC-19, VC-20, VC-23, VC-25, "Ingreso de lotes", "Ventas a plazos" |
| 5 | Ofertas (CRUD y precio con descuento) y dashboard con consultas.py de Mateo, o versión provisional con las mismas firmas (R8–R12) | "Ofertas", "Dashboard" |
| 6 | Integración: juntar lo de Mateo y Fernando, probar todo, corregir errores | VC-30 |
