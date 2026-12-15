# Fix-Flow

Society/apartment maintenance complaint system jisme resident ticket + photo raise kare, staff assign/status update kare, resolve ke baad rating aaye, admin basic report dekhe.

## Features

- Role-based access: resident, staff, admin
- Raise maintenance ticket with optional photo
- Staff work queue: assign + status updates
- Resolution note on resolve
- Resident rating (1–5) after resolved
- Admin summary reports
- Demo seed data for quick walkthrough

## Tech stack

- Backend: Django + Django REST Framework
- Frontend: Django templates + HTML/CSS/JS
- Auth: session-based
- DB: SQLite (dev/demo)
- Media: local `media/` for ticket photos
- Extra: Pillow

## Setup

1. Create / activate venv (already hai to skip create):

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

2. Install packages:

```powershell
pip install django djangorestframework pillow
```

3. Project root me `.env` banao:

```
SECRET_KEY=your-secret-key-here
```

4. Migrate + seed + run:

```powershell
.\venv\Scripts\python.exe manage.py migrate
.\venv\Scripts\python.exe manage.py seed_demo
.\venv\Scripts\python.exe manage.py runserver
```

Open: http://127.0.0.1:8000/

## Demo accounts

Password for all: `Demo@12345`

| Username | Role |
|----------|------|
| demo_admin | admin |
| staff1 | staff |
| resident_a101 | resident |

(Optional: `staff2`, `resident_a102`, `resident_b201` — same password)

## Demo flow (2–3 min)

1. Login as `resident_a101` → raise a plumbing ticket (+ photo optional)
2. Login as `staff1` → open queue → assign → set `in_progress`
3. Staff → mark `resolved` + resolution note
4. Resident → rate 1–5 stars
5. Login as `demo_admin` → reports: open / resolved / avg rating

## Project structure

- `accounts/` — custom user, roles, auth API/UI
- `tickets/` — categories, tickets, ratings, assign/status
- `reports/` — admin summary
- `templates/` + `static/` — UI
- `config/` — settings, urls
