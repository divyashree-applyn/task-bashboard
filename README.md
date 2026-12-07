# Appliku sample dashboard

A small Python app you can run on your laptop and deploy from the Appliku dashboard.

The browser loads the frontend. The frontend calls the backend API. The backend reads and writes the database.

```
frontend/  --HTTP JSON /api-->  backend/  --SQL-->  SQLite locally, PostgreSQL on Appliku
```

## Layout

```
appliku-dashboard-sample/
  appliku.yml          Appliku build image, web process, and PostgreSQL
  Procfile             same web command, if you set the process in the dashboard
  requirements.txt
  backend/
    main.py            FastAPI app: pages, /api/*, database calls
    database.py        DATABASE_URL or local SQLite
    models.py          tasks table
    init_db.py         create tables and seed rows (Appliku release command)
  frontend/
    index.html         dashboard page
    styles.css
    app.js             calls /api/health, /api/stats, /api/tasks
```

## Run on your laptop

From this folder:

```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
```

Open http://127.0.0.1:8000

With no `DATABASE_URL`, rows are stored in `data/app.db` (SQLite). That file is created on first start and is not committed.

To point the same code at PostgreSQL locally, copy `.env.example` to `.env` and set:

```
DATABASE_URL=postgresql://USER:PASSWORD@localhost:5432/dbname
```

## Deploy on Appliku

1. Push this folder to GitHub or GitLab.
2. In the Appliku dashboard, open **Applications** and choose **Add Application**.
3. Pick the repository and branch, and the server you already connected.
4. Appliku reads `appliku.yml`:
   - build image `python-3.12`
   - container port `8000`
   - PostgreSQL 16 database named `db`
   - `DATABASE_URL` set from that database (private URL)
   - release command `python -m backend.init_db` (creates the `tasks` table)
   - web process `gunicorn backend.main:app --worker-class uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000 --log-file -`
5. Deploy, then open **View Application**.

If you create the database from the dashboard instead of `appliku.yml`, add it on the application overview (**Add Database** → PostgreSQL) and set environment variable `DATABASE_URL` to the database private connection URL. Set the web process to the gunicorn command above and the container port to `8000`.

The frontend does not need a second Appliku app. FastAPI serves `frontend/` and the API on the same port.
