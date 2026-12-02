"""Usuario: documento de la colección usuarios.

Los clientes tienen rol "comprador" y los vendedores rol "vendedor".
No hay login, así que no se guarda contraseña.
"""
from models.auto import ahora_utc

ROLES = {'comprador': 'Cliente (comprador)', 'vendedor': 'Vendedor'}


class Usuario:
    def __init__(self, nombre, email, telefono, rol, perfil):
        self.nombre = nombre
        self.email = email
        self.telefono = telefono
        self.rol = rol
        self.perfil = perfil   # datos que cambian según el rol

    def to_db(self):
        return {
            'nombre': self.nombre,
            'email': self.email,
            'telefono': self.telefono,
            'rol': self.rol,
            'activo': True,
            'fecha_registro': ahora_utc(),
            'perfil_especifico': self.perfil,
        }

    @staticmethod
    def desde_formulario(form, prefijo=''):
        """Lee y valida el formulario. Devuelve (usuario, errores).
        prefijo permite reutilizarlo dentro del formulario de venta (campos 'cliente_nombre', etc.)."""
        def campo(nombre):
            return form.get(prefijo + nombre, '').strip()

        errores = []
        nombre = campo('nombre')
        email = campo('email')
        telefono = campo('telefono')
        rol = campo('rol') or 'comprador'

        if not nombre:
            errores.append('El nombre es obligatorio.')
        if email and '@' not in email:
            errores.append('El email no es válido.')
        if rol not in ROLES:
            errores.append('Rol no válido.')

        if rol == 'vendedor':
            perfil = {'codigo_empleado': campo('codigo_empleado'), 'sucursal': campo('sucursal')}
            if not perfil['codigo_empleado']:
                errores.append('El código de empleado es obligatorio para un vendedor.')
        else:
            perfil = {'ci_nit': campo('ci_nit'), 'direccion': campo('direccion')}
            if not perfil['ci_nit']:
                errores.append('El CI/NIT del cliente es obligatorio.')

        if errores:
            return None, errores
        return Usuario(nombre, email, telefono, rol, perfil), []
