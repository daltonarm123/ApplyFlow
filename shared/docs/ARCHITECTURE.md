# ApplyFlow Architecture

## Services
- API: FastAPI, SQLAlchemy, SQLite default (PostgreSQL-ready)
- Worker: Python queue consumer executing queued applications with ATS adapters
- Web: React + Vite dashboard
- Mobile: Expo React Native companion app

## Core Flow
1. User is created
2. User authenticates and receives JWT
3. User sets job intent and filters (required first step)
4. Resume text is parsed into skills + experience
5. Jobs are ingested
6. Match scores are generated
7. Auto queue adds only high-fit jobs and pushes IDs to Redis
8. Worker reads queue and submits through ATS adapters
9. Dashboard shows conversion metrics

## Data Model Focus
- UserProfile
- UserPreferences
- ResumeProfile
- JobPosting
- MatchScore
- Application
