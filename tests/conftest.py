"""
pytest configuration — spins up the Flask test client
with an in-memory SQLite database so no MySQL is required
during CI.
"""
import pytest
import sys
import os

# Make sure the project root is on the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from app import app as flask_app, init_db


@pytest.fixture(scope='session')
def app():
    flask_app.config.update({
        'TESTING': True,
        'SECRET_KEY': 'test-secret',
        'WTF_CSRF_ENABLED': False,
    })
    yield flask_app


@pytest.fixture(scope='session')
def client(app):
    return app.test_client()


@pytest.fixture
def auth_client(client):
    """Return a client that is already logged-in as a test user."""
    # Register
    client.post('/register', data={
        'name': 'Test User',
        'email': 'test@devops.com',
        'password': 'test1234'
    }, follow_redirects=True)
    # Login
    client.post('/login', data={
        'email': 'test@devops.com',
        'password': 'test1234'
    }, follow_redirects=True)
    yield client
    # Logout after test
    client.get('/logout')
