"""
Unit tests — Health check and static routes
"""


def test_health_check(client):
    """GET /health returns 200 with JSON status ok."""
    r = client.get('/health')
    assert r.status_code == 200
    data = r.get_json()
    assert data['status'] == 'ok'
    assert 'version' in data
    assert 'uptime' in data


def test_health_returns_json(client):
    """Health endpoint Content-Type is application/json."""
    r = client.get('/health')
    assert 'application/json' in r.content_type


def test_readiness_check(client):
    """GET /ready returns 200 when app is ready."""
    r = client.get('/ready')
    assert r.status_code in (200, 503)   # 503 if DB unreachable in CI
    data = r.get_json()
    assert 'database' in data


def test_metrics_endpoint(client):
    """GET /metrics returns plain text metrics."""
    r = client.get('/metrics')
    assert r.status_code == 200
    assert b'expense_tracker' in r.data or b'requests' in r.data
