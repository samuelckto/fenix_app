from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_bcrypt import Bcrypt
from flask_mail import Mail
import os

db       = SQLAlchemy()
login_manager = LoginManager()
bcrypt   = Bcrypt()
mail     = Mail()

def create_app():
    app = Flask(__name__, template_folder='templates', static_folder='static')

    # Config
    from config.config import Config
    app.config.from_object(Config)

    # Create upload folder
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

    # Init extensions
    db.init_app(app)
    bcrypt.init_app(app)
    mail.init_app(app)

    login_manager.init_app(app)
    login_manager.login_view = 'auth.login'
    login_manager.login_message = 'Por favor inicia sesión para continuar.'
    login_manager.login_message_category = 'warning'

    # Register blueprints
    from app.routes.auth       import auth_bp
    from app.routes.admin      import admin_bp
    from app.routes.productos  import productos_bp
    from app.routes.cotizaciones import cotizaciones_bp
    from app.routes.dashboard  import dashboard_bp
    from app.routes.api        import api_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(admin_bp,       url_prefix='/admin')
    app.register_blueprint(productos_bp,   url_prefix='/productos')
    app.register_blueprint(cotizaciones_bp,url_prefix='/cotizaciones')
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(api_bp,         url_prefix='/api')

    # Create tables
    with app.app_context():
        from app.models import usuario, producto, cotizacion, parametro, cliente
        db.create_all()
        _seed_defaults(app)

    return app


def _seed_defaults(app):
    """Crea datos iniciales y SIEMPRE sincroniza la contrasena del admin."""
    from app.models.usuario   import Usuario
    from app.models.parametro import Parametro

    # Buscar admin existente o crear uno nuevo
    admin = Usuario.query.filter_by(email='admin@fenix.com').first()
    if not admin:
        admin = Usuario(
            nombre='Administrador',
            email='admin@fenix.com',
            rol='admin'
        )
        db.session.add(admin)

    # SIEMPRE actualizar la contrasena para que coincida con la definida aqui
    admin.set_password('Fenix2024!')

    # Default parameters
    defaults = [
        ('IVA',        0.16,  'Impuesto al Valor Agregado'),
        ('indirectos', 0.10,  'Costos indirectos'),
        ('utilidad',   0.20,  'Porcentaje de utilidad'),
    ]
    for nombre, valor, desc in defaults:
        if not Parametro.query.filter_by(nombre=nombre).first():
            db.session.add(Parametro(nombre=nombre, valor=valor, descripcion=desc))

    db.session.commit()
