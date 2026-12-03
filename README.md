# Yukti

**Smart Pricing, Inventory & Demand Intelligence Platform**

Yukti (*युक्ति* — smart strategy) helps commerce businesses turn historical sales data into safe price recommendations, early stockout alerts, live A/B price experiments, automated executive briefings, and plain-English answers.

---

## Core Capabilities

| Capability | Description |
|---|---|
| **Demand Forecasting & AutoML** | Chronological (`TimeSeriesSplit`) cross-validation across linear and tree-based models with data-leakage protection and MLflow tracking |
| **Safe Price Optimization** | Evaluates 60 price points per SKU within configured min/max limits to maximize revenue, profit, or unit volume |
| **Stock-Aware Pricing & Inventory** | Computes safety stock, reorder points, and EOQ; adjusts recommended prices when SKUs approach stockout risk |
| **A/B Price Testing Tracker** | Compares Option A vs. Option B prices on live order revenue, profit, and statistical confidence |
| **13-Tool AI Business Advisor** | SQL-backed conversational assistant for revenue decomposition, anomaly detection, inline Chart.js charts, and UI-confirmed action proposals |
| **Automated HTML & PDF Reports** | Scheduled and on-demand executive reports with CSS trend bars and pure-Python `fpdf2` PDF exports |
| **Role-Based Access Control (RBAC)** | `admin`, `owner`, and `employee` roles with workspace sharing, profit/cost redaction, and scoped AI tools |
| **Async Workers & Monitoring** | Redis/RQ background training queue, nightly forecast backtesting (`DailyEvaluation`), drift detection (Evidently AI), and in-app/SMTP alerts |

---

## Tech Stack

- **Backend:** Python 3.11 · FastAPI · SQLAlchemy · Alembic · PostgreSQL / SQLite
- **ML & Optimization:** scikit-learn · SciPy · MLflow · Evidently AI
- **AI & Reporting:** LangChain (Groq / Gemini / OpenAI / Anthropic) · Jinja2 · `fpdf2`
- **Workers & Scheduling:** Redis · RQ · APScheduler · Docker Compose
- **Frontend:** Vue 3 (Composition API) · Pinia · Naive UI · Chart.js · Vite

---

## Getting Started (Local)

### 1. Backend (`http://localhost:8000`)
```bash
cd backend
python -m venv .venv
.venv\Scripts\activate      # Windows
# source .venv/bin/activate # macOS / Linux

pip install -r requirements.txt
cp .env.example .env        # Configure DATABASE_URL, SECRET_KEY, and optional LLM / SMTP keys

alembic upgrade head
uvicorn main:app --reload
```

### 2. Frontend (`http://localhost:5173`)
```bash
cd frontend
npm install
npm run dev
```

### 3. Docker Compose (Full Stack: API + Worker + Scheduler + Postgres + Redis + MLflow + Caddy)
```bash
cd backend
docker compose up --build
```

---

## Verification

```bash
# Backend unit & integration tests
cd backend
python -m unittest discover -s tests -v

# Frontend lint & production build
cd frontend
npm run lint
npm run build
```
