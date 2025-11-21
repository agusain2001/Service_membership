from sqlalchemy import create_engine, event, text
from sqlalchemy.orm import sessionmaker, declarative_base
from app.config import get_settings

settings = get_settings()

# Determine if using SQLite
is_sqlite = settings.database_url.startswith("sqlite")

# Create engine with appropriate settings
if is_sqlite:
    engine = create_engine(
        settings.database_url,
        connect_args={"check_same_thread": False}
    )
else:
    engine = create_engine(settings.database_url)

# Session factory
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base class for models
Base = declarative_base()


def get_db():
    """Dependency to get database session."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def create_tables():
    """Create all database tables."""
    Base.metadata.create_all(bind=engine)


def apply_triggers():
    """Apply database triggers based on database type."""
    with engine.connect() as conn:
        if is_sqlite:
            # SQLite trigger
            trigger_sql = """
            CREATE TRIGGER IF NOT EXISTS increment_check_ins
            AFTER INSERT ON attendance
            BEGIN
                UPDATE member 
                SET total_check_ins = total_check_ins + 1
                WHERE id = NEW.member_id;
            END;
            """
            conn.execute(text(trigger_sql))
            conn.commit()
        else:
            # PostgreSQL trigger
            function_sql = """
            CREATE OR REPLACE FUNCTION increment_member_check_ins()
            RETURNS TRIGGER AS $$
            BEGIN
                UPDATE member 
                SET total_check_ins = total_check_ins + 1
                WHERE id = NEW.member_id;
                RETURN NEW;
            END;
            $$ LANGUAGE plpgsql;
            """
            
            trigger_sql = """
            DROP TRIGGER IF EXISTS trigger_increment_check_ins ON attendance;
            CREATE TRIGGER trigger_increment_check_ins
            AFTER INSERT ON attendance
            FOR EACH ROW
            EXECUTE FUNCTION increment_member_check_ins();
            """
            
            conn.execute(text(function_sql))
            conn.execute(text(trigger_sql))
            conn.commit()


def init_db():
    """Initialize database: create tables and apply triggers."""
    create_tables()
    apply_triggers()