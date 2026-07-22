# Coremega Backend (Django + DRF)

See also: [`../BACKEND_PLAN.md`](../BACKEND_PLAN.md)

## Setup

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements/local.txt
python manage.py migrate
python manage.py seed_coremega
python manage.py runserver 0.0.0.0:8000
```

API base: `http://127.0.0.1:8000/api/v1/`

Admin: create with `python manage.py createsuperuser` → `/admin/`

## Seed

`seed_coremega` loads:
- 4 stores
- 3 capacities
- 24 games
- offers from `scripts/seed_data/offers.live.json`
- 12 store reviews

## Apps

| App | Responsibility |
|-----|----------------|
| `catalog` | Games + list/detail/search/banner APIs |
| `marketplace` | Stores, capacities, offers, sync meta |
| `reviews` | Store reviews |
| `cart` | Multi-store cart optimizer |
