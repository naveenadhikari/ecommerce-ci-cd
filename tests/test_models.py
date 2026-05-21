import pytest
from app import create_app
from app.models import db, Product, Order

@pytest.fixture
def app():
    app = create_app({
        'TESTING': True,
        'SQLALCHEMY_DATABASE_URI': 'sqlite:///:memory:'
    })
    with app.app_context():
        db.create_all()
        yield app
        db.drop_all()

@pytest.fixture
def client(app):
    return app.test_client()

def test_product_creation(app):
    with app.app_context():
        product = Product(name='Laptop', price=999.99, stock=10)
        db.session.add(product)
        db.session.commit()
        assert product.id is not None
        assert product.name == 'Laptop'

def test_product_to_dict(app):
    with app.app_context():
        product = Product(name='Phone', price=499.99, stock=5)
        db.session.add(product)
        db.session.commit()
        d = product.to_dict()
        assert d['name'] == 'Phone'
        assert d['price'] == 499.99

def test_order_creation(app):
    with app.app_context():
        product = Product(name='Tablet', price=299.99, stock=3)
        db.session.add(product)
        db.session.commit()
        order = Order(product_id=product.id, quantity=2)
        db.session.add(order)
        db.session.commit()
        assert order.status == 'pending'