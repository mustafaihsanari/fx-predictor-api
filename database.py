import os
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from dotenv import load_dotenv

# .env dosyasındaki gizli bilgileri okumaya yarar
load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")

# Veri tabanı motorunu çalıştırıyoruz
engine = create_engine(DATABASE_URL)

# Her işlemde veri tabanıyla konuşacak session yapısı
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Tabloları miras alacağımız temel sınıf
Base = declarative_base()