import logging
import sys

# Logların nasıl görüneceğini belirliyoruz (Tarih - Seviye - Dosya - Mesaj)
formatter = logging.Formatter("%(asctime)s - %(levelname)s - %(name)s - %(message)s")

# 1. Kayıt Yeri: Fiziksel bir dosya (api_system.log adında bir dosya oluşturup içine yazacak)
file_handler = logging.FileHandler("api_system.log", encoding="utf-8")
file_handler.setFormatter(formatter)

# 2. Kayıt Yeri: Terminal ekranı (Aynı anda ekranda da görmek için)
console_handler = logging.StreamHandler(sys.stdout)
console_handler.setFormatter(formatter)

# Loglayıcımızı oluşturup her iki kayıt yerini de ekliyoruz
logger = logging.getLogger("doviz_api")
logger.setLevel(logging.INFO) # INFO ve daha kritik (WARNING, ERROR) mesajları yakala
logger.addHandler(file_handler)
logger.addHandler(console_handler)