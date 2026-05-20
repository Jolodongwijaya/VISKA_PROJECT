import os

class Config:
    # Menggunakan environment variable lebih aman, tapi fallback ke string rahasia untuk development
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'rahasia_negara_kastengel_super_aman'
    
    # Path absolut agar SQLite tidak bingung naruh file databasenya
    BASE_DIR = os.path.abspath(os.path.dirname(__file__))
    # SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or \
    #     'sqlite:///' + os.path.join(BASE_DIR, 'database_kastengel.db')
    
    # SUDAH DIGANTI: Mengarah ke MySQL (viska_db) menggunakan PyMySQL
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or \
        'mysql+pymysql://u2vnz6kxr0rcasn6:ilwUupeJiSQc7mb7TNbo@bqncof4no9cipvccn80g-mysql.services.clever-cloud.com:3306/bqncof4no9cipvccn80g'

    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # Konfigurasi Upload
    UPLOAD_FOLDER = os.path.join(BASE_DIR, 'app/static/uploads')
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg'}
    MAX_CONTENT_LENGTH = 5 * 1024 * 1024  # Batasi ukuran file maksimal 5MB agar RAM aman