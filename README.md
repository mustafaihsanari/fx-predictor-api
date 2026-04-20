# FX Predictor & Portfolio Management API 🚀

An end-to-end, Dockerized REST API that simulates a foreign exchange portfolio management system, enriched with a Machine Learning recommendation engine to predict short-term USD/TRY price movements.

## 📌 Project Overview
This project demonstrates a full MLOps pipeline and backend architecture. It autonomously fetches live foreign exchange rates, allows users to manage a virtual portfolio with safe transactional logging, and provides AI-driven buy/sell/hold recommendations based on historical data analysis.

## 🛠️ Tech Stack & Architecture
* **Backend Framework:** Python, FastAPI
* **Database & ORM:** PostgreSQL, SQLAlchemy
* **Machine Learning:** Scikit-Learn, Pandas, Joblib (Linear Regression for Time-Series)
* **Data Sources:** Yahoo Finance (yfinance), TCMB (Central Bank of the Republic of Turkey)
* **Task Scheduling:** APScheduler
* **Containerization:** Docker, Docker Compose

## ✨ Key Features
1. **Automated Data Pipeline:** Background tasks pull daily exchange rates without manual intervention.
2. **Transactional Integrity:** ACID-compliant wallet operations using PostgreSQL. Every deposit and trade is persistently logged.
3. **Machine Learning Integration:** Uses a pre-trained regression model to predict next-day USD prices based on moving averages (MA7, MA30) and lag features.
4. **Recommendation Engine:** A dedicated endpoint provides real-time "BUY", "SELL", or "HOLD" signals based on ML predictions.
5. **System Logging:** Comprehensive middleware that tracks request times, paths, and potential errors into a physical `api_system.log` file.

## 🐳 Quick Start (Docker)
You don't need to install Python or PostgreSQL on your local machine. The entire infrastructure is containerized.

1. Clone the repository:
   ```bash
   git clone [https://github.com/yourusername/fx-predictor-api.git](https://github.com/yourusername/fx-predictor-api.git)
   cd fx-predictor-api
   ```

2. Spin up the containers:
   ```bash
   docker-compose up --build
   ```

3. Access the interactive API documentation (Swagger UI):
   Open your browser and navigate to: `http://localhost:8000/docs`

## 🧠 Machine Learning Pipeline
The model training process is isolated from the main API.
* **Historical Data:** Pulled 5 years of USD/TRY data via `yfinance`.
* **Feature Engineering:** Calculated 7-day and 30-day Moving Averages, and created 1-day/2-day lag features to capture market trends.
* **Model:** Trained a Linear Regression model with an optimized Mean Absolute Error (MAE), serialized via `joblib` for rapid inference in the production API.

## 🔌 Core API Endpoints
* `POST /users/`: Create a new user and initialize a base TRY wallet.
* `POST /wallets/deposit/`: Add fiat funds to the user's wallet safely.
* `POST /trade/buy/`: Execute a currency trade using real-time rates.
* `GET /transactions/{user_id}`: Retrieve a complete, immutable transaction history.
* `GET /recommendation/usd/`: **[AI Endpoint]** Instantly computes current features, runs inference on the ML model, and returns a price prediction with a trading recommendation.