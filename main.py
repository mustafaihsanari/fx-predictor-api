from fastapi import FastAPI, Depends, HTTPException, Request
from contextlib import asynccontextmanager
from sqlalchemy.orm import Session
from decimal import Decimal
import time
import models, schemas
from database import engine, SessionLocal
from scheduler import start_scheduler
from logger import logger

# --- YENİ EKLENEN KÜTÜPHANELER ---
import yfinance as yf
import joblib
import pandas as pd
import warnings

# Sklearn'in gereksiz isim uyarılarını gizleyelim
warnings.filterwarnings("ignore", category=UserWarning)

# Tabloların varlığını garantiye al
models.Base.metadata.create_all(bind=engine)

@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Sistem Ayağa Kalkıyor - Arka plan görevleri başlatılıyor...")
    scheduler = start_scheduler()
    yield 
    logger.warning("Sistem Kapanıyor - Arka plan görevleri durduruluyor...")
    scheduler.shutdown()

app = FastAPI(lifespan=lifespan, title="Döviz, Portföy ve Yapay Zeka API")

@app.middleware("http")
async def log_requests(request: Request, call_next):
    start_time = time.time()
    response = await call_next(request)
    process_time = time.time() - start_time
    logger.info(f"YOL: {request.url.path} | METOD: {request.method} | DURUM: {response.status_code} | SÜRE: {process_time:.4f}sn")
    return response

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.get("/")
def read_root():
    return {"durum": "Başarılı", "mesaj": "Döviz ve Yapay Zeka API Sorunsuz Çalışıyor."}

# --- YAPAY ZEKA TAVSİYE MOTORU (YENİ UÇ NOKTA) ---
@app.get("/recommendation/usd/")
def get_usd_recommendation():
    try:
        # 1. Canlı veriyi çek (Ortalamaları bulmak için son 60 gün yetecektir)
        data = yf.download("USDTRY=X", period="60d", interval="1d", progress=False)
        df = data[['Close']].copy()
        df.columns = ['USD_TRY_Close']
        df.ffill(inplace=True)

        # 2. Modelin eğitildiği özellikleri (Features) canlı olarak hesapla
        df['MA_7'] = df['USD_TRY_Close'].rolling(window=7).mean()
        df['MA_30'] = df['USD_TRY_Close'].rolling(window=30).mean()
        df['Lag_1'] = df['USD_TRY_Close'].shift(1)
        df['Lag_2'] = df['USD_TRY_Close'].shift(2)

        df.dropna(inplace=True)

        # 3. En son günün (bugünün) verisini izole et
        latest_data = df.iloc[-1:] 
        current_price = float(latest_data['USD_TRY_Close'].iloc[0])

        # 4. Eğittiğimiz Modeli Yükle ve Tahmin Et
        model = joblib.load("usd_try_model.joblib")
        
        features_for_prediction = latest_data[['USD_TRY_Close', 'MA_7', 'MA_30', 'Lag_1', 'Lag_2']]
        predicted_price = float(model.predict(features_for_prediction)[0])

        # 5. Karar Mekanizması (Hata payımız yaklaşık 3-4 kuruş olduğu için marjı 5 kuruş tutuyoruz)
        if predicted_price > current_price + 0.05: 
            tavsiye = "AL (Yükseliş Bekleniyor)"
        elif predicted_price < current_price - 0.05:
            tavsiye = "SAT (Düşüş Bekleniyor)"
        else:
            tavsiye = "BEKLE (Yatay Seyir Bekleniyor)"

        return {
            "guncel_fiyat": round(current_price, 4),
            "yarin_tahmin": round(predicted_price, 4),
            "tavsiye": tavsiye,
            "mesaj": "Bu bir yatırım tavsiyesi değildir, makine öğrenmesi modelinin matematiksel öngörüsüdür."
        }
    except Exception as e:
        logger.error(f"Yapay Zeka Motoru Hatası: {e}")
        raise HTTPException(status_code=500, detail="Tahmin motoru çalışırken bir hata oluştu.")

