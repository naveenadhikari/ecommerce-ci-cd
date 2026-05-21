from flask import Flask
from .models import db
from .routes import api

def create_app(config=None):
    app = Flask(__name__)

    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///ecommerce.db'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['TESTING'] = False

    if config:
        app.config.update(config)

    db.init_app(app)
    app.register_blueprint(api, url_prefix='/api')

    with app.app_context():
        db.create_all()

    return app