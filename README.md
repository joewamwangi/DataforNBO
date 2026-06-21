# J Tech Global Lead Intelligence Platform

Discover, analyze, score, qualify, and organize high-probability SME prospects in Kenya for ICT, ELV, CCTV, Access Control, Networking, IP Telephony, Meeting Room Systems, Managed IT Services, and Annual Maintenance Contracts.

## Architecture

```
jtech-lead-intelligence/
├── backend/                    # FastAPI Python backend
│   ├── app/
│   │   ├── api/               # REST API endpoints
│   │   ├── models/            # SQLAlchemy database models
│   │   ├── schemas/           # Pydantic request/response schemas
│   │   ├── services/          # Business logic (scoring, analysis, scraping)
│   │   ├── utils/             # Helper utilities
│   │   ├── config.py          # Environment configuration
│   │   ├── database.py        # Database connection setup
│   │   └── main.py            # FastAPI application entry point
│   ├── Dockerfile
│   └── requirements.txt
├── frontend/                   # Next.js TypeScript frontend
│   ├── src/
│   │   ├── app/               # Pages (dashboard, leads, crm, exports, analytics)
│   │   ├── components/        # UI and feature components
│   │   ├── lib/               # API client and utilities
│   │   └── types/             # TypeScript type definitions
│   ├── Dockerfile
│   └── package.json
├── docker-compose.yml
└── README.md
```

## Tech Stack

| Component | Technology |
|-----------|-----------|
| Frontend | Next.js 14, TypeScript, TailwindCSS, ShadCN UI |
| Backend | FastAPI, Python 3.11 |
| Database | PostgreSQL 16 (async with SQLAlchemy) |
| AI | NVIDIA NIM APIs (OpenAI-compatible, Llama 3 70B) |
| Deployment | Vercel (frontend), Railway (backend + DB) |

## Prerequisites

- Python 3.11+
- Node.js 20+
- PostgreSQL 16 (or Docker)
- NVIDIA NIM API key (free tier available at https://build.nvidia.com)

## Quick Start with Docker

```bash
# Clone the repository
git clone <repo-url> && cd jtech-lead-intelligence

# Copy environment files
cp backend/.env.example backend/.env
cp frontend/.env.example frontend/.env.local

# Set your NVIDIA API key in backend/.env
# NVIDIA_API_KEY=your-key-here

# Start all services
docker-compose up --build

# Access:
# - Frontend: http://localhost:3000
# - Backend API: http://localhost:8000
# - API Docs: http://localhost:8000/docs
```

## Manual Setup

### Backend

```bash
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt

# Set environment variables
cp .env.example .env
# Edit .env with your database URL and NVIDIA API key

# Run migrations
alembic upgrade head

# Start server
uvicorn app.main:app --reload --port 8000
```

### Frontend

```bash
cd frontend
npm install
cp .env.example .env.local
npm run dev
```

## Environment Variables

### Backend (`backend/.env`)

| Variable | Description | Default |
|----------|-------------|---------|
| `DATABASE_URL` | PostgreSQL connection string | `postgresql+asyncpg://postgres:postgres@localhost:5432/jtech_leads` |
| `NVIDIA_API_KEY` | NVIDIA NIM API key | (required for AI analysis) |
| `NVIDIA_API_URL` | NVIDIA API endpoint | `https://integrate.api.nvidia.com/v1` |
| `NVIDIA_MODEL` | AI model name | `meta/llama3-70b-instruct` |
| `DEBUG` | Debug mode | `true` |
| `SECRET_KEY` | App secret key | (change in production) |

### Frontend (`frontend/.env.local`)

| Variable | Description | Default |
|----------|-------------|---------|
| `NEXT_PUBLIC_API_URL` | Backend API URL | `http://localhost:8000` |

## API Endpoints

### Companies
- `GET /api/companies` - List/filter companies
- `GET /api/companies/stats` - Dashboard statistics
- `GET /api/companies/:id` - Get company details
- `POST /api/companies` - Create company
- `PATCH /api/companies/:id` - Update company
- `DELETE /api/companies/:id` - Delete company
- `POST /api/companies/discover?url=` - Auto-discover from website

### CRM
- `GET /api/crm` - List CRM records
- `GET /api/crm/stats` - CRM statistics
- `POST /api/crm` - Create CRM record
- `PATCH /api/crm/:id` - Update CRM record
- `DELETE /api/crm/:id` - Delete CRM record

### Analysis
- `POST /api/analysis/analyze` - AI analyze company
- `POST /api/analysis/analyze-bulk` - Bulk analysis
- `GET /api/analysis/:company_id` - Get analysis result

### Exports
- `GET /api/exports/csv` - Export as CSV
- `GET /api/exports/excel` - Export as Excel
- `GET /api/exports/json` - Export as JSON

## Lead Scoring Model

Scores range from 0-100 based on weighted factors:

| Factor | Weight | Description |
|--------|--------|-------------|
| Industry Fit | ±20 | Prioritizes target industries, excludes government |
| Location Priority | +10 | Nairobi priority areas get bonus |
| Founding Year | ±15 | Newer companies (2018+) preferred |
| Employee Count | ±15 | 5-150 employees is ideal |
| Growth Signals | +15 | Hiring, expansion, new offices |
| Technology Signals | +10 | Website, software, digital presence |
| Procurement Penalty | -30 | Government procurement indicators |
| Exclusion Industry | -50 | Government/public sector |
| Founder Visibility | +5 | Founder presence on LinkedIn |

## Features

- **Dashboard**: Real-time overview of pipeline, top leads, industry/location breakdown
- **Lead Discovery**: Auto-scrape company websites for data
- **Smart Scoring**: Multi-factor lead scoring with detailed rationale
- **AI Analysis**: NVIDIA NIM-powered insights for each company
- **CRM**: Airtable-style pipeline management (new → contacted → proposal → won/lost)
- **Exports**: CSV, Excel, and JSON export options
- **Exclusion Engine**: Automatically filters government/procurement-heavy companies

## Deployment

### Vercel (Frontend)

```bash
cd frontend
npx vercel --prod
```

Set environment variable: `NEXT_PUBLIC_API_URL` = your Railway backend URL

### Railway (Backend)

```bash
cd backend
# Create new Railway project from the backend directory
# Add PostgreSQL plugin
# Set environment variables
# Deploy
```

## Free Tier Limits

- **Vercel**: 100GB bandwidth, 6000 build minutes/month
- **Railway**: $5 credit/month (enough for small DB + backend)
- **NVIDIA NIM**: Free tier with rate limits (sufficient for development)
- **GitHub**: Free for public/private repos
