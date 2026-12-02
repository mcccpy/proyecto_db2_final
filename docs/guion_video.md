# Guion del video (máximo 3 minutos)

| Tiempo | Quién | Pantalla | Qué decir y hacer |
|---|---|---|---|
| 0:00–0:15 | Fernando | Inicio | Presentar AutoCentro: concesionario hecho con Flask, MongoDB Atlas, Jinja2 y Bootstrap. Mostrar "Conectado a MongoDB Atlas" y las ofertas vigentes. |
| 0:15–0:30 | Fernando | Menú | Recorrer las secciones: Catálogo, Ventas, Clientes, Ofertas y Dashboard. |
| 0:30–0:50 | Daniel | Catálogo | Mostrar las tarjetas con foto, precio, stock y categoría. Combinar filtros: categoría SUV + texto "toyota" + precio mínimo. |
| 0:50–1:10 | Daniel | Nuevo auto | Registrar un auto subiendo una imagen. Mostrar un error de validación y que el formulario conserva los datos. |
| 1:10–1:30 | Daniel | Detalle, editar, eliminar | Ficha técnica, stock con/sin placa y tabla de unidades. Editar el precio. Eliminar con la pantalla de confirmación. Abrir un id inválido para mostrar el 404. |
| 1:30–1:50 | Daniel | Lote y venta | Ingresar un lote de 3 unidades. Vender una unidad a plazos con un cliente nuevo: el stock baja y se aplica la oferta. |
| 1:50–2:05 | Daniel | Venta a plazos | Ver cuotas pagadas y pendientes y registrar un pago de cuota. |
| 2:05–2:35 | Mateo | Dashboard y Atlas | Explicar el modelo: unidades y descuentos embebidos, ventas con referencia extendida y la transacción al vender. Mostrar el dashboard con las agregaciones de consultas.py. |
| 2:35–3:00 | Mateo | Estructura de carpetas | Recorrer app.py, models/, routes/ (Blueprints), templates/, static/, seed.py, consultas.py y docs/. |

## Consejos de grabación

- Antes de grabar, carguen los datos de demostración con `seed.py` (ver README) y comprueben la conexión.
- Mantengan el navegador a pantalla completa y usen un zoom legible.
- Preparen la imagen que van a subir y los datos del cliente nuevo para no perder tiempo escribiendo.
- Hablen con frases breves y cambien de pantalla con calma. Ensayen una vez con cronómetro.
