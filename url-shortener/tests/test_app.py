import os
import tempfile
import pytest

from app import create_app


@pytest.fixture
def app():
    db_fd, db_path = tempfile.mkstemp(suffix='.db')
    application = create_app({'DATABASE': db_path, 'TESTING': True})
    yield application
    os.close(db_fd)
    os.unlink(db_path)


@pytest.fixture
def client(app):
    return app.test_client()


# ---------------------------------------------------------------------------
# Unit tests
# ---------------------------------------------------------------------------

def test_shorten_valid_url(client):
    response = client.post('/shorten', json={'url': 'https://example.com'})
    assert response.status_code == 201
    data = response.get_json()
    assert 'short_code' in data
    assert 'short_url' in data
    assert len(data['short_code']) == 6
    assert data['short_url'].endswith(data['short_code'])


def test_shorten_invalid_url_no_scheme(client):
    response = client.post('/shorten', json={'url': 'example.com'})
    assert response.status_code == 400
    assert 'error' in response.get_json()


def test_shorten_missing_url_body(client):
    response = client.post('/shorten', json={})
    assert response.status_code == 400
    assert 'error' in response.get_json()


def test_shorten_no_json_body(client):
    response = client.post('/shorten')
    assert response.status_code == 400
    assert 'error' in response.get_json()


def test_redirect_not_found(client):
    response = client.get('/nonexistent')
    assert response.status_code == 404


def test_stats_not_found(client):
    response = client.get('/stats/nonexistent')
    assert response.status_code == 404


# ---------------------------------------------------------------------------
# Integration test: shorten → redirect → stats
# ---------------------------------------------------------------------------

def test_full_flow(client):
    # 1. Shorten a URL
    shorten_resp = client.post('/shorten', json={'url': 'https://example.com/long-path'})
    assert shorten_resp.status_code == 201
    short_code = shorten_resp.get_json()['short_code']

    # 2. Redirect (follow_redirects=False so we capture the 302)
    redirect_resp = client.get(f'/{short_code}', follow_redirects=False)
    assert redirect_resp.status_code == 302
    assert redirect_resp.headers['Location'] == 'https://example.com/long-path'

    # 3. Stats — click count must be 1 after one redirect
    stats_resp = client.get(f'/stats/{short_code}')
    assert stats_resp.status_code == 200
    stats = stats_resp.get_json()
    assert stats['original_url'] == 'https://example.com/long-path'
    assert stats['short_code'] == short_code
    assert stats['clicks'] == 1
    assert 'created_at' in stats

    # 4. Another redirect → click count becomes 2
    client.get(f'/{short_code}', follow_redirects=False)
    stats2 = client.get(f'/stats/{short_code}').get_json()
    assert stats2['clicks'] == 2
