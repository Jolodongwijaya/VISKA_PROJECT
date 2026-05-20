import os
from datetime import datetime
import pytz
from flask import Blueprint, render_template, request, redirect, url_for, flash, current_app
from flask_login import login_required, current_user
from werkzeug.utils import secure_filename

from app import db
from app.models import History
from app.services.cnn_inference import predict_kastengel

main_bp = Blueprint('main', __name__)

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in current_app.config['ALLOWED_EXTENSIONS']

@main_bp.route('/')
def index():
    return render_template('main/index.html')

@main_bp.route('/scan', methods=['GET', 'POST'])
@login_required
def scan():
    # Proteksi Role: Hanya Staff yang boleh ke halaman ini
    if current_user.role == 'Owner':
        return redirect(url_for('main.dashboard'))
    elif current_user.role != 'Staff':
        flash('Akses ditolak.', 'danger')
        return redirect(url_for('auth.login'))

    result = None
    if request.method == 'POST':
        if 'file' not in request.files:
            flash('Tidak ada file yang diunggah.', 'danger')
            return redirect(request.url)
        
        file = request.files['file']
        if file and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            filepath = os.path.join(current_app.config['UPLOAD_FOLDER'], filename)
            file.save(filepath)
            
            # --- PANGGIL SERVICE INFERENCE CNN ---
            pred_data = predict_kastengel(filepath)
            
            if 'error' in pred_data:
                flash(f"Error AI: {pred_data['error']}", 'danger')
            else:
                # Setup Waktu Indonesia Barat (WIB)
                tz_wib = pytz.timezone('Asia/Jakarta')
                waktu_wib_sekarang = datetime.now(tz_wib).replace(tzinfo=None)

                # Simpan ke Database
                new_scan = History(
                    image_path=filename,
                    quality_result=pred_data['label'],
                    accuracy=pred_data['conf'],
                    grading_status="-",  
                    timestamp=waktu_wib_sekarang, 
                    user_id=current_user.id
                )
                db.session.add(new_scan)
                db.session.commit()
                
                result = {
                    'image': filename,
                    'label': pred_data['label'],
                    'css': pred_data['css'],
                    'conf': pred_data['conf']
                }

    return render_template('main/scan.html', result=result)

@main_bp.route('/dashboard')
@login_required
def dashboard():
    # Proteksi Role: Hanya Owner yang boleh ke dashboard
    if current_user.role == 'Staff':
        return redirect(url_for('main.scan'))
        
    # Menghitung Statistik
    total_scan = History.query.count()
    grade_a_count = History.query.filter(History.quality_result.like('%Baik%')).count()
    grade_b_count = History.query.filter(History.quality_result.like('%Cacat Bentuk%')).count()
    grade_c_count = History.query.filter(History.quality_result.like('%Cacat Warna%')).count()
    
    # Filter & Pagination Orientasi Data
    start_date_str = request.args.get('start_date')
    end_date_str = request.args.get('end_date')
    filter_grade = request.args.get('filter_grade')
    page = request.args.get('page', 1, type=int)

    query = History.query

    if start_date_str:
        start_date = datetime.strptime(start_date_str, '%Y-%m-%d')
        query = query.filter(History.timestamp >= start_date)
        
    if end_date_str:
        end_date = datetime.strptime(end_date_str, '%Y-%m-%d').replace(hour=23, minute=59, second=59)
        query = query.filter(History.timestamp <= end_date)

    if filter_grade and filter_grade != 'all':
        query = query.filter(History.quality_result.like(f'%{filter_grade}%'))

    # Eksekusi dengan Pagination
    data_pagination = query.order_by(History.timestamp.desc()).paginate(page=page, per_page=10, error_out=False)
    
    return render_template('main/dashboard.html', 
                           total=total_scan, 
                           grade_a_count=grade_a_count, 
                           grade_b_count=grade_b_count,
                           grade_c_count=grade_c_count,
                           history=data_pagination.items,
                           pagination=data_pagination,
                           start_date=start_date_str,
                           end_date=end_date_str,
                           filter_grade=filter_grade)