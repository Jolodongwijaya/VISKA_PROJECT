from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, current_user
from app.models import User
from app import db

# Mendefinisikan blueprint dengan nama 'auth'
auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('main.dashboard') if current_user.role == 'Owner' else url_for('main.scan'))

    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        user = User.query.filter_by(username=username).first()
        
        # Validasi menggunakan fungsi hash yang aman
        if user and user.check_password(password):
            login_user(user)
            if user.role == 'Owner':
                return redirect(url_for('main.dashboard')) # Nanti kita buat rute main.dashboard
            else:
                return redirect(url_for('main.scan')) # Nanti kita buat rute main.scan
        else:
            flash('Login Gagal. Cek username atau password.', 'danger')
            
    return render_template('auth/login.html')

@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('main.dashboard') if current_user.role == 'Owner' else url_for('main.scan'))

    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        role = request.form.get('role')
        
        existing_user = User.query.filter_by(username=username).first()
        if existing_user:
            flash('Username sudah digunakan. Silakan pilih yang lain.', 'warning')
            return redirect(url_for('auth.register'))
            
        new_user = User(username=username, role=role)
        new_user.set_password(password) # Password dienkripsi di sini!
        db.session.add(new_user)
        db.session.commit()
        
        flash('Akun berhasil dibuat! Silakan masuk sistem.', 'success')
        return redirect(url_for('auth.login'))
        
    return render_template('auth/register.html')

@auth_bp.route('/logout')
def logout():
    logout_user()
    return redirect(url_for('auth.login'))