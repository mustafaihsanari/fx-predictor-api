from pydantic import BaseModel
from decimal import Decimal

# Kullanıcı oluşturma isteği
class UserCreate(BaseModel):
    username: str

# Para yatırma isteği
class DepositRequest(BaseModel):
    user_id: int
    amount: Decimal

# Alım-Satım işlemi isteği
class TradeRequest(BaseModel):
    user_id: int
    currency: str  # USD veya EUR
    amount: Decimal # Kaç birim alacağı veya satacağı