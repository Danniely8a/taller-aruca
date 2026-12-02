import os
from dotenv import load_dotenv
load_dotenv()

from flask import Flask, jsonify, send_from_directory
from flask_cors import CORS
from flask_login import LoginManager
from models.user import db, bcrypt, User
from routes import (
    auth_bp, users_bp, clients_bp, equipments_bp,
    work_orders_bp, photos_bp, status_history_bp, qr_bp, payments_bp, notifications_bp,
    public_order_bp, reports_bp
)
from routes.pagos_semanales import pagos_semanales_bp

# static_folder=None: desactivamos la ruta estática automática de Flask
# (/<path:filename>) que tapaba nuestro catch-all y rompía enlaces directos
# como /login o /ordenes (devolvían 404 en recargas / PWA).
# Servimos el frontend manualmente en serve_frontend().
app = Flask(__name__, static_folder=None)
FRONTEND_DIST = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'frontend', 'dist'))
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'dev-secret-key-aruca-2026')
basedir = os.path.abspath(os.path.dirname(__file__))

uploads_dir = os.path.join('/tmp', 'uploads') if os.getenv('VERCEL') else os.path.join(basedir, 'uploads')
os.makedirs(uploads_dir, exist_ok=True)
app.config['UPLOAD_FOLDER'] = uploads_dir

database_url = os.getenv('DATABASE_URL')
if database_url:
    database_url = database_url.replace('postgres://', 'postgresql://', 1)
    database_url = database_url.replace('%24', '$')
    # SQLAlchemy 2.x necesita el driver explicito (psycopg2)
    if database_url.startswith('postgresql://'):
        database_url = 'postgresql+psycopg2://' + database_url[len('postgresql://'):]
    app.config['SQLALCHEMY_DATABASE_URI'] = database_url
else:
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(basedir, 'taller_maquinas.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'

db.init_app(app)
bcrypt.init_app(app)
CORS(app, supports_credentials=True)

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'auth.login'

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

app.register_blueprint(auth_bp, url_prefix='/api/auth')
app.register_blueprint(users_bp, url_prefix='/api/users')
app.register_blueprint(clients_bp, url_prefix='/api/clients')
app.register_blueprint(equipments_bp, url_prefix='/api/equipments')
app.register_blueprint(work_orders_bp, url_prefix='/api/work-orders')
app.register_blueprint(photos_bp, url_prefix='/api/photos')
app.register_blueprint(status_history_bp, url_prefix='/api/status-history')
app.register_blueprint(qr_bp, url_prefix='/api/qr')
app.register_blueprint(payments_bp, url_prefix='/api/payments')
app.register_blueprint(notifications_bp, url_prefix='/api/notifications')
app.register_blueprint(public_order_bp, url_prefix='/ver')
app.register_blueprint(pagos_semanales_bp, url_prefix='/api/pagos-semanales')
app.register_blueprint(reports_bp, url_prefix='/api/reports')

@app.route('/api/health', methods=['GET'])
def health():
    return jsonify({'status': 'ok', 'message': 'API funcionando correctamente'})

@app.route('/', defaults={'path': ''})
@app.route('/<path:path>')
def serve_frontend(path):
    if path.startswith('api/') or path.startswith('ver/') or path.startswith('ot/'):
        return jsonify({'error': 'Not found'}), 404
    if path:
        full = os.path.join(FRONTEND_DIST, path)
        if os.path.isfile(full):
            return send_from_directory(FRONTEND_DIST, path)
    return send_from_directory(FRONTEND_DIST, 'index.html')

def seed_initial_data():
    """Crea los usuarios iniciales si la tabla esta vacia.

    La contrasena inicial se toma de DEFAULT_PASSWORD; si no esta definida no se
    asigna ninguna contrasena (el usuario debera crearla en su primer acceso).
    """
    default_password = os.getenv('DEFAULT_PASSWORD')
    if User.query.count() == 0:
        usuarios = [
            {'nombre': 'Alberto Bonetti', 'correo': 'alberto@aruca.com', 'rol': 'Gerente General'},
            {'nombre': 'Eduardo Reinosa', 'correo': 'eduardo@aruca.com', 'rol': 'Técnico'},
            {'nombre': 'Hernán Rojas', 'correo': 'hernan@aruca.com', 'rol': 'Supervisor'},
            {'nombre': 'Daniely Ochoa', 'correo': 'daniely@aruca.com', 'rol': 'Recepción / Ventas'},
            {'nombre': 'Carlos Perez', 'correo': 'carlos@gmail.com', 'rol': 'Técnico'},
            {'nombre': 'Genesis', 'correo': 'genesis@aruca.com', 'rol': 'Pagos'},
            {'nombre': 'Sebastián Delgado', 'correo': 'sebastian@aruca.com', 'rol': 'Recepción / Ventas'},
        ]
        for u in usuarios:
            user = User(nombre=u['nombre'], correo=u['correo'], rol=u['rol'])
            if default_password:
                user.set_password(default_password)
            db.session.add(user)
        db.session.commit()
        print("OK: Usuarios iniciales creados")
    else:
        user = User.query.filter_by(correo='sebastian@aruca.com').first()
        if not user:
            user = User(nombre='Sebastián Delgado', correo='sebastian@aruca.com', rol='Recepción / Ventas')
            if default_password:
                user.set_password(default_password)
            db.session.add(user)
            db.session.commit()
            print("OK: Usuario Sebastián Delgado creado")
        else:
            cambios = False
            if user.nombre != 'Sebastián Delgado':
                user.nombre = 'Sebastián Delgado'
                cambios = True
            if user.rol != 'Recepción / Ventas':
                user.rol = 'Recepción / Ventas'
                cambios = True
            if cambios:
                db.session.commit()
                print("OK: Usuario Sebastián Delgado reparado")

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        seed_initial_data()
    app.run(debug=True, host='0.0.0.0', port=8080)
