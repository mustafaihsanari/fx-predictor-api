import pandas as pd

def preprocess_data():
    print("Veri ön işleme ve Öznitelik Mühendisliği başlıyor...")
    
    try:
        # 1. Aşama 1'de indirdiğimiz ham veriyi okuyoruz (Tarih sütununu indeks yaparak)
        df = pd.read_csv("historical_usd_try.csv", index_col='Date', parse_dates=True)
        
        # 2. ÖZNİTELİK MÜHENDİSLİĞİ (Feature Engineering)
        # Modelin "trend" kavramını anlaması için hareketli ortalamalar ekliyoruz
        df['MA_7'] = df['USD_TRY_Close'].rolling(window=7).mean() # Son 7 günün ortalaması
        df['MA_30'] = df['USD_TRY_Close'].rolling(window=30).mean() # Son 30 günün ortalaması
        
        # Model dünü ve evvelsi günü bilmeli
        df['Lag_1'] = df['USD_TRY_Close'].shift(1) # 1 gün önceki (Dünkü) kapanış fiyatı
        df['Lag_2'] = df['USD_TRY_Close'].shift(2) # 2 gün önceki kapanış fiyatı
        
        # 3. HEDEF SÜTUN (Target / y)
        # Modelin tahmin etmeye çalışacağı şey "Yarının Fiyatı". 
        # Mevcut fiyatı 1 gün yukarı (geriye) kaydırırsak, o satırın yanına "yarının" fiyatı gelmiş olur.
        df['Target_Next_Day'] = df['USD_TRY_Close'].shift(-1)
        
        # 4. VERİ TEMİZLİĞİ
        # Geçmişe dönük (MA_30 gibi) hesaplamalar yaptığımız için ilk 30 günde hesaplanamayan boşluklar (NaN) oluştu.
        # Ayrıca en son satırın "yarını" olmadığı için o da NaN oldu.
        # DİKKAT: Makine öğrenmesi algoritmaları NaN değerlerden nefret eder ve anında çöker. Bunları siliyoruz.
        df.dropna(inplace=True)
        
        # 5. İşlenmiş veriyi kaydetme
        df.to_csv("processed_usd_try.csv")
        
        print("\n--- ÖN İŞLEME BAŞARILI ---")
        print(f"Eğitime hazır, temizlenmiş veri satır sayısı: {len(df)}")
        print("\nModele verilecek sütunlar:")
        print(df.columns.tolist())
        print("\nİşlenmiş veri 'processed_usd_try.csv' olarak kaydedildi.")
        
    except FileNotFoundError:
        print("KRİTİK HATA: 'historical_usd_try.csv' dosyası bulunamadı. Önce Aşama 1'i tamamladığından emin ol.")
    except Exception as e:
        print(f"BEKLENMEYEN HATA: {e}")

if __name__ == "__main__":
    preprocess_data()