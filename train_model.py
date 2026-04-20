import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error
import joblib

def train_and_save_model():
    print("Makine Öğrenmesi Modeli Eğitimi Başlıyor...\n")
    
    try:
        # 1. İşlenmiş veriyi yüklüyoruz
        df = pd.read_csv("processed_usd_try.csv", index_col='Date', parse_dates=True)
        
        # 2. X (Özellikler/Girdiler) ve y (Hedef/Çıktı) Ayrımı
        # Hedef sütunumuz olan 'Target_Next_Day' hariç her şeyi X'e veriyoruz
        X = df.drop(columns=['Target_Next_Day'])
        y = df['Target_Next_Day']
        
        # 3. Zaman Serisi Ayrımı (Train / Test Split)
        # Verinin %80'ini eğitim, son %20'sini test için sıralı şekilde bölüyoruz. 
        # ASLA RASTGELE BÖLMÜYORUZ!
        split_index = int(len(df) * 0.8)
        
        X_train = X.iloc[:split_index]
        X_test = X.iloc[split_index:]
        y_train = y.iloc[:split_index]
        y_test = y.iloc[split_index:]
        
        print(f"Eğitim Verisi: {len(X_train)} gün")
        print(f"Test Verisi (Gelecek Simülasyonu): {len(X_test)} gün\n")
        
        # 4. Modeli Tanımlama ve Eğitme
        model = LinearRegression()
        model.fit(X_train, y_train)
        
        # 5. Modeli Test Etme ve Hata Payını Ölçme
        # Eğitimde hiç görmediği son %20'lik veriyi sorup tahminlerini alıyoruz
        predictions = model.predict(X_test)
        
        # Gerçek değerler (y_test) ile tahminleri (predictions) karşılaştırıp Ortalama Mutlak Hata'yı (MAE) buluyoruz.
        mae = mean_absolute_error(y_test, predictions)
        
        print("--- MODEL PERFORMANSI ---")
        # Örnek: MAE 0.15 çıkarsa, modelin tahminleri ortalama 15 kuruş sapıyor demektir.
        print(f"Ortalama Mutlak Hata (MAE): {mae:.4f} TL") 
        
        # 6. Modeli Kaydetme (Dondurma)
        # Eğitilmiş bu beyni API'de kullanmak üzere bir dosyaya kaydediyoruz
        joblib.dump(model, "usd_try_model.joblib")
        print("\nBAŞARILI: Model eğitildi ve 'usd_try_model.joblib' olarak kaydedildi.")
        
    except FileNotFoundError:
        print("HATA: 'processed_usd_try.csv' dosyası bulunamadı. Önce Aşama 2'yi tamamlayın.")
    except Exception as e:
        print(f"BEKLENMEYEN HATA: {e}")

if __name__ == "__main__":
    train_and_save_model()