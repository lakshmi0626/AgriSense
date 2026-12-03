# AgriSense
**AI Crop Doctor • Your Language • Your Voice.**  
A mobile-first, software-only Telugu + English AI agriculture platform (PWA + Capacitor-ready).

> **Project Scope Notice:** AgriSense is 100% software-only. It does not include IoT hardware, ESP32, Arduino, sensors, relay modules, or water pumps.

## Key Features
- **Crop Doctor (AI Leaf Disease Detection)**: Mobile camera capture & gallery upload across 8 crops (`Rice`, `Tomato`, `Cotton`, `Chilli`, `Maize`, `Groundnut`, `Mango`, `Banana`), OpenCV leaf preprocessing & quality checks, pretrained PyTorch MobileNetV2 classification, confidence score, low-confidence expert-verification warning, symptoms, causes, prevention, and safe treatment guidance.
- **AgriBot AI Assistant**: Conversational AI in Telugu and English with Web Speech STT voice input, SpeechSynthesis TTS spoken responses, suggested farming prompts, saved conversation history, and Crop Doctor diagnosis follow-ups.
- **Verified Expert Consultation**: Admin-verified expert directory with search/filtering, consultation requests, real-time WebSocket chat, and WebRTC voice/video calling.
- **My Crops & Live Weather**: Full crop CRUD (variety, sowing date, land area, soil type, crop-specific guidance, past disease reports) plus live location-based Open-Meteo weather & 5-day rainfall forecast.
- **Role-Based Dashboards**: Separate Farmer, Agriculture Expert, and Administrator dashboards (admin stats, user management, expert verification approvals, consultation oversight, bilingual farming tips CRUD).

## Tech Stack
- **Frontend**: React 19, TypeScript, Vite, Tailwind CSS v4, React Router, i18next (`en` / `te`), Recharts, Lucide, PWA, Capacitor (`capacitor.config.ts`)
- **Backend**: Python FastAPI, SQLAlchemy 2.0, Alembic, PostgreSQL, PyJWT, bcrypt, SlowAPI
- **AI Service**: FastAPI, OpenCV, PyTorch, Hugging Face Transformers (`linkanjarad/mobilenet_v2_1.0_224-plant-disease-identification`), OpenAI API (optional)

## Run Locally (Without Docker)
### 1. Database & Environment
Copy `.env.example` to `.env` and configure `DATABASE_URL` and `JWT_SECRET`.

### 2. AI Service (`http://localhost:8000`)
```powershell
cd ai-service
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

### 3. FastAPI Backend (`http://localhost:8080`)
```powershell
cd backend
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
alembic upgrade head
uvicorn app.main:app --reload --port 8080
```

### 4. Frontend PWA (`http://localhost:5173`)
```powershell
cd frontend
npm install
npm run dev
```

## Run with Docker
```powershell
cp .env.example .env
docker compose up --build
```

## Tests
```powershell
cd backend; .\.venv\Scripts\python.exe -m pytest -v
cd ai-service; py -m pytest -v
cd frontend; npm test; npm run build
```
