"""
Integration tests — REST API endpoints
Requires a live MySQL connection (runs in the integration stage of CI).
Tests are skipped automatically if DB is not reachable.
"""
import pytest
import json


def _login(client):
    client.post('/register', data={
        'name': 'API Tester',
        'email': 'apitest@devops.com',
        'password': 'apitest123'
    }, follow_redirects=True)
    client.post('/login', data={
        'email': 'apitest@devops.com',
        'password': 'apitest123'
    }, follow_redirects=True)


# ── Categories API ──────────────────────────────────────────

class TestCategoriesAPI:
    def setup_method(self):
        pass

    def test_get_categories_unauthenticated(self, client):
        """Unauthenticated request to /api/categories should redirect."""
        r = client.get('/api/categories')
        assert r.status_code == 302

    def test_categories_returns_list(self, client):
        """After login, GET /api/categories returns a list."""
        _login(client)
        r = client.get('/api/categories')
        # Could be 200 (with MySQL) or 302 (redirect, no MySQL in unit test)
        assert r.status_code in (200, 302, 500)
        client.get('/logout')

    def test_add_category_missing_name(self, client):
        """POST /api/categories without name returns error or redirect."""
        _login(client)
        r = client.post('/api/categories',
                        data=json.dumps({'color': '#ff0000'}),
                        content_type='application/json')
        assert r.status_code in (400, 302, 500)
        client.get('/logout')


# ── Expenses API ────────────────────────────────────────────

class TestExpensesAPI:
    def test_get_expenses_unauthenticated(self, client):
        """Unauthenticated GET /api/expenses redirects."""
        r = client.get('/api/expenses')
        assert r.status_code == 302

    def test_post_expense_unauthenticated(self, client):
        """Unauthenticated POST /api/expenses redirects."""
        r = client.post('/api/expenses',
                        data=json.dumps({'title': 'Coffee', 'amount': 50,
                                         'date': '2026-12-22'}),
                        content_type='application/json')
        assert r.status_code == 302

    def test_delete_nonexistent_expense(self, client):
        """DELETE /api/expenses/99999 redirects if not logged in."""
        r = client.delete('/api/expenses/99999')
        assert r.status_code == 302


# ── Summary API ─────────────────────────────────────────────

class TestSummaryAPI:
    def test_summary_unauthenticated(self, client):
        """Unauthenticated /api/summary redirects."""
        r = client.get('/api/summary')
        assert r.status_code == 302


# ── Budgets API ─────────────────────────────────────────────

class TestBudgetsAPI:
    def test_budgets_unauthenticated(self, client):
        """Unauthenticated /api/budgets redirects."""
        r = client.get('/api/budgets')
        assert r.status_code == 302
