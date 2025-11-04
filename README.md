# FocusMe FastAPI (SQL Server on Somee)

Minimal API for posture sessions, rewards and redemptions, ready for Render.

## Quick start (local)

1. Create `.env` in project root:

```
DB_HOST=FocusMePr.mssql.somee.com
DB_PORT=1433
DB_USER=your_user
DB_PASSWORD=your_password
DB_NAME=your_db
```

2. Install & run:

```bash
pip install -r requirements.txt
uvicorn app.main:app --reload
```

## Deploy to Render

- Create a new Web Service from this repo.
- Runtime: Python 3.x
- Start command is already in `Procfile` (Render auto-detects it).
- Add environment variables from `.env` into Render's dashboard.

## Notes

- Uses **pymssql** (FreeTDS) to connect to SQL Server on Somee — no extra ODBC driver needed.
- Endpoints are minimal and map directly to the DB schema you created.
