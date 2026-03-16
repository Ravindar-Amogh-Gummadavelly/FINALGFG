# InsightFlow AI

**Conversational Business Intelligence** — Transform natural language questions into interactive dashboards powered by Google Gemini AI.

## Quick Start

```bash
# 1. Backend
cd backend
pip install -r requirements.txt
cp .env.example .env   # Add your GOOGLE_API_KEY
python main.py          # Runs on http://localhost:8002

# 2. Frontend
cd frontend
npm install
npm run dev             # Runs on http://localhost:3000
```

## Features

- 🗣️ **Natural Language Queries** — Ask questions in plain English
- 📊 **12+ Chart Types** — Bar, Line, Pie, Area, Scatter, and more
- 🤖 **AI Insights** — Gemini-powered analysis with **bold** highlights
- 📤 **CSV Upload** — Auto-cleaning, type inference, schema detection
- 🔗 **Dashboard Sharing** — Copy a URL to share with teammates
- 👍 **AI Feedback** — Thumbs up/down to improve suggestions
- 💡 **Smart Suggestions** — Personalized based on query history
- 📖 **Site Guide** — Built-in chatbot explaining all features
- 🐳 **Docker Ready** — One-command deployment

## Architecture

See [ARCHITECTURE.md](./ARCHITECTURE.md) for full system design.

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Frontend | Next.js 14, React 18, TypeScript, TailwindCSS, Recharts, Framer Motion |
| Backend | FastAPI, Python 3.12, Pandas, SQLite |
| AI | Google Gemini API (`gemini-2.0-flash`) |
| DevOps | Docker, GitHub Actions CI/CD |

## Color Palette

| Color | Hex | Usage |
|-------|-----|-------|
| Deep Navy | `#00296B` | Primary text |
| Steel Blue | `#003F88` | Secondary |
| Professional Blue | `#00509D` | Tertiary |
| Warm Gold | `#FDC500` | CTA buttons |
| Bright Yellow | `#FFD500` | Accents |

## Testing

```bash
cd backend
pytest tests/ -v
```

## Docker Deployment

```bash
# Create .env with GOOGLE_API_KEY
docker compose up --build
```

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/health` | System health |
| POST | `/api/query` | NL → SQL → Dashboard |
| POST | `/api/upload-csv` | CSV ingestion |
| GET | `/api/suggestions` | Smart suggestions |
| POST | `/api/feedback` | AI feedback |
| POST | `/api/export` | Data export |
| POST | `/api/chat` | Follow-up queries |

## License

MIT