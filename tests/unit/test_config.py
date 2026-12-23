"""Unit tests for production database configuration."""
import pytest

from config import ProductionConfig

DB_VARS = ('DATABASE_URL', 'POSTGRES_HOST', 'POSTGRES_PORT', 'POSTGRES_DB',
           'POSTGRES_USER', 'POSTGRES_PASSWORD', 'POSTGRES_SSLMODE')


@pytest.fixture
def db_env(monkeypatch):
    for name in DB_VARS:
        monkeypatch.delenv(name, raising=False)
    return monkeypatch


def test_builds_uri_from_postgres_vars(db_env):
    db_env.setenv('POSTGRES_HOST', 'db')
    db_env.setenv('POSTGRES_PORT', '6543')
    db_env.setenv('POSTGRES_DB', 'flaskapp')
    db_env.setenv('POSTGRES_USER', 'flaskuser')
    db_env.setenv('POSTGRES_PASSWORD', 'p@ss:w/rd')
    db_env.setenv('POSTGRES_SSLMODE', 'require')

    assert ProductionConfig.build_database_uri() == (
        'postgresql+psycopg://flaskuser:p%40ss%3Aw%2Frd@db:6543/flaskapp?sslmode=require'
    )


def test_missing_postgres_vars_raise(db_env):
    db_env.setenv('POSTGRES_HOST', 'db')
    with pytest.raises(RuntimeError, match='POSTGRES_DB, POSTGRES_USER, POSTGRES_PASSWORD'):
        ProductionConfig.build_database_uri()


@pytest.mark.parametrize('url', [
    'postgres://u:p@h:5432/d',
    'postgresql://u:p@h:5432/d',
    'postgresql+psycopg://u:p@h:5432/d',
])
def test_database_url_is_normalised_to_psycopg(db_env, url):
    db_env.setenv('DATABASE_URL', url)
    assert ProductionConfig.build_database_uri() == 'postgresql+psycopg://u:p@h:5432/d'


@pytest.mark.parametrize('url', ['sqlite:///prod.db', 'mysql+pymysql://u:p@h/d'])
def test_non_postgres_database_url_rejected(db_env, url):
    db_env.setenv('DATABASE_URL', url)
    with pytest.raises(RuntimeError, match='Only PostgreSQL'):
        ProductionConfig.build_database_uri()
