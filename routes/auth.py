"""
Route autentikasi admin (login, logout).
"""
from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from models.models import Admin

auth_bp = Blueprint('auth', __name__)


@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if 'admin_id' in session:
        return redirect(url_for('dashboard.index'))

    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '').strip()

        if not username or not password:
            flash('Username dan password wajib diisi!', 'danger')
            return redirect(url_for('auth.login'))

        admin = Admin.query.filter_by(username=username).first()
        if admin and admin.password == password:
            session['admin_id'] = admin.id
            session['admin_name'] = admin.username
            flash(f'Selamat datang, {admin.username}!', 'success')
            return redirect(url_for('dashboard.index'))
        else:
            flash('Username atau password salah!', 'danger')

    return render_template('login.html')


@auth_bp.route('/logout')
def logout():
    session.clear()
    flash('Anda telah logout.', 'info')
    return redirect(url_for('auth.login'))