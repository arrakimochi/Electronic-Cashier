"""
Route dashboard: statistik, grafik penjualan, produk terlaris.
"""
from datetime import datetime, timedelta
from flask import Blueprint, render_template
from sqlalchemy import func
from models.models import db, Product, Transaction, TransactionItem
from utils.helpers import login_required

dashboard_bp = Blueprint('dashboard', __name__)


@dashboard_bp.route('/')
@login_required
def index():
    total_products = Product.query.count()
    total_transactions = Transaction.query.count()
    total_revenue = db.session.query(func.coalesce(func.sum(Transaction.grand_total), 0)).scalar()
    total_items_sold = db.session.query(func.coalesce(func.sum(TransactionItem.qty), 0)).scalar()

    # Produk terlaris (5 besar)
    top_products = db.session.query(
        TransactionItem.product_name,
        func.sum(TransactionItem.qty).label('sold')
    ).group_by(TransactionItem.product_name)\
     .order_by(func.sum(TransactionItem.qty).desc()).limit(5).all()

    # Grafik penjualan 7 hari terakhir
    labels, data = [], []
    today = datetime.utcnow().date()
    for i in range(6, -1, -1):
        day = today - timedelta(days=i)
        total = db.session.query(func.coalesce(func.sum(Transaction.grand_total), 0))\
            .filter(func.date(Transaction.created_at) == day).scalar()
        labels.append(day.strftime('%d %b'))
        data.append(float(total))

    recent = Transaction.query.order_by(Transaction.created_at.desc()).limit(5).all()

    return render_template('index.html',
                           total_products=total_products,
                           total_transactions=total_transactions,
                           total_revenue=total_revenue,
                           total_items_sold=total_items_sold,
                           top_products=top_products,
                           chart_labels=labels,
                           chart_data=data,
                           recent=recent)