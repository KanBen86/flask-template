import pytest

from app import create_app
from app.models import db as _db


@pytest.fixture(scope='session')
def app():
    """Create and configure the Flask application for the entire test session."""
    application = create_app('testing')
    ctx = application.app_context()
    ctx.push()
    _db.create_all()
    yield application
    _db.session.remove()
    _db.drop_all()
    ctx.pop()


@pytest.fixture(scope='function')
def db(app):
    """Wipe all table rows before each test to ensure full isolation."""
    for table in reversed(_db.metadata.sorted_tables):
        _db.session.execute(table.delete())
    _db.session.commit()
    yield _db
    _db.session.rollback()


@pytest.fixture(scope='function')
def client(app, db):
    """Test client with an empty database."""
    return app.test_client()
