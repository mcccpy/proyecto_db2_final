"""Modelo de auto: cada documento de la colección modelos_autos (ej. Toyota Corolla Cross 2026).

Igual que product.py del tutorial, la clase guarda los datos y to_db() devuelve el
diccionario que se guarda en MongoDB. Las unidades y los descuentos van embebidos
en el mismo documento, pero se manejan en otras fases (lotes, ventas, ofertas).
"""

CATEGORIAS = ["Sedán", "SUV", "Camioneta", "Hatchback", "Deportivo"]
IMAGEN_POR_DEFECTO = "/static/img/default-car.jpg"
EQUIPAMIENTOS = ["Base", "Intermedio", "Full"]


class Auto:
    def __init__(self, marca, modelo, anio, categoria, precio_base, descripcion,
                 especificaciones, imagenes_url=None):
        self.marca = marca
        self.modelo = modelo
        self.anio = anio
        self.categoria = categoria
        self.precio_base = precio_base
        self.descripcion = descripcion
        self.especificaciones = especificaciones
        self.imagenes_url = imagenes_url or []

    def to_db(self):
        """Campos del modelo que se crean y editan desde el formulario."""
        return {
            'marca': self.marca,
            'modelo': self.modelo,
            'anio': self.anio,
            'categoria': self.categoria,
            'precio_base': self.precio_base,
            'descripcion': self.descripcion,
            'especificaciones_generales': self.especificaciones,
            'imagenes_url': self.imagenes_url,
        }

    @staticmethod
    def desde_formulario(form):
        """Lee el formulario, convierte los tipos y valida.
        Devuelve (auto, errores). Si hay errores, auto es None."""
        errores = []

        marca = form.get('marca', '').strip()
        modelo = form.get('modelo', '').strip()
        categoria = form.get('categoria', '').strip()
        descripcion = form.get('descripcion', '').strip()

        if not marca:
            errores.append('La marca es obligatoria.')
        if not modelo:
            errores.append('El modelo es obligatorio.')
        if categoria not in CATEGORIAS:
            errores.append('Elige una categoría válida.')

        anio = a_numero(form.get('anio'), int, 'Año', errores, obligatorio=True)
        if anio is not None and not (1950 <= anio <= 2030):
            errores.append('El año debe estar entre 1950 y 2030.')

        precio_base = a_numero(form.get('precio_base'), float, 'Precio', errores, obligatorio=True)
        if precio_base is not None and precio_base <= 0:
            errores.append('El precio debe ser mayor que 0.')

        # Ficha técnica (opcional): textos y números enteros
        especificaciones = {
            'motor': form.get('motor', '').strip(),
            'transmision': form.get('transmision', '').strip(),
            'combustible': form.get('combustible', '').strip(),
            'puertas': a_numero(form.get('puertas'), int, 'Puertas', errores),
            'capacidad_pasajeros': a_numero(form.get('capacidad_pasajeros'), int, 'Pasajeros', errores),
            'cilindrada': a_numero(form.get('cilindrada'), int, 'Cilindrada', errores),
            'potencia': a_numero(form.get('potencia'), int, 'Potencia', errores),
        }

        if errores:
            return None, errores
        auto = Auto(marca, modelo, anio, categoria, precio_base, descripcion, especificaciones)
        return auto, []


def a_numero(valor, tipo, campo, errores, obligatorio=False):
    """Convierte un texto del formulario a int o float. Vacío → None."""
    valor = (valor or '').strip()
    if valor == '':
        if obligatorio:
            errores.append(f'El campo {campo} es obligatorio.')
        return None
    try:
        return tipo(valor)
    except ValueError:
        errores.append(f'El campo {campo} debe ser un número.')
        return None


def preparar_para_vista(auto):
    """Agrega al documento datos calculados que muestran las plantillas."""
    unidades = auto.get('unidades', [])
    disponibles = [u for u in unidades if u.get('estado') == 'disponible']
    imagenes = auto.get('imagenes_url') or []

    auto['nombre'] = f"{auto.get('marca', '')} {auto.get('modelo', '')} {auto.get('anio', '')}"
    auto['imagen'] = imagenes[0] if imagenes else IMAGEN_POR_DEFECTO
    auto['stock'] = len(disponibles)
    auto['con_placa'] = len([u for u in disponibles if u.get('placa')])
    auto['sin_placa'] = auto['stock'] - auto['con_placa']
    auto['colores'] = sorted({u.get('color') for u in disponibles if u.get('color')})
    return auto
