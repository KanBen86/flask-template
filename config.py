import os
from dotenv import load_dotenv
from sqlalchemy.engine import URL, make_url

basedir = os.path.abspath(os.path.dirname(__file__))
load_dotenv(os.path.join(basedir, '.env'))

class Config:
    """Base config."""
    SECRET_KEY = os.environ.get('SECRET_KEY', 'default-secret-key')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    DEBUG = False
    TESTING = False
    
    # Babel configuration
    LANGUAGES = ['en', 'de', 'es', 'fr']  # Add your supported languages here
    BABEL_DEFAULT_LOCALE = 'en'
    BABEL_DEFAULT_TIMEZONE = 'UTC'

class DevelopmentConfig(Config):
    """Development environment configuration."""
    DEBUG = True
    ENV = 'development'
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or 'sqlite:///' + os.path.join(basedir, 'dev.db')

class TestingConfig(Config):
    """Testing environment configuration."""
    TESTING = True
    ENV = 'testing'
    SQLALCHEMY_DATABASE_URI = os.environ.get('TEST_DATABASE_URL') or 'sqlite:///:memory:'

class ProductionConfig(Config):
    """Production environment configuration (PostgreSQL only)."""
    ENV = 'production'
    DB_DRIVER = 'postgresql+psycopg'

    SQLALCHEMY_ENGINE_OPTIONS = {
        'pool_pre_ping': True,
        'pool_recycle': 1800,
    }

    @classmethod
    def build_database_uri(cls):
        """Return the PostgreSQL URI from DATABASE_URL or the POSTGRES_* variables."""
        database_url = os.environ.get('DATABASE_URL')
        if database_url:
            url = make_url(database_url)
            # Accept the common postgres:// / postgresql:// forms and pin the psycopg driver
            if url.get_backend_name() in ('postgres', 'postgresql'):
                url = url.set(drivername=cls.DB_DRIVER)
            if url.get_backend_name() != 'postgresql':
                raise RuntimeError(
                    f'Unsupported database dialect "{url.get_backend_name()}". '
                    'Only PostgreSQL is supported in production.'
                )
            return url.render_as_string(hide_password=False)

        required = ('POSTGRES_HOST', 'POSTGRES_DB', 'POSTGRES_USER', 'POSTGRES_PASSWORD')
        missing = [name for name in required if not os.environ.get(name)]
        if missing:
            raise RuntimeError(
                'PostgreSQL connection is not configured. Set DATABASE_URL or '
                f'the missing variable(s): {", ".join(missing)}. '
                'SQLite is not permitted in production.'
            )

        query = {}
        if os.environ.get('POSTGRES_SSLMODE'):
            query['sslmode'] = os.environ['POSTGRES_SSLMODE']

        return URL.create(
            drivername=cls.DB_DRIVER,
            username=os.environ['POSTGRES_USER'],
            password=os.environ['POSTGRES_PASSWORD'],
            host=os.environ['POSTGRES_HOST'],
            port=int(os.environ.get('POSTGRES_PORT', 5432)),
            database=os.environ['POSTGRES_DB'],
            query=query,
        ).render_as_string(hide_password=False)

    @classmethod
    def init_app(cls, app):
        app.config['SQLALCHEMY_DATABASE_URI'] = cls.build_database_uri()
    
config = {
    'development': DevelopmentConfig,
    'testing': TestingConfig,
    'production': ProductionConfig,
    'default': DevelopmentConfig
}
