"""
app.py
Entry point aplikasi Electronic POS System
"""
import os
from datetime import datetime, timedelta
from flask import Flask
from models.models import db, Admin, Product, Promo, Testimonial

def create_app():
    app = Flask(__name__)
    # Konfigurasi utama
    app.config['SECRET_KEY'] = 'electronic-pos-secret-key-2025'
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['UPLOAD_FOLDER'] = os.path.join('static', 'images')
    app.config['MAX_CONTENT_LENGTH'] = 5 * 1024 * 1024  # 5MB

    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

    db.init_app(app)

    # Register blueprint
    from routes.auth import auth_bp
    from routes.products import products_bp
    from routes.transactions import transactions_bp
    from routes.dashboard import dashboard_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(products_bp)
    app.register_blueprint(transactions_bp)
    app.register_blueprint(dashboard_bp)

    with app.app_context():
        db.create_all()
        seed_data()

    return app


def seed_data():
    """Seed data awal (admin, produk, promo, testimoni)."""
    # Admin default
    if not Admin.query.first():
        db.session.add(Admin(username='admin', password='admin123'))

    # Promo default
    if not Promo.query.first():
        promos = [
            Promo(code='WELCOME10', discount_percent=10, min_purchase=100000),
            Promo(code='HEMAT20', discount_percent=20, min_purchase=500000),
            Promo(code='MAHASISWA', discount_percent=15, min_purchase=200000),
            Promo(code='NEWUSER', discount_nominal=50000, min_purchase=300000),
        ]
        db.session.add_all(promos)

    # Produk contoh
    if not Product.query.first():
        now = datetime.utcnow()
        products = [
            Product(name='Samsung Galaxy S24', brand='Samsung', category='Elektronik',
                    price=12000000, discount_percent=10, stock=15, flash_sale=True,
                    flash_sale_end=now + timedelta(hours=12)),
            Product(name='Xiaomi Redmi Note 13', brand='Xiaomi', category='Elektronik',
                    price=3200000, discount_percent=15, stock=20, flash_sale=True,
                    flash_sale_end=now + timedelta(hours=6)),
            Product(name='ASUS ROG Strix G16', brand='Asus', category='Laptop',
                    price=18500000, discount_nominal=1500000, stock=5),
            Product(name='Apple MacBook Air M2', brand='Apple', category='Laptop',
                    price=16500000, discount_percent=5, stock=8),
            Product(name='Lenovo ThinkPad X1', brand='Lenovo', category='Laptop',
                    price=21000000, stock=4),
            Product(name='Logitech MX Master 3S', brand='Logitech', category='Mouse',
                    price=1350000, discount_percent=10, stock=30, flash_sale=True,
                    flash_sale_end=now + timedelta(hours=24)),
            Product(name='Logitech MX Keys', brand='Logitech', category='Keyboard',
                    price=1500000, stock=25),
            Product(name='Monitor LG UltraWide 34"', brand='LG', category='Monitor',
                    price=6500000, discount_nominal=500000, stock=10),
            Product(name='Printer Epson L3250', brand='Epson', category='Printer',
                    price=2800000, stock=12),
            Product(name='Headset Sony WH-1000XM5', brand='Sony', category='Aksesoris',
                    price=4500000, discount_percent=12, stock=18, flash_sale=True,
                    flash_sale_end=now + timedelta(hours=8)),
        ]
        db.session.add_all(products)

    # Testimoni contoh
    if not Testimonial.query.first():
        testimonials = [
            Testimonial(name='Andi Pratama', rating=5,
                        comment='Pelayanan cepat, produk original, recommended!'),
            Testimonial(name='Siti Nurhaliza', rating=4,
                        comment='Harga bersaing dan pengiriman cepat.'),
            Testimonial(name='Budi Santoso', rating=5,
                        comment='Flash sale-nya mantap, dapat diskon besar.'),
        ]
        db.session.add_all(testimonials)

    db.session.commit()


app = create_app()

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)