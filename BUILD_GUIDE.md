# Apartment Maintenance Tickets — Complete Build Guide

> Status: **NOTED ONLY — do not build until asked.**
> Project folder: Fix-Flow

## 1) Project one-liner

Society/apartment maintenance complaint system jisme resident ticket + photo raise kare, staff assign/status update kare, resolve ke baad rating aaye, admin basic report dekhe.

**Resume line:**
Developed a resident complaint and maintenance workflow app with role-based access, assignment, status tracking, and resolution ratings.

**Personal story (interview):**
Society caretaker leave kar gaya tha, complaints WhatsApp pe lose ho rahi thin — isliye structured ticket workflow banaya.

## 2) Tech stack

| Layer | Choice |
|-------|--------|
| Backend | Django + Django REST Framework |
| Frontend | HTML + CSS + JS (Django templates / fetch API) |
| Auth | Session (preferred with templates) or JWT |
| DB | SQLite (dev/demo) → later Postgres |
| Media | local `media/` for ticket photos |
| Extra | Django filters, Pillow |

## 3) Roles (RBAC — simple)

| Role | Permissions |
|------|-------------|
| resident | Create ticket, view own tickets, rate resolved |
| staff | View open/assigned, assign, update status, resolve |
| admin | All tickets, manage categories/users, reports |

**Object rules:**
- Resident → only own tickets
- Staff → open + assigned to them (admin can allow all)
- Admin → everything

## 4) Status flow

```
open → assigned → in_progress → resolved
                              ↘ rejected (optional)
resolved → reopened (optional)
```

**MVP statuses:** `open`, `assigned`, `in_progress`, `resolved`

## 5) Apps structure

```
maintenance_desk/
  manage.py
  config/           # settings, urls
  accounts/         # user, roles, auth
  tickets/          # categories, tickets, ratings
  reports/          # admin stats
  templates/
  static/
  media/
```

## 6) Models (final MVP)

### accounts.User (custom user recommended)
- email/username
- role: `resident` | `staff` | `admin`
- block / flat_number (for residents)
- phone (optional)
- is_active

### tickets.Category
- name (Plumbing, Electrical, Cleaning, Lift, Other)
- is_active

### tickets.Ticket
- ticket_no (auto, e.g. TKT-0001)
- title, description
- category (FK)
- photo (ImageField, optional but keep in MVP)
- priority: `low` | `medium` | `high`
- status: `open` | `assigned` | `in_progress` | `resolved`
- created_by (FK User)
- assigned_to (FK User, null)
- block / flat_number (snapshot from resident)
- resolution_note (text, null)
- created_at / updated_at
- resolved_at (null)

### tickets.TicketRating
- ticket (OneToOne)
- rated_by (FK User)
- score (1–5)
- comment (optional)
- created_at

### tickets.TicketEvent (optional but strong — audit trail)
- ticket, actor
- from_status / to_status
- note, created_at

## 7) API list (DRF)

### Auth
- `POST /api/auth/register/` (resident)
- `POST /api/auth/login/`
- `POST /api/auth/logout/`
- `GET /api/auth/me/`

### Categories
- `GET /api/categories/`
- `POST /api/categories/` (admin)
- `PATCH /api/categories/{id}/` (admin)

### Tickets
- `GET /api/tickets/` — resident: own; staff: open + assigned; admin: all
- `POST /api/tickets/` (resident/admin)
- `GET /api/tickets/{id}/`
- `POST /api/tickets/{id}/assign/` (staff/admin) body: `{assigned_to}`
- `POST /api/tickets/{id}/status/` (staff/admin) body: `{status, note?}`
- `POST /api/tickets/{id}/rate/` (owner resident) body: `{score, comment?}`

### Reports (admin)
- `GET /api/reports/summary/`
  - returns: total, open, assigned, in_progress, resolved, avg_rating

**Useful filters:** status, category, priority, block, date range

## 8) Pages (HTML/CSS/JS)

### Common
- Login / Register
- Navbar by role

### Resident
- Dashboard (my open/resolved counts)
- Raise Ticket form
- My Tickets list
- Ticket Detail (+ rate form if resolved)

