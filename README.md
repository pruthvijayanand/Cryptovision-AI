# 🚀 CryptoVision AI – Intelligent Cryptocurrency Analytics & Prediction Platform

CryptoVision AI is a full-stack cryptocurrency analytics platform designed to help users monitor live cryptocurrency markets, analyze historical price movements, evaluate portfolio risk, and explore machine-learning-based price predictions.

The platform combines real-time market data, technical indicators, predictive analytics, portfolio management, and AI-driven insights in a unified dashboard.

## 🌟 Key Features

### 📊 1. Cryptocurrency Market Analytics
- Monitor live cryptocurrency prices.
- Track market capitalization and 24-hour price changes.
- Explore historical cryptocurrency price data.
- View market trends through interactive dashboards.

### 🤖 2. Machine Learning Price Prediction
- Random Forest-based cryptocurrency price prediction.
- Historical price analysis and feature engineering.
- Technical indicators used as model features.
- Forecasting functionality for exploring potential future price movements.

*Note: Predictions are experimental and should not be treated as guaranteed financial outcomes.*

### 📈 3. Technical Indicators
Analyze cryptocurrency market trends using:
- Simple Moving Average (SMA)
- Exponential Moving Average (EMA)
- Relative Strength Index (RSI)
- Moving Average Convergence Divergence (MACD)
- MACD Signal Line

### 💡 4. AI-Powered Market Insights
- Generate BUY, SELL, and HOLD signals.
- Analyze technical market conditions.
- Generate cryptocurrency recommendations.
- Evaluate market sentiment.

### 💼 5. Portfolio Management
- Create and manage cryptocurrency portfolios.
- Track portfolio holdings and performance.
- Analyze asset allocation.
- Evaluate portfolio diversification and risk exposure.

### ⚠️ 6. Risk Analysis
- Cryptocurrency volatility analysis.
- Portfolio risk assessment.
- Historical market risk evaluation.
- Risk classification into Low, Moderate, and High categories.

### ⭐ 7. Watchlist Management
- Add cryptocurrencies to a personal watchlist.
- Remove cryptocurrencies from the watchlist.
- Monitor selected cryptocurrency market information.

### 🔐 8. Authentication and User Dashboard
- User registration and login.
- JWT-based authentication.
- Personalized user dashboard.
- Protected application routes.

### ⚡ 9. Background Processing and Performance
- Redis-based caching.
- Celery background task processing.
- WebSocket support using Django Channels.
- API response optimization and request caching.

---

## 🛠️ Technology Stack

| Category | Technologies |
|---|---|
| Frontend | React.js, TypeScript, Vite |
| Styling | Tailwind CSS |
| Backend | Python, Django, Django REST Framework |
| Database | PostgreSQL |
| Machine Learning | Scikit-learn, Random Forest |
| Data Processing | Pandas, NumPy, SciPy |
| Authentication | JWT |
| Background Tasks | Celery |
| Caching | Redis |
| Real-Time Communication | Django Channels, WebSockets |
| Containerization | Docker, Docker Compose |
| Version Control | Git, GitHub |
| CI/CD | GitHub Actions |

## 🏗️ Project Architecture

The application follows a frontend-backend architecture.

```text
             CryptoVision AI
                    |
          +---------+---------+
          |                   |
     React Frontend       Django Backend
          |                   |
     User Dashboard      REST API Services
     Market Analytics    Authentication
     Portfolio UI        Market Analytics
     AI Insights         ML Predictions
     Risk Analysis       Risk Assessment
          |                   |
          +---------+---------+
                    |
              PostgreSQL
                    |
          +---------+---------+
          |                   |
         Redis              Celery
          |
     Django Channels
     / WebSocket Support
```

## 📁 Project Structure

```text
Cryptovision-AI/
│
├── backend/
│   ├── config/
│   ├── crypto/
│   ├── portfolio/
│   ├── users/
│   ├── manage.py
│   ├── requirements.txt
│   └── Dockerfile
│
├── frontend/
│   ├── src/
│   ├── public/
│   ├── package.json
│   └── package-lock.json
│
├── .github/
│   └── workflows/
│       └── ci.yml
│
├── docker-compose.yml
├── .dockerignore
└── .gitignore
```

## ⚙️ Installation and Setup

### Prerequisites

Install the following before running the project:

- Python 3.13+
- Node.js 22+
- PostgreSQL
- Redis
- Docker Desktop (optional)

### 1. Clone the Repository

```bash
git clone https://github.com/pruthvijayanand/Cryptovision-AI.git

cd Cryptovision-AI
```

### 2. Backend Setup

Navigate to the backend directory:

```bash
cd backend
```

Create and activate a virtual environment:

```bash
python -m venv venv
```

Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Configure your local `backend/.env` file with the required Django, PostgreSQL, Redis, and external API settings.

Run migrations:

```bash
python manage.py migrate
```

Start the backend:

```bash
python manage.py runserver
```

Backend URL:

`http://127.0.0.1:8000/`

### 3. Frontend Setup

Open another terminal:

```bash
cd frontend
```

Install dependencies:

```bash
npm ci
```

Start the frontend:

```bash
npm run dev
```

Frontend URL:

`http://localhost:5173/`

### 4. Docker Setup

From the project root:

```bash
docker compose up --build
```

This starts the configured application services. PostgreSQL must also be available at the host connection configured for the Docker environment.

---

## 🧪 Testing

### Backend Tests

```bash
cd backend

python manage.py check

python manage.py test
```

### Frontend Production Build

```bash
cd frontend

npm run build
```

### Dependency Security Audit

```bash
npm audit
```

## 🔄 Continuous Integration

CryptoVision AI uses GitHub Actions for automated validation.

The CI workflow runs on pushes and pull requests targeting the `main` branch.

Automated checks include:

- Python dependency installation.
- PostgreSQL and Redis service setup.
- Django system checks.
- Database migrations.
- Backend automated tests.
- Frontend dependency installation.
- TypeScript compilation.
- Vite production build.

Workflow location:

`.github/workflows/ci.yml`

## 🔮 Future Enhancements

- Improve machine-learning prediction accuracy through model evaluation and experimentation.
- Integrate additional market data providers.
- Enhance real-time price alerts.
- Improve portfolio optimization and risk metrics.
- Introduce more advanced AI-powered market insights.
- Optimize frontend bundle size and application performance.
- Deploy the application to a cloud platform.

## 👨‍💻 Developer

**Pruthvik J**

MCA Graduate | Full Stack Developer | AI & ML Enthusiast

- GitHub: https://github.com/pruthvijayanand
- LinkedIn: https://www.linkedin.com/in/pruthvik-j-0058a4256

## 📄 License

This project is available for educational and portfolio purposes. Add a formal open-source license if you intend to grant others specific reuse and distribution permissions.

---

**CryptoVision AI – Transforming Cryptocurrency Market Data into Actionable Insights.**
