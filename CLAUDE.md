# Proyecto Final BD2 – Concesionario de autos (Flask + MongoDB)

## Contexto
Proyecto universitario de Bases de Datos II. Parte del tutorial "CRUD con Python, Flask y MongoDB" de Codenautas
(réplica en la rama `rama_mateo`: database.py + product.py + app.py + index.html) y lo amplía a un sistema
de concesionario de autos. Equipo de 3. Daniel escribe la app con Claude Code; Mateo y Fernando suben sus
archivos por la web de GitHub:

- Mateo (base de datos): `seed.py`, `consultas.py`, `docs/modelo_datos.md`, `docs/consultas_mongo.md`
- Fernando (diseño y documentación): `templates/base.html`, `templates/index.html`, `templates/error.html`,
  `static/css/style.css`, `static/img/default-car.svg`, `README.md`, `docs/manual_usuario.md`, `docs/guion_video.md`

NO reescribas los archivos de los compañeros. Intégralos tal cual; si algo no encaja (un nombre de variable,
un enlace), haz el cambio mínimo y avísame qué cambiaste para que se lo diga a ellos. Hasta que lleguen,
usa versiones provisionales mínimas de base.html e index.html.

## Requisitos obligatorios del docente
- CRUD de autos, cada acción en su página: `/autos`, `/autos/new`, `/autos/<id>`, `/autos/<id>/edit`,
  `/autos/<id>/delete` (GET muestra confirmación, POST borra).
- Imagen: URL o subida de archivo a `static/uploads/` (secure_filename, solo jpg/jpeg/png/webp).
  Si falta, usar `static/img/default-car.svg`.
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
  (las ofertas son el array `descuentos` embebido en cada modelo, no una colección aparte)
- R13 seguimiento de ventas a plazos: ver cuotas pagadas/pendientes y botón "registrar pago de cuota"
No hay login ni contraseñas: clientes y vendedores son `usuarios` con rol. El menú separa secciones (Catálogo, Ventas, Clientes, Ofertas, Dashboard).

## Stack y reglas
- Python 3.13 (Windows, PowerShell), Flask, pymongo, python-dotenv, certifi. Mantener `requirements.txt`.
- `MONGO_URI`, `MONGO_DB` y `SECRET_KEY` en `.env` (en .gitignore). Subir `.env.example` sin valores reales.
  Base de datos: `proyecto_concecionaria` (MongoDB Atlas compartido). Conectar con `tlsCAFile=certifi.where()`.
- La conexión está en `database.py` de Mateo con su función `dbConnection()` (devuelve la db o `None` si falla);
  `app.py` la llama una vez y la guarda en `app.config['DB']`.
- Identificar documentos siempre por `_id` (ObjectId), nunca por nombre. ObjectId inválido → 404.
- Convertir tipos del formulario: precio_base y valor de descuento float; anio, kilometraje, cilindrada, potencia,
  puertas, capacidad_pasajeros, cuotas int.
  Validar campos obligatorios y mostrar errores con flash.
- Templates heredan de `base.html` con `{% block title %}` y `{% block content %}`.
  Mensajes: `flash(msg, categoria)` con categorías de Bootstrap (success, danger, warning, info).
- Enlaces del menú con rutas fijas: `/`, `/autos`, `/autos/new`, `/ventas`, `/ventas/new`, `/clientes`,
  `/ofertas`, `/dashboard`.
- La ruta `/` renderiza `index.html` pasando `autos` (últimos 6 modelos) y `ofertas` (descuentos activos aplanados,
  cada uno con `titulo` = descripcion, `auto_nombre` = "marca modelo anio", `descuento_pct` = valor, `auto_id` = _id del modelo;
  se mantienen esos nombres para que el index.html de Fernando no cambie).
- Código y comentarios en español, simple y legible: son estudiantes y deben poder explicarlo.
- Correr en el puerto 4000 con debug.

