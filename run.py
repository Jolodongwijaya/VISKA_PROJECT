from app import create_app, db
from app.models import User
import os

app = create_app()

# Membuat folder uploads jika belum ada dan inisialisasi database awal
with app.app_context():
    if not os.path.exists(app.config['UPLOAD_FOLDER']):
        os.makedirs(app.config['UPLOAD_FOLDER'])
    
    db.create_all()
    
    # Inisialisasi akun default (dengan password yang di-hash!)
    if not User.query.filter_by(username='owner').first():
        print("⚙️ Membuat user default...")
        owner_user = User(username='owner', role='Owner')
        owner_user.set_password('123') # Password akan dienkripsi
        
        staff_user = User(username='staff', role='Staff')
        staff_user.set_password('123')
        
        db.session.add(owner_user)
        db.session.add(staff_user)
        db.session.commit()
        print("✅ User 'staff' dan 'owner' berhasil dibuat dengan aman!")

if __name__ == '__main__':
    # Ubah menjadi host 0.0.0.0 dan port 7860
    app.run(host='0.0.0.0', port=7860, debug=False)