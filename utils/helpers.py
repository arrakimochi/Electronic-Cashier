"""
Utility helpers: auth, invoice, perhitungan total.
"""
import random
import string
from datetime import datetime
from functools import wraps
from flask import session, redirect, url_for, flash


def login_required(f):
    """Decorator: hanya admin yang sudah login yang bisa akses."""
    @wraps(f)
    def wrapper(*args, **kwargs):
        if 'admin_id' not in session:
            flash('Silakan login terlebih dahulu.', 'warning')
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return wrapper


def generate_invoice():
    """Format: INV-YYYYMMDD-HHMMSS-XXX"""
    now = datetime.now()
    rand = ''.join(random.choices(string.digits, k=3))
    return f"INV-{now.strftime('%Y%m%d-%H%M%S')}-{rand}"


PPN_RATE = 0.11  # PPN 11%


def hitung_total(items, promo=None):
    """
    Hitung subtotal, diskon produk, diskon promo, PPN, grand total.
    items = list of dict: {price, qty, discount}
    """
    subtotal = 0
    total_discount = 0
    for it in items:
        harga_asli = it['price'] * it['qty']
        diskon = (it.get('discount', 0)) * it['qty']
        subtotal += harga_asli
        total_discount += diskon

    subtotal_setelah_diskon = subtotal - total_discount
    promo_discount = 0

    if promo:
        if promo.discount_percent:
            promo_discount = subtotal_setelah_diskon * promo.discount_percent / 100
        elif promo.discount_nominal:
            promo_discount = promo.discount_nominal

    dasar_ppn = max(subtotal_setelah_diskon - promo_discount, 0)
    tax = dasar_ppn * PPN_RATE
    grand_total = dasar_ppn + tax

    return {
        'subtotal': round(subtotal, 2),
        'total_discount': round(total_discount, 2),
        'promo_discount': round(promo_discount, 2),
        'tax': round(tax, 2),
        'grand_total': round(grand_total, 2),
    }