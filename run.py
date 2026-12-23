import os
import sys
import click
from app import create_app
from flask_migrate import upgrade

app = create_app(os.environ.get('FLASK_CONFIG', 'default'))


@app.cli.command('db-upgrade')
def db_upgrade():
    """Apply all pending database migrations."""
    upgrade()
    print('Database upgraded successfully.')


@app.cli.command('test')
@click.option('--unit', 'scope', flag_value='unit', help='Run unit tests only.')
@click.option('--integration', 'scope', flag_value='integration', help='Run integration tests only.')
@click.option('--all', 'scope', flag_value='all', default=True, help='Run all tests (default).')
@click.option('--coverage', is_flag=True, default=False, help='Emit an XML coverage report.')
def run_tests(scope, coverage):
    """Run the test suite via pytest."""
    import pytest

    path_map = {
        'unit': 'tests/unit/',
        'integration': 'tests/integration/',
        'all': 'tests/',
    }
    args = [path_map[scope], '-v', '--tb=short']
    if coverage:
        args += [
            '--cov=app',
            '--cov-report=term-missing',
            '--cov-report=xml:coverage.xml',
        ]
    sys.exit(pytest.main(args))


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
