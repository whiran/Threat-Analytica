"""
Database initialization and session management
"""
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker, scoped_session
from sqlalchemy.pool import StaticPool
import logging
from models import Base
from config import DATABASE_URL

logger = logging.getLogger(__name__)

# Create engine with connection pooling
engine = create_engine(
    DATABASE_URL,
    echo=False,  # Set to True for SQL debugging
    connect_args={'check_same_thread': False},  # Required for SQLite
    poolclass=StaticPool  # Use static pool for SQLite
)

# Create session factory
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Thread-safe session
Session = scoped_session(SessionLocal)


def init_db():
    """
    Initialize database by creating all tables
    """
    try:
        Base.metadata.create_all(bind=engine)
        logger.info("Database initialized successfully")
        return True
    except Exception as e:
        logger.error(f"Error initializing database: {e}")
        return False


def get_session():
    """
    Get a new database session
    Use with context manager: with get_session() as session:
    """
    session = Session()
    try:
        yield session
        session.commit()
    except Exception as e:
        session.rollback()
        logger.error(f"Session error: {e}")
        raise
    finally:
        session.close()


def get_db():
    """
    Get database session for dependency injection
    """
    db = SessionLocal()
    try:
        return db
    finally:
        db.close()


def drop_all_tables():
    """
    Drop all tables (use with caution!)
    """
    Base.metadata.drop_all(bind=engine)
    logger.warning("All tables dropped")


def reset_database():
    """
    Reset database by dropping and recreating all tables
    """
    drop_all_tables()
    init_db()
    logger.info("Database reset completed")


# SQLite-specific optimizations
@event.listens_for(engine, 'connect')
def set_sqlite_pragma(dbapi_conn, connection_record):
    """
    Set SQLite performance optimizations
    """
    cursor = dbapi_conn.cursor()
    cursor.execute("PRAGMA journal_mode=WAL")  # Write-Ahead Logging
    cursor.execute("PRAGMA synchronous=NORMAL")  # Balance safety and speed
    cursor.execute("PRAGMA cache_size=10000")  # 10MB cache
    cursor.execute("PRAGMA temp_store=MEMORY")  # Store temp tables in memory
    cursor.close()
