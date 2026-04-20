from apscheduler.schedulers.background import BackgroundScheduler
from tcmb import fetch_and_save_tcmb_rates

def start_scheduler():
    # Arka planda çalışacak bir zamanlayıcı oluşturuyoruz
    scheduler = BackgroundScheduler()
    
    # DÜRÜST BİR UYARI: TCMB normalde kurları hafta içi her gün 15:30'da günceller.
    # Sektörde bu kodu "cron" parametresiyle sadece o saatte çalışacak şekilde ayarlarız.
    # ANCAK; şu an test aşamasındayız. Kodun çalıştığını kendi gözlerinle görmen için
    # şimdilik "1 dakikada bir" çalışacak şekilde ayarlıyorum. 
    # Proje bittiğinde 'interval' yerine 'cron' kullanacağız.
    
    scheduler.add_job(fetch_and_save_tcmb_rates, 'interval', minutes=1)
    
    # Zamanlayıcıyı başlat
    scheduler.start()
    return scheduler