from app.core.config import get_settings
from app.core.security import hash_password
from app.db import SessionLocal
from app.models import AdminUser


def main() -> None:
    settings = get_settings()
    if not settings.admin_bootstrap_email or not settings.admin_bootstrap_password:
        raise SystemExit("Set ADMIN_BOOTSTRAP_EMAIL and ADMIN_BOOTSTRAP_PASSWORD in backend/.env")
    db = SessionLocal()
    try:
        existing = db.query(AdminUser).filter(AdminUser.email == settings.admin_bootstrap_email.lower()).first()
        if existing:
            print("Admin already exists")
            return
        db.add(AdminUser(email=settings.admin_bootstrap_email.lower(), password_hash=hash_password(settings.admin_bootstrap_password)))
        db.commit()
        print("Admin created; login and enroll 2FA before operating the dashboard")
    finally:
        db.close()


if __name__ == "__main__":
    main()
