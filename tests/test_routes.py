import pytest
from app import create_app
from app.models import db, Product

@pytest.fixture
def client():
    app = create_app({
        'TESTING': True,
        'SQLALCHEMY_DATABASE_URI': 'sqlite:///:memory:'
    })
    with app.app_context():
        db.create_all()
        yield app.test_client()
        db.drop_all()

def test_health_check(client):
    response = client.get('/api/health')
    assert response.status_code == 200
    assert response.json['status'] == 'healthy'

def test_get_products_empty(client):
    response = client.get('/api/products')
    assert response.status_code == 200
    assert response.json == []

def test_create_product(client):
    response = client.post('/api/products',
        json={'name': 'Keyboard', 'price': 79.99, 'stock': 20})
    assert response.status_code == 201
    assert response.json['name'] == 'Keyboard'

def test_create_product_missing_fields(client):
    response = client.post('/api/products', json={'name': 'Broken'})
    assert response.status_code == 400

def test_create_order_insufficient_stock(client):
    client.post('/api/products',
        json={'name': 'Mouse', 'price': 29.99, 'stock': 1})
    response = client.post('/api/orders',
        json={'product_id': 1, 'quantity': 99})
    assert response.status_code == 400
    assert 'insufficient stock' in response.json['error']