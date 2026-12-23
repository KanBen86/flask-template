from flask import Flask, request, current_app
from config import config
from app.models import db
from flask_migrate import Migrate
import os
from flask_babel import Babel

def get_locale():
    return request.accept_languages.best_match(current_app.config.get('LANGUAGES', ['en']))

babel = Babel()
migrate = Migrate()

def create_app(config_name=None):
    if config_name is None:
        config_name = os.environ.get('FLASK_CONFIG', 'default')

    app = Flask(__name__)
    app.config.from_object(config[config_name])

    # Let the config class run any environment-specific validation
    if hasattr(config[config_name], 'init_app'):
        config[config_name].init_app(app)

    db.init_app(app)
    migrate.init_app(app, db)
    babel.init_app(app, locale_selector=get_locale)

    from app.main import main as main_blueprint
    app.register_blueprint(main_blueprint)

    @app.route('/health')
    def health_check():
        return {'status': 'healthy', 'environment': config_name}

    return app
