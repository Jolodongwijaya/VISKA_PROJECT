from datetime import datetime
import pytz
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from app import db, login_manager

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(150), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False) # Menggunakan hash password untuk keamanan
    role = db.Column(db.String(50), nullable=False)  # 'Staff' atau 'Owner'

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

class History(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    image_path = db.Column(db.String(300))
    quality_result = db.Column(db.String(50)) # Berisi: 'Baik', 'Cacat Bentuk', 'Cacat Warna'
    accuracy = db.Column(db.Float)
    grading_status = db.Column(db.String(50))  
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    
    # ORM Relationship untuk menghubungkan riwayat langsung ke data User/Staff
    user = db.relationship('User', backref='histories')

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))