## Estructura
```
app.py              # create_app(), registra blueprints, errorhandler 404/413 → error.html (recibe `code`)
database.py         # de Mateo: dbConnection() lee MONGO_URI y MONGO_DB del .env
models/             # auto.py (modelos_autos), usuario.py, venta.py, oferta.py (clase con to_db() como product.py del video)
routes/             # autos.py, ventas.py, clientes.py, ofertas.py, dashboard.py, main.py (Blueprints)
templates/          # base.html, index.html, error.html, autos/ (con _tarjeta.html), ventas/, clientes/, ofertas/, dashboard.html
static/             # css/style.css, img/default-car.svg, uploads/ (con .gitkeep)
seed.py, consultas.py, docs/, README.md, requirements.txt, .env.example, .gitignore
```

## Contrato de datos (modelo final de Mateo; no cambiar nombres sin avisar al grupo)
3 colecciones principales + `consultas`. Patrón **embebido** (unidades y descuentos dentro del modelo) y
**referencia extendida** en `ventas` (se guarda el `_id` y además una copia de los datos clave al momento de la venta,
para que la factura histórica no cambie si después cambia el precio, el descuento o el nombre).
```js
// usuarios  (clientes = rol "comprador", vendedores = rol "vendedor"; sin login ni password_hash)
{ nombre, email, telefono, rol: "admin|vendedor|comprador", activo: bool, fecha_registro: datetime,
  perfil_especifico: { codigo_empleado, sucursal }          // si es vendedor
                   | { ci_nit, direccion } }                 // si es comprador
// modelos_autos  (= los "autos" del CRUD)
{ marca, modelo, anio:int, categoria: "Sedán|SUV|Camioneta|Hatchback|Deportivo", precio_base:float (USD),
  descripcion,
  especificaciones_generales: { motor, transmision, combustible, puertas:int, capacidad_pasajeros:int,
                                cilindrada:int, potencia:int },
  imagenes_url: [str],   // URL externa o "/static/uploads/x.jpg"; la principal es [0]; vacío → imagen por defecto
  descuentos: [{ codigo, descripcion, tipo: "porcentaje|monto_fijo", valor:float,
                 fecha_inicio: datetime, fecha_fin: datetime, activo: bool }],   // = ofertas (R10, R11)
  unidades: [{ unidad_id:ObjectId, vin, numero_motor, color, kilometraje:int, ubicacion_lote,
               estado: "disponible|reservado|vendido|mantenimiento", fecha_ingreso: datetime,
               placa: str|null,   // null = sin placa
               equipamiento: "Base|Intermedio|Full" }] }
// ventas  (referencia extendida)
{ numero_factura: "FAC-2026-00089", fecha_venta: datetime,
  estado_venta: "pendiente_pago|completada|cancelada",
  cliente:  { usuario_id:ObjectId, nombre, ci_nit, email },
  vendedor: { usuario_id:ObjectId, nombre, codigo_empleado },
  unidades_vendidas: [{ modelo_id:ObjectId, unidad_id:ObjectId, marca, modelo, anio, vin, color,
                        precio_lista:float, descuento_aplicado: { codigo, monto_descontado:float } | null,
                        precio_final_unidad:float }],
  pago: { metodo: "efectivo|transferencia_bancaria|financiamiento", moneda: "USD", subtotal:float,
          total_descuentos:float, impuestos:float, total_pagado:float,
          plazos: { cuotas:int, monto_cuota:float, cuotas_pagadas:int } } }   // plazos solo si financiamiento
// consultas
{ tipo: "consulta|reclamo", cliente_nombre, modelo_id:ObjectId|null, mensaje, fecha: datetime,
  estado: "Abierto|Cerrado" }
```
Reglas de uso:
- Precio = `precio_base`. Precio con oferta = aplicar el primer descuento con `activo: true` y la fecha de hoy
  entre `fecha_inicio` y `fecha_fin` (porcentaje → `precio_base * (1 - valor/100)`; monto_fijo → `precio_base - valor`).