### Staff
- Work Queue (open/high priority first)
- Ticket Detail (assign/status/resolution note)

### Admin
- All Tickets + filters
- Categories manage
- Staff list (basic)
- Reports page

**JS:** fetch APIs, status badge colors, image preview before upload, filter without full reload (optional)

## 9) Permission matrix (implement exactly)

| Action | Resident | Staff | Admin |
|--------|----------|-------|-------|
| Register self | ✅ | ❌ | ❌ |
| Create ticket | ✅ | ❌ | ✅ |
| View own ticket | ✅ | ✅ (if assigned/open policy) | ✅ |
| Assign ticket | ❌ | ✅ | ✅ |
| Change status | ❌ | ✅ | ✅ |
| Rate ticket | ✅ (own + resolved) | ❌ | ❌ |
| Reports | ❌ | ❌/optional | ✅ |
| Manage categories | ❌ | ❌ | ✅ |

## 10) Build flow (phase-wise)

### Phase 0 — Setup
virtualenv + Django + DRF + Pillow; project/apps; custom user + role; base templates; SQLite + media  
**Checkpoint:** server runs, admin opens

### Phase 1 — Auth + RBAC skeleton
register/login/logout; role redirects; permission classes (`IsResident`, `IsStaff`, `IsAdmin`, `IsOwner`); `/api/auth/me/`  
**Checkpoint:** 3 roles alag home dekhte hain

### Phase 2 — Categories + Create Ticket
Category + seed; Ticket + ticket_no; create form + image; my tickets list/detail  
**Checkpoint:** resident photo ke sath complaint bana sake

### Phase 3 — Staff workflow
queue page; assign; status transitions; resolution_note; TicketEvent (optional)  
**Checkpoint:** open → assigned → in_progress → resolved

### Phase 4 — Ratings
rating model; only owner + resolved; avg for admin later  
**Checkpoint:** resolved ticket pe 1–5 rating save

### Phase 5 — Admin reports
summary API; counts by status/category; avg rating  
**Checkpoint:** admin dashboard meaningful numbers

### Phase 6 — Polish + demo data
validations; empty states; mobile CSS; seed command; README + screenshots  
**Checkpoint:** 5-minute demo ready

## 11) 10-day plan

| Day | Focus |
|-----|-------|
| 1 | setup, apps, custom user, base UI |
| 2 | auth + role redirects + permissions |
| 3 | Category + Ticket models, migrations |
| 4 | raise ticket + my tickets UI/API |
| 5 | staff queue + assign |
| 6 | status updates + resolution note |
| 7 | ratings |
| 8 | admin reports |
| 9 | bugfix, permissions hardening, seed data |
| 10 | UI polish, README, demo script practice |

## 12) Business rules (enforce in code)

- Resident freely delete na kare (optional soft close)
- Status skip random na ho (MVP me allow bhi kar sakte ho — decide policy)
- Rating sirf ek baar
- `assigned_to` ke bina `assigned` status na lage
- Photo size limit (2–5 MB)
- Priority default: medium

## 13) Seed demo data (interview)

- 1 admin
- 2 staff
- 3 residents (A-101, A-102, B-201)
- 5 categories
- 8 tickets mixed statuses
- 3 ratings

## 14) Demo script (2–3 min)

1. Resident A-101 login → plumbing ticket + photo
2. Staff login → queue → assign → in_progress
3. Staff → resolved + note “washer replaced”
4. Resident → rate 5★
5. Admin → report: open/resolved/avg rating

## 15) Interview talking points

- Real problem: caretaker left, WhatsApp chaos
- RBAC + object ownership
- Clear state machine
- DRF API + HTML/JS frontend
- SQLite now, Postgres-ready settings pattern
- Future: notifications, SLA timers, multi-society tenancy

## 16) Future upgrades (post-MVP)

- Email/WhatsApp notify on status change
- SLA due time by priority
- Reopen ticket
- Staff workload balancing
- Postgres + cloud deploy
- Multi-society (buildings)

## 17) Build order mantra

```
Auth → Create Ticket → List/Detail → Assign/Status → Rating → Report → Polish
```
