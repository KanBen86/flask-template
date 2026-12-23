# Flask template

A minimal Flask application with an application factory and an HTML template.

## Getting started

Python 3.9 or newer is required.

```sh
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
flask --app app run
```

Open <http://127.0.0.1:5000/>. On Windows, activate the virtual environment
with `.venv\Scripts\activate` instead.

Edit `app.py` to add routes and `templates/index.html` to change the home page.
The Flask development server is not intended for production deployment.

## Tests

```sh
python -m unittest discover -s tests
```
