# ApplyFlow ⚡

**AI-powered job search & application tracking platform**

ApplyFlow finds jobs that actually match your resume, scores each listing with AI, and helps you track every application in one clean dashboard — so you stop spamming applications and start landing interviews.

---

## ✨ Features

| Feature | Status |
|---|---|
| Resume upload + AI parsing (skills, experience, education) | ✅ |
| Job aggregation from Adzuna & JSearch | ✅ |
| AI match scoring (skill · experience · location · salary) | ✅ |
| Semantic similarity via OpenAI embeddings | ✅ |
| Application queue & tracker dashboard | ✅ |
| Analytics (response rate, interview rate, offer rate) | ✅ |
| Auth (JWT, register/login) | ✅ |
| Auto-apply via browser automation | 🔜 Phase 2 |
| Mobile app (React Native) | 🔜 Phase 2 |

---

## 🏗️ Tech Stack

**Backend**
- [FastAPI](https://fastapi.tiangolo.com/) — async Python API
- [PostgreSQL](https://www.postgresql.org/) — primary database
- [SQLAlchemy 2](https://www.sqlalchemy.org/) — async ORM
- [Alembic](https://alembic.sqlalchemy.org/) — database migrations
- [Redis](https://redis.io/) + [Celery](https://docs.celeryq.dev/) — background task queue (Phase 2)
- [OpenAI API](https://platform.openai.com/) — resume parsing & embeddings

**Frontend**
- [React 18](https://react.dev/) + [Vite](https://vitejs.dev/)
- [Tailwind CSS](https://tailwindcss.com/)
- [Recharts](https://recharts.org/) — analytics charts
- [React Router v6](https://reactrouter.com/)

---

## 🚀 Quick Start (Docker)

### Prerequisites
- Docker & Docker Compose
- An [OpenAI API key](https://platform.openai.com/api-keys)

### 1. Clone and configure

```bash
git clone https://github.com/daltonarm123/ApplyFlow.git
cd ApplyFlow
cp .env.example .env
# Edit .env — set OPENAI_API_KEY and SECRET_KEY at minimum
```

### 2. Start everything

```bash
docker compose up --build
```

| Service | URL |
|---|---|
| Frontend | http://localhost:5173 |
| Backend API | http://localhost:8000 |
| API docs | http://localhost:8000/docs |

---

## 🛠️ Local Development (without Docker)

### Backend

```bash
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

# Copy and edit env file
cp ../.env.example .env

# Run migrations
alembic upgrade head

# Start dev server
uvicorn app.main:app --reload
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

---

## 🧪 Tests

```bash
cd backend
pytest tests/ -v
```

---

## 📐 AI Match Scoring

Each job is scored against your resume using a weighted multi-factor model:

| Factor | Weight | How it's calculated |
|---|---|---|
| **Skills** | 40% | % of required job skills present in your resume |
| **Experience** | 30% | Level compatibility (entry / mid / senior) |
| **Location** | 15% | Preference match; remote = always 100% |
| **Salary** | 15% | Job offer vs. your preferred range |

When OpenAI embeddings are available, a semantic similarity score is blended in (30% weight) on top of the rule-based score.

**Example:**
```
Resume:  Python, FastAPI, PostgreSQL, React  ·  mid-level
Job:     Backend Engineer, Remote, $120–160k, requires Python/FastAPI

Skills       → 100%
Experience   →  100%
Location     →  100% (remote)
Salary       →  100%
─────────────────────────────
Match Score  →  100%
```

---

## 📂 Project Structure

```
ApplyFlow/
├── backend/
│   ├── app/
│   │   ├── main.py           # FastAPI app entry point
│   │   ├── config.py         # Settings (env vars)
│   │   ├── database.py       # Async SQLAlchemy engine
│   │   ├── dependencies.py   # Auth dependency injection
│   │   ├── models/           # SQLAlchemy ORM models
│   │   ├── routes/           # API route handlers
│   │   ├── schemas/          # Pydantic request/response schemas
│   │   └── services/
│   │       ├── ai_parser.py      # OpenAI resume parser
│   │       ├── job_aggregator.py # Adzuna + JSearch fetcher
│   │       ├── job_matcher.py    # AI match scoring engine
│   │       └── auth.py           # JWT + password hashing
│   ├── alembic/              # Database migrations
│   ├── tests/                # Unit tests
│   └── requirements.txt
├── frontend/
│   └── src/
│       ├── pages/            # Dashboard, Jobs, Applications, Resume
│       ├── components/       # Navbar, JobCard, ResumeUpload
│       ├── hooks/            # useAuth
│       └── services/api.js   # Axios API client
├── docker-compose.yml
├── .env.example
└── README.md
```

---

## 🗺️ Roadmap

### Phase 1 (Current — MVP)
- [x] Resume upload + AI parsing
- [x] Job aggregation (Adzuna, JSearch)
- [x] AI match scoring
- [x] Application tracker dashboard
- [x] Auth (JWT)

### Phase 2
- [ ] Auto-apply via Playwright browser automation (Workday, Greenhouse, Lever)
- [ ] AI-generated cover letters
- [ ] Resume optimization suggestions
- [ ] Mobile app (React Native / Expo)

### Phase 3
- [ ] Interview prep AI
- [ ] Salary negotiation AI
- [ ] Premium subscription tiers

---

## 💰 Planned Monetization

| Tier | Price | Features |
|---|---|---|
| **Free** | $0 | 10 job matches/day, manual apply |
| **Basic** | $19/mo | Unlimited matches, AI resume optimization |
| **Pro** | $49/mo | Auto-apply, analytics, unlimited jobs |
| **Elite** | $99/mo | Interview prep AI, salary negotiation AI |

---

## 📄 License

MIT
