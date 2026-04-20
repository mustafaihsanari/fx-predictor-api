# Resmi ve hafif bir Python imajı kullanıyoruz
FROM python:3.11-slim

# Konteyner içindeki çalışma dizinimiz
WORKDIR /app

# Önce gereksinim dosyasını kopyala ve paketleri kur
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Şimdi tüm kodlarımızı ve model dosyamızı (joblib, csv vb.) kopyala
COPY . .

# FastAPI'nin çalışacağı portu dışarıya aç
EXPOSE 8000

# Sunucuyu başlatma komutu
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]