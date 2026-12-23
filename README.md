# 🌿 LeafDoc – AI Plant Disease Detection System

> **IGNOU MCA Final Year Project | MCSP-232**
>
> **Developed By:** Neeraj Kumar
>
> **Disclaimer:** This is an Educational Practical project.
>
> Detect plant diseases instantly using AI — upload a leaf photo and get diagnosis + treatment in seconds.

![LeafDoc Banner](https://img.shields.io/badge/LeafDoc-AI%20Plant%20Doctor-1A5C1A?style=for-the-badge&logo=leaf)
![Python](https://img.shields.io/badge/Python-3.11+-blue?style=flat-square)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115-green?style=flat-square)
![React](https://img.shields.io/badge/React-18.3-blue?style=flat-square)
![TensorFlow](https://img.shields.io/badge/TensorFlow-2.16-orange?style=flat-square)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-blue?style=flat-square)
![Docker](https://img.shields.io/badge/Docker-Compose-blue?style=flat-square)

---

## 📋 Table of Contents

- [Overview](#overview)
- [Tech Stack](#tech-stack)
- [Project Structure](#project-structure)
- [Quick Start](#quick-start)
- [Backend Setup](#backend-setup)
- [ML Model Training](#ml-model-training)
- [Frontend Setup](#frontend-setup)
- [Docker Deployment](#docker-deployment)
- [API Documentation](#api-documentation)
- [Running Tests](#running-tests)
- [Environment Variables](#environment-variables)

---

## 🎯 Overview

LeafDoc is a production-ready web application that uses **MobileNetV2 Transfer Learning**
to detect plant diseases from leaf photographs. The v2 model is trained on the
**PlantVillage dataset plus free Indian crop, herb and flower datasets** (Mendeley Data, CC BY 4.0):
89,352 images · 115 classes · 49 plants, with **93.7% test accuracy** (13,468 held-out images).
(v1: PlantVillage only, 38 classes, 95.6%.)

### Key Features
- 🔍 **115 classes** across 49 plants: rice, wheat, cotton, sugarcane, mango, chilli, tomato, potato,
  herbs (coriander, mint, curry leaf…), flowers (rose, marigold, hibiscus…), plus a "not a plant" class
- ⚡ **Real-time prediction** — results in under 2 seconds
- 💊 **Treatment guidance** — cause, symptoms, treatment, pesticide recommendations
- 📊 **Prediction history** — track all past diagnoses
- 🔐 **JWT authentication** — secure user accounts
- 👨‍💼 **Admin dashboard** — manage users, diseases, view analytics
- 🐳 **Docker ready** — one command deployment

---

## 🛠 Tech Stack

| Layer        | Technology                              |
|:-------------|:----------------------------------------|
| ML Model     | TensorFlow 2.16 · MobileNetV2 · Keras  |
| Backend      | FastAPI · Python 3.11 · SQLAlchemy      |
| Database     | PostgreSQL 16 · Alembic migrations      |
| Auth         | JWT · Bcrypt (12 rounds)                |
| Frontend     | React 18 · Vite · Zustand               |
| UI           | Framer Motion · Lucide Icons · Recharts |
| Deployment   | Docker · Docker Compose · Nginx         |

---

## 📁 Project Structure

```
leafdoc/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI entry point
│   │   ├── config.py            # Settings (pydantic)
│   │   ├── db/
│   │   │   ├── models.py        # SQLAlchemy ORM models
│   │   │   ├── session.py       # DB engine & session
│   │   │   └── seed.py          # Database seeder
│   │   ├── routers/
│   │   │   ├── auth.py          # Auth endpoints
│   │   │   ├── disease.py       # Prediction endpoints
│   │   │   └── admin.py         # Admin endpoints
│   │   ├── schemas/
│   │   │   └── schemas.py       # Pydantic schemas
│   │   ├── services/
│   │   │   ├── model_service.py # CNN inference
│   │   │   └── auth_service.py  # JWT & bcrypt
│   │   ├── utils/
│   │   │   └── image_processing.py
│   │   └── models/
│   │       └── leafdoc_model.h5 # Trained model (place here)
│   ├── alembic/                 # DB migrations
│   ├── tests/                   # pytest tests
│   ├── requirements.txt
│   ├── Dockerfile
│   └── .env
│
├── frontend/
│   ├── src/
│   │   ├── App.jsx              # Router & route guards
│   │   ├── main.jsx             # Entry point
│   │   ├── pages/
│   │   │   ├── LandingPage.jsx
│   │   │   ├── LoginPage.jsx
│   │   │   ├── RegisterPage.jsx
│   │   │   ├── UploadPage.jsx   # Core feature
│   │   │   ├── ResultPage.jsx   # Prediction result
│   │   │   ├── HistoryPage.jsx
│   │   │   ├── ProfilePage.jsx
│   │   │   └── AdminPage.jsx
│   │   ├── components/
│   │   │   └── Navbar.jsx
│   │   └── services/
│   │       ├── api.js           # Axios client
│   │       └── authStore.js     # Zustand store
│   ├── Dockerfile
│   ├── nginx.conf
│   ├── vite.config.js
│   └── package.json
│
├── ml/
│   └── scripts/
│       ├── train.py             # Model training
│       └── prepare_dataset.py  # Dataset download & split
│
└── docker-compose.yml
```

---

## ⚡ Quick Start

### Option 1 — Docker (Recommended)

```bash
# Clone the repo
git clone https://github.com/your-username/leafdoc.git
cd leafdoc

# Place trained model
cp path/to/leafdoc_model.h5 backend/app/models/

# Start all services
docker-compose up --build

# Seed database (first time only)
docker exec leafdoc_backend python -m app.db.seed
```

Open **http://localhost:3000** — login as `admin@leafdoc.ai` with the password you set in `ADMIN_PASSWORD` before running the seed script (if unset, a random one is printed once)

---

### Option 2 — Manual Setup

---

## 🐍 Backend Setup

### 1. Create virtual environment

```bash
cd backend
python -m venv venv

# Windows
venv\Scripts\activate

# macOS / Linux
source venv/bin/activate
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure environment

```bash
cp .env.example .env
# Edit .env with your DB credentials and secret keys
```

### 4. Start PostgreSQL

```bash
# Using Docker
docker run -d \
  --name leafdoc_postgres \
  -e POSTGRES_DB=leafdoc_db \
  -e POSTGRES_USER=leafdoc_user \
  -e POSTGRES_PASSWORD=leafdoc_pass \
  -p 5432:5432 \
  postgres:16-alpine
```

### 5. Run migrations

```bash
alembic upgrade head
```

### 6. Seed database

```bash
python -m app.db.seed
```

### 7. Start FastAPI server

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

API running at: **http://localhost:8000**
Swagger docs:   **http://localhost:8000/docs**

---

## 🧠 ML Model Training

### 1. Download PlantVillage dataset

```bash
cd ml/scripts

# Install Kaggle API
pip install kaggle

# Place kaggle.json in ~/.kaggle/
python prepare_dataset.py --download --split --verify
```

### 2. Train the model

```bash
python train.py
```

Training runs in **2 phases**:
- **Phase 1** (30 epochs): Feature extraction with frozen MobileNetV2 base
- **Phase 2** (20 epochs): Fine-tuning top 30 layers with lr=1e-5

Expected output: `models/leafdoc_model.h5` with **>90% accuracy**

Training plots saved to: `plots/` directory

### 3. Copy model to backend

```bash
cp models/leafdoc_model.h5 ../backend/app/models/
```

---

## ⚛️ Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Start dev server (proxies API to :8000)
npm run dev
```

Frontend running at: **http://localhost:3000**

### Build for production

```bash
npm run build
# Output in dist/
```

---

## 🐳 Docker Deployment

```bash
# Build & start all services
docker-compose up --build -d

# View logs
docker-compose logs -f

# Stop all services
docker-compose down

# Stop & remove volumes (WARNING: deletes all data)
docker-compose down -v
```

### Services

| Service      | Port  | URL                      |
|:-------------|:------|:-------------------------|
| Frontend     | 3000  | http://localhost:3000    |
| Backend API  | 8000  | http://localhost:8000    |
| PostgreSQL   | 5432  | localhost:5432           |
| Redis        | 6379  | localhost:6379           |

---

## 📚 API Documentation

After starting the backend, visit:

- **Swagger UI**  : http://localhost:8000/docs
- **ReDoc**       : http://localhost:8000/redoc

### Core Endpoints

| Method | Endpoint                              | Description                  | Auth  |
|:-------|:--------------------------------------|:-----------------------------|:------|
| POST   | `/api/v1/auth/register`               | Register new user            | ❌    |
| POST   | `/api/v1/auth/login`                  | Login & get JWT tokens       | ❌    |
| GET    | `/api/v1/auth/me`                     | Get current user profile     | ✅    |
| PATCH  | `/api/v1/auth/me`                     | Update profile               | ✅    |
| POST   | `/api/v1/disease/predict`             | Upload leaf & get prediction | ✅    |
| GET    | `/api/v1/disease/history`             | Get prediction history       | ✅    |
| POST   | `/api/v1/disease/feedback/{id}`       | Submit prediction feedback   | ✅    |
| GET    | `/api/v1/disease/diseases`            | List all 38 diseases         | ❌    |
| GET    | `/api/v1/admin/stats`                 | Dashboard statistics         | 👑    |
| GET    | `/api/v1/admin/users`                 | List all users               | 👑    |
| GET    | `/api/v1/admin/predictions`           | View all prediction logs     | 👑    |

### Example: Predict Disease

```bash
curl -X POST http://localhost:8000/api/v1/disease/predict \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -F "file=@/path/to/leaf.jpg"
```

Response:
```json
{
  "id": 42,
  "class_label": "Tomato___Late_blight",
  "crop": "Tomato",
  "disease": "Late blight",
  "is_healthy": false,
  "confidence": 94.32,
  "above_threshold": true,
  "top_predictions": [
    {"class_label": "Tomato___Late_blight",  "confidence": 94.32},
    {"class_label": "Tomato___Early_blight", "confidence": 4.11},
    {"class_label": "Tomato___healthy",      "confidence": 1.57}
  ],
  "disease_info": {
    "cause": "Phytophthora infestans oomycete",
    "symptoms": "Pale green water-soaked lesions...",
    "treatment": "Apply metalaxyl + mancozeb immediately...",
    "pesticide": "Metalaxyl (Ridomil Gold)",
    "severity_level": "High"
  },
  "processing_time": 0.842,
  "predicted_at": "2025-10-15T14:23:11Z"
}
```

---

## 🧪 Running Tests

```bash
cd backend

# Install test dependencies
pip install pytest pytest-asyncio httpx aiosqlite

# Run all tests
pytest tests/ -v

# Run with coverage
pytest tests/ -v --cov=app --cov-report=html
```

Test coverage targets: **>80%** on all critical paths

---

## 🔧 Environment Variables

### Backend `.env`

| Variable                    | Default           | Description                    |
|:----------------------------|:------------------|:-------------------------------|
| `APP_ENV`                   | `development`     | Environment mode               |
| `SECRET_KEY`                | —                 | App secret key (change this!)  |
| `DATABASE_URL`              | —                 | PostgreSQL connection URL       |
| `JWT_SECRET_KEY`            | —                 | JWT signing key (change this!) |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | `60`            | Access token TTL               |
| `UPLOAD_DIR`                | `uploads`         | Image upload directory         |
| `MAX_FILE_SIZE_MB`          | `5`               | Max upload size in MB          |
| `MODEL_PATH`                | `app/models/leafdoc_model.h5` | CNN model path   |
| `CONFIDENCE_THRESHOLD`      | `0.70`            | Min confidence to accept result|
| `ALLOWED_ORIGINS`           | `http://localhost:3000` | CORS allowed origins     |

### Frontend `.env`

| Variable       | Default                 | Description      |
|:---------------|:------------------------|:-----------------|
| `VITE_API_URL` | `http://localhost:8000` | Backend API URL  |

---

## 🌿 Disease Classes (38 Total)

<details>
<summary>Click to expand full list</summary>

| # | Class Label                                              | Crop       |
|---|:---------------------------------------------------------|:-----------|
| 1 | Apple___Apple_scab                                       | Apple      |
| 2 | Apple___Black_rot                                        | Apple      |
| 3 | Apple___Cedar_apple_rust                                 | Apple      |
| 4 | Apple___healthy                                          | Apple      |
| 5 | Blueberry___healthy                                      | Blueberry  |
| 6 | Cherry_(including_sour)___Powdery_mildew                 | Cherry     |
| 7 | Cherry_(including_sour)___healthy                        | Cherry     |
| 8 | Corn_(maize)___Cercospora_leaf_spot Gray_leaf_spot       | Corn       |
| 9 | Corn_(maize)___Common_rust_                              | Corn       |
| 10 | Corn_(maize)___Northern_Leaf_Blight                     | Corn       |
| 11 | Corn_(maize)___healthy                                  | Corn       |
| 12 | Grape___Black_rot                                       | Grape      |
| 13 | Grape___Esca_(Black_Measles)                            | Grape      |
| 14 | Grape___Leaf_blight_(Isariopsis_Leaf_Spot)              | Grape      |
| 15 | Grape___healthy                                         | Grape      |
| 16 | Orange___Haunglongbing_(Citrus_greening)                | Orange     |
| 17 | Peach___Bacterial_spot                                  | Peach      |
| 18 | Peach___healthy                                         | Peach      |
| 19 | Pepper,_bell___Bacterial_spot                           | Pepper     |
| 20 | Pepper,_bell___healthy                                  | Pepper     |
| 21 | Potato___Early_blight                                   | Potato     |
| 22 | Potato___Late_blight                                    | Potato     |
| 23 | Potato___healthy                                        | Potato     |
| 24 | Raspberry___healthy                                     | Raspberry  |
| 25 | Soybean___healthy                                       | Soybean    |
| 26 | Squash___Powdery_mildew                                 | Squash     |
| 27 | Strawberry___Leaf_scorch                                | Strawberry |
| 28 | Strawberry___healthy                                    | Strawberry |
| 29 | Tomato___Bacterial_spot                                 | Tomato     |
| 30 | Tomato___Early_blight                                   | Tomato     |
| 31 | Tomato___Late_blight                                    | Tomato     |
| 32 | Tomato___Leaf_Mold                                      | Tomato     |
| 33 | Tomato___Septoria_leaf_spot                             | Tomato     |
| 34 | Tomato___Spider_mites Two-spotted_spider_mite           | Tomato     |
| 35 | Tomato___Target_Spot                                    | Tomato     |
| 36 | Tomato___Tomato_Yellow_Leaf_Curl_Virus                  | Tomato     |
| 37 | Tomato___Tomato_mosaic_virus                            | Tomato     |
| 38 | Tomato___healthy                                        | Tomato     |

</details>

---

## 📄 License

MIT License — see [LICENSE](LICENSE) for details.

---

## 👨‍💻 Author

**LeafDoc** · IGNOU MCA Final Year Project · MCSP-232 · 2025–2026

Built with ❤️ using TensorFlow, FastAPI, React, and PostgreSQL.
