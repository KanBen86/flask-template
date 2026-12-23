"""Integration tests for public / static pages."""


class TestStaticPages:
    def test_index_renders(self, client):
        r = client.get('/')
        assert r.status_code == 200
        assert b'Your Flask application is ready.' in r.data

    def test_health_check_returns_healthy(self, client):
        r = client.get('/health')
        assert r.status_code == 200
        data = r.get_json()
        assert data['status'] == 'healthy'
        assert data['environment'] == 'testing'
