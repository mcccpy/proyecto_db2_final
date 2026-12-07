# Manual de usuario – AutoCentro

## Menú

El menú superior separa las secciones (no hay inicio de sesión):

- **AutoCentro** (logo): vuelve al inicio.
- **Catálogo**: lista de autos con filtros.
- **Nuevo auto**: registrar un modelo de auto.
- **Ventas** y **Nueva venta**: ver y registrar ventas.
- **Clientes**: clientes y vendedores.
- **Ofertas**: descuentos de cada modelo.
- **Dashboard**: datos para tomar decisiones.
- **Buscador**: escribe una marca o un modelo y presiona **Buscar**.

## Inicio

1. Revisa el estado de la conexión: *Conectado a MongoDB Atlas* o *Sin conexión a la base de datos*.
2. En **Ofertas vigentes** verás los autos con descuento y su precio rebajado.
3. En **Últimos autos ingresados** verás los 6 modelos más recientes.

## Catálogo y filtros

1. Abre **Catálogo**.
2. Completa uno o más filtros: texto (marca o modelo), categoría, precio mínimo y precio máximo.
3. Presiona **Filtrar**. Los filtros se combinan y el formulario conserva lo elegido. **Limpiar** muestra todo.
4. En cada tarjeta usa **Ver detalles**, **Editar** o **Eliminar**.

## Registrar un auto

1. Presiona **Nuevo auto**.
2. Completa marca, modelo, año, categoría y precio base (obligatorios). La descripción y la ficha técnica
   (motor, transmisión, combustible, cilindrada, potencia, puertas, pasajeros) son opcionales.
3. Para la imagen escribe una URL o elige un archivo (jpg, jpeg, png o webp, máximo 5 MB). El archivo tiene
   prioridad. Si no pones ninguna, se muestra una imagen por defecto.
4. Presiona **Registrar auto**. Si falta algo, verás el error en rojo y lo que escribiste se conserva.

## Detalle del auto

1. Abre un auto desde su tarjeta.
2. Consulta el precio (y el precio con oferta si hay una vigente), el stock disponible, cuántas unidades tienen
   placa y cuántas no, los colores y la ficha técnica.
3. Más abajo está la **tabla de unidades** con VIN, color, equipamiento, placa, kilometraje, ubicación y estado.
4. Botones: **Editar**, **Eliminar**, **+ Ingreso de lote**, **+ Oferta** y **Vender** (en cada unidad disponible).

## Ingreso de lote

1. En el detalle del auto presiona **+ Ingreso de lote**.
2. Indica la cantidad (1 a 50), color, equipamiento (Base, Intermedio o Full), kilometraje y ubicación.
3. Presiona **Registrar lote**. El VIN y el número de motor se generan solos y las unidades entran sin placa.

## Editar y eliminar un auto

1. **Editar** abre el formulario con todos los datos cargados. Cambia lo necesario y presiona **Guardar cambios**.
   Las unidades y las ofertas del modelo no se modifican.
2. **Eliminar** muestra una pantalla de confirmación. Presiona **Sí, eliminar** o **Cancelar**.
   Las ventas ya registradas no se pierden.

## Clientes y vendedores

1. Abre **Clientes**. Arriba están los clientes y abajo los vendedores.
2. **+ Nuevo cliente** pide nombre y CI/NIT (obligatorios), teléfono, email y dirección.
3. **+ Nuevo vendedor** pide nombre y código de empleado (obligatorios) y sucursal.
4. **Ver** muestra los datos y sus compras (cliente) o sus ventas (vendedor).

## Registrar una venta

1. Presiona **Nueva venta** (o **Vender** en una unidad del detalle del auto).
2. Elige la unidad disponible. Si el modelo tiene una oferta vigente, verás el precio con descuento.
3. Elige un cliente existente o **+ Registrar cliente nuevo** y completa sus datos.
4. Elige el vendedor y la forma de pago: efectivo, transferencia bancaria o financiamiento.
   Con financiamiento indica el número de cuotas (2 a 60).
5. Presiona **Registrar venta**. La unidad queda como vendida y el stock baja en 1.

## Ventas a plazos

1. Abre **Ventas** y elige **A plazos con cuotas pendientes**.
2. Presiona **Ver** en una venta: verás cuotas totales, pagadas, pendientes, monto por cuota y saldo.
3. Presiona **Registrar pago de cuota** cada vez que el cliente pague. Con la última cuota la venta
   pasa a *completada*.

## Ofertas

1. Abre **Ofertas** para ver todas con su estado: vigente, programada, vencida o inactiva.
2. **+ Nueva oferta**: elige el modelo, un código (ej. BONO2026), la descripción, el tipo (porcentaje o monto fijo),
   el valor, las fechas y si está activa.
3. **Editar** y **Eliminar** (con confirmación) en cada fila.
4. Solo las ofertas vigentes se aplican al precio y a las ventas.

## Dashboard

Muestra los indicadores generales, los autos más vendidos, las ventas por vendedor y por mes, el stock por
modelo, las consultas y reclamos, y las ventas a plazos con saldo pendiente.

## Errores

1. Si una página o un auto no existe, verás la página de error con el código 404.
2. Presiona **Ir al inicio** o **Ver autos en stock** para continuar.
3. Si aparece *Sin conexión a la base de datos*, revisa el archivo `.env` y que tu IP esté autorizada en
   MongoDB Atlas, y vuelve a iniciar la aplicación.
