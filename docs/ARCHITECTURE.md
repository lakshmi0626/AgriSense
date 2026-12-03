# AgriSense Architecture

AgriSense is a **software-only**, mobile-first AI agriculture platform built as a monorepo with **no IoT hardware, sensors, ESP32, or Arduino components**.

## System Overview
1. **Frontend (`frontend/`)**:
   - React 19 + TypeScript + Vite + Tailwind CSS v4 + React Router + i18next (`en` / `te`).
   - Mobile-first white, natural green, and light cream UI with a fixed bottom navigation bar, installable PWA (`manifest.webmanifest`, `sw.js`), Web Speech API STT/TTS, WebRTC voice/video UI, and Capacitor Android configuration (`capacitor.config.ts`).
2. **Backend (`backend/`)**:
   - Python FastAPI + SQLAlchemy 2.0 + Alembic + PostgreSQL + SlowAPI rate limiting.
   - JWT authentication (access + refresh tokens), bcrypt password hashing, and role-based permissions (`farmer`, `expert`, `admin`).
   - Secure leaf image upload validation (content-type, Pillow magic-byte verification, 5 MB limit, UUID filenames, SHA-256).
   - Live Open-Meteo weather & 5-day rainfall forecast integration persisted in `weather_records`.
   - WebSocket room signaling (`/api/v1/ws/consultations/{id}`) for real-time consultation chat and WebRTC voice/video calls.
   - *(Previous Spring Boot MVP files are preserved unmodified under `backend/legacy-spring/`.)*
3. **AI Service (`ai-service/`)**:
   - FastAPI microservice using **OpenCV** (`cv2` CLAHE contrast enhancement, Laplacian blur check, HSV foliage ratio) + **PyTorch / Hugging Face Transformers** (`linkanjarad/mobilenet_v2_1.0_224-plant-disease-identification`, 38 classes) for plant disease detection.
   - Low-confidence or cross-crop predictions are transparently flagged as uncertain (`is_uncertain = true`) with a recommendation to consult a verified Agriculture Expert.
   - Bilingual Telugu & English AgriBot supporting OpenAI Chat Completions (`OPENAI_API_KEY`) with a deterministic agronomy knowledge engine fallback.
