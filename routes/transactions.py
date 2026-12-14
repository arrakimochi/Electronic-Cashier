"""
Route keranjang, checkout, riwayat transaksi, export.
"""
import io
import csv
from datetime import datetime
from flask import (Blueprint, render_template, request, redirect, url_for,
                   session, flash, jsonify, Response)
from models.models import db, Product, Promo, Transaction, TransactionItem
from utils.helpers import login_required, hitung_total, generate_invoice

transactions_bp = Blueprint('transactions', __name__)

PAYMENT_METHODS = ['Tunai', 'QRIS', 'Transfer Bank', 'Debit', 'Kredit',
                   'OVO', 'GoPay', 'DANA', 'ShopeePay']
INSTALLMENTS = [1, 3, 6, 12, 24]


def get_cart():
    return session.get('cart', [])


def save_cart(cart):
    session['cart'] = cart
    session.modified = True


def cart_detail():
    """Bangun rincian cart dari session (id + qty)."""
    cart = get_cart()
    items = []
    for entry in cart:
        product = Product.query.get(entry['id'])
        if not product:
            continue
        qty = entry['qty']
        items.append({
            'product': product,
            'qty': qty,
            'price': product.final_price,
            'discount': product.discount_amount,
            'line_total': product.final_price * qty,
        })
    return items


@transactions_bp.route('/checkout')
@login_required
def checkout():
    items = cart_detail()
    totals = hitung_total([{'price': i['product'].price,
                            'qty': i['qty'],
                            'discount': i['discount']} for i in items])
    return render_template('checkout.html',
                           items=items,
                           totals=totals,
                           payment_methods=PAYMENT_METHODS,
                           installments=INSTALLMENTS)


@transactions_bp.route('/cart/add/<int:pid>', methods=['POST'])
@login_required
def add_to_cart(pid):
    product = Product.query.get_or_404(pid)
    if product.stock <= 0:
        return jsonify({'success': False, 'message': 'Stok habis'})

    cart = get_cart()
    for entry in cart:
        if entry['id'] == pid:
            entry['qty'] += 1
            save_cart(cart)
            return jsonify({'success': True, 'message': 'Jumlah ditambah'})
    cart.append({'id': pid, 'qty': 1})
    save_cart(cart)
    return jsonify({'success': True, 'message': 'Ditambahkan ke keranjang'})


@transactions_bp.route('/cart/update/<int:pid>', methods=['POST'])
@login_required
def update_cart(pid):
    data = request.get_json() or {}
    qty = int(data.get('qty', 1))
    cart = get_cart()
    for entry in cart:
        if entry['id'] == pid:
            if qty <= 0:
                cart.remove(entry)
            else:
                entry['qty'] = qty
            break
    save_cart(cart)
    return jsonify({'success': True})


@transactions_bp.route('/cart/remove/<int:pid>', methods=['POST'])
@login_required
def remove_from_cart(pid):
    cart = [e for e in get_cart() if e['id'] != pid]
    save_cart(cart)
    return jsonify({'success': True})


@transactions_bp.route('/cart/clear', methods=['POST'])
@login_required
def clear_cart():
    save_cart([])
    return jsonify({'success': True})


