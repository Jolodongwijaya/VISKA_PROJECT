from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from app.models import User
from app import db

admin_bp = Blueprint('admin', __name__)

@admin_bp.route('/manajemen_akun', methods=['GET', 'POST'])
@login_required
def manajemen_akun():
    # 🌟 PROTEKSI BACKEND KETAT: Hanya Owner yang boleh masuk ke modul ini 🌟
    if current_user.role != 'Owner':
        return redirect(url_for('main.scan'))

    user_db = User.query.get(current_user.id)

    if request.method == 'POST':
        new_username = request.form.get('username')
        new_password = request.form.get('password')
        
        if not new_username:
            flash('Kolom username tidak boleh kosong!', 'warning')
            return redirect(url_for('admin.manajemen_akun'))
            
        # Cek jika username kembar dengan milik orang lain
        user_cek = User.query.filter(User.username == new_username, User.id != current_user.id).first()
        if user_cek:
            flash('Username sudah digunakan oleh akun lain.', 'danger')
            return redirect(url_for('admin.manajemen_akun'))

        user_db.username = new_username
        if new_password and new_password.strip() != "":
            user_db.set_password(new_password) # Password baru otomatis di-hash
            
        db.session.commit()
        flash('Kredensial berhasil diperbarui!', 'success')
        return redirect(url_for('admin.manajemen_akun'))
        
    all_users = User.query.all()
    return render_template('admin/manajemen_akun.html', users=all_users)

@admin_bp.route('/edit_user_admin/<int:user_id>', methods=['POST'])
@login_required
def edit_user_admin(user_id):
    # Proteksi keamanan rute aksi dari manipulasi URL method POST
    if current_user.role != 'Owner':
        flash('Anda tidak memiliki hak akses untuk fitur ini!', 'danger')
        return redirect(url_for('main.scan'))
        
    user_target = User.query.get(user_id)
    if user_target:
        admin_username = request.form.get('username')
        admin_password = request.form.get('password')
        
        if admin_username:
            user_target.username = admin_username
        if admin_password and admin_password.strip() != "":
            user_target.set_password(admin_password) # Enkripsi satu arah aktif
            
        db.session.commit()
        flash(f'Akun {user_target.username} berhasil diperbarui oleh Owner!', 'success')
    
    return redirect(url_for('admin.manajemen_akun'))

@admin_bp.route('/hapus_user_admin/<int:user_id>', methods=['GET'])
@login_required
def hapus_user_admin(user_id):
    if current_user.role != 'Owner':
        return redirect(url_for('main.scan'))
        
    # Mencegah Owner menghapus akun dirinya sendiri secara tidak sengaja
    if user_id == current_user.id:
        flash('Gagal! Anda tidak bisa menghapus akun utama Anda sendiri.', 'danger')
        return redirect(url_for('admin.manajemen_akun'))
        
    user_target = User.query.get(user_id)
    if user_target:
        nama_user = user_target.username
        db.session.delete(user_target)
        db.session.commit()
        flash(f'Akun {nama_user} telah dihapus permanen dari sistem!', 'success')
        
    return redirect(url_for('admin.manajemen_akun'))