- Imagen: al subir archivo o poner URL se guarda en `imagenes_url`. Mostrar `imagenes_url[0]` o `static/img/default-car.svg`.
- Colores del modelo = colores distintos de sus unidades. Kilometraje y placa son de cada unidad.
- Stock disponible = unidades con `estado: "disponible"`. Con placa / sin placa = `placa` no nula / nula.
- Lote (R4) = agregar N unidades con `$push: {"unidades": {"$each": [...]}}`, cada una con su `unidad_id` nuevo.
- Venta: insertar en `ventas` con la referencia extendida y poner la unidad en vendido con el operador posicional
  (`{"_id": modelo_id, "unidades.unidad_id": unidad_id}` + `$set: {"unidades.$.estado": "vendido"}`).
  Hacerlo en una transacción (`client.start_session()` + `session.with_transaction(...)`) si el cluster lo permite;
  si no, dos operaciones simples (explicar la diferencia en la presentación).
- Financiamiento: `estado_venta` = "pendiente_pago" hasta que `cuotas_pagadas == cuotas`, entonces "completada".
  Registrar pago de cuota = `$inc: {"pago.plazos.cuotas_pagadas": 1}`.

## consultas.py (lo escribe Mateo; cada función recibe `db` y devuelve una lista de dicts)
- `auto_mas_vendido(db)` → [{auto_nombre, total_vendidos}] top 5 (ventas, `$unwind` de `unidades_vendidas`, agrupado por `modelo_id`)
- `ventas_por_vendedor(db)` → [{vendedor, cantidad, total_usd}] (ventas, agrupado por `vendedor.usuario_id`, suma `pago.total_pagado`)
- `ventas_por_mes(db)` → [{mes: "2026-11", cantidad, total_usd}] (ventas, agrupado por mes de `fecha_venta`)
- `resumen_stock(db)` → [{auto_nombre, categoria, disponibles, con_placa, sin_placa}] (modelos_autos, unidades con estado "disponible")
- `resumen_consultas(db)` → [{tipo, estado, cantidad}] (consultas)
- `ventas_a_plazos_pendientes(db)` → [{_id, cliente_nombre, auto_nombre, cuotas, cuotas_pagadas, saldo_usd}]
  (ventas con `pago.metodo: "financiamiento"` y `cuotas_pagadas < cuotas`; saldo = (cuotas - pagadas) * monto_cuota)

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
7. El autor de todos los commits es solo Daniel. No agregues "Co-Authored-By", "Generated with Claude Code"
   ni ninguna mención a Claude o a IA en los mensajes de commit ni en los push. Los mensajes llevan solo
   el formato "VC-xx: descripción".

## Plan de fases de Daniel (con tarjetas del Trello)
Cada fase = 1 commit. No se crean tarjetas nuevas en el Trello; se usa este mapeo. Las fases 1–3 cubren todo lo obligatorio de la docente (prioridad: presentamos pronto).

| Fase | Qué se hace | Tarjetas |
|---|---|---|
| 1 | Esqueleto y conexión: estructura, venv, requirements, .env, arreglo de database.py, Blueprints vacíos, base.html e index.html provisionales, inicio con estado de conexión | VC-4, VC-13, VC-14 |
| 2 | CRUD completo de autos con imágenes: lista, nuevo, detalle con ficha técnica y stock, editar, eliminar con confirmación | VC-15, VC-16, VC-17, VC-18, VC-22, VC-24, "Página de detalle" |
| 3 | Filtros combinados en /autos: categoría, texto, rango de precio | VC-10, VC-11 |
| 4 | Unidades y lotes, clientes, ventas que descuentan stock, ventas a plazos con pago de cuotas (R2–R6, R13) | VC-19, VC-20, VC-23, VC-25 |
| 5 | Ofertas (CRUD y precio con descuento) y dashboard con consultas.py de Mateo, o versión provisional con las mismas firmas (R8–R12) | (sin código VC) |
| 6 | Integración: juntar lo de Mateo y Fernando, probar todo, corregir errores | VC-27, VC-28, VC-29, VC-30 |
