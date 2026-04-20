import yfinance as yf
import pandas as pd

def fetch_historical_data():
    print("Yahoo Finance üzerinden geçmiş veriler çekiliyor...")
    print("Lütfen bekleyin...")
    
    # Finans dünyasında Dolar/TL'nin borsa sembolü USDTRY=X şeklindedir.
    ticker = "USDTRY=X"
    
    try:
        # Son 5 yılın ('5y'), günlük ('1d') verisini çekiyoruz.
        data = yf.download(ticker, period="5y", interval="1d")
        
        if data.empty:
            print("HATA: Veri çekilemedi. İnternet bağlantınızı kontrol edin.")
            return

        # Gelen veride Açılış, En Yüksek, En Düşük, Hacim gibi gereksiz kolonlar var.
        # Makine öğrenmesi modelimiz için sadece o günün "Kapanış" (Close) fiyatını alacağız.
        df = data[['Close']].copy()
        
        # Kolon adını daha anlaşılır yapalım
        df.columns = ['USD_TRY_Close']
        
        # Verinin içinde hafta sonları gibi boş (NaN) değerler olabilir. 
        # Sektörde 'Kapanış' fiyatı kayıpsız istenir. Boşlukları önceki günün değeriyle dolduruyoruz.
        df.ffill(inplace=True)
        
        # Veriyi CSV formatında fiziksel bir dosyaya kaydediyoruz
        df.to_csv("historical_usd_try.csv")
        
        print("\n--- İŞLEM BAŞARILI ---")
        print(f"Toplam {len(df)} günlük geçmiş veri başarıyla indirildi.")
        print("Veriler 'historical_usd_try.csv' dosyasına kaydedildi.")
        
        # Verinin ilk 5 ve son 5 satırını ekrana yazdırıp kontrol edelim
        print("\nVerinin Başlangıcı:")
        print(df.head())
        print("\nVerinin Sonu (En Güncel):")
        print(df.tail())
        
    except Exception as e:
        print(f"KRİTİK HATA: İşlem sırasında bir sorun oluştu: {e}")

if __name__ == "__main__":
    fetch_historical_data()