# 1. Gunakan image Python resmi sebagai dasar
FROM python:3.9-slim

# 2. Tentukan direktori kerja di dalam kontainer
WORKDIR /app

# 3. Salin file kebutuhan library
COPY requirements.txt .

# 4. Instal library (Docker akan mendownload ini ke dalam kontainer)
RUN pip install --no-cache-dir -r requirements.txt

# 5. Salin semua file dari folder laptop Anda ke dalam folder /app di Docker
# Titik pertama (.) artinya 'sumber di laptop', titik kedua (.) artinya 'tujuan di Docker'
COPY . .

# 6. Port Flask
EXPOSE 5000

# 7. Perintah menjalankan aplikasi
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "app:app"]