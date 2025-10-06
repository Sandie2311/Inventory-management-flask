import sys
import importlib
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from seed_db import seed


def test_routes_return_200():
    # Seed DB
    seed()

    import app as app_module
    importlib.reload(app_module)
    app = app_module.app
    client = app.test_client()

    paths = ['/', '/products', '/locations', '/movements', '/balance']
    for p in paths:
        r = client.get(p)
        assert r.status_code == 200, f"{p} returned {r.status_code}"
