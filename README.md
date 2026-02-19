# Django Movie Survey App

Flow implemented:
1. Consent form (explicit webcam recording notice)
2. Movie carousel (IMDb-style set of movies)
3. Click movie -> description appears immediately
4. Optional detail page with review snippets (SST-labeled)
5. Webcam clips uploaded in the background after consent

## Quick start

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python manage.py makemigrations
python manage.py migrate
python manage.py runserver
```

Open: `http://127.0.0.1:8000/`

## Notes

- Default DB is SQLite (`db.sqlite3`).
- Webcam clips are stored under `media/webcam_clips/`.
- If you want SQL Server later, change `DATABASES` in `survey_project/settings.py` to use `mssql-django`.
