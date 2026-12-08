import os
from flask import Flask, render_template
from dotenv import load_dotenv

from database import dbConnection
from routes.main import main_bp
from routes.autos import autos_bp
from routes.clientes import clientes_bp
from routes.ventas import ventas_bp
from routes.ofertas import ofertas_bp
from routes.dashboard import dashboard_bp
from routes.reportes import reportes_bp

load_dotenv()


def create_app():
    app = Flask(__name__)
    app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'clave-de-desarrollo')
    app.config['UPLOAD_FOLDER'] = os.path.join(app.root_path, 'static', 'uploads')
    app.config['MAX_CONTENT_LENGTH'] = 5 * 1024 * 1024  # imágenes de hasta 5 MB

    # Conectamos una sola vez al arrancar. Si falla, db queda en None
    # y las páginas muestran el aviso "Sin conexión a la base de datos".
    app.config['DB'] = dbConnection()

    # Registramos cada módulo (Blueprint) de la aplicación
    app.register_blueprint(main_bp)
    app.register_blueprint(autos_bp)
    app.register_blueprint(clientes_bp)
    app.register_blueprint(ventas_bp)
    app.register_blueprint(ofertas_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(reportes_bp)

    # Páginas de error con el diseño de Fernando (error.html recibe el código)
    @app.errorhandler(404)
    def pagina_no_encontrada(e):
        return render_template('error.html', code=404), 404

    @app.errorhandler(413)
    def archivo_muy_grande(e):
        return render_template('error.html', code=413), 413

    return app


if __name__ == '__main__':
    app = create_app()
    app.run(port=4000, debug=True)
