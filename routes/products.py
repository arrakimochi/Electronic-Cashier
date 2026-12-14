"""
Route produk: CRUD, sort, search, pagination, promo, testimoni.
"""
import os
import uuid
from datetime import datetime
from flask import (Blueprint, render_template, request, redirect, url_for,
                   session, flash, jsonify, current_app)
from werkzeug.utils import secure_filename
from models.models import db, Product, Promo, Testimonial
from utils.helpers import login_required

products_bp = Blueprint('products', __name__)

ALLOWED_EXT = {'png', 'jpg', 'jpeg', 'gif', 'webp'}
SORT_MAP = {
    'price_asc': Product.price.asc(),
    'price_desc': Product.price.desc(),
    'name_asc': Product.name.asc(),
    'name_desc': Product.name.desc(),
    'brand': Product.brand.asc(),
    'category': Product.category.asc(),
    'flash_sale': Product.flash_sale.desc(),
    'discount': Product.discount_percent.desc(),
}


def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXT


@products_bp.route('/products')
@login_required
def list_products():
    q = request.args.get('q', '').strip()
    sort = request.args.get('sort', 'name_asc')
    page = int(request.args.get('page', 1))
    per_page = 8

    query = Product.query
    if q:
        like = f"%{q}%"
        query = query.filter(
            db.or_(Product.name.ilike(like),
                   Product.brand.ilike(like),
                   Product.category.ilike(like))
        )

    order = SORT_MAP.get(sort, Product.name.asc())
    query = query.order_by(order)

    pagination = query.paginate(page=page, per_page=per_page, error_out=False)

    return render_template('products.html',
                           products=pagination.items,
                           pagination=pagination,
                           q=q,
                           sort=sort,
                           now=datetime.utcnow())


@products_bp.route('/products/add', methods=['POST'])
@login_required
def add_product():
    try:
        name = request.form.get('name', '').strip()
        brand = request.form.get('brand', '').strip()
        category = request.form.get('category', '').strip()
        price = float(request.form.get('price', 0) or 0)
        discount_percent = float(request.form.get('discount_percent', 0) or 0)
        discount_nominal = float(request.form.get('discount_nominal', 0) or 0)
        stock = int(request.form.get('stock', 0) or 0)
        flash_sale = request.form.get('flash_sale') == 'on'
        flash_hours = int(request.form.get('flash_hours', 0) or 0)

        if not name or not brand or not category or price <= 0:
            flash('Semua field wajib diisi dengan benar!', 'danger')
            return redirect(url_for('products.list_products'))

        # Handle upload
        image_file = request.files.get('image')
        filename = None
        if image_file and image_file.filename and allowed_file(image_file.filename):
            safe = secure_filename(image_file.filename)
            filename = f"{uuid.uuid4().hex[:8]}_{safe}"
            image_file.save(os.path.join(current_app.config['UPLOAD_FOLDER'], filename))

        product = Product(
            name=name, brand=brand, category=category,
            price=price, discount_percent=discount_percent,
            discount_nominal=discount_nominal, stock=stock,
            image=filename, flash_sale=flash_sale,
            flash_sale_end=(datetime.utcnow().replace(microsecond=0)
                            + __import__('datetime').timedelta(hours=flash_hours))
            if flash_sale and flash_hours > 0 else None,
        )
        db.session.add(product)
        db.session.commit()
        flash(f'Produk "{name}" berhasil ditambahkan!', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Gagal menambah produk: {e}', 'danger')

    return redirect(url_for('products.list_products'))


@products_bp.route('/products/delete/<int:pid>', methods=['POST'])
@login_required
def delete_product(pid):
    p = Product.query.get_or_404(pid)
    db.session.delete(p)
    db.session.commit()
    flash('Produk berhasil dihapus.', 'success')
    return redirect(url_for('products.list_products'))


@products_bp.route('/promo/validate', methods=['POST'])
@login_required
def validate_promo():
    """AJAX: validasi kode promo terhadap subtotal."""
    data = request.get_json() or {}
    code = (data.get('code') or '').strip().upper()
    subtotal = float(data.get('subtotal', 0) or 0)

    promo = Promo.query.filter_by(code=code, active=True).first()
    if not promo:
        return jsonify({'valid': False, 'message': 'Kode promo tidak valid'})
    if subtotal < promo.min_purchase:
        return jsonify({
            'valid': False,
            'message': f'Minimal belanja Rp {int(promo.min_purchase):,}'.replace(',', '.')
        })

    discount = 0
    if promo.discount_percent:
        discount = subtotal * promo.discount_percent / 100
    elif promo.discount_nominal:
        discount = promo.discount_nominal

    return jsonify({
        'valid': True,
        'code': promo.code,
        'discount': round(discount, 2),
        'message': f'Promo diterapkan! Hemat Rp {int(discount):,}'.replace(',', '.')
    })


# ---------- Testimoni ----------
@products_bp.route('/testimonial')
@login_required
def testimonial():
    items = Testimonial.query.order_by(Testimonial.created_at.desc()).all()
    return render_template('testimonial.html', testimonials=items)


@products_bp.route('/testimonial/add', methods=['POST'])
@login_required
def add_testimonial():
    name = request.form.get('name', '').strip()
    rating = int(request.form.get('rating', 5))
    comment = request.form.get('comment', '').strip()

    if not name or not comment:
        flash('Nama dan komentar wajib diisi!', 'danger')
        return redirect(url_for('products.testimonial'))

    db.session.add(Testimonial(name=name, rating=rating, comment=comment))
    db.session.commit()
    flash('Terima kasih atas testimoni Anda!', 'success')
    return redirect(url_for('products.testimonial'))