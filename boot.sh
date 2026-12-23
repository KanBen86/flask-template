#!/bin/bash
# Exit immediately if a command exits with a non-zero status.
set -e

# Apply any pending database migrations before starting the server
echo "Running database migrations..."
flask db upgrade

# Run gunicorn WSGI server
exec gunicorn --bind 0.0.0.0:8743 --access-logfile - --error-logfile - run:app
