# Menggunakan sistem operasi Python ringan
FROM python:3.9-slim

# Menentukan folder kerja di dalam server
WORKDIR /app

# Meng-copy semua file dari laptopmu ke server
COPY . .

# Meng-install semua isi requirements.txt yang tadi kamu buat
RUN pip install --no-cache-dir -r requirements.txt

# Membuka jalur komunikasi khusus Hugging Face (Port 7860)
EXPOSE 7860

# Perintah untuk nge-run aplikasi
CMD ["python", "run.py"]