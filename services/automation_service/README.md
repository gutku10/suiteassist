# Automation Service

Background scheduling and daily briefing generation.

## Phase 5

- APScheduler (one instance)
- 9:00 AM briefing in user timezone
- Gmail delivery via Google Service
- Persistent job execution records

## Run

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8004
```

## Tests

```bash
pytest
```
