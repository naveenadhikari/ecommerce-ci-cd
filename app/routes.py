from flask import Blueprint, jsonify, request
from .models import db, Product, Order

api = Blueprint('api', __name__)

@api.route('/health')
def health():
    return jsonify({'status': 'healthy', 'service': 'ecommerce-api'})

@api.route('/products', methods=['GET'])
def get_products():
    products = Product.query.all()
    return jsonify([p.to_dict() for p in products])

@api.route('/products', methods=['POST'])
def create_product():
    data = request.get_json()
    if not data or 'name' not in data or 'price' not in data:
        return jsonify({'error': 'name and price are required'}), 400
    product = Product(
        name=data['name'],
        price=data['price'],
        stock=data.get('stock', 0)
    )
    db.session.add(product)
    db.session.commit()
    return jsonify(product.to_dict()), 201

@api.route('/products/<int:id>', methods=['GET'])
def get_product(id):
    product = Product.query.get_or_404(id)
    return jsonify(product.to_dict())

@api.route('/orders', methods=['POST'])
def create_order():
    data = request.get_json()
    if not data or 'product_id' not in data or 'quantity' not in data:
        return jsonify({'error': 'product_id and quantity are required'}), 400
    product = Product.query.get_or_404(data['product_id'])
    if product.stock < data['quantity']:
        return jsonify({'error': 'insufficient stock'}), 400
    order = Order(product_id=data['product_id'], quantity=data['quantity'])
    product.stock -= data['quantity']
    db.session.add(order)
    db.session.commit()
    return jsonify(order.to_dict()), 201

@api.route('/orders', methods=['GET'])
def get_orders():
    orders = Order.query.all()
    return jsonify([o.to_dict() for o in orders])