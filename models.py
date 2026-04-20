from sqlalchemy import Column, Integer, String, Numeric, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
from database import Base

class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Bir kullanıcının birden fazla cüzdanı olabilir ilişkisi
    wallets = relationship("Wallet", back_populates="owner")

class Wallet(Base):
    __tablename__ = "wallets"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    currency = Column(String(3), nullable=False) # Örn: TRY, USD, EUR
    # Finansal verilerde asla Float kullanılmaz. Numeric(12, 4) -> Toplam 12 hane, 4'ü ondalık.
    balance = Column(Numeric(12, 4), default=0.0000, nullable=False) 
    
    owner = relationship("User", back_populates="wallets")

class ExchangeRate(Base):
    __tablename__ = "exchange_rates"
    
    id = Column(Integer, primary_key=True, index=True)
    currency = Column(String(3), nullable=False) # Hangi döviz olduğu
    rate = Column(Numeric(10, 4), nullable=False) # TL karşılığı fiyatı
    date = Column(DateTime, default=datetime.utcnow)

class Transaction(Base):
    __tablename__ = "transactions"
    
    id = Column(Integer, primary_key=True, index=True)
    wallet_id = Column(Integer, ForeignKey("wallets.id"), nullable=False)
    transaction_type = Column(String, nullable=False) # DEPOSIT (Para Ekleme), BUY (Al), SELL (Sat)
    amount = Column(Numeric(12, 4), nullable=False) # İşlem miktarı
    exchange_rate_id = Column(Integer, ForeignKey("exchange_rates.id"), nullable=True) # Hangi kurdan işlem yapıldı
    created_at = Column(DateTime, default=datetime.utcnow)