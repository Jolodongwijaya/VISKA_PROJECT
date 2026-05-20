import os
import numpy as np
from tensorflow.keras.models import load_model
from tensorflow.keras.preprocessing import image

# Inisialisasi variabel global untuk model
MODEL_PATH = 'model_kastengel_final.keras'
model = None

# Aturan grading disesuaikan persis dengan 3 node output CNN kamu
GRADING_RULES = {
    0: {'label': 'Baik', 'css': 'success'},
    1: {'label': 'Cacat Bentuk', 'css': 'warning'},
    2: {'label': 'Cacat Warna', 'css': 'danger'}
}

def init_model():
    """Fungsi untuk memuat model saat aplikasi Flask pertama kali berjalan."""
    global model
    try:
        if os.path.exists(MODEL_PATH):
            model = load_model(MODEL_PATH)
            print(f"✅ Model '{MODEL_PATH}' berhasil dimuat!")
        else:
            print(f"⚠️ WARNING: File '{MODEL_PATH}' tidak ditemukan. Fitur prediksi off.")
    except Exception as e:
        print(f"❌ ERROR loading model: {e}")

def predict_kastengel(filepath):
    """
    Fungsi ini murni untuk data science: 
    menerima path gambar, melakukan preprocessing, dan mengembalikan hasil prediksi.
    """
    global model
    if model is None:
        return {'error': 'Model belum dimuat. Cek file .keras kamu.'}

    try:
        # Preprocessing orientasi data
        img = image.load_img(filepath, target_size=(224, 224))
        img_array = image.img_to_array(img)
        img_array = np.expand_dims(img_array, axis=0)
        img_array /= 255.0  # Normalisasi (rescaling)

        # Inferensi
        prediction = model.predict(img_array)
        class_idx = np.argmax(prediction[0])
        confidence = round(float(np.max(prediction[0])) * 100, 2)
        
        rule = GRADING_RULES.get(class_idx, {'label': 'Unknown', 'css': 'secondary'})
        
        return {
            'label': rule['label'],
            'css': rule['css'],
            'conf': confidence,
            'class_idx': class_idx
        }
    except Exception as e:
        print(f"Error saat prediksi gambar: {e}")
        return {'error': str(e)}