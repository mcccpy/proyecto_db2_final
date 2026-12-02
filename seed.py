import os
import random
from datetime import datetime, timedelta, timezone
from bson import ObjectId
from pymongo import MongoClient
import certifi

# Puedes definir MONGO_URI en tus variables de entorno o pegarla directamente aquí
MONGO_URI = os.getenv(
    "MONGO_URI",
    "mongodb+srv://proyecto_accesos:4.HBuGwGtR44-sF@cluster0.vbiymxj.mongodb.net/proyecto_concecionaria"
)

def run_seed():
    """Recrea los datos de demostración de la concesionaria en MongoDB."""
    client = MongoClient(MONGO_URI, tlsCAFile=certifi.where())
    db = client["proyecto_concecionaria"]

    # 1. Limpiar colecciones existentes
    colecciones = ["usuarios", "modelos_autos", "ventas", "consultas"]
    for col in colecciones:
        db[col].delete_many({})

    ahora = datetime.now(timezone.utc)

    # =========================================================================
    # 2. USUARIOS (1 admin, 3 vendedores, 10 compradores = 14 total)
    # =========================================================================
    usuarios_data = [
        # 1 Admin
        {
            "nombre": "Roberto Carlos Torrico",
            "email": "roberto.torrico@autobolivia.bo",
            "rol": "admin",
            "telefono": "+591 70710001",
            "activo": True,
            "fecha_registro": ahora - timedelta(days=240),
            "perfil_especifico": {
                "cargo": "Gerente General",
                "sucursal": "Central Cochabamba"
            }
        },
        # 3 Vendedores
        {
            "nombre": "Carlos Mendoza",
            "email": "carlos.mendoza@autobolivia.bo",
            "rol": "vendedor",
            "telefono": "+591 70012345",
            "activo": True,
            "fecha_registro": ahora - timedelta(days=220),
            "perfil_especifico": {
                "codigo_empleado": "VEND-042",
                "sucursal": "Central Cochabamba"
            }
        },
        {
            "nombre": "Mariana Villarroel",
            "email": "mariana.villarroel@autobolivia.bo",
            "rol": "vendedor",
            "telefono": "+591 71455678",
            "activo": True,
            "fecha_registro": ahora - timedelta(days=210),
            "perfil_especifico": {
                "codigo_empleado": "VEND-043",
                "sucursal": "Sucursal Santa Cruz"
            }
        },
        {
            "nombre": "Diego Alejandro Paz",
            "email": "diego.paz@autobolivia.bo",
            "rol": "vendedor",
            "telefono": "+591 72098765",
            "activo": True,
            "fecha_registro": ahora - timedelta(days=200),
            "perfil_especifico": {
                "codigo_empleado": "VEND-044",
                "sucursal": "Sucursal La Paz"
            }
        },
        # 10 Compradores
        {
            "nombre": "Ana Sofía Rojas",
            "email": "ana.rojas@gmail.com",
            "rol": "comprador",
            "telefono": "+591 71122334",
            "activo": True,
            "fecha_registro": ahora - timedelta(days=175),
            "perfil_especifico": {"ci_nit": "87654321", "direccion": "Av. América #450, Cochabamba"}
        },
        {
            "nombre": "Jorge Luis Vargas",
            "email": "jorge.vargas@hotmail.com",
            "rol": "comprador",
            "telefono": "+591 72233445",
            "activo": True,
            "fecha_registro": ahora - timedelta(days=160),
            "perfil_especifico": {"ci_nit": "4567890", "direccion": "Calle Beni #120, Santa Cruz"}
        },
        {
            "nombre": "Luis Fernando Mamani",
            "email": "luis.mamani@gmail.com",
            "rol": "comprador",
            "telefono": "+591 73044556",
            "activo": True,
            "fecha_registro": ahora - timedelta(days=150),
            "perfil_especifico": {"ci_nit": "6123987", "direccion": "Av. Arce #2100, La Paz"}
        },
        {
            "nombre": "Valeria Antezana",
            "email": "valeria.antezana@outlook.com",
            "rol": "comprador",
            "telefono": "+591 70788990",
            "activo": True,
            "fecha_registro": ahora - timedelta(days=140),
            "perfil_especifico": {"ci_nit": "5298741", "direccion": "Av. Pando #890, Cochabamba"}
        },
        {
            "nombre": "Marco Antonio Quispe",
            "email": "marco.quispe@gmail.com",
            "rol": "comprador",
            "telefono": "+591 71566778",
            "activo": True,
            "fecha_registro": ahora - timedelta(days=130),
            "perfil_especifico": {"ci_nit": "7845123", "direccion": "Zona Sur Calacoto Calle 15, La Paz"}
        },
        {
            "nombre": "Paola Andrea Justiniano",
            "email": "paola.justiniano@gmail.com",
            "rol": "comprador",
            "telefono": "+591 76011223",
            "activo": True,
            "fecha_registro": ahora - timedelta(days=120),
            "perfil_especifico": {"ci_nit": "9012345", "direccion": "Equipetrol Norte Calle 4, Santa Cruz"}
        },
        {
            "nombre": "Héctor Ramiro Choque",
            "email": "hector.choque@yahoo.com",
            "rol": "comprador",
            "telefono": "+591 71722334",
            "activo": True,
            "fecha_registro": ahora - timedelta(days=110),
            "perfil_especifico": {"ci_nit": "3456789", "direccion": "Av. Blanco Galindo Km 4, Cochabamba"}
        },
        {
            "nombre": "Camila Fernanda Terrazas",
            "email": "camila.terrazas@gmail.com",
            "rol": "comprador",
            "telefono": "+591 70399887",
            "activo": True,
            "fecha_registro": ahora - timedelta(days=95),
            "perfil_especifico": {"ci_nit": "8123456", "direccion": "Av. Circunvalación #310, Cochabamba"}
        },
        {
            "nombre": "Álvaro Gonzalo Condori",
            "email": "alvaro.condori@gmail.com",
            "rol": "comprador",
            "telefono": "+591 72544332",
            "activo": True,
            "fecha_registro": ahora - timedelta(days=80),
            "perfil_especifico": {"ci_nit": "6789012", "direccion": "El Alto Ciudad Satélite Plan 482, La Paz"}
        },
        {
            "nombre": "Gabriela Beatriz Salvatierra",
            "email": "gabriela.salvatierra@gmail.com",
            "rol": "comprador",
            "telefono": "+591 77055667",
            "activo": True,
            "fecha_registro": ahora - timedelta(days=65),
            "perfil_especifico": {"ci_nit": "9876543", "direccion": "Av. Banzer 4to Anillo, Santa Cruz"}
        }
    ]

    res_usuarios = db["usuarios"].insert_many(usuarios_data)
    for doc, inserted_id in zip(usuarios_data, res_usuarios.inserted_ids):
        doc["_id"] = inserted_id

    vendedores = [u for u in usuarios_data if u["rol"] == "vendedor"]
    compradores = [u for u in usuarios_data if u["rol"] == "comprador"]

    # =========================================================================
    # 3. MODELOS_AUTOS (10 modelos con 2 a 5 unidades cada uno = 35 unidades)
    # =========================================================================
    catalogo_base = [
        {
            "marca": "Toyota", "modelo": "Corolla Cross", "anio": 2026, "categoria": "SUV",
            "descripcion": "SUV híbrida compacta ideal para ciudad y carretera.",
            "precio_base": 28500.00,
            "especificaciones_generales": {
                "motor": "2.0L 4 cilindros", "cilindrada": "1987 cc", "potencia": "169 HP",
                "transmision": "Automática CVT", "combustible": "Híbrido", "puertas": 5, "capacidad_pasajeros": 5
            },
            "imagenes_url": [
                "https://upload.wikimedia.org/wikipedia/commons/thumb/3/3c/2021_Toyota_Corolla_Cross_1.8_Hybrid_Premium_Safety_%28Colombia%29_front_view_01.png/960px-2021_Toyota_Corolla_Cross_1.8_Hybrid_Premium_Safety_%28Colombia%29_front_view_01.png"
            ],
            "descuentos": [{
                "codigo": "BONO2026", "descripcion": "Bono de lanzamiento de temporada",
                "tipo": "porcentaje", "valor": 5,
                "fecha_inicio": ahora - timedelta(days=30), "fecha_fin": ahora + timedelta(days=30), "activo": True
            }],
            "num_unidades": 4
        },
        {
            "marca": "Toyota", "modelo": "Hilux 4x4", "anio": 2026, "categoria": "Pickup",
            "descripcion": "Camioneta doble cabina turbodiésel de trabajo pesado y todoterreno.",
            "precio_base": 41900.00,
            "especificaciones_generales": {
                "motor": "2.8L Turbo Diésel", "cilindrada": "2755 cc", "potencia": "201 HP",
                "transmision": "Automática 6 vel.", "combustible": "Diésel", "puertas": 4, "capacidad_pasajeros": 5
            },
            "imagenes_url": [
                "https://upload.wikimedia.org/wikipedia/commons/thumb/5/59/2021_Toyota_Hilux_Invincible_X_D-4D_4WD_2.8_Front.jpg/960px-2021_Toyota_Hilux_Invincible_X_D-4D_4WD_2.8_Front.jpg"
            ],
            "descuentos": [{
                "codigo": "AGRO1500", "descripcion": "Bono directo sector productivo",
                "tipo": "monto_fijo", "valor": 1500,
                "fecha_inicio": ahora - timedelta(days=20), "fecha_fin": ahora + timedelta(days=40), "activo": True
            }],
            "num_unidades": 4
        },
        {
            "marca": "Suzuki", "modelo": "Grand Vitara", "anio": 2026, "categoria": "SUV",
            "descripcion": "SUV versátil con tecnología Mild-Hybrid de bajo consumo urbano.",
            "precio_base": 23900.00,
            "especificaciones_generales": {
                "motor": "1.5L DualJet SHVS", "cilindrada": "1462 cc", "potencia": "102 HP",
                "transmision": "Automática 6 vel.", "combustible": "Híbrido", "puertas": 5, "capacidad_pasajeros": 5
            },
            "imagenes_url": [
                "https://upload.wikimedia.org/wikipedia/commons/thumb/6/6b/2022_Suzuki_Grand_Vitara_Smart_Hybrid_Alpha_%28India%29_front_view.png/960px-2022_Suzuki_Grand_Vitara_Smart_Hybrid_Alpha_%28India%29_front_view.png"
            ],
            "descuentos": [],
            "num_unidades": 4
        },
        {
            "marca": "Suzuki", "modelo": "Swift", "anio": 2026, "categoria": "Hatchback",
            "descripcion": "Compacto ágil y económico, líder en eficiencia en ciudad.",
            "precio_base": 16800.00,
            "especificaciones_generales": {
                "motor": "1.2L 3 cilindros", "cilindrada": "1197 cc", "potencia": "82 HP",
                "transmision": "Manual 5 vel.", "combustible": "Gasolina", "puertas": 5, "capacidad_pasajeros": 5
            },
            "imagenes_url": [
                "https://upload.wikimedia.org/wikipedia/commons/thumb/9/9f/2024_Suzuki_Swift_1.2_Mild_Hybrid_Ultra_front.jpg/960px-2024_Suzuki_Swift_1.2_Mild_Hybrid_Ultra_front.jpg"
            ],
            "descuentos": [{
                "codigo": "PRIMERAUTO", "descripcion": "Descuento especial pago al contado",
                "tipo": "monto_fijo", "valor": 600,
                "fecha_inicio": ahora - timedelta(days=15), "fecha_fin": ahora + timedelta(days=45), "activo": True
            }],
            "num_unidades": 3
        },
        {
            "marca": "Nissan", "modelo": "Kicks", "anio": 2026, "categoria": "SUV",
            "descripcion": "Crossover urbano con asistencias inteligentes de conducción.",
            "precio_base": 22500.00,
            "especificaciones_generales": {
                "motor": "1.6L 4 cilindros", "cilindrada": "1598 cc", "potencia": "118 HP",
                "transmision": "Automática CVT", "combustible": "Gasolina", "puertas": 5, "capacidad_pasajeros": 5
            },
            "imagenes_url": [
                "https://upload.wikimedia.org/wikipedia/commons/thumb/a/a7/2021_Nissan_Kicks_SR_in_Electric_Blue_Metallic%2C_Front_Left%2C_09-20-2021.jpg/960px-2021_Nissan_Kicks_SR_in_Electric_Blue_Metallic%2C_Front_Left%2C_09-20-2021.jpg"
            ],
            "descuentos": [],
            "num_unidades": 3
        },
        {
            "marca": "Nissan", "modelo": "Frontier", "anio": 2026, "categoria": "Pickup",
            "descripcion": "Pickup robusta con suspensión trasera multilink para mayor confort.",
            "precio_base": 36500.00,
            "especificaciones_generales": {
                "motor": "2.5L Turbo Diésel", "cilindrada": "2488 cc", "potencia": "188 HP",
                "transmision": "Manual 6 vel.", "combustible": "Diésel", "puertas": 4, "capacidad_pasajeros": 5
            },
            "imagenes_url": [
                "https://upload.wikimedia.org/wikipedia/commons/thumb/a/a2/2022_Nissan_Frontier_PRO-4X_in_Tactical_Green_Metallic%2C_Front_Left%2C_06-11-2022.jpg/960px-2022_Nissan_Frontier_PRO-4X_in_Tactical_Green_Metallic%2C_Front_Left%2C_06-11-2022.jpg"
            ],
            "descuentos": [],
            "num_unidades": 3
        },
        {
            "marca": "Hyundai", "modelo": "Tucson", "anio": 2026, "categoria": "SUV",
            "descripcion": "SUV familiar de diseño paramétrico y amplio espacio interior.",
            "precio_base": 29800.00,
            "especificaciones_generales": {
                "motor": "2.0L Smartstream", "cilindrada": "1999 cc", "potencia": "154 HP",
                "transmision": "Automática 6 vel.", "combustible": "Gasolina", "puertas": 5, "capacidad_pasajeros": 5
            },
            "imagenes_url": [
                "https://upload.wikimedia.org/wikipedia/commons/thumb/2/22/2022_Hyundai_Tucson_SEL_in_Amazon_Gray%2C_Front_Left%2C_04-28-2022.jpg/960px-2022_Hyundai_Tucson_SEL_in_Amazon_Gray%2C_Front_Left%2C_04-28-2022.jpg"
            ],
            "descuentos": [{
                "codigo": "HYUNDAI4", "descripcion": "4% de descuento por aniversario",
                "tipo": "porcentaje", "valor": 4,
                "fecha_inicio": ahora - timedelta(days=10), "fecha_fin": ahora + timedelta(days=25), "activo": True
            }],
            "num_unidades": 4
        },
        {
            "marca": "Kia", "modelo": "Sportage", "anio": 2026, "categoria": "SUV",
            "descripcion": "SUV moderna con doble pantalla panorámica y alto equipamiento.",
            "precio_base": 30500.00,
            "especificaciones_generales": {
                "motor": "2.0L MPI", "cilindrada": "1999 cc", "potencia": "154 HP",
                "transmision": "Automática 6 vel.", "combustible": "Gasolina", "puertas": 5, "capacidad_pasajeros": 5
            },
            "imagenes_url": [
                "https://upload.wikimedia.org/wikipedia/commons/thumb/2/27/2023_Kia_Sportage_X-Line_AWD_in_Jungle_Green%2C_Front_Left%2C_06-18-2022.jpg/960px-2023_Kia_Sportage_X-Line_AWD_in_Jungle_Green%2C_Front_Left%2C_06-18-2022.jpg"
            ],
            "descuentos": [],
            "num_unidades": 4
        },
        {
            "marca": "Chevrolet", "modelo": "Tracker Turbo", "anio": 2026, "categoria": "SUV",
            "descripcion": "SUV compacta con motor turbo eficiente ideal para altura.",
            "precio_base": 21900.00,
            "especificaciones_generales": {
                "motor": "1.2L Turbo", "cilindrada": "1199 cc", "potencia": "130 HP",
                "transmision": "Automática 6 vel.", "combustible": "Gasolina", "puertas": 5, "capacidad_pasajeros": 5
            },
            "imagenes_url": [
                "https://upload.wikimedia.org/wikipedia/commons/thumb/4/49/Chevrolet_Tracker_Premier_1.2_Turbo_2021_%28front%29.jpg/960px-Chevrolet_Tracker_Premier_1.2_Turbo_2021_%28front%29.jpg"
            ],
            "descuentos": [{
                "codigo": "TURBO800", "descripcion": "Bono directo de fábrica",
                "tipo": "monto_fijo", "valor": 800,
                "fecha_inicio": ahora - timedelta(days=25), "fecha_fin": ahora + timedelta(days=20), "activo": True
            }],
            "num_unidades": 3
        },
        {
            "marca": "Mitsubishi", "modelo": "L200 Triton", "anio": 2026, "categoria": "Pickup",
            "descripcion": "Camioneta 4x4 Super Select preparada para minería y ruta exigente.",
            "precio_base": 38900.00,
            "especificaciones_generales": {
                "motor": "2.4L MIVEC Diésel", "cilindrada": "2442 cc", "potencia": "181 HP",
                "transmision": "Automática 6 vel.", "combustible": "Diésel", "puertas": 4, "capacidad_pasajeros": 5
            },
            "imagenes_url": [
                "https://upload.wikimedia.org/wikipedia/commons/thumb/8/80/2019_Mitsubishi_L200_Barbarian_X_DI-D_4WD_2.3_Front.jpg/960px-2019_Mitsubishi_L200_Barbarian_X_DI-D_4WD_2.3_Front.jpg"
            ],
            "descuentos": [],
            "num_unidades": 3
        }
    ]

    colores = ["Blanco Perlado", "Gris Metálico", "Plata", "Negro Obsidiana", "Rojo Carmesí", "Azul Marino"]
    equipamientos = ["Base", "Intermedio", "Full"]
    ubicaciones = ["Showroom Central", "Patio Norte - Fila A", "Patio Norte - Fila B", "Sucursal Santa Cruz", "Sucursal La Paz"]
    letras_placa = ["KLP", "TGB", "RFD", "XSW", "MNB", "VCX", "PLM", "QWE"]

    modelos_data = []
    vin_counter = 100001
    placa_counter = 5810

    for item in catalogo_base:
        unidades = []
        for idx in range(item["num_unidades"]):
            # Alterna unidades matriculadas (con placa) y nuevas (sin placa).
            tiene_placa = (idx % 2 == 1)
            placa = f"{placa_counter}-{random.choice(letras_placa)}" if tiene_placa else None
            if tiene_placa:
                placa_counter += 7

            unidades.append({
                "unidad_id": ObjectId(),
                "vin": f"9BRBL3HE5P0{vin_counter}",
                "numero_motor": f"MTR-{vin_counter}",
                "placa": placa,
                "equipamiento": equipamientos[idx % len(equipamientos)],
                "color": colores[(vin_counter + idx) % len(colores)],
                "kilometraje": random.randint(15, 450) if tiene_placa else 0,
                "ubicacion_lote": random.choice(ubicaciones),
                "estado": "disponible",  # Se actualizará a "vendido" exactamente para las unidades vendidas
                "fecha_ingreso": ahora - timedelta(days=random.randint(185, 220))
            })
            vin_counter += 13

        modelos_data.append({
            "marca": item["marca"],
            "modelo": item["modelo"],
            "anio": item["anio"],
            "categoria": item["categoria"],
            "descripcion": item["descripcion"],
            "precio_base": item["precio_base"],
            "especificaciones_generales": item["especificaciones_generales"],
            "imagenes_url": item["imagenes_url"],
            "descuentos": item["descuentos"],
            "unidades": unidades
        })

    res_modelos = db["modelos_autos"].insert_many(modelos_data)
    for doc, inserted_id in zip(modelos_data, res_modelos.inserted_ids):
        doc["_id"] = inserted_id

    # =========================================================================
    # 4. VENTAS (15 ventas en los últimos 6 meses; 5 con financiamiento y plazos)
    # =========================================================================
    # Recolectar pool de todas las unidades físicas disponibles
    pool_unidades = []
    for m in modelos_data:
        for u in m["unidades"]:
            pool_unidades.append((m, u))

    # Seleccionar exactamente 15 unidades distintas para vender (1 por venta)
    unidades_a_vender = random.sample(pool_unidades, 15)
    ventas_data = []

    for i, (modelo_doc, unidad_doc) in enumerate(unidades_a_vender):
        cliente = compradores[i % len(compradores)]
        vendedor = vendedores[i % len(vendedores)]
        fecha_venta = ahora - timedelta(days=random.randint(2, 175))

        precio_lista = modelo_doc["precio_base"]
        descuento_aplicado = None
        monto_descontado = 0.0

        # Aplicar el descuento configurado para el modelo, si existe.
        if modelo_doc["descuentos"]:
            desc = modelo_doc["descuentos"][0]
            if desc["tipo"] == "porcentaje":
                monto_descontado = round(precio_lista * (desc["valor"] / 100.0), 2)
            else:
                monto_descontado = float(desc["valor"])
            descuento_aplicado = {
                "codigo": desc["codigo"],
                "monto_descontado": monto_descontado
            }

        precio_final = round(precio_lista - monto_descontado, 2)

        # Primeras 5 ventas serán con financiamiento y plazos (R13)
        es_financiamiento = (i < 5)
        if es_financiamiento:
            metodo_pago = "financiamiento"
            estado_venta = "pendiente_pago"
            cuotas = random.choice([24, 36, 48, 60])
            monto_cuota = round(precio_final / cuotas, 2)
            cuotas_pagadas = random.randint(1, min(6, cuotas - 1))
            pago_obj = {
                "metodo": metodo_pago,
                "moneda": "USD",
                "subtotal": precio_lista,
                "total_descuentos": monto_descontado,
                "impuestos": 0.00,
                "total_pagado": precio_final,
                "plazos": {
                    "cuotas": cuotas,
                    "monto_cuota": monto_cuota,
                    "cuotas_pagadas": cuotas_pagadas
                }
            }
        else:
            metodo_pago = random.choice(["transferencia_bancaria", "efectivo"])
            estado_venta = "completada"
            pago_obj = {
                "metodo": metodo_pago,
                "moneda": "USD",
                "subtotal": precio_lista,
                "total_descuentos": monto_descontado,
                "impuestos": 0.00,
                "total_pagado": precio_final
            }

        venta_doc = {
            "numero_factura": f"FAC-2026-{i + 1:05d}",
            "fecha_venta": fecha_venta,
            "estado_venta": estado_venta,
            "cliente": {
                "usuario_id": cliente["_id"],
                "nombre": cliente["nombre"],
                "ci_nit": cliente["perfil_especifico"]["ci_nit"],
                "email": cliente["email"]
            },
            "vendedor": {
                "usuario_id": vendedor["_id"],
                "nombre": vendedor["nombre"],
                "codigo_empleado": vendedor["perfil_especifico"]["codigo_empleado"]
            },
            "unidades_vendidas": [
                {
                    "modelo_id": modelo_doc["_id"],
                    "unidad_id": unidad_doc["unidad_id"],
                    "marca": modelo_doc["marca"],
                    "modelo": modelo_doc["modelo"],
                    "anio": modelo_doc["anio"],
                    "vin": unidad_doc["vin"],
                    "placa": unidad_doc["placa"],
                    "equipamiento": unidad_doc["equipamiento"],
                    "color": unidad_doc["color"],
                    "precio_lista": precio_lista,
                    "descuento_aplicado": descuento_aplicado,
                    "precio_final_unidad": precio_final
                }
            ],
            "pago": pago_obj
        }
        ventas_data.append(venta_doc)

        # Marcar exactamente esta unidad como "vendido" en modelos_autos
        db["modelos_autos"].update_one(
            {"_id": modelo_doc["_id"], "unidades.unidad_id": unidad_doc["unidad_id"]},
            {"$set": {"unidades.$.estado": "vendido"}}
        )

    db["ventas"].insert_many(ventas_data)

    # =========================================================================
    # 5. CONSULTAS (8 consultas o reclamos - R9)
    # =========================================================================
    consultas_data = [
        {
            "tipo": "consulta",
            "cliente_nombre": "Luis Fernando Mamani",
            "modelo_id": modelos_data[0]["_id"],  # Toyota Corolla Cross
            "mensaje": "¿Tienen disponibilidad de la versión Full en color Gris Metálico con entrega inmediata en La Paz?",
            "fecha": ahora - timedelta(days=12),
            "estado": "Abierto"
        },
        {
            "tipo": "reclamo",
            "cliente_nombre": "Ana Sofía Rojas",
            "modelo_id": modelos_data[0]["_id"],
            "mensaje": "Demora de 5 días adicionales en la entrega del RUAT y trámite de placas en sucursal Central.",
            "fecha": ahora - timedelta(days=25),
            "estado": "Cerrado"
        },
        {
            "tipo": "consulta",
            "cliente_nombre": "Patricia Gómez",
            "modelo_id": modelos_data[1]["_id"],  # Toyota Hilux 4x4
            "mensaje": "¿Cuál es la cuota inicial mínima para financiar una Hilux 4x4 a 48 meses con el Banco Nacional?",
            "fecha": ahora - timedelta(days=5),
            "estado": "Abierto"
        },
        {
            "tipo": "consulta",
            "cliente_nombre": "Carlos Eduardo Arce",
            "modelo_id": modelos_data[2]["_id"],  # Suzuki Grand Vitara
            "mensaje": "¿El sistema Mild-Hybrid de la Grand Vitara requiere algún mantenimiento especial en altura?",
            "fecha": ahora - timedelta(days=18),
            "estado": "Cerrado"
        },
        {
            "tipo": "reclamo",
            "cliente_nombre": "Jorge Luis Vargas",
            "modelo_id": modelos_data[4]["_id"],  # Nissan Kicks
            "mensaje": "El manual de garantía impreso no vino dentro de la guantera al momento de retirar el vehículo.",
            "fecha": ahora - timedelta(days=8),
            "estado": "Abierto"
        },
        {
            "tipo": "consulta",
            "cliente_nombre": "Valeria Antezana",
            "modelo_id": modelos_data[6]["_id"],  # Hyundai Tucson
            "mensaje": "¿Aceptan vehículo usado como parte de pago para sacar una Hyundai Tucson 2026?",
            "fecha": ahora - timedelta(days=3),
            "estado": "Abierto"
        },
        {
            "tipo": "reclamo",
            "cliente_nombre": "Héctor Ramiro Choque",
            "modelo_id": None,  # Reclamo general sin modelo asociado
            "mensaje": "Tiempo de espera prolongado en caja al momento de registrar el pago de la cuota mensual.",
            "fecha": ahora - timedelta(days=32),
            "estado": "Cerrado"
        },
        {
            "tipo": "consulta",
            "cliente_nombre": "Sofía Lorena Méndez",
            "modelo_id": None,  # Consulta general sin modelo asociado
            "mensaje": "¿Cuál es el horario de atención los días sábados en la sucursal de Av. América?",
            "fecha": ahora - timedelta(days=1),
            "estado": "Abierto"
        }
    ]

    db["consultas"].insert_many(consultas_data)

    # =========================================================================
    # 6. RESUMEN DE DOCUMENTOS INSERTADOS
    # =========================================================================
    print("Seed ejecutado correctamente en 'proyecto_concecionaria':")
    for col in colecciones:
        total = db[col].count_documents({})
        print(f" - {col}: {total} documentos")

    # Verificación rápida de unidades vendidas vs disponibles
    pipeline = [
        {"$unwind": "$unidades"},
        {"$group": {"_id": "$unidades.estado", "cantidad": {"$sum": 1}}}
    ]
    estados_unidades = list(db["modelos_autos"].aggregate(pipeline))
    print("\nEstado de unidades embebidas en 'modelos_autos':")
    for est in estados_unidades:
        print(f" - {est['_id']}: {est['cantidad']} unidades")

    client.close()

if __name__ == "__main__":
    run_seed()
