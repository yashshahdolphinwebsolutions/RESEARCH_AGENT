# Research Agent — AI-Powered Requirements Analyzer

An end-to-end AI system that accepts project requirement documents, analyzes them, generates intelligent clarification questions, validates tech stacks, and exports structured questionnaires as PDF/DOCX.

---

## Architecture

```
User Input → Document Extraction → Requirement Analyzer
           → ChromaDB Retrieval  → Tech Stack Validator
           → Confidence Scoring  → Retry Engine
           → Human Approval (if needed)
           → Question Generator  → PDF/DOCX Export
```

---

## Project Structure

```
research_agent/
├── backend/               # Flask API
│   ├── app/
│   │   ├── api/           # Routes + Controllers
│   │   ├── agents/        # AI agents (requirement, question, confidence, retry)
│   │   ├── services/      # ChromaDB, Extraction, Export, Approval, Validation
│   │   ├── models/        # SQLAlchemy models
│   │   ├── utils/         # LLM client, file utils, decorators
│   │   └── config/        # Environment config
│   ├── main.py
│   └── requirements.txt
├── frontend/              # React + Vite
│   └── src/
│       ├── pages/         # Login, Dashboard, Upload, Analysis, Questions, Approval, Export
│       ├── layouts/       # MainLayout (sidebar), AuthLayout
│       ├── services/      # Axios API client
│       └── store/         # Zustand auth store
├── chromadb/              # Vector DB persistence
├── scripts/               # init_db.py, seed_chromadb.py
└── docs/
```

---

## Setup

### Backend

```bash
cd backend
cp .env.example .env          # Fill in your values
pip install -r requirements.txt

# Initialize the database
python scripts/init_db.py

# Seed ChromaDB knowledge base
python scripts/seed_chromadb.py

# Run Flask
python main.py
```

### Frontend

```bash
cd frontend
npm install
npm run dev                   # Starts at http://localhost:5173
```

---

## Environment Variables (`.env`)

| Variable             | Description                          |
|----------------------|--------------------------------------|
| `DATABASE_URL`       | PostgreSQL connection string         |
| `SECRET_KEY`         | Flask secret key                     |
| `JWT_SECRET_KEY`     | JWT signing key                      |
| `LLM_PROVIDER`       | `openai` or `ollama`                 |
| `OPENAI_API_KEY`     | OpenAI API key                       |
| `OPENAI_MODEL`       | e.g. `gpt-4o-mini`                   |
| `OLLAMA_BASE_URL`    | e.g. `http://localhost:11434`        |
| `OLLAMA_MODEL`       | e.g. `llama3`                        |
| `CHROMA_PERSIST_DIR` | Path to ChromaDB storage             |
| `CONFIDENCE_THRESHOLD` | Min score to skip retry (default 0.9) |
| `MAX_RETRY_COUNT`    | Max retries before human approval (default 3) |

---

## API Reference

| Method | Endpoint                         | Description                      |
|--------|----------------------------------|----------------------------------|
| POST   | `/api/auth/register`             | Create account                   |
| POST   | `/api/auth/login`                | Login, receive JWT               |
| POST   | `/api/upload/`                   | Upload file or manual text       |
| POST   | `/api/analyze/`                  | Run AI analysis pipeline         |
| GET    | `/api/analyze/<id>`              | Get analysis result              |
| POST   | `/api/questions/generate`        | Generate questionnaire           |
| GET    | `/api/questions/<session_id>`    | Get questions                    |
| PUT    | `/api/questions/<id>/answer`     | Save answer                      |
| GET    | `/api/approval/pending`          | List pending approvals           |
| POST   | `/api/approval/<id>/approve`     | Approve workflow                 |
| POST   | `/api/approval/<id>/reject`      | Reject workflow                  |
| GET    | `/api/export/pdf/<session_id>`   | Download PDF                     |
| GET    | `/api/export/docx/<session_id>`  | Download DOCX                    |

---

## Development Phases

- **Phase 1** ✅ — Setup, Auth, Upload, Extraction
- **Phase 2** ✅ — Requirement Analyzer, ChromaDB, Question Generation
- **Phase 3** ✅ — Confidence Scoring, Retry Engine, Human Approval
- **Phase 4** ✅ — PDF/DOCX Export, Logging
- **Phase 5** 🔜 — Optimization, Testing, Dashboard analytics
