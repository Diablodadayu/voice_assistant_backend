# calendar_assistant backend

This is the FastAPI backend for the calendar_assistant project.

Common ways to run:

- Run as a module (recommended):

```bash
# from the project root `backend/`
python -m app.main
```

- Use `uvicorn` directly (development, hot reload):

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Why not `python app/main.py`? — By default running `python app/main.py` executes the script with its working directory set to `app/`, which prevents top-level `app` imports from working. The `app/main.py` includes a small compatibility snippet so direct execution often works, but the recommended approach is `python -m app.main` or `uvicorn app.main:app`.

If you prefer to run the file directly, make sure your current working directory is the project root (backend) or set `PYTHONPATH=.` first.

```bash
PYTHONPATH=. python app/main.py
```

## Known Problem

llama3.2:3b, model not stable
playwright:
operation on backend host's browser
can not locate time
didn't check time conflicted