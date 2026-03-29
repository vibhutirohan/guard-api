# GuardAI Feedback Points API

This project converts the feedback points notebook into a FastAPI REST API and is structured so it can be pushed to GitHub and deployed on Vercel.

## Project structure

```text
guard-api/
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── schemas.py
│   ├── services.py
│   └── store.py
├── app.py
├── requirements.txt
├── .python-version
└── .gitignore
```

## Local setup

```bash
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Open:

- `http://127.0.0.1:8000/docs`

## Main endpoints

- `GET /`
- `POST /calculate-points`
- `POST /helpers`
- `GET /helpers`
- `GET /helpers/{helper_id}`
- `POST /helpers/{helper_id}/reviews`
- `GET /helpers/{helper_id}/summary`
- `GET /leaderboard`

## Example review request

`POST /helpers/1/reviews`

```json
{
  "seeker_name": "Maria Lopez",
  "stars": 5,
  "feedback": "She found me emergency housing within 24 hours. Truly life-changing support."
}
```

## Git commands

```bash
git init
git add .
git commit -m "Initial FastAPI API"
git branch -M main
git remote add origin https://github.com/vibhutirohan/guard-api.git
git push -u origin main
```

## Vercel deployment

1. Import the GitHub repo into Vercel.
2. Deploy the project.
3. Open `/docs` on the deployed URL.

## Important note

This version uses in-memory storage. On Vercel, data resets between deployments and serverless instance restarts. For persistence, move helpers and reviews to a database such as Supabase, PostgreSQL, or SQLite.
