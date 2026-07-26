# AIVOA Complaint Copilot

An AI-assisted Customer Complaint Management System tailored to pharmaceutical manufacturing. It accepts a complaint email/PDF-style text, extracts a structured complaint record, guides a reviewer through completion, and produces a risk assessment with recommended next steps.

## Stack

- React + Vite + Redux Toolkit
- Python FastAPI + SQLAlchemy
- LangGraph for the complaint assessment workflow
- SQLite by default (set `DATABASE_URL` to use PostgreSQL/MySQL)
- Optional Groq (`gemma2-9b-it`) enrichment when `GROQ_API_KEY` is configured

## Run locally

Open two terminals from this directory.

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

```bash
cd frontend
npm install
npm run dev
```

Visit the URL shown by Vite. The frontend uses `http://localhost:8000` by default; override it with `VITE_API_URL`.

## Demo flow

1. Paste the included sample complaint (or upload a text/PDF/image placeholder).
2. Select **Analyse complaint**. The LangGraph workflow extracts product, batch, issue, patient impact, and evidence.
3. Review the prefilled **Log Customer Complaint** form and save it.
4. Use the AI Copilot panel to see the risk decision, completeness gaps, duplicate signal, CAPA recommendations, and suggested investigation actions.

The deterministic local rules make the project immediately demoable. When a Groq key is present, the extraction node also asks Gemma for a concise complaint summary.
