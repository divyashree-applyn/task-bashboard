"""Create tables and seed sample rows. Appliku runs this as the release command."""

from sqlalchemy import func, select

from backend.database import Base, SessionLocal, engine
from backend.models import Task

SEED = [
    ("Review the weekly plan", "Alex", "open"),
    ("Follow up with the design team", "Sam", "open"),
    ("Publish the status update", "You", "done"),
]


def init_db() -> None:
    Base.metadata.create_all(engine)
    with SessionLocal() as session:
        count = session.scalar(select(func.count()).select_from(Task)) or 0
        if count == 0:
            session.add_all(
                Task(title=title, owner=owner, status=status)
                for title, owner, status in SEED
            )
            session.commit()


if __name__ == "__main__":
    init_db()
    print("database ready")
