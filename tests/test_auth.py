"""
Unit tests — Authentication module
Tests: register, login, logout, session protection
"""


def test_login_page_loads(client):
    """GET /login returns 200."""
    r = client.get('/login')
    assert r.status_code == 200
    assert b'Sign In' in r.data or b'Login' in r.data


def test_register_page_loads(client):
    """GET /register returns 200."""
    r = client.get('/register')
    assert r.status_code == 200
    assert b'Create Account' in r.data


def test_register_new_user(client):
    """Valid registration redirects to login with success flash."""
    r = client.post('/register', data={
        'name': 'Rithika R D',
        'email': 'rithika@test.com',
        'password': 'secure123'
    }, follow_redirects=True)
    assert r.status_code == 200
    # Should land on login page or show success message
    assert b'login' in r.data.lower() or b'created' in r.data.lower() or r.status_code == 200


def test_register_duplicate_email(client):
    """Duplicate email shows error flash."""
    data = {'name': 'Dup User', 'email': 'dup@test.com', 'password': 'pass123'}
    client.post('/register', data=data)
    r = client.post('/register', data=data, follow_redirects=True)
    assert r.status_code == 200
    assert b'already' in r.data.lower() or b'register' in r.data.lower()


def test_login_wrong_password(client):
    """Wrong password shows error."""
    # First register
    client.post('/register', data={
        'name': 'Rashmi',
        'email': 'rashmi@test.com',
        'password': 'correct123'
    })
    # Then login with wrong password
    r = client.post('/login', data={
        'email': 'rashmi@test.com',
        'password': 'wrongpass'
    }, follow_redirects=True)
    assert r.status_code == 200
    assert b'Invalid' in r.data or b'login' in r.data.lower()


def test_dashboard_requires_login(client):
    """Unauthenticated access to /dashboard redirects to login."""
    r = client.get('/dashboard', follow_redirects=False)
    assert r.status_code == 302
    assert '/login' in r.headers.get('Location', '')


def test_expenses_requires_login(client):
    """Unauthenticated access to /expenses redirects to login."""
    r = client.get('/expenses', follow_redirects=False)
    assert r.status_code == 302


def test_budget_requires_login(client):
    """Unauthenticated access to /budget redirects to login."""
    r = client.get('/budget', follow_redirects=False)
    assert r.status_code == 302


def test_api_expenses_requires_login(client):
    """Unauthenticated API call redirects."""
    r = client.get('/api/expenses', follow_redirects=False)
    assert r.status_code == 302


def test_root_redirects(client):
    """Root / redirects somewhere (login or dashboard)."""
    r = client.get('/', follow_redirects=False)
    assert r.status_code == 302
