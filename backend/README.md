# Stream Selection API

    pip install -r requirements-dev.txt
    pytest
    uvicorn app.main:app --reload     # docs at /docs

Without credentials it runs in memory (data is lost on restart).

| Variable | Purpose |
|---|---|
| GOOGLE_APPLICATION_CREDENTIALS | path to service account key, kept outside this folder |
| ADMIN_KEY | required for /api/admin/stats (16+ characters in production) |
| ALLOWED_ORIGINS | comma-separated frontend URLs |
| ENVIRONMENT | set to production when deployed (automatic on Cloud Run) |
| GROQ_API_KEY | turns on the AI agents |
| YOUTUBE_API_KEY, TAVILY_API_KEY | optional resource links |

Not yet included: rate limiting, pagination of admin stats.
