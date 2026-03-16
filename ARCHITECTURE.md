# InsightFlow AI — System Architecture

## Overview

InsightFlow AI is a **Conversational Business Intelligence** platform that converts natural language questions into interactive dashboards powered by the **Google Gemini API** and **SQLite**.

```
┌──────────────────────────┐
│     Next.js Frontend     │  Port 3000
│  (React 18 + TypeScript) │
│  ┌────────────────────┐  │
│  │ Dashboard (Recharts)│  │
│  │ Upload Zone (CSV)   │  │
│  │ Insight Panel (AI)  │  │
│  │ Suggestions Carousel│  │
│  └────────────────────┘  │
└──────────┬───────────────┘
           │ HTTP/JSON (axios)
           ▼
┌──────────────────────────┐
│     FastAPI Backend      │  Port 8002
│    (Python 3.12)         │
│  ┌────────────────────┐  │
│  │ API Layer          │  │
│  │  /api/query        │  │
│  │  /api/upload-csv   │  │
│  │  /api/suggestions  │  │
│  │  /api/feedback     │  │
│  │  /api/export       │  │
│  │  /api/health       │  │
│  └────────┬───────────┘  │
│  ┌────────▼───────────┐  │
│  │ Service Layer      │  │
│  │  SQL Generator     │──┼──► Google Gemini API
│  │  Chart Selector    │  │    (gemini-2.0-flash)
│  │  Insight Generator │  │
│  │  Data Ingestion    │  │
│  │  Query Processor   │  │
│  └────────┬───────────┘  │
│  ┌────────▼───────────┐  │
│  │ Database Layer     │  │
│  │  SQLite + Pandas   │  │
│  │  query_history     │  │
│  │  feedback_log.txt  │  │
│  └────────────────────┘  │
└──────────────────────────┘
```

## Data Flow

1. **User uploads CSV** → `data_ingestion.py` cleans data → SQLite table created
2. **User types question** → `sql_generator.py` calls Gemini → SQL generated
3. **SQL executed** → `query_processor.py` runs it → DataFrame returned
4. **Chart selected** → `chart_selector.py` picks type → Config sent to frontend
5. **Insights generated** → `insight_generator.py` calls Gemini → Text returned
6. **Frontend renders** → Recharts draws chart → InsightPanel shows insights

## Tech Stack

| Layer | Technology | Purpose |
|-------|-----------|---------|
| Frontend | Next.js 14, React 18, TypeScript | UI Framework |
| Styling | TailwindCSS | Design system |
| Charts | Recharts | 12+ chart types |
| Animations | Framer Motion | Smooth transitions |
| State | Zustand | Client state management |
| HTTP | axios | API client |
| Backend | FastAPI, Python 3.12 | REST API server |
| AI/LLM | Google Gemini API | SQL generation, insights |
| Database | SQLite | Data storage |
| Data | Pandas, NumPy | Data processing |
| Deployment | Docker, docker-compose | Containerization |
| CI/CD | GitHub Actions | Automated testing |

## Color Palette

| Name | Hex | Usage |
|------|-----|-------|
| Deep Navy | `#00296B` | Primary text, headers |
| Steel Blue | `#003F88` | Secondary elements |
| Professional Blue | `#00509D` | Tertiary, links |
| Warm Gold | `#FDC500` | Primary CTA buttons |
| Bright Yellow | `#FFD500` | Secondary CTA |

## Security

- **SQL Injection Prevention**: Dangerous keywords (DROP, DELETE, UPDATE) blocked
- **Input Validation**: Pydantic models validate all API inputs
- **CORS**: Restricted to localhost:3000 origins
- **File Validation**: CSV-only uploads, 50MB size limit
- **Rate Limiting**: Graceful handling of Gemini API quotas

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/health` | System health check |
| POST | `/api/query` | Natural language → SQL → Results |
| POST | `/api/upload-csv` | CSV file ingestion |
| POST | `/api/chat` | Conversational follow-up |
| GET | `/api/suggestions` | Smart query suggestions |
| POST | `/api/export` | Export results (CSV/JSON) |
| POST | `/api/feedback` | AI feedback (thumbs up/down) |