# --- STANDART İŞLEMLER (AŞAMA 4 KODLARI BURADAN DEVAM EDİYOR) ---
@app.post("/users/")
def create_user(user: schemas.UserCreate, db: Session = Depends(get_db)):
    db_user = models.User(username=user.username)
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    
    try_wallet = models.Wallet(user_id=db_user.id, currency="TRY", balance=0)
    db.add(try_wallet)
    db.commit()
    logger.info(f"Yeni kullanıcı oluşturuldu. ID: {db_user.id}")
    return {"mesaj": "Kullanıcı ve TRY cüzdanı oluşturuldu", "user_id": db_user.id}

@app.post("/wallets/deposit/")
def deposit_money(request: schemas.DepositRequest, db: Session = Depends(get_db)):
    wallet = db.query(models.Wallet).filter(
        models.Wallet.user_id == request.user_id, 
        models.Wallet.currency == "TRY"
    ).first()
    
    if not wallet:
        raise HTTPException(status_code=404, detail="Cüzdan bulunamadı.")
    
    wallet.balance += request.amount
    
    new_transaction = models.Transaction(
        wallet_id=wallet.id,
        transaction_type="DEPOSIT",
        amount=request.amount
    )
    db.add(new_transaction)
    db.commit()
    return {"mesaj": f"{request.amount} TRY başarıyla yatırıldı. Yeni bakiye: {wallet.balance}"}

@app.post("/trade/buy/")
def buy_currency(request: schemas.TradeRequest, db: Session = Depends(get_db)):
    current_rate = db.query(models.ExchangeRate).filter(
        models.ExchangeRate.currency == request.currency
    ).order_by(models.ExchangeRate.date.desc()).first()

    if not current_rate:
        raise HTTPException(status_code=400, detail="Geçersiz döviz cinsi veya kur bulunamadı.")

    total_cost = request.amount * current_rate.rate 

    try_wallet = db.query(models.Wallet).filter(
        models.Wallet.user_id == request.user_id, 
        models.Wallet.currency == "TRY"
    ).first()

    if not try_wallet or try_wallet.balance < total_cost:
        raise HTTPException(status_code=400, detail="Yetersiz TRY bakiyesi!")

    target_wallet = db.query(models.Wallet).filter(
        models.Wallet.user_id == request.user_id, 
        models.Wallet.currency == request.currency
    ).first()

    if not target_wallet:
        target_wallet = models.Wallet(user_id=request.user_id, currency=request.currency, balance=0)
        db.add(target_wallet)
        db.flush() 

    try:
        try_wallet.balance -= total_cost 
        target_wallet.balance += request.amount 
        
        log = models.Transaction(
            wallet_id=target_wallet.id,
            transaction_type="BUY",
            amount=request.amount,
            exchange_rate_id=current_rate.id
        )
        db.add(log)
        db.commit()
        return {"mesaj": f"Başarıyla {request.amount} {request.currency} alındı."}
    except Exception as e:
        db.rollback()
        logger.error(f"KRİTİK HATA! Döviz alımı sırasında patladı: {e}")
        raise HTTPException(status_code=500, detail="İşlem sırasında bir hata oluştu.")

@app.get("/transactions/{user_id}")
def get_transaction_history(user_id: int, db: Session = Depends(get_db)):
    wallets = db.query(models.Wallet).filter(models.Wallet.user_id == user_id).all()
    if not wallets:
        raise HTTPException(status_code=404, detail="Kullanıcıya ait cüzdan bulunamadı.")
    
    wallet_ids = [wallet.id for wallet in wallets]
    
    transactions = db.query(models.Transaction).filter(
        models.Transaction.wallet_id.in_(wallet_ids)
    ).order_by(models.Transaction.created_at.desc()).all()
    
    return {"islem_gecmisi": transactions}