@transactions_bp.route('/checkout/process', methods=['POST'])
@login_required
def process_checkout():
    items = cart_detail()
    if not items:
        flash('Keranjang masih kosong!', 'warning')
        return redirect(url_for('transactions.checkout'))

    customer = request.form.get('customer', 'Umum').strip() or 'Umum'
    payment_method = request.form.get('payment_method', 'Tunai')
    installment = int(request.form.get('installment', 1))
    promo_code = request.form.get('promo_code', '').strip().upper()

    totals = hitung_total([{'price': i['product'].price,
                            'qty': i['qty'],
                            'discount': i['discount']} for i in items])

    promo = None
    if promo_code:
        promo = Promo.query.filter_by(code=promo_code, active=True).first()
        if promo and totals['subtotal'] >= promo.min_purchase:
            if promo.discount_percent:
                totals['promo_discount'] = round(
                    totals['subtotal'] * promo.discount_percent / 100, 2)
            elif promo.discount_nominal:
                totals['promo_discount'] = promo.discount_nominal
            dasar = max(totals['subtotal'] - totals['total_discount']
                        - totals['promo_discount'], 0)
            totals['tax'] = round(dasar * 0.11, 2)
            totals['grand_total'] = round(dasar + totals['tax'], 2)

    trx = Transaction(
        invoice=generate_invoice(),
        customer=customer,
        subtotal=totals['subtotal'],
        discount=totals['total_discount'],
        promo_code=promo.code if promo else None,
        promo_discount=totals['promo_discount'],
        tax=totals['tax'],
        grand_total=totals['grand_total'],
        payment_method=payment_method,
        installment=installment,
        installment_per_month=round(totals['grand_total'] / installment, 2),
    )
    db.session.add(trx)
    db.session.flush()

    for i in items:
        db.session.add(TransactionItem(
            transaction_id=trx.id,
            product_id=i['product'].id,
            product_name=i['product'].name,
            price=i['product'].final_price,
            qty=i['qty'],
            subtotal=i['line_total'],
        ))
        i['product'].stock = max(i['product'].stock - i['qty'], 0)

    db.session.commit()
    save_cart([])
    flash(f'Transaksi {trx.invoice} berhasil!', 'success')
    return redirect(url_for('transactions.receipt', tid=trx.id))


@transactions_bp.route('/receipt/<int:tid>')
@login_required
def receipt(tid):
    trx = Transaction.query.get_or_404(tid)
    return render_template('receipt.html', trx=trx)


@transactions_bp.route('/transactions')
@login_required
def history():
    q = request.args.get('q', '').strip()
    page = int(request.args.get('page', 1))
    per_page = 10

    query = Transaction.query
    if q:
        query = query.filter(Transaction.invoice.ilike(f'%{q}%'))
    pagination = query.order_by(Transaction.created_at.desc())\
                      .paginate(page=page, per_page=per_page, error_out=False)

    return render_template('transactions.html',
                           transactions=pagination.items,
                           pagination=pagination, q=q)


@transactions_bp.route('/transactions/export/csv')
@login_required
def export_csv():
    rows = Transaction.query.order_by(Transaction.created_at.desc()).all()
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(['Invoice', 'Tanggal', 'Customer', 'Subtotal', 'Diskon',
                     'Promo', 'Pajak', 'Grand Total', 'Pembayaran', 'Cicilan'])
    for t in rows:
        writer.writerow([t.invoice, t.created_at.strftime('%Y-%m-%d %H:%M'),
                         t.customer, t.subtotal, t.discount, t.promo_discount,
                         t.tax, t.grand_total, t.payment_method, t.installment])
    return Response(output.getvalue(), mimetype='text/csv',
                    headers={'Content-Disposition': 'attachment;filename=transaksi.csv'})


@transactions_bp.route('/transactions/export/excel')
@login_required
def export_excel():
    from openpyxl import Workbook
    wb = Workbook()
    ws = wb.active
    ws.title = 'Transaksi'
    ws.append(['Invoice', 'Tanggal', 'Customer', 'Subtotal', 'Diskon',
               'Promo', 'Pajak', 'Grand Total', 'Pembayaran', 'Cicilan'])
    for t in Transaction.query.order_by(Transaction.created_at.desc()).all():
        ws.append([t.invoice, t.created_at.strftime('%Y-%m-%d %H:%M'),
                   t.customer, t.subtotal, t.discount, t.promo_discount,
                   t.tax, t.grand_total, t.payment_method, t.installment])
    buf = io.BytesIO()
    wb.save(buf)
    buf.seek(0)
    return Response(buf.read(),
                    mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
                    headers={'Content-Disposition': 'attachment;filename=transaksi.xlsx'})