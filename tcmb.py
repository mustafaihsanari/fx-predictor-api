import requests
import xml.etree.ElementTree as ET
from sqlalchemy.orm import Session
from models import ExchangeRate
from database import SessionLocal

def fetch_and_save_tcmb_rates():
    # TCMB günlük kur XML adresi
    url = "https://www.tcmb.gov.tr/kurlar/today.xml"
    
    try:
        # Ağa çık ve veriyi al
        response = requests.get(url)
        # Eğer sunucu 200 (Başarılı) dışında bir cevap döndürdüyse sistemi durdurma, hata fırlat
        response.raise_for_status() 
    except Exception as e:
        print(f"KRİTİK HATA: TCMB servisine ulaşılamadı. Detay: {e}")
        return

    # XML verisini Python'un anlayacağı bir ağaca çeviriyoruz
    tree = ET.fromstring(response.content)
    
    # Şimdilik sadece USD ve EUR kurlarını hedefliyoruz
    target_currencies = ["USD", "EUR"]
    rates_to_save = []
    
    for currency in tree.findall("Currency"):
        kod = currency.get("Kod")
        if kod in target_currencies:
            # Döviz Satış (ForexSelling) fiyatını alıyoruz
            forex_selling = currency.find("ForexSelling").text
            if forex_selling:
                rates_to_save.append({
                    "currency": kod,
                    "rate": float(forex_selling)
                })

    # Veriyi yakaladık, şimdi veri tabanına yazma zamanı
    db: Session = SessionLocal()
    try:
        for item in rates_to_save:
            # Models.py'da tanımladığımız ExchangeRate sınıfından yeni bir kayıt oluşturuyoruz
            new_rate = ExchangeRate(
                currency=item["currency"],
                rate=item["rate"]
            )
            db.add(new_rate) # Veri tabanına ekle
        
        db.commit() # Değişiklikleri onayla ve kalıcı yap
        print(f"BAŞARILI: Kurlar çekildi ve veri tabanına yazıldı -> {rates_to_save}")
    except Exception as e:
        db.rollback() # Bir hata olursa yarım yamalak kaydetme, işlemi tamamen iptal et
        print(f"VERİ TABANI HATASI: Kurlar kaydedilemedi. Detay: {e}")
    finally:
        db.close() # İşlem bitince veri tabanı bağlantısını mutlaka kapat