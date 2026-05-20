from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.seed_data import (
    ANALYZE_RESULTS,
    ANALYZE_STATUSES,
    CHANNELS,
    EXCEPTION_TYPES,
    ROLES,
)
from app.db.session import SessionLocal
from app.models.analyze_result import AnalyzeResult
from app.models.analyze_status import AnalyzeStatus
from app.models.channel import Channel
from app.models.exception_type import ExceptionType
from app.models.role import Role

def _seed_model(db: Session, model: type, items: list[dict[str, str]]) -> int:
    created_count = 0
    for item in items:
        name = item["name"]
        existing = db.execute(select(model).where(model.name == name)).scalar_one_or_none()
        if existing is not None:
            continue

        db.add(model(name=name, description=item["description"]))
        created_count += 1

    return created_count

def seed_reference_data() -> None:
    db = SessionLocal()
    try:
        created_total = 0
        created_total += _seed_model(db, Role, ROLES)
        created_total += _seed_model(db, AnalyzeStatus, ANALYZE_STATUSES)
        created_total += _seed_model(db, AnalyzeResult, ANALYZE_RESULTS)
        created_total += _seed_model(db, ExceptionType, EXCEPTION_TYPES)
        created_total += _seed_model(db, Channel, CHANNELS)

        if created_total > 0:
            db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()

def main() -> None:
    seed_reference_data()

if __name__ == "__main__":
    main()
