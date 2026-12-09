# WeLoad24 Backend

FastAPI API foundation for the production customer, rider and operations system.

## Local development

1. Copy `.env.example` to `.env` and set a real `SECRET_KEY`.
2. Start infrastructure from the repository root:

```powershell
docker compose -f infra/docker-compose.yml up -d
```

3. Install the backend:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -e ".[dev]"
```

4. Create the first migration after reviewing models:

```powershell
alembic revision --autogenerate -m "initial production schema"
alembic upgrade head
```

5. Start the API:

```powershell
uvicorn app.main:app --reload --port 8000
```

Production mode intentionally refuses to simulate OTP/payment/provider success. Configure MSG91, Razorpay, Google Maps, Exotel and private object storage before enabling those workflows.

## Existing MySQL setup

The configured local schema is `weload24` on MySQL 8. The applied migration head can be checked with `alembic current`. Create an operations admin by setting `ADMIN_BOOTSTRAP_EMAIL` and `ADMIN_BOOTSTRAP_PASSWORD` in `.env`, then run:

```powershell
python scripts/create_admin.py
```

Sign in through `/api/v1/admin/auth/login`, enroll 2FA at `/api/v1/admin/auth/2fa/setup`, and verify it before using the dashboard. Provider credentials remain local secrets and are never committed.
