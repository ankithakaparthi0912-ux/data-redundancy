Data Redundancy Removal System - Prototype

This project is a runnable prototype that demonstrates:
- ingestion API (Flask)
- canonicalization and fingerprinting
- exact deduplication with Postgres unique constraint + Redis quick set
- fuzzy matching with RapidFuzz
- a toy ML classifier for reducing false positives
- docker-compose to run Postgres and Redis

Quick start (Linux / macOS / WSL on Windows):

1. Start Postgres and Redis:
   docker compose up -d

2. Create virtual environment & install Python deps:
   python -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt

3. Train toy model:
   python train_model.py
   (creates model.pkl)

4. Initialize DB schema and run the app:
   python app.py

5. Test:
   curl -X POST http://127.0.0.1:5000/ingest -H "Content-Type: application/json" -d '{"name":"Alice Johnson","address":"123 Main St","phone":"+1 (555) 123-4567","email":"alice@example.com","source":"api"}'

Notes:
- The app expects Postgres at localhost:5432 with user dedupe / password dedupe and database dedupe_db (docker compose creates this).
- Redis at localhost:6379.
- For production hardening, see the project notes in code comments.
