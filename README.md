# Inventory Management - Flask Project

This is a small inventory management web app built with Flask and SQLite.

What's included:
- `app.py` - main Flask application and routes
- `models.py` - database initialization and connection helpers
- `seed_db.py` - idempotent seeding script to insert sample data
- `templates/` - Jinja2 templates for pages
- `static/style.css` - basic styles
- `requirements.txt` - pinned dependencies
- `tests/` - basic pytest smoke test

Quick start (Windows PowerShell):

```powershell
cd "C:\Users\ASUS\OneDrive\Desktop\WEB Developement\Flask project"
python -m pip install -r requirements.txt
python -c "from models import init_db; init_db()"
python seed_db.py
# Run the app
# Recommended: set a secret key before running
$env:FLASK_SECRET = 'replace-with-a-secure-random-string'
python app.py
```

Then open http://127.0.0.1:5000 in your browser.

To run tests:

```powershell
python -m pip install pytest
pytest -q
```
