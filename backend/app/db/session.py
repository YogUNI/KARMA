from sqlalchemy import create_engine, MetaData
from sqlalchemy.orm import sessionmaker, DeclarativeBase
from app.core.config import settings

# Naming convention baku sesuai ADR & docs/04 agar migration constraint Alembic konsisten
POSTGRES_NAMING_CONVENTION = {
    "ix": "ix_%(column_0_label)s",
    "uq": "uq_%(table_name)s_%(column_0_name)s",
    "ck": "ck_%(table_name)s_%(constraint_name)s",
    "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
    "pk": "pk_%(table_name)s"
}


class Base(DeclarativeBase):
    metadata = MetaData(naming_convention=POSTGRES_NAMING_CONVENTION)


# Engine SQLAlchemy 2.x dengan driver psycopg v3 (postgresql+psycopg://...)
# pool_pre_ping=True menjaga koneksi dari timeout / stale connection (docs/03 §7)
engine = create_engine(
    settings.DATABASE_URL,
    pool_pre_ping=True,
    # E-30: echo SQL hanya bila diminta eksplisit (DB_ECHO=true). Menyalakannya
    # otomatis di development membuat parameter query (teks keluhan) tercetak di log.
    echo=bool(getattr(settings, "DB_ECHO", False)),
    connect_args={"connect_timeout": 5},
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def get_db():
    """Dependency injection generator untuk FastAPI router."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
