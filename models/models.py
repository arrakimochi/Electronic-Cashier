"""
Model database SQLAlchemy untuk Electronic POS System
"""
from datetime import datetime
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


class Admin(db.Model):
    __tablename__ = 'admin'
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)


class Product(db.Model):
    __tablename__ = 'product'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    brand = db.Column(db.String(60), nullable=False)
    category = db.Column(db.String(60), nullable=False)
    price = db.Column(db.Float, nullable=False, default=0)
    discount_percent = db.Column(db.Float, default=0)
    discount_nominal = db.Column(db.Float, default=0)
    stock = db.Column(db.Integer, default=0)
    image = db.Column(db.String(200))
    flash_sale = db.Column(db.Boolean, default=False)
    flash_sale_end = db.Column(db.DateTime, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    @property
    def final_price(self):
        """Harga setelah diskon persen & nominal."""
        price = self.price or 0
        if self.discount_percent:
            price -= price * self.discount_percent / 100
        if self.discount_nominal:
            price -= self.discount_nominal
        return max(price, 0)

    @property
    def discount_amount(self):
        return max((self.price or 0) - self.final_price, 0)

    @property
    def is_flash_active(self):
        if not self.flash_sale:
            return False
        if not self.flash_sale_end:
            return True
        return self.flash_sale_end > datetime.utcnow()

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'brand': self.brand,
            'category': self.category,
            'price': self.price,
            'discount_percent': self.discount_percent,
            'discount_nominal': self.discount_nominal,
            'final_price': self.final_price,
            'discount_amount': self.discount_amount,
            'stock': self.stock,
            'image': self.image,
            'flash_sale': self.is_flash_active,
            'flash_sale_end': self.flash_sale_end.isoformat() if self.flash_sale_end else None,
        }


class Promo(db.Model):
    __tablename__ = 'promo'
    id = db.Column(db.Integer, primary_key=True)
    code = db.Column(db.String(50), unique=True, nullable=False)
    discount_percent = db.Column(db.Float, default=0)
    discount_nominal = db.Column(db.Float, default=0)
    min_purchase = db.Column(db.Float, default=0)
    active = db.Column(db.Boolean, default=True)


class Transaction(db.Model):
    __tablename__ = 'transaction'
    id = db.Column(db.Integer, primary_key=True)
    invoice = db.Column(db.String(50), unique=True, nullable=False)
    customer = db.Column(db.String(100), default='Umum')
    subtotal = db.Column(db.Float, default=0)
    discount = db.Column(db.Float, default=0)
    promo_code = db.Column(db.String(50))
    promo_discount = db.Column(db.Float, default=0)
    tax = db.Column(db.Float, default=0)
    grand_total = db.Column(db.Float, default=0)
    payment_method = db.Column(db.String(50))
    installment = db.Column(db.Integer, default=1)
    installment_per_month = db.Column(db.Float, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    items = db.relationship('TransactionItem', backref='transaction',
                            cascade='all, delete-orphan')


class TransactionItem(db.Model):
    __tablename__ = 'transaction_item'
    id = db.Column(db.Integer, primary_key=True)
    transaction_id = db.Column(db.Integer, db.ForeignKey('transaction.id'))
    product_id = db.Column(db.Integer, db.ForeignKey('product.id'))
    product_name = db.Column(db.String(120))
    price = db.Column(db.Float)
    qty = db.Column(db.Integer)
    subtotal = db.Column(db.Float)


class Testimonial(db.Model):
    __tablename__ = 'testimonial'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    rating = db.Column(db.Integer, default=5)
    comment = db.Column(db.Text, nullable=False)
    photo = db.Column(db.String(200))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)