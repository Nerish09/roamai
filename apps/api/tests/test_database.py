from sqlalchemy.orm import Session

from app.database import get_db


def test_get_db_yields_a_session():
    gen = get_db()
    db = next(gen)
    assert isinstance(db, Session)
    gen.